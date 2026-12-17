from django.shortcuts import get_object_or_404

from .models import Item, TodoList


def get_owned_list(user, pk):
    """Return the list only if the given user owns it; otherwise 404."""
    return get_object_or_404(TodoList.objects.for_user(user), pk=pk)


def get_owned_item(user, pk):
    """Return the item only if its list is owned by the given user."""
    return get_object_or_404(Item.objects.for_user(user), pk=pk)
