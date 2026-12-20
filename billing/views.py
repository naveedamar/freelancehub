from uuid import uuid4

from django.contrib import messages
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.access import workspace, scoped_object
from accounts.models import Workspace
from dashboard.views import page
from notifications.services import notify
from .forms import InvoiceForm, Items, PaymentForm
from .models import Invoice, InvoiceItem, Payment
from .money import totals


@workspace
def invoices(request):
    q = request.GET.get("q", "").strip()
    match = Q(client__name__icontains=q) | Q(client__company__icontains=q)
    number = q.upper().removeprefix("INV-")
    if number.isascii() and number.isdigit() and len(number) <= 10:
        match |= Q(number=int(number))
    rows = request.space.invoice_set.filter(match).select_related(
        "client").prefetch_related("payment_set").order_by("-number")
    status = request.GET.get("status")
    if status:
        rows = [i for i in rows if i.status == status]
    return render(request, "billing/list.html", {"page": page(request, rows), "states": ["Paid", "Pending", "Overdue"]})


@workspace
@transaction.atomic
def builder(request, pk=None):
    space = Workspace.objects.select_for_update().get(pk=request.space.pk)
    profile = request.user.profile
    if pk:
        invoice = get_object_or_404(space.invoice_set.select_for_update(), pk=pk)
        if invoice.payment_set.exists():
            messages.error(request, "Invoices with payments are locked.")
            return redirect("invoice", pk)
    else:
        if not space.client_set.filter(archived=False).exists():
            messages.info(request, "Add or restore a client before invoicing.")
            return redirect("clients")
        invoice = Invoice(workspace=space, number=space.next_invoice,
                          currency=profile.currency, tax_rate=profile.tax)
    data = request.POST if request.method == "POST" else None
    form = InvoiceForm(space, data, instance=invoice, initial={}
                       if pk else {"client": request.GET.get("client")})
    items = Items(data, instance=invoice, prefix="items",
                  queryset=invoice.invoiceitem_set.order_by("pk") if pk else InvoiceItem.objects.none())
    if data is not None and form.is_valid() and items.is_valid():
        persisted = set(invoice.invoiceitem_set.values_list("pk", flat=True)) if pk else set()
        submitted = [f.instance.pk for f in items.initial_forms]
        if set(submitted) != persisted or len(submitted) != len(persisted):
            form.add_error(None, "Invoice lines changed. Reload before saving.")
        else:
            lines = [(f.cleaned_data["quantity"], f.cleaned_data["unit_price"]) for f in items
                     if f.cleaned_data and not f.cleaned_data.get("DELETE")]
            invoice.subtotal, invoice.tax_amount, invoice.total = totals(lines, invoice.tax_rate)
            if invoice.total >= 10**14:
                form.add_error(None, "Invoice total exceeds the supported range.")
            else:
                if invoice.project_id:
                    get_object_or_404(space.project_set.select_for_update(),
                                      pk=invoice.project_id, client=invoice.client)
                form.save()
                items.save()
                if not pk:
                    space.next_invoice += 1
                    space.save(update_fields=["next_invoice"])
                messages.success(request, "Invoice saved.")
                return redirect("invoice", invoice.pk)
    return render(request, "billing/builder.html", {"form": form, "items": items, "invoice": invoice})


@workspace
def detail(request, pk):
    invoice = scoped_object(request, Invoice, pk)
    form = PaymentForm(instance=Payment(invoice=invoice, token=uuid4()),
                       initial={"amount": invoice.balance})
    return show(request, invoice, form)


def show(request, invoice, form):
    return render(request, "billing/detail.html", {"i": invoice, "form": form,
                                                   "payments": invoice.payment_set.order_by("-date", "-pk")})


@workspace
@require_POST
@transaction.atomic
def pay(request, pk):
    invoice = get_object_or_404(request.space.invoice_set.select_for_update(), pk=pk)
    form = PaymentForm(request.POST, instance=Payment(invoice=invoice))
    if form.is_valid():
        try:
            with transaction.atomic():
                payment = form.save()
        except IntegrityError:
            form.add_error(None, "Duplicate payment. Check payment history before retrying.")
        else:
            notify(request.space, "invoice", "Payment recorded", f"{invoice} · {invoice.currency} {payment.amount}",
                   f"/billing/{pk}/", f"payment-{payment.pk}")
            messages.success(request, "Payment recorded.")
            return redirect("invoice", pk)
    messages.error(
        request, "Payment not saved. Check the balance, reference and submission token. Reload if already submitted.")
    return show(request, invoice, form)


@workspace
def history(request):
    rows = Payment.objects.filter(invoice__workspace=request.space).select_related(
        "invoice__client").order_by("-date", "-pk")
    return render(request, "billing/payments.html", {"page": page(request, rows)})
