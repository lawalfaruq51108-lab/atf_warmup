from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from todos.models import Item, TodoList

User = get_user_model()
PASSWORD = "Str0ngPass!23"


class ItemCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="a@example.com", password=PASSWORD)
        self.client.force_login(self.user)
        self.todo_list = TodoList.objects.create(owner=self.user, name="List")

    def detail_url(self):
        return reverse("todos:list-detail", args=[self.todo_list.pk])

    def test_add_item(self):
        response = self.client.post(
            reverse("todos:item-add", args=[self.todo_list.pk]), {"text": "  Milk  "}
        )
        self.assertRedirects(response, self.detail_url())
        self.assertTrue(Item.objects.filter(text="Milk", done=False).exists())

    def test_empty_item_rejected(self):
        for text in ["", "   "]:
            with self.subTest(text=text):
                response = self.client.post(
                    reverse("todos:item-add", args=[self.todo_list.pk]),
                    {"text": text},
                )
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Please enter an item.")
        self.assertEqual(Item.objects.count(), 0)

    def test_edit_item(self):
        item = Item.objects.create(todo_list=self.todo_list, text="Before")
        response = self.client.post(
            reverse("todos:item-edit", args=[item.pk]), {"text": "After"}
        )
        self.assertRedirects(response, self.detail_url())
        item.refresh_from_db()
        self.assertEqual(item.text, "After")

    def test_toggle_done_and_back(self):
        item = Item.objects.create(todo_list=self.todo_list, text="Task")
        url = reverse("todos:item-toggle", args=[item.pk])
        self.client.post(url)
        item.refresh_from_db()
        self.assertTrue(item.done)
        self.client.post(url)
        item.refresh_from_db()
        self.assertFalse(item.done)

    def test_delete_item(self):
        item = Item.objects.create(todo_list=self.todo_list, text="Task")
        response = self.client.post(reverse("todos:item-delete", args=[item.pk]))
        self.assertRedirects(response, self.detail_url())
        self.assertFalse(Item.objects.filter(pk=item.pk).exists())

    def test_open_count_updates_on_every_change(self):
        url = reverse("todos:item-add", args=[self.todo_list.pk])
        self.client.post(url, {"text": "a"})
        self.client.post(url, {"text": "b"})
        response = self.client.get(self.detail_url())
        self.assertContains(response, "2 open")

        item = Item.objects.get(text="a")
        self.client.post(reverse("todos:item-toggle", args=[item.pk]))
        response = self.client.get(self.detail_url())
        self.assertContains(response, "1 open")

        self.client.post(reverse("todos:item-delete", args=[item.pk]))
        response = self.client.get(self.detail_url())
        self.assertContains(response, "1 open")

    def test_done_items_are_marked_and_sorted_below_open_items(self):
        done = Item.objects.create(todo_list=self.todo_list, text="Done task", done=True)
        Item.objects.create(todo_list=self.todo_list, text="Open task")
        response = self.client.get(self.detail_url())
        self.assertContains(response, 'class="item is-done"')
        self.assertLess(
            response.content.decode().index("Open task"),
            response.content.decode().index("Done task"),
        )
        self.assertTrue(done.done)

    def test_missing_item_returns_404(self):
        import uuid

        response = self.client.post(
            reverse("todos:item-toggle", args=[uuid.uuid4()])
        )
        self.assertEqual(response.status_code, 404)
