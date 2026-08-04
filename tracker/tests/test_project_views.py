from django.test import TestCase
from django.urls import reverse

from tracker.models import Issue
from .factories import make_issue, make_project


class ProjectListViewTests(TestCase):
    def test_lists_all_projects(self):
        make_project(name="Alpha")
        make_project(name="Beta")

        response = self.client.get(reverse("tracker:project_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alpha")
        self.assertContains(response, "Beta")


class ProjectBoardViewTests(TestCase):
    def setUp(self):
        self.project = make_project(name="Board Project")
        self.todo = make_issue(
            project=self.project, title="Todo Issue", status=Issue.Status.TODO
        )
        self.in_progress = make_issue(
            project=self.project,
            title="In Progress Issue",
            status=Issue.Status.IN_PROGRESS,
        )
        self.done = make_issue(
            project=self.project, title="Done Issue", status=Issue.Status.DONE
        )

    def test_returns_full_html_document(self):
        response = self.client.get(
            reverse("tracker:project_board", args=[self.project.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<html", status_code=200)
        self.assertContains(response, "<body")

    def test_groups_issues_by_status_column(self):
        response = self.client.get(
            reverse("tracker:project_board", args=[self.project.id])
        )
        content = response.content.decode()

        # All three status headings must be present.
        for label in ("To Do", "In Progress", "Done"):
            self.assertIn(label, content)

        # Every issue title should appear somewhere in the rendered board.
        self.assertContains(response, "Todo Issue")
        self.assertContains(response, "In Progress Issue")
        self.assertContains(response, "Done Issue")

    def test_404_for_unknown_project(self):
        response = self.client.get(reverse("tracker:project_board", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_includes_create_issue_form(self):
        response = self.client.get(
            reverse("tracker:project_board", args=[self.project.id])
        )
        self.assertContains(response, "<form")
        self.assertContains(response, 'name="title"')
