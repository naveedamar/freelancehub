from django.db import migrations, models
from django.utils import timezone

CURRENCIES = [(c, c) for c in ("PKR", "USD", "EUR", "GBP", "AED", "CAD", "AUD", "INR")]


class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length'), ('accounts',
                                                                        '0001_initial'), ('clients', '0001_initial'), ('projects', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Invoice",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("workspace", models.ForeignKey("accounts.Workspace", on_delete=models.PROTECT)),
                ("client", models.ForeignKey("clients.Client", on_delete=models.PROTECT)),
                ("project", models.ForeignKey("projects.Project",
                                              on_delete=models.PROTECT, blank=True, null=True)),
                ("number", models.PositiveIntegerField()),
                ("issue", models.DateField(default=timezone.localdate)),
                ("due", models.DateField(db_index=True)),
                ("currency", models.CharField(max_length=3, choices=CURRENCIES)),
                ("tax_rate", models.DecimalField(max_digits=5, decimal_places=2, default=0)),
                ("subtotal", models.DecimalField(max_digits=16, decimal_places=2)),
                ("tax_amount", models.DecimalField(max_digits=16, decimal_places=2)),
                ("total", models.DecimalField(max_digits=16, decimal_places=2)),
                ("notes", models.TextField(blank=True)),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=["workspace", "number"], name="invoice_number"),
                    models.CheckConstraint(condition=models.Q(
                        due__gte=models.F("issue")), name="invoice_dates"),
                    models.CheckConstraint(condition=models.Q(
                        tax_rate__range=(0, 100)), name="invoice_tax"),
                    models.CheckConstraint(condition=models.Q(
                        total__gte=0, subtotal__gte=0, tax_amount__gte=0), name="nonnegative_invoice"),
                ],
            },
        ),
        migrations.CreateModel(
            name="InvoiceItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("invoice", models.ForeignKey("billing.Invoice", on_delete=models.CASCADE)),
                ("description", models.CharField(max_length=200)),
                ("quantity", models.DecimalField(max_digits=8, decimal_places=2)),
                ("unit_price", models.DecimalField(max_digits=12, decimal_places=2)),
            ],
            options={
                "constraints": [models.CheckConstraint(condition=models.Q(quantity__gt=0, unit_price__gte=0), name="valid_line")],
            },
        ),
        migrations.CreateModel(
            name="Payment",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("invoice", models.ForeignKey("billing.Invoice", on_delete=models.PROTECT)),
                ("amount", models.DecimalField(max_digits=16, decimal_places=2)),
                ("date", models.DateField(default=timezone.localdate)),
                ("method", models.CharField(max_length=50)),
                ("reference", models.CharField(max_length=100, blank=True)),
                ("notes", models.TextField(blank=True)),
                ("token", models.UUIDField(unique=True)),
            ],
            options={
                "constraints": [
                    models.CheckConstraint(condition=models.Q(amount__gt=0), name="positive_payment"),
                    models.UniqueConstraint(fields=["invoice", "reference"], condition=~models.Q(
                        reference=""), name="payment_reference"),
                ],
            },
        ),
    ]
