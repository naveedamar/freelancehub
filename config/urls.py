from django.urls import include, path

urlpatterns = [
    path("accounts/", include("accounts.urls")),
    path("clients/", include("clients.urls")),
    path("projects/", include("projects.urls")),
    path("billing/", include("billing.urls")),
    path("messages/", include("messaging.urls")),
    path("notifications/", include("notifications.urls")),
    path("", include("dashboard.urls")),
]
