from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from todos.models import Item, TodoList

User = get_user_model()
PASSWORD = "Str0ngPass!23"


class ListCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="a@example.com", password=PASSWORD)
        self.client.force_login(self.user)

    def test_create_list_strips_name(self):
        response = self.client.post(
            reverse("todos:list-create"), {"name": "  Groceries  "}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            TodoList.objects.filter(owner=self.user, name="Groceries").exists()
        )

    def test_empty_or_whitespace_name_rejected(self):
        for name in ["", "   "]:
            with self.subTest(name=name):
                response = self.client.post(
                    reverse("todos:list-create"), {"name": name}
                )
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Please enter a list name.")
        self.assertEqual(TodoList.objects.count(), 0)

    def test_rename_list(self):
        todo_list = TodoList.objects.create(owner=self.user, name="Old")
        response = self.client.post(
            reverse("todos:list-rename", args=[todo_list.pk]), {"name": "New"}
        )
        self.assertRedirects(
            response, reverse("todos:list-detail", args=[todo_list.pk])
        )
        todo_list.refresh_from_db()
        self.assertEqual(todo_list.name, "New")

    def test_delete_has_confirmation_step_and_removes_items(self):
        todo_list = TodoList.objects.create(owner=self.user, name="Old")
        Item.objects.create(todo_list=todo_list, text="x")
        url = reverse("todos:list-delete", args=[todo_list.pk])

        confirm = self.client.get(url)
        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, "Are you sure")
        self.assertTrue(TodoList.objects.filter(pk=todo_list.pk).exists())

        deleted = self.client.post(url)
        self.assertRedirects(deleted, reverse("todos:index"))
        self.assertFalse(TodoList.objects.filter(pk=todo_list.pk).exists())
        self.assertFalse(Item.objects.exists())

    def test_overview_shows_only_own_lists_with_open_counts(self):
        other = User.objects.create_user(email="b@example.com", password=PASSWORD)
        mine = TodoList.objects.create(owner=self.user, name="Mine")
        TodoList.objects.create(owner=other, name="Theirs")
        Item.objects.create(todo_list=mine, text="open 1")
        Item.objects.create(todo_list=mine, text="open 2")
        Item.objects.create(todo_list=mine, text="done", done=True)

        response = self.client.get(reverse("todos:index"))
        self.assertContains(response, "Mine")
        self.assertNotContains(response, "Theirs")
        self.assertContains(response, "2 open")

    def test_missing_list_returns_404(self):
        import uuid

        response = self.client.get(
            reverse("todos:list-detail", args=[uuid.uuid4()])
        )
        self.assertEqual(response.status_code, 404)
