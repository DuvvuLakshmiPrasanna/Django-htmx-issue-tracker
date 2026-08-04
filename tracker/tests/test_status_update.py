from django.test import TestCase
from django.urls import reverse

from tracker.models import Issue
from .factories import make_issue


class UpdateIssueStatusStandardRequestTests(TestCase):
    """Requirement 5: plain form POST -> 302 redirect + full page reload."""

    def test_standard_post_updates_status_and_redirects(self):
        issue = make_issue(status=Issue.Status.TODO)
        url = reverse("tracker:update_issue_status", args=[issue.id])

        response = self.client.post(url, {"status": Issue.Status.DONE})

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response, reverse("tracker:project_board", args=[issue.project.id])
        )
        issue.refresh_from_db()
        self.assertEqual(issue.status, Issue.Status.DONE)

    def test_get_not_allowed(self):
        issue = make_issue()
        url = reverse("tracker:update_issue_status", args=[issue.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 405)

    def test_404_for_unknown_issue(self):
        url = reverse("tracker:update_issue_status", args=[99999])
        response = self.client.post(url, {"status": Issue.Status.DONE})
        self.assertEqual(response.status_code, 404)


class UpdateIssueStatusEnhancedRequestTests(TestCase):
    """Requirements 7 & 9: HX-Request header -> 200 + HTML fragment only."""

    def test_htmx_post_returns_fragment_not_full_page(self):
        issue = make_issue(status=Issue.Status.TODO)
        url = reverse("tracker:update_issue_status", args=[issue.id])

        response = self.client.post(
            url, {"status": Issue.Status.IN_PROGRESS}, HTTP_HX_REQUEST="true"
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tracker/partials/_issue_card.html")
        content = response.content.decode()
        self.assertNotIn("<html", content.lower())
        self.assertNotIn("<body", content.lower())

    def test_htmx_post_updates_database(self):
        issue = make_issue(status=Issue.Status.TODO)
        url = reverse("tracker:update_issue_status", args=[issue.id])

        self.client.post(url, {"status": Issue.Status.DONE}, HTTP_HX_REQUEST="true")

        issue.refresh_from_db()
        self.assertEqual(issue.status, Issue.Status.DONE)

    def test_htmx_fragment_contains_issue_id_and_title(self):
        issue = make_issue(title="A very specific title", status=Issue.Status.TODO)
        url = reverse("tracker:update_issue_status", args=[issue.id])

        response = self.client.post(
            url, {"status": Issue.Status.DONE}, HTTP_HX_REQUEST="true"
        )

        self.assertContains(response, "A very specific title")
        self.assertContains(response, f'id="issue-{issue.id}"')

    def test_same_endpoint_differentiates_by_header(self):
        """Requirement 9: hitting the SAME URL with/without the header
        must yield a 302 in one case and a 200 fragment in the other."""
        issue = make_issue(status=Issue.Status.TODO)
        url = reverse("tracker:update_issue_status", args=[issue.id])

        standard_response = self.client.post(url, {"status": Issue.Status.IN_PROGRESS})
        self.assertEqual(standard_response.status_code, 302)

        enhanced_response = self.client.post(
            url, {"status": Issue.Status.DONE}, HTTP_HX_REQUEST="true"
        )
        self.assertEqual(enhanced_response.status_code, 200)
        self.assertNotIn("<html", enhanced_response.content.decode().lower())
