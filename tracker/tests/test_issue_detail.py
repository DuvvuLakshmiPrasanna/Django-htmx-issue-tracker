from django.test import TestCase
from django.urls import reverse

from .factories import make_comment, make_issue


class IssueDetailViewTests(TestCase):
    def test_returns_full_html_document(self):
        issue = make_issue(title="Detail Issue")
        response = self.client.get(reverse("tracker:issue_detail", args=[issue.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<html")
        self.assertContains(response, "Detail Issue")

    def test_shows_comments(self):
        issue = make_issue()
        make_comment(issue=issue, content="First comment body")
        response = self.client.get(reverse("tracker:issue_detail", args=[issue.id]))
        self.assertContains(response, "First comment body")

    def test_404_for_unknown_issue(self):
        response = self.client.get(reverse("tracker:issue_detail", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_shows_comment_form(self):
        issue = make_issue()
        response = self.client.get(reverse("tracker:issue_detail", args=[issue.id]))
        self.assertContains(response, "<form")
        self.assertContains(response, 'name="content"')
