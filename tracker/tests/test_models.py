from django.test import TestCase

from tracker.models import Issue
from .factories import make_comment, make_issue, make_project


class ProjectModelTests(TestCase):
    def test_str_returns_name(self):
        project = make_project(name="Alpha")
        self.assertEqual(str(project), "Alpha")

    def test_get_absolute_url(self):
        project = make_project()
        self.assertEqual(project.get_absolute_url(), f"/projects/{project.id}/")

    def test_issues_by_status_groups_correctly(self):
        project = make_project()
        make_issue(project=project, title="A", status=Issue.Status.TODO)
        make_issue(project=project, title="B", status=Issue.Status.IN_PROGRESS)
        make_issue(project=project, title="C", status=Issue.Status.DONE)
        make_issue(project=project, title="D", status=Issue.Status.TODO)

        grouped = project.issues_by_status()

        self.assertEqual(len(grouped[Issue.Status.TODO]), 2)
        self.assertEqual(len(grouped[Issue.Status.IN_PROGRESS]), 1)
        self.assertEqual(len(grouped[Issue.Status.DONE]), 1)

    def test_issues_by_status_includes_empty_columns(self):
        project = make_project()
        grouped = project.issues_by_status()
        self.assertEqual(grouped[Issue.Status.TODO], [])
        self.assertEqual(grouped[Issue.Status.IN_PROGRESS], [])
        self.assertEqual(grouped[Issue.Status.DONE], [])


class IssueModelTests(TestCase):
    def test_str_returns_title(self):
        issue = make_issue(title="Fix the bug")
        self.assertEqual(str(issue), "Fix the bug")

    def test_default_status_is_todo(self):
        issue = make_issue()
        self.assertEqual(issue.status, Issue.Status.TODO)

    def test_get_absolute_url(self):
        issue = make_issue()
        self.assertEqual(issue.get_absolute_url(), f"/issues/{issue.id}/")

    def test_updated_at_changes_on_save(self):
        issue = make_issue()
        original = issue.updated_at
        issue.status = Issue.Status.DONE
        issue.save()
        issue.refresh_from_db()
        self.assertGreaterEqual(issue.updated_at, original)


class CommentModelTests(TestCase):
    def test_comment_linked_to_issue(self):
        issue = make_issue()
        comment = make_comment(issue=issue, content="Hello")
        self.assertEqual(comment.issue, issue)
        self.assertIn(comment, issue.comments.all())

    def test_comment_ordering_is_chronological(self):
        issue = make_issue()
        first = make_comment(issue=issue, content="first")
        second = make_comment(issue=issue, content="second")
        comments = list(issue.comments.all())
        self.assertEqual(comments, [first, second])
