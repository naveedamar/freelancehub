from django.conf import settings
from django.contrib.auth.views import LoginView, PasswordResetView
from django.views.generic import TemplateView
from django.urls import include, path
from . import views
from .forms import Login

reset_view = (PasswordResetView.as_view() if settings.PASSWORD_RESET_ENABLED else
              TemplateView.as_view(template_name="registration/password_reset_form.html"))

urlpatterns = [
    path("password_reset/", reset_view, name="password_reset"),
    path("signup/", views.signup, name="signup"),
    path("login/", LoginView.as_view(authentication_form=Login), name="login"),
    path("settings/", views.settings, name="settings"),
    path("theme/", views.theme, name="theme"),
    path("photo/", views.photo, name="photo"),
    path("switch/<int:pk>/", views.switch, name="switch"),
    path("team/", views.team, name="team"),
    path("", include("django.contrib.auth.urls")),
]
