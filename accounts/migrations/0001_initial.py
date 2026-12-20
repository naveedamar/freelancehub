from django.db import migrations, models
from django.utils import timezone

CURRENCIES = [(c, c) for c in ("PKR", "USD", "EUR", "GBP", "AED", "CAD", "AUD", "INR")]


class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length')]
    operations = [
        migrations.CreateModel(
            name="Profile",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("user", models.OneToOneField("auth.User", on_delete=models.CASCADE)),
                ("photo", models.ImageField(upload_to="avatars/", blank=True)),
                ("business", models.CharField(max_length=120, blank=True)),
                ("phone", models.CharField(max_length=32, blank=True)),
                ("address", models.TextField(blank=True)),
                ("currency", models.CharField(max_length=3, choices=CURRENCIES, default="PKR")),
                ("tax", models.DecimalField(max_digits=5, decimal_places=2, default=0)),
                ("invoice_alerts", models.BooleanField(default=True)),
                ("task_alerts", models.BooleanField(default=True)),
                ("message_alerts", models.BooleanField(default=True)),
                ("dark", models.BooleanField(default=False)),
            ],
            options={
                "constraints": [models.CheckConstraint(condition=models.Q(tax__range=(0, 100)), name="profile_tax_range")],
            },
        ),
        migrations.CreateModel(
            name="Workspace",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=160)),
                ("owner", models.OneToOneField("auth.User", on_delete=models.PROTECT)),
                ("next_invoice", models.PositiveIntegerField(default=1)),
            ],
            options={

            },
        ),
        migrations.CreateModel(
            name="Membership",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("workspace", models.ForeignKey("accounts.Workspace", on_delete=models.CASCADE)),
                ("member", models.ForeignKey("auth.User", on_delete=models.CASCADE)),
                ("role", models.CharField(max_length=10, choices=[
                 ("owner", "Owner"), ("editor", "Editor")])),
                ("active", models.BooleanField(default=True)),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=["workspace", "member"], name="one_membership")],
            },
        ),
    ]
