from django.contrib.auth.views import LoginView
from django.urls import include, path
from . import views
from .forms import Login

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("login/", LoginView.as_view(authentication_form=Login), name="login"),
    path("settings/", views.settings, name="settings"),
    path("photo/", views.photo, name="photo"),
    path("switch/<int:pk>/", views.switch, name="switch"),
    path("team/", views.team, name="team"),
    path("", include("django.contrib.auth.urls")),
]
