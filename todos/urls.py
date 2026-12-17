from django.urls import path

from . import views

app_name = "todos"

urlpatterns = [
    path("lists/", views.index, name="index"),
    path("", views.index, name="home"),
    path("lists/new/", views.create_list, name="list-create"),
    path("lists/<uuid:pk>/", views.list_detail, name="list-detail"),
    path("lists/<uuid:pk>/rename/", views.rename_list, name="list-rename"),
    path("lists/<uuid:pk>/delete/", views.delete_list, name="list-delete"),
    path("lists/<uuid:pk>/items/add/", views.add_item, name="item-add"),
    path("items/<uuid:pk>/edit/", views.edit_item, name="item-edit"),
    path("items/<uuid:pk>/toggle/", views.toggle_item, name="item-toggle"),
    path("items/<uuid:pk>/delete/", views.delete_item, name="item-delete"),
]
