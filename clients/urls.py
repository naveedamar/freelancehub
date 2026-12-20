from django.urls import path
from . import views

urlpatterns = [
    path("", views.directory, name="clients"),
    path("new/", views.edit, name="new_client"),
    path("<int:pk>/", views.detail, name="client"),
    path("<int:pk>/edit/", views.edit, name="edit_client"),
    path("<int:pk>/change/", views.change, name="change_client"),
]
