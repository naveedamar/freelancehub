from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from accounts.access import workspace, scoped_object
from clients.models import Client
from notifications.services import notify
from .forms import MessageForm
from .models import Conversation, Message


def records(request, client=None):
    rows = Message.objects.filter(conversation__workspace=request.space)
    return rows.filter(conversation__client=client) if client else rows


@workspace
def inbox(request, pk=None):
    client = scoped_object(request, Client, pk) if pk else None
    if request.method == "POST" and not client:
        return redirect("inbox")
    form = MessageForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        with transaction.atomic():
            conversation, _ = Conversation.objects.get_or_create(workspace=request.space, client=client)
            message = form.save(commit=False)
            message.conversation = conversation
            message.sender = request.user
            message.save()
            message.readers.add(request.user)
            conversation.save(update_fields=["updated"])
            notify(request.space, "message", "New internal message", str(client),
                   f"/messages/{pk}/", f"message-{message.pk}", exclude=request.user)
        return redirect("thread", pk)
    q = request.GET.get("q", "")
    clients = request.space.client_set.filter(Q(name__icontains=q) | Q(
        company__icontains=q)).order_by("-conversation__updated", "name")
    unread = records(request).exclude(readers=request.user)
    counts = dict(unread.values_list("conversation__client_id").annotate(count=Count("pk")))
    return render(request, "messaging/inbox.html", {
        "threads": [(c, counts.get(c.pk, 0)) for c in clients], "c": client, "form": form,
        "unseen": counts.get(pk, 0), "history": records(request, client).select_related("sender").prefetch_related("readers").order_by("created") if client else [],
    })


@workspace
@require_POST
def read(request, pk):
    client = scoped_object(request, Client, pk)
    for message in records(request, client).exclude(readers=request.user):
        message.readers.add(request.user)
    return redirect("thread", pk)
