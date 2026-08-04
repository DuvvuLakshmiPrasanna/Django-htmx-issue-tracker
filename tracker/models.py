from django.db import models
from django.urls import reverse


class Project(models.Model):
    """Represents a software project that groups issues together."""

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("tracker:project_board", kwargs={"project_id": self.pk})

    def issues_by_status(self):
        """Return a dict mapping each status value to its list of issues.

        Used by the project board view/template to render three columns
        (To Do / In Progress / Done) with a single query.
        """
        issues = self.issues.order_by("-updated_at")
        grouped = {key: [] for key, _ in Issue.Status.choices}
        for issue in issues:
            grouped[issue.status].append(issue)
        return grouped


class Issue(models.Model):
    """A task or bug that belongs to a Project."""

    class Status(models.TextChoices):
        TODO = "To Do", "To Do"
        IN_PROGRESS = "In Progress", "In Progress"
        DONE = "Done", "Done"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.TODO
    )
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="issues"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("tracker:issue_detail", kwargs={"issue_id": self.pk})


class Comment(models.Model):
    """A comment left on an Issue."""

    content = models.TextField()
    issue = models.ForeignKey(
        Issue, on_delete=models.CASCADE, related_name="comments"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment on {self.issue.title} ({self.pk})"
