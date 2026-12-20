from django.contrib import messages
from django.db.models import Q, ProtectedError
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from accounts.access import scoped_object, workspace
from billing.models import Payment
from dashboard.views import page, balances
from messaging.models import Message
from .forms import ClientForm
from .models import Client


@workspace
def directory(request):
    q = request.GET.get("q", "").strip()
    rows = request.space.client_set.filter(Q(name__icontains=q) | Q(
        company__icontains=q) | Q(email__icontains=q))
    state = request.GET.get("status", "Active")
    if state != "All":
        rows = rows.filter(archived=state == "Archived")
    order = request.GET.get("sort")
    rows = rows.order_by({"new": "-created", "company": "company",
                          "reverse": "-name"}.get(order, "name"), "pk")
    return render(request, "clients/list.html", {"page": page(request, rows), "state": state})


@workspace
def detail(request, pk):
    client = scoped_object(request, Client, pk)
    invoices = client.invoice_set.filter(workspace=request.space).prefetch_related("payment_set")
    return render(request, "clients/detail.html", {
        "c": client, "invoices": invoices, "amounts": balances(invoices),
        "payments": Payment.objects.filter(invoice__in=invoices).select_related("invoice").order_by("-date"),
        "history": Message.objects.filter(conversation__client=client, conversation__workspace=request.space).order_by("-created")[:5],
    })


@workspace
def edit(request, pk=None):
    client = scoped_object(request, Client, pk) if pk else Client(workspace=request.space)
    form = ClientForm(request.POST if request.method == "POST" else None, instance=client)
    if form.is_valid():
        form.save()
        messages.success(request, "Client saved.")
        return redirect("client", client.pk)
    return render(request, "form.html", {"form": form, "title": "Edit client" if pk else "Add client", "cancel": "/clients/"})


def change_record(request, record, destination):
    action = request.POST.get("action")
    if action == "delete":
        try:
            record.delete()
            messages.success(request, "Record deleted.")
            return redirect(destination)
        except ProtectedError:
            messages.error(request, "Linked history prevents deletion. Archive this record instead.")
    elif action in ("archive", "restore"):
        record.archived = action == "archive"
        record.save(update_fields=["archived", "updated"])
        messages.success(request, "Archive status updated.")
    return redirect(request.path.removesuffix("change/"))


@workspace
@require_POST
def change(request, pk):
    return change_record(request, scoped_object(request, Client, pk), "clients")
