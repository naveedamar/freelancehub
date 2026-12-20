from django.db import models


class Conversation(models.Model):
    workspace = models.ForeignKey("accounts.Workspace", on_delete=models.PROTECT)
    client = models.OneToOneField("clients.Client", on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


class Message(models.Model):
    conversation = models.ForeignKey("messaging.Conversation", on_delete=models.PROTECT)
    sender = models.ForeignKey("auth.User", on_delete=models.PROTECT)
    body = models.TextField(max_length=4000)
    created = models.DateTimeField(auto_now_add=True)
    readers = models.ManyToManyField("auth.User", related_name="read_messages", blank=True)
