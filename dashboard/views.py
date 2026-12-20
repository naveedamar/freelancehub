from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

from django.core.paginator import Paginator
from django.shortcuts import render
from django.utils import timezone

from accounts.access import workspace
from billing.models import Payment
from messaging.models import Message
from projects.models import Task, STAGES
from django.db.models import Count


def page(request, objects):
    return Paginator(objects, 12).get_page(request.GET.get("page"))


def balances(invoices):
    amounts = defaultdict(Decimal)
    for invoice in invoices:
        amounts[invoice.currency] += invoice.balance
    return dict(amounts)


def home(request):
    return render(request, "dashboard/home.html")


@workspace
def dashboard(request):
    space = request.space
    today = timezone.localdate()
    projects = space.project_set.filter(archived=False).exclude(
        status="Completed").prefetch_related("task_set").order_by("deadline")
    stages = dict(space.project_set.filter(archived=False).values_list(
        "status").annotate(count=Count("pk")))
    invoices = list(space.invoice_set.prefetch_related("payment_set"))
    received = defaultdict(Decimal)
    monthly = defaultdict(Decimal)
    payments = Payment.objects.filter(invoice__workspace=space).select_related(
        "invoice").order_by("-date", "-pk")
    for payment in payments:
        received[payment.invoice.currency] += payment.amount
        if payment.date >= today.replace(day=1):
            monthly[payment.invoice.currency] += payment.amount
    counts = {s: sum(i.status == s for i in invoices) for s in ("Pending", "Paid", "Overdue")}
    return render(request, "dashboard/index.html", {
        "stages": [(s, stages.get(s, 0)) for s, _ in STAGES], "project_count": sum(stages.values()),
        "clients": space.client_set.filter(archived=False).count(),
        "projects": projects[:5], "active": projects.count(), "counts": counts,
        "invoice_count": len(invoices), "received": dict(received), "monthly": dict(monthly),
        "outstanding": balances(invoices), "payments": payments[:4],
        "tasks": Task.objects.filter(project__workspace=space, project__archived=False,
                                     due__lte=today + timedelta(days=14)).exclude(status="Done").order_by("due")[:6],
        "recent": Message.objects.filter(conversation__workspace=space).select_related("conversation__client").order_by("-created")[:4],
    })
