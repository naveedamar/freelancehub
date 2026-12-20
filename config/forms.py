from django import forms


class NativeDateField(forms.DateField):
    widget = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")

    def __init__(self, **kwargs):
        if not kwargs.get("help_text"):
            kwargs["help_text"] = "Follow the picker’s date order. If no picker is available, enter DD/MM/YYYY."
        super().__init__(**kwargs)
