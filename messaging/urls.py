from django.urls import path
from . import views

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("<int:pk>/", views.inbox, name="thread"),
    path("<int:pk>/read/", views.read, name="read_thread"),
]
