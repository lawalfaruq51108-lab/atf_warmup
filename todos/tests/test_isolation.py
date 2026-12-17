"""Proof for requirement D3: one user can never read or change another's data."""
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from todos.models import Item, TodoList

User = get_user_model()
PASSWORD = "Str0ngPass!23"


class CrossUserIsolationTests(TestCase):
    def setUp(self):
        self.a = User.objects.create_user(email="a@example.com", password=PASSWORD)
        self.b = User.objects.create_user(email="b@example.com", password=PASSWORD)
        self.a_list = TodoList.objects.create(owner=self.a, name="A's private list")
        self.a_item = Item.objects.create(
            todo_list=self.a_list, text="A's private item"
        )
        self.b_client = Client()
        self.b_client.force_login(self.b)

    def test_b_cannot_view_a_list(self):
        response = self.b_client.get(
            reverse("todos:list-detail", args=[self.a_list.pk])
        )
        self.assertEqual(response.status_code, 404)
        self.assertNotIn("A's private item", response.content.decode())

    def test_b_cannot_see_a_list_on_confirmation_page(self):
        response = self.b_client.get(
            reverse("todos:list-delete", args=[self.a_list.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_b_index_shows_no_a_lists(self):
        response = self.b_client.get(reverse("todos:index"))
        self.assertNotContains(response, "A's private list")

    def test_b_cannot_rename_a_list(self):
        response = self.b_client.post(
            reverse("todos:list-rename", args=[self.a_list.pk]), {"name": "hacked"}
        )
        self.assertEqual(response.status_code, 404)
        self.a_list.refresh_from_db()
        self.assertEqual(self.a_list.name, "A's private list")

    def test_b_cannot_delete_a_list(self):
        response = self.b_client.post(
            reverse("todos:list-delete", args=[self.a_list.pk])
        )
        self.assertEqual(response.status_code, 404)
        self.assertTrue(TodoList.objects.filter(pk=self.a_list.pk).exists())

    def test_b_cannot_add_item_into_a_list(self):
        response = self.b_client.post(
            reverse("todos:item-add", args=[self.a_list.pk]), {"text": "injected"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Item.objects.filter(text="injected").exists())

    def test_b_cannot_edit_a_item(self):
        response = self.b_client.post(
            reverse("todos:item-edit", args=[self.a_item.pk]), {"text": "hacked"}
        )
        self.assertEqual(response.status_code, 404)
        self.a_item.refresh_from_db()
        self.assertEqual(self.a_item.text, "A's private item")

    def test_b_cannot_toggle_a_item(self):
        response = self.b_client.post(
            reverse("todos:item-toggle", args=[self.a_item.pk])
        )
        self.assertEqual(response.status_code, 404)
        self.a_item.refresh_from_db()
        self.assertFalse(self.a_item.done)

    def test_b_cannot_delete_a_item(self):
        response = self.b_client.post(
            reverse("todos:item-delete", args=[self.a_item.pk])
        )
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Item.objects.filter(pk=self.a_item.pk).exists())

    def test_unauthenticated_posts_redirect_and_change_nothing(self):
        anonymous = Client()
        response = anonymous.post(
            reverse("todos:list-create"), {"name": "anonymous list"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith("/login/"))
        self.assertFalse(TodoList.objects.filter(name="anonymous list").exists())

        response = anonymous.post(
            reverse("todos:item-toggle", args=[self.a_item.pk])
        )
        self.assertEqual(response.status_code, 302)
        self.a_item.refresh_from_db()
        self.assertFalse(self.a_item.done)

    def test_post_without_csrf_token_is_forbidden(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.a)
        response = client.post(reverse("todos:list-create"), {"name": "no csrf"})
        self.assertEqual(response.status_code, 403)
        self.assertFalse(TodoList.objects.filter(name="no csrf").exists())

    def test_user_scoped_querysets(self):
        other = TodoList.objects.create(owner=self.b, name="B's list")
        self.assertEqual(
            list(TodoList.objects.for_user(self.a)), [self.a_list]
        )
        self.assertEqual(
            list(Item.objects.for_user(self.a)), [self.a_item]
        )
        self.assertNotIn(self.a_list, TodoList.objects.for_user(self.b))
        self.assertNotIn(other, TodoList.objects.for_user(self.a))
