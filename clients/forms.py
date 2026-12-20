from django import forms
from .models import Client


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        exclude = ["workspace", "archived"]
        widgets = {field: forms.Textarea(attrs={"rows": 3}) for field in ("notes", "address")}
