from django.db import models
from django.utils import timezone

PRIORITIES = [(p, p) for p in ("Low", "Medium", "High", "Urgent")]
STAGES = [(s, s) for s in ("Planning", "In Progress", "Completed", "On Hold")]
COLUMNS = [(s, s) for s in ("To Do", "In Progress", "Done")]


class Project(models.Model):
    workspace = models.ForeignKey("accounts.Workspace", on_delete=models.PROTECT)
    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    start = models.DateField(default=timezone.localdate)
    deadline = models.DateField(db_index=True)
    budget = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    priority = models.CharField(max_length=10, choices=PRIORITIES, default="Medium")
    status = models.CharField(max_length=12, choices=STAGES, default="Planning")
    archived = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(
                deadline__gte=models.F("start")), name="project_dates"),
            models.CheckConstraint(condition=models.Q(budget__gte=0), name="project_budget"),
        ]

    def __str__(self):
        return self.name

    @property
    def progress(self):
        tasks = list(self.task_set.all())
        return round(100 * sum(t.status == "Done" for t in tasks) / len(tasks)) if tasks else 0


class Task(models.Model):
    project = models.ForeignKey("projects.Project", on_delete=models.PROTECT)
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    assignee = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True, blank=True)
    due = models.DateField(db_index=True)
    priority = models.CharField(max_length=10, choices=PRIORITIES, default="Medium")
    status = models.CharField(max_length=12, choices=COLUMNS, default="To Do")
    position = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position", "pk"]
        indexes = [models.Index(fields=["project", "status", "position"], name="board_order")]

    def __str__(self):
        return self.title

    @property
    def overdue(self):
        return self.due < timezone.localdate() and self.status != "Done"
