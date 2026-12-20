from django.db import models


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
