"""
Mirrors the exact example test given in the assignment's FAQ / Step 4
section, to guarantee our implementation satisfies it verbatim.
"""

from django.test import TestCase

from .factories import make_issue


class IssueUpdateTests(TestCase):
    def setUp(self):
        self.issue = make_issue()

    def test_update_status_htmx(self):
        response = self.client.post(
            f"/issues/{self.issue.id}/update-status/",
            {"status": "Done"},
            HTTP_HX_REQUEST="true",  # Simulate an HTMX request
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tracker/partials/_issue_card.html")
        self.assertNotContains(response, "<html>")  # Verify it's a partial
