from datetime import timedelta

from django.utils import timezone

from projects.models import Task
from .models import Notification


def notify(space, kind, title, message, link, event, recipient=None, exclude=None):
    members = space.membership_set.filter(active=True, member__is_active=True,
                                          **{f"member__profile__{kind}_alerts": True})
    if recipient:
        members = members.filter(member=recipient)
    if exclude:
        members = members.exclude(member=exclude)
    for membership in members:
        Notification.objects.get_or_create(workspace=space, recipient_id=membership.member_id, event=event,
                                           defaults={"title": title, "message": message, "kind": kind, "link": link})


def reminders(space, user):
    today = timezone.localdate()
    soon = today + timedelta(days=3)
    if user.profile.invoice_alerts:
        for invoice in space.invoice_set.filter(due__lt=today).prefetch_related("payment_set"):
            if invoice.balance > 0:
                notify(space, "invoice", "Invoice overdue", str(invoice),
                       f"/billing/{invoice.pk}/", f"late-{invoice.pk}-{invoice.due}", user)
    if user.profile.task_alerts:
        for task in Task.objects.filter(project__workspace=space, project__archived=False,
                                        due__range=(today, soon)).exclude(status="Done"):
            notify(space, "task", "Task due soon", f"{task} · {task.due}",
                   f"/projects/{task.project_id}/", f"due-{task.pk}-{task.due}", user)
        for project in space.project_set.filter(archived=False, deadline__range=(today, soon)).exclude(status="Completed"):
            notify(space, "task", "Project due soon", f"{project} · {project.deadline}",
                   f"/projects/{project.pk}/", f"project-{project.pk}-{project.deadline}", user)
