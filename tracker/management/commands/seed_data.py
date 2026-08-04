from django.core.management.base import BaseCommand
from django.db import transaction

from tracker.models import Comment, Issue, Project


SEED_PROJECTS = [
    {
        "name": "Issue Tracker Core",
        "description": "The Django + HTMX progressively enhanced issue tracker itself.",
        "issues": [
            ("Set up Docker Compose", "Wire up web + db services with health checks.", Issue.Status.DONE),
            ("Design data model", "Project, Issue, Comment models with relations.", Issue.Status.DONE),
            ("Build no-JS board view", "Server-rendered board grouped by status.", Issue.Status.IN_PROGRESS),
            ("Add HTMX status updates", "Swap issue card in place on status change.", Issue.Status.IN_PROGRESS),
            ("Write HTMX + standard tests", "Cover both request modes for every endpoint.", Issue.Status.TODO),
            ("Polish README", "Document setup, architecture, and design decisions.", Issue.Status.TODO),
        ],
    },
    {
        "name": "Marketing Site Revamp",
        "description": "Refresh of the public marketing site and blog.",
        "issues": [
            ("Audit current page speed", "Baseline Lighthouse scores before changes.", Issue.Status.DONE),
            ("Redesign hero section", "New hero layout with updated copy.", Issue.Status.IN_PROGRESS),
            ("Migrate blog to new CMS", "Move posts and preserve URLs.", Issue.Status.TODO),
            ("Add newsletter signup", "Inline form wired to mailing list provider.", Issue.Status.TODO),
        ],
    },
    {
        "name": "Mobile App Beta",
        "description": "Closed beta of the companion mobile application.",
        "issues": [
            ("Fix crash on cold start", "App crashes on some Android 12 devices.", Issue.Status.IN_PROGRESS),
            ("Add push notifications", "Issue status change notifications.", Issue.Status.TODO),
            ("Implement offline cache", "Cache last-viewed board for offline access.", Issue.Status.TODO),
            ("Beta feedback triage", "Weekly pass through TestFlight feedback.", Issue.Status.DONE),
        ],
    },
]

SAMPLE_COMMENTS = [
    "Looks good, one small nit on naming.",
    "Can we get this reviewed before end of day?",
    "Verified locally, works as expected.",
    "Blocked on the upstream dependency for now.",
]


class Command(BaseCommand):
    help = "Seed the database with sample projects, issues, and comments."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete all existing projects/issues/comments before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            Comment.objects.all().delete()
            Issue.objects.all().delete()
            Project.objects.all().delete()
            self.stdout.write(self.style.WARNING("Cleared existing tracker data."))

        if Project.objects.exists():
            self.stdout.write(
                self.style.NOTICE(
                    "Projects already exist -- skipping seed (use --reset to force)."
                )
            )
            return

        for project_data in SEED_PROJECTS:
            project = Project.objects.create(
                name=project_data["name"], description=project_data["description"]
            )
            for i, (title, description, status) in enumerate(project_data["issues"]):
                issue = Issue.objects.create(
                    title=title,
                    description=description,
                    status=status,
                    project=project,
                )
                if i % 2 == 0:
                    Comment.objects.create(
                        issue=issue, content=SAMPLE_COMMENTS[i % len(SAMPLE_COMMENTS)]
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {Project.objects.count()} projects, "
                f"{Issue.objects.count()} issues, "
                f"{Comment.objects.count()} comments."
            )
        )
