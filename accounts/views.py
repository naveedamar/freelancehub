from django.conf import settings as config
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.http import FileResponse, Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from config.media import UploadUnavailable

from .access import provision, spaces, workspace
from .forms import Identity, Preferences, Signup
from .models import Membership, Profile


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = Signup(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            with transaction.atomic():
                user = form.save()
                provision(user)
        except IntegrityError:
            form.add_error("email", "This address is already registered.")
        else:
            login(request, user)
            return redirect("dashboard")
    return render(request, "registration/login.html", {"form": form, "signup": True})


@workspace
def settings(request):
    data = request.POST if request.method == "POST" else None
    identity = Identity(data, instance=request.user)
    prefs = Preferences(data, request.FILES or None, instance=request.user.profile)
    if not config.PROFILE_UPLOADS:
        prefs.fields.pop("photo")
        if "photo" in request.FILES:
            prefs.add_error(None, "Photo uploads are unavailable on this service.")
    if identity.is_valid() and prefs.is_valid():
        try:
            with transaction.atomic():
                identity.save()
                prefs.save()
        except UploadUnavailable:
            prefs.add_error("photo", "Photo storage is unavailable. Retry later or save without a photo.")
        except IntegrityError:
            identity.add_error("email", "Email already in use.")
        else:
            messages.success(request, "Settings saved.")
            return redirect("settings")
    return render(request, "settings/index.html", {"identity": identity, "prefs": prefs,
                                                   "members": request.space.membership_set.select_related("member")})


@require_POST
@login_required
def theme(request):
    appearance = request.POST.get("theme")
    if appearance not in Profile.Theme.values:
        return JsonResponse({"error": "Choose Light, Dark or System default."}, status=400)
    Profile.objects.update_or_create(user=request.user, defaults={"theme": appearance})
    return JsonResponse({"theme": appearance})


@workspace
def photo(request):
    image = request.user.profile.photo
    if not config.PROFILE_UPLOADS or not image:
        raise Http404
    try:
        response = FileResponse(image.open("rb"), content_type="image/jpeg")
    except FileNotFoundError:
        raise Http404
    response["Cache-Control"] = "private, no-store"
    return response


@workspace
@require_POST
def switch(request, pk):
    request.session["space"] = get_object_or_404(spaces(request.user), pk=pk).pk
    return redirect("dashboard")


@workspace
@require_POST
def team(request):
    if request.space.owner_id != request.user.pk:
        return HttpResponseForbidden()
    email = request.POST.get("email", "").strip().lower()
    member = User.objects.filter(username=email, is_active=True).exclude(pk=request.user.pk).first()
    if member and request.POST.get("action") in ("add", "remove"):
        Membership.objects.update_or_create(workspace=request.space, member=member,
                                            defaults={"role": "editor", "active": request.POST.get("action") == "add"})
        messages.success(request, "Membership updated.")
    else:
        messages.error(request, "Use another registered account’s email.")
    return redirect("settings")
