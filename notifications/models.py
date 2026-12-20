from datetime import date

from django.db import models
from django.utils.formats import date_format


class Notification(models.Model):
    workspace = models.ForeignKey("accounts.Workspace", on_delete=models.CASCADE)
    recipient = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    kind = models.CharField(max_length=16)
    title = models.CharField(max_length=100)
    message = models.TextField()
    link = models.CharField(max_length=200)
    event = models.CharField(max_length=150)
    read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        constraints = [models.UniqueConstraint(
            fields=["recipient", "workspace", "event"], name="one_event")]

    @property
    def display_message(self):
        # Reminder messages and event keys both retain their original ISO date.
        if self.event.startswith(("due-", "project-")):
            label, separator, iso_date = self.message.rpartition(" · ")
            if separator and self.event.endswith(f"-{iso_date}"):
                try:
                    reminder_date = date.fromisoformat(iso_date)
                except ValueError:
                    return self.message
                return f"{label}{separator}{date_format(reminder_date)}"
        return self.message
