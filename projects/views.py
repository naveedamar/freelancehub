from django.contrib import messages
from django.db import transaction
from django.db.models import Max
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.access import scoped_object, workspace
from accounts.models import Workspace
from clients.views import change_record
from dashboard.views import page
from notifications.services import notify
from .forms import ProjectForm, TaskForm
from .models import COLUMNS, Project, Task


@workspace
def projects(request):
    rows = request.space.project_set.filter(name__icontains=request.GET.get("q", ""),
                                            archived="archived" in request.GET).select_related("client").prefetch_related("task_set").order_by("deadline", "pk")
    return render(request, "projects/list.html", {"page": page(request, rows)})


@workspace
def detail(request, pk):
    return render(request, "projects/detail.html", {"p": scoped_object(request, Project, pk)})


@workspace
@transaction.atomic
def edit(request, pk=None):
    project = get_object_or_404(request.space.project_set.select_for_update(),
                                pk=pk) if pk else Project(workspace=request.space)
    if not pk and not request.space.client_set.filter(archived=False).exists():
        messages.info(request, "Add or restore a client before creating a project.")
        return redirect("clients")
    form = ProjectForm(request.space, request.POST if request.method == "POST" else None, instance=project,
                       initial={} if pk else {"client": request.GET.get("client")})
    if form.is_valid():
        form.save()
        messages.success(request, "Project saved.")
        return redirect("project", project.pk)
    return render(request, "form.html", {"form": form, "title": "Edit project" if pk else "Create project", "cancel": "/projects/"})


@workspace
@require_POST
def change(request, pk):
    return change_record(request, scoped_object(request, Project, pk), "projects")


def tasks(space):
    return Task.objects.filter(project__workspace=space, project__archived=False)


@workspace
def board(request):
    rows = tasks(request.space).select_related("project", "assignee").filter(
        title__icontains=request.GET.get("q", ""))
    selected = request.GET.get("project", "")
    if selected:
        rows = rows.filter(project=get_object_or_404(request.space.project_set, pk=int(
            selected) if selected.isascii() and selected.isdigit() and len(selected) < 19 else 0))
    if "late" in request.GET:
        rows = rows.filter(due__lt=timezone.localdate()).exclude(status="Done")
    return render(request, "projects/board.html", {
        "columns": [(s, rows.filter(status=s)) for s, _ in COLUMNS],
        "choices": COLUMNS, "projects": request.space.project_set.filter(archived=False),
    })


def task_alert(space, task, title):
    notify(space, "task", title, str(task) + " · " + task.status,
           f"/projects/{task.project_id}/", f"{title}-{task.pk}-{task.updated.isoformat()}")


@workspace
@transaction.atomic
def task(request, pk=None):
    space = Workspace.objects.select_for_update().get(pk=request.space.pk)
    record = get_object_or_404(tasks(space), pk=pk) if pk else Task()
    if not space.project_set.filter(archived=False).exists():
        messages.info(request, "Create or restore a project first.")
        return redirect("projects")
    old = record.status
    assignee = record.assignee_id
    form = TaskForm(space, request.POST if request.method == "POST" else None, instance=record,
                    initial={} if pk else {"project": request.GET.get("project")})
    if form.is_valid():
        if not pk or old != record.status:
            record.position = (tasks(space).filter(status=record.status).aggregate(
                Max("position"))["position__max"] or 0) + 1
        form.save()
        if record.assignee_id and record.assignee_id != assignee:
            task_alert(space, record, "Task assigned to " +
                       (record.assignee.first_name or "member")[:60])
        if pk and old != record.status:
            task_alert(space, record, "Task moved")
        messages.success(request, "Task saved.")
        return redirect("board")
    return render(request, "form.html", {"form": form, "title": "Edit task" if pk else "Add task", "cancel": "/projects/board/"})


@workspace
@require_POST
def delete_task(request, pk):
    get_object_or_404(tasks(request.space), pk=pk).delete()
    messages.success(request, "Task deleted.")
    return redirect("board")


@workspace
@require_POST
@transaction.atomic
def move(request, pk):
    space = Workspace.objects.select_for_update().get(pk=request.space.pk)
    rows = tasks(space)
    card = get_object_or_404(rows, pk=pk)
    target = request.POST.get("status")
    before = request.POST.get("before")
    direction = request.POST.get("direction")
    if target not in dict(COLUMNS):
        return JsonResponse({"error": "Invalid column"}, status=400)
    previous = card.status
    ordered = list(rows.filter(status=target))
    index = ordered.index(card) if card in ordered else len(ordered)
    ordered = [t for t in ordered if t.pk != pk]
    if before:
        index = next((i for i, t in enumerate(ordered) if str(t.pk) == before), None)
        if index is None:
            return JsonResponse({"error": "Board changed"}, status=409)
    elif direction in ("up", "down"):
        index = max(0, index + (1 if direction == "down" else -1))
    else:
        index = len(ordered)
    ordered.insert(index, card)
    card.status = target
    for position, item in enumerate(ordered):
        item.position = position
    Task.objects.bulk_update(ordered, ["position", "status"])
    card.save(update_fields=["updated"])
    if target != previous:
        task_alert(space, card, "Task moved")
    if request.headers.get("Accept") == "application/json":
        return JsonResponse({"saved": True})
    messages.success(request, "Board saved.")
    return redirect("board")
