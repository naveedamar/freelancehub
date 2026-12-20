from django.conf import settings
from django.http import FileResponse, HttpResponse, JsonResponse
from django.urls import include, path
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_safe


@require_safe
def health(request):
    return JsonResponse({"status": "ok"})


@require_safe
@cache_control(public=True, max_age=86400)
def favicon(request):
    icon = settings.BASE_DIR / "static" / "icons" / "favicon.ico"
    return FileResponse(icon.open("rb"), content_type="image/x-icon")


@require_safe
def robots(request):
    rules = """User-agent: *
Disallow: /accounts/
Disallow: /dashboard/
Disallow: /clients/
Disallow: /projects/
Disallow: /billing/
Disallow: /messages/
Disallow: /notifications/
Disallow: /media/
Disallow: /health/
Allow: /
"""
    return HttpResponse(rules, content_type="text/plain; charset=utf-8")


urlpatterns = [
    path("favicon.ico", favicon, name="favicon"),
    path("robots.txt", robots, name="robots"),
    path("health/", health, name="health"),
    path("accounts/", include("accounts.urls")),
    path("clients/", include("clients.urls")),
    path("projects/", include("projects.urls")),
    path("billing/", include("billing.urls")),
    path("messages/", include("messaging.urls")),
    path("notifications/", include("notifications.urls")),
    path("", include("dashboard.urls")),
]
