from django.urls import path
from . import views

urlpatterns = [
    path("", views.history, name="notifications"),
    path("read/", views.read, name="read_all"),
    path("<int:pk>/read/", views.read, name="read"),
]
