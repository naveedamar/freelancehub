from django import forms
from django.contrib.auth.models import User
from django.db.models import Q

from .models import Project, Task


class DateInput(forms.DateInput):
    input_type = "date"

    def __init__(self):
        super().__init__(format="%Y-%m-%d")


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        exclude = ["workspace", "archived"]
        widgets = {"start": DateInput(), "deadline": DateInput(),
                   "description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, space, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["client"].queryset = space.client_set.filter(
            Q(archived=False) | Q(pk=self.instance.client_id))
        self.fields["budget"].min_value = 0
        if self.instance.pk and self.instance.invoice_set.exists():
            self.fields["client"].disabled = True
            self.fields["client"].help_text = "Client locked to protect invoice history."

    def clean(self):
        data = super().clean()
        if data.get("deadline") and data.get("start") and data["deadline"] < data["start"]:
            self.add_error("deadline", "Deadline must be on or after the start.")
        return data

    def clean_budget(self):
        if self.cleaned_data["budget"] < 0:
            raise forms.ValidationError("Enter zero or a positive budget.")
        return self.cleaned_data["budget"]


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        exclude = ["position"]
        widgets = {"due": DateInput(), "description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, space, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["project"].queryset = space.project_set.filter(archived=False)
        self.fields["assignee"].queryset = User.objects.filter(
            membership__workspace=space, membership__active=True, is_active=True)
