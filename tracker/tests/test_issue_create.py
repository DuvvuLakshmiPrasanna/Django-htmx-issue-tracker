from django.test import TestCase
from django.urls import reverse

from tracker.models import Issue
from .factories import make_project


class IssueCreateViewTests(TestCase):
    def setUp(self):
        self.project = make_project()
        self.url = reverse("tracker:issue_create", args=[self.project.id])

    def test_valid_submission_creates_issue_and_redirects(self):
        initial_count = Issue.objects.filter(project=self.project).count()

        response = self.client.post(
            self.url,
            {
                "title": "Brand new issue",
                "description": "Some details.",
                "status": Issue.Status.TODO,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response, reverse("tracker:project_board", args=[self.project.id])
        )
        self.assertEqual(
            Issue.objects.filter(project=self.project).count(), initial_count + 1
        )
        created = Issue.objects.filter(project=self.project).latest("id")
        self.assertEqual(created.title, "Brand new issue")
        self.assertEqual(created.status, Issue.Status.TODO)

    def test_missing_title_does_not_create_issue(self):
        initial_count = Issue.objects.count()

        response = self.client.post(
            self.url, {"title": "", "description": "no title", "status": Issue.Status.TODO}
        )

        self.assertEqual(response.status_code, 422)
        self.assertEqual(Issue.objects.count(), initial_count)

    def test_get_not_allowed(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)

    def test_404_for_unknown_project(self):
        response = self.client.post(
            reverse("tracker:issue_create", args=[99999]),
            {"title": "x", "description": "y", "status": Issue.Status.TODO},
        )
        self.assertEqual(response.status_code, 404)
