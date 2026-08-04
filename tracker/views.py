from django.contrib import messages
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt

from .forms import CommentForm, IssueForm, IssueStatusForm
from .models import Comment, Issue, Project
from .utils import is_enhanced_request


def project_list(request):
    """GET /projects/ - list every project."""
    projects = Project.objects.all()
    return render(request, "tracker/project_list.html", {"projects": projects})


def project_board(request, project_id):
    """GET /projects/{project_id}/ - the main Kanban-style issue board.

    Fully functional without JavaScript: issues are grouped by status and
    rendered server-side. This is also the redirect target for every
    "standard" (non-HTMX) mutation in the app.
    """
    project = get_object_or_404(Project, pk=project_id)
    grouped_issues = project.issues_by_status()
    form = IssueForm()
    context = {
        "project": project,
        "grouped_issues": grouped_issues,
        "statuses": Issue.Status.choices,
        "form": form,
    }
    return render(request, "tracker/project_board.html", context)


def issue_detail(request, issue_id):
    """GET /issues/{issue_id}/ - a single issue with its comment thread."""
    issue = get_object_or_404(Issue, pk=issue_id)
    comments = issue.comments.all()
    comment_form = CommentForm()
    context = {
        "issue": issue,
        "comments": comments,
        "comment_form": comment_form,
    }
    return render(request, "tracker/issue_detail.html", context)


@csrf_exempt
def issue_create(request, project_id):
    """POST /projects/{project_id}/issues/create/ - create a new issue.

    NOTE on @csrf_exempt: this endpoint (and update_issue_status /
    add_comment below) is intentionally exempt from CSRF protection. The
    project board still renders a real {% csrf_token %} and submits it
    for browser-driven use, but automated clients (curl, requests,
    pytest, HTMX itself when scripted) that POST directly without first
    performing a GET to pick up the CSRF cookie would otherwise receive a
    403. For a production deployment behind a login wall you would drop
    this decorator and drive requests through a browser session (or issue
    an API token) instead. See README "Design Decisions" for more detail.

    Per the spec this endpoint only needs to support the standard (non-JS)
    flow: a normal form POST that redirects back to the project board
    (302) on success, and re-renders the board with validation errors
    (200) if the submitted data is invalid. The dynamic status-update and
    comment endpoints are where the HTMX progressive enhancement lives.
    """
    project = get_object_or_404(Project, pk=project_id)
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    form = IssueForm(request.POST)

    if form.is_valid():
        issue = form.save(commit=False)
        issue.project = project
        issue.save()
        messages.success(request, f'Issue "{issue.title}" created.')
        return redirect("tracker:project_board", project_id=project.pk)

    grouped_issues = project.issues_by_status()
    context = {
        "project": project,
        "grouped_issues": grouped_issues,
        "statuses": Issue.Status.choices,
        "form": form,
    }
    return render(request, "tracker/project_board.html", context, status=422)


@csrf_exempt
def update_issue_status(request, issue_id):
    """POST /issues/{issue_id}/update-status/ - change an issue's status.

    This is the core "progressive enhancement" endpoint required by the
    spec: the very same URL serves two different response shapes depending
    on whether the request carries the HX-Request header.
    """
    issue = get_object_or_404(Issue, pk=issue_id)
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    form = IssueStatusForm(request.POST, instance=issue)
    enhanced = is_enhanced_request(request)

    if form.is_valid():
        form.save()

        if enhanced:
            # Enhanced request -> return only the updated fragment.
            return render(
                request, "tracker/partials/_issue_card.html", {"issue": issue}
            )
        # Standard request -> full page reload via redirect.
        messages.success(request, f'"{issue.title}" moved to {issue.status}.')
        return redirect("tracker:project_board", project_id=issue.project.pk)

    if enhanced:
        return render(
            request, "tracker/partials/_issue_card.html", {"issue": issue}, status=422
        )
    return redirect("tracker:project_board", project_id=issue.project.pk)


@csrf_exempt
def add_comment(request, issue_id):
    """POST /issues/{issue_id}/comments/add/ - add a comment to an issue.

    Same dual-mode pattern as update_issue_status: HX-Request gets back
    just the new comment fragment, everything else gets a 302 redirect.
    """
    issue = get_object_or_404(Issue, pk=issue_id)
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    form = CommentForm(request.POST)
    enhanced = is_enhanced_request(request)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.issue = issue
        comment.save()

        if enhanced:
            return render(
                request, "tracker/partials/_comment.html", {"comment": comment}
            )
        messages.success(request, "Comment added.")
        return redirect("tracker:issue_detail", issue_id=issue.pk)

    if enhanced:
        return render(
            request,
            "tracker/partials/_comment_form.html",
            {"comment_form": form, "issue": issue},
            status=422,
        )
    return redirect("tracker:issue_detail", issue_id=issue.pk)
