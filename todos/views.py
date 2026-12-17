from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .forms import ItemForm, ListForm
from .models import TodoList
from .ownership import get_owned_item, get_owned_list


def _lists_for(user):
    return TodoList.objects.for_user(user).annotate(
        open_count=Count("items", filter=Q(items__done=False))
    )


def _detail_context(todo_list, item_form=None, rename_form=None):
    return {
        "todo_list": todo_list,
        "items": todo_list.items.all(),
        "open_count": todo_list.items.filter(done=False).count(),
        "item_form": item_form or ItemForm(),
        "rename_form": rename_form or ListForm(instance=todo_list),
    }


@login_required
@never_cache
def index(request):
    return render(
        request,
        "todos/index.html",
        {"lists": _lists_for(request.user), "list_form": ListForm()},
    )


@login_required
@never_cache
@require_POST
def create_list(request):
    form = ListForm(request.POST)
    if form.is_valid():
        todo_list = form.save(commit=False)
        todo_list.owner = request.user
        todo_list.save()
        return redirect("todos:list-detail", pk=todo_list.pk)
    return render(
        request,
        "todos/index.html",
        {"lists": _lists_for(request.user), "list_form": form},
    )


@login_required
@never_cache
def list_detail(request, pk):
    todo_list = get_owned_list(request.user, pk)
    return render(request, "todos/list_detail.html", _detail_context(todo_list))


@login_required
@never_cache
@require_POST
def rename_list(request, pk):
    todo_list = get_owned_list(request.user, pk)
    form = ListForm(request.POST, instance=todo_list)
    if form.is_valid():
        form.save()
        return redirect("todos:list-detail", pk=todo_list.pk)
    return render(
        request,
        "todos/list_detail.html",
        _detail_context(todo_list, rename_form=form),
    )


@login_required
@never_cache
def delete_list(request, pk):
    todo_list = get_owned_list(request.user, pk)
    if request.method == "POST":
        todo_list.delete()
        return redirect("todos:index")
    return render(request, "todos/list_confirm_delete.html", {"todo_list": todo_list})


@login_required
@never_cache
@require_POST
def add_item(request, pk):
    todo_list = get_owned_list(request.user, pk)
    form = ItemForm(request.POST)
    if form.is_valid():
        item = form.save(commit=False)
        item.todo_list = todo_list
        item.save()
        return redirect("todos:list-detail", pk=todo_list.pk)
    return render(
        request, "todos/list_detail.html", _detail_context(todo_list, item_form=form)
    )


@login_required
@never_cache
@require_POST
def edit_item(request, pk):
    item = get_owned_item(request.user, pk)
    form = ItemForm(request.POST, instance=item)
    if form.is_valid():
        form.save()
        return redirect("todos:list-detail", pk=item.todo_list_id)
    return render(
        request,
        "todos/list_detail.html",
        _detail_context(item.todo_list, item_form=form),
    )


@login_required
@never_cache
@require_POST
def toggle_item(request, pk):
    item = get_owned_item(request.user, pk)
    item.done = not item.done
    item.save(update_fields=["done"])
    return redirect("todos:list-detail", pk=item.todo_list_id)


@login_required
@never_cache
@require_POST
def delete_item(request, pk):
    item = get_owned_item(request.user, pk)
    todo_list_id = item.todo_list_id
    item.delete()
    return redirect("todos:list-detail", pk=todo_list_id)
