from django.urls import path
from . import views

urlpatterns = [
    path("", views.projects, name="projects"),
    path("new/", views.edit, name="new_project"),
    path("<int:pk>/", views.detail, name="project"),
    path("<int:pk>/edit/", views.edit, name="edit_project"),
    path("<int:pk>/change/", views.change, name="change_project"),
    path("board/", views.board, name="board"),
    path("tasks/new/", views.task, name="new_task"),
    path("tasks/<int:pk>/", views.task, name="task"),
    path("tasks/<int:pk>/delete/", views.delete_task, name="delete_task"),
    path("tasks/<int:pk>/move/", views.move, name="move"),
]
