from django.db import models

CURRENCIES = [(c, c) for c in ("PKR", "USD", "EUR", "GBP", "AED", "CAD", "AUD", "INR")]


class Profile(models.Model):
    class Theme(models.TextChoices):
        LIGHT = "light", "Light"
        DARK = "dark", "Dark"
        SYSTEM = "system", "System default"

    user = models.OneToOneField("auth.User", on_delete=models.CASCADE)
    photo = models.ImageField(upload_to="avatars/", blank=True)
    business = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=32, blank=True)
    address = models.TextField(blank=True)
    currency = models.CharField(max_length=3, choices=CURRENCIES, default="PKR")
    tax = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    invoice_alerts = models.BooleanField(default=True)
    task_alerts = models.BooleanField(default=True)
    message_alerts = models.BooleanField(default=True)
    theme = models.CharField(max_length=6, choices=Theme, default=Theme.DARK)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(
            tax__range=(0, 100)), name="profile_tax_range")]


class Workspace(models.Model):
    name = models.CharField(max_length=160)
    owner = models.OneToOneField("auth.User", on_delete=models.PROTECT)
    next_invoice = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.name


class Membership(models.Model):
    workspace = models.ForeignKey("accounts.Workspace", on_delete=models.CASCADE)
    member = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=[("owner", "Owner"), ("editor", "Editor")])
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["workspace", "member"], name="one_membership")]
