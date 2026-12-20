from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.access import workspace
from dashboard.views import page
from .services import reminders


@workspace
def history(request):
    reminders(request.space, request.user)
    rows = request.user.notification_set.filter(workspace=request.space)
    return render(request, "notifications/history.html", {"page": page(request, rows)})


@workspace
@require_POST
def read(request, pk=None):
    rows = request.user.notification_set.filter(workspace=request.space)
    if pk:
        notice = get_object_or_404(rows, pk=pk)
        rows.filter(pk=pk).update(read=True)
        if "open" in request.POST:
            return redirect(notice.link)
    else:
        rows.update(read=True)
    return redirect("notifications")
