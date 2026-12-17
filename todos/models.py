import uuid

from django.conf import settings
from django.db import models


class OwnedListQuerySet(models.QuerySet):
    """The safe default path: every list lookup is scoped to its owner."""

    def for_user(self, user):
        return self.filter(owner=user)


class ItemQuerySet(models.QuerySet):
    """Items are reachable only through a list owned by the given user."""

    def for_user(self, user):
        return self.filter(todo_list__owner=user)


class TodoList(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lists",
    )
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OwnedListQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Item(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    todo_list = models.ForeignKey(
        TodoList, on_delete=models.CASCADE, related_name="items"
    )
    text = models.CharField(max_length=500)
    done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ItemQuerySet.as_manager()

    class Meta:
        ordering = ["done", "created_at"]

    def __str__(self):
        return self.text
