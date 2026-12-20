from functools import wraps

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404

from .models import Membership, Profile, Workspace


@transaction.atomic
def provision(user):
    Profile.objects.get_or_create(user=user)
    space, _ = Workspace.objects.get_or_create(
        owner=user, defaults={"name": (user.first_name or "My") + " workspace"})
    Membership.objects.get_or_create(workspace=space, member=user, defaults={"role": "owner"})
    return space


def spaces(user):
    return Workspace.objects.filter(membership__member=user, membership__active=True)


def workspace(view):
    @login_required
    @wraps(view)
    def scoped(request, *args, **kwargs):
        available = spaces(request.user)
        selected = request.session.get("space")
        request.space = available.filter(pk=selected).first() if selected else None
        if request.space is None:
            request.space = provision(request.user)
            request.session["space"] = request.space.pk
        return view(request, *args, **kwargs)
    return scoped


def context(request):
    features = {"profile_uploads": settings.PROFILE_UPLOADS,
                "password_reset_enabled": settings.PASSWORD_RESET_ENABLED,
                "local_email": not settings.PRODUCTION}
    if not hasattr(request, "space"):
        return features
    from notifications.services import reminders
    reminders(request.space, request.user)
    notices = request.user.notification_set.filter(workspace=request.space)
    return {**features, "space": request.space, "spaces": spaces(request.user),
            "unread": notices.filter(read=False).count(), "latest": notices[:4]}


def scoped_object(request, model, pk, **kwargs):
    return get_object_or_404(model, workspace=request.space, pk=pk, **kwargs)
