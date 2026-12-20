from django import forms
from django.db.models import Q
from django.utils import timezone

from config.forms import NativeDateField

from .models import Invoice, InvoiceItem, Payment


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ["client", "project", "issue", "due", "currency", "tax_rate", "notes"]
        field_classes = {"issue": NativeDateField, "due": NativeDateField}
        widgets = {"notes": forms.Textarea(attrs={"rows": 2})}
        labels = {"tax_rate": "Tax rate (%)"}

    def __init__(self, space, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["client"].queryset = space.client_set.filter(
            Q(archived=False) | Q(pk=self.instance.client_id))
        self.fields["project"].queryset = space.project_set.filter(
            Q(archived=False) | Q(pk=self.instance.project_id))
        self.fields["project"].help_text = "Optional. Choose a project belonging to the selected client."

    def clean(self):
        data = super().clean()
        if data.get("project") and data["project"].client != data.get("client"):
            self.add_error("project", "This project belongs to a different client.")
        if data.get("due") and data.get("issue") and data["due"] < data["issue"]:
            self.add_error("due", "Choose a date on or after issue.")
        if "tax_rate" in data and not 0 <= data["tax_rate"] <= 100:
            self.add_error("tax_rate", "Use a rate between 0 and 100.")
        return data


class ItemForm(forms.ModelForm):
    class Meta:
        model = InvoiceItem
        fields = ["description", "quantity", "unit_price"]

    def clean_quantity(self):
        value = self.cleaned_data["quantity"]
        if value <= 0:
            raise forms.ValidationError("Quantity must be positive.")
        return value

    def clean_unit_price(self):
        value = self.cleaned_data["unit_price"]
        if value < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return value


Items = forms.inlineformset_factory(Invoice, InvoiceItem, form=ItemForm,
                                    extra=0, min_num=1, validate_min=True, max_num=50, validate_max=True, absolute_max=60)


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["amount", "date", "method", "reference", "notes", "token"]
        field_classes = {"date": NativeDateField}
        widgets = {"token": forms.HiddenInput(),
                   "notes": forms.Textarea(attrs={"rows": 2})}

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date > timezone.localdate() or date < self.instance.invoice.issue:
            raise forms.ValidationError("Choose a date between issue and today.")
        return date

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= 0 or amount > self.instance.invoice.balance:
            raise forms.ValidationError("Enter a positive payment up to the outstanding balance.")
        return amount
