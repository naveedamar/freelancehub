from decimal import Decimal

from django.db import models
from django.utils import timezone

from accounts.models import CURRENCIES
from . import money


class Invoice(models.Model):
    workspace = models.ForeignKey("accounts.Workspace", on_delete=models.PROTECT)
    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT)
    project = models.ForeignKey("projects.Project", on_delete=models.PROTECT, blank=True, null=True)
    number = models.PositiveIntegerField()
    issue = models.DateField(default=timezone.localdate)
    due = models.DateField(db_index=True)
    currency = models.CharField(max_length=3, choices=CURRENCIES)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=16, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=16, decimal_places=2)
    total = models.DecimalField(max_digits=16, decimal_places=2)
    notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["workspace", "number"], name="invoice_number"),
            models.CheckConstraint(condition=models.Q(due__gte=models.F("issue")), name="invoice_dates"),
            models.CheckConstraint(condition=models.Q(tax_rate__range=(0, 100)), name="invoice_tax"),
            models.CheckConstraint(condition=models.Q(total__gte=0, subtotal__gte=0, tax_amount__gte=0), name="nonnegative_invoice"),
        ]

    def __str__(self):
        return f"INV-{self.number:04d}"

    @property
    def paid(self):
        return sum((p.amount for p in self.payment_set.all()), Decimal("0.00"))

    @property
    def balance(self):
        return self.total - self.paid

    @property
    def status(self):
        return money.status(self.balance, self.due, timezone.localdate())


class InvoiceItem(models.Model):
    invoice = models.ForeignKey("billing.Invoice", on_delete=models.CASCADE)
    description = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=8, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(quantity__gt=0, unit_price__gte=0), name="valid_line")]

    @property
    def line_total(self):
        return money.rounded(self.quantity * self.unit_price)


class Payment(models.Model):
    invoice = models.ForeignKey("billing.Invoice", on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=16, decimal_places=2)
    date = models.DateField(default=timezone.localdate)
    method = models.CharField(max_length=50)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    token = models.UUIDField(unique=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(amount__gt=0), name="positive_payment"),
            models.UniqueConstraint(fields=["invoice", "reference"], condition=~models.Q(reference=""), name="payment_reference"),
        ]
