from django import forms
from .models import Message


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["body"]
        labels = {"body": "Internal message"}
        widgets = {"body": forms.Textarea(attrs={"rows": 3})}
