from django.test import TestCase
from django.urls import reverse

from tracker.models import Comment
from .factories import make_issue


class AddCommentStandardRequestTests(TestCase):
    """Requirement 6: plain form POST -> 302 redirect to issue detail."""

    def test_standard_post_creates_comment_and_redirects(self):
        issue = make_issue()
        url = reverse("tracker:comment_add", args=[issue.id])
        initial_count = Comment.objects.filter(issue=issue).count()

        response = self.client.post(url, {"content": "Nice work!"})

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response, reverse("tracker:issue_detail", args=[issue.id])
        )
        self.assertEqual(
            Comment.objects.filter(issue=issue).count(), initial_count + 1
        )

    def test_get_not_allowed(self):
        issue = make_issue()
        url = reverse("tracker:comment_add", args=[issue.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 405)

    def test_404_for_unknown_issue(self):
        url = reverse("tracker:comment_add", args=[99999])
        response = self.client.post(url, {"content": "x"})
        self.assertEqual(response.status_code, 404)


class AddCommentEnhancedRequestTests(TestCase):
    """Requirement 8: HX-Request header -> 200 + comment fragment only."""

    def test_htmx_post_returns_fragment_not_full_page(self):
        issue = make_issue()
        url = reverse("tracker:comment_add", args=[issue.id])

        response = self.client.post(
            url, {"content": "Fragment please"}, HTTP_HX_REQUEST="true"
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tracker/partials/_comment.html")
        content = response.content.decode()
        self.assertNotIn("<html", content.lower())
        self.assertNotIn("<body", content.lower())
        self.assertIn("Fragment please", content)

    def test_htmx_post_creates_comment_in_database(self):
        issue = make_issue()
        url = reverse("tracker:comment_add", args=[issue.id])
        initial_count = Comment.objects.filter(issue=issue).count()

        self.client.post(url, {"content": "Saved via htmx"}, HTTP_HX_REQUEST="true")

        self.assertEqual(
            Comment.objects.filter(issue=issue).count(), initial_count + 1
        )
        self.assertTrue(
            Comment.objects.filter(issue=issue, content="Saved via htmx").exists()
        )

    def test_htmx_fragment_uses_expected_wrapper_tag(self):
        issue = make_issue()
        url = reverse("tracker:comment_add", args=[issue.id])

        response = self.client.post(
            url, {"content": "hello"}, HTTP_HX_REQUEST="true"
        )
        # Should be a small element like <li> or <div>, not a document.
        content = response.content.decode().strip()
        self.assertTrue(content.startswith("<li") or content.startswith("<div"))
