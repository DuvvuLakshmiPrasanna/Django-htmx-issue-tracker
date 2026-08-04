from tracker.models import Comment, Issue, Project


def make_project(name="Test Project", description="A test project."):
    return Project.objects.create(name=name, description=description)


def make_issue(project=None, title="Test Issue", status=Issue.Status.TODO, **kwargs):
    project = project or make_project()
    return Issue.objects.create(
        project=project, title=title, status=status, **kwargs
    )


def make_comment(issue=None, content="A test comment."):
    issue = issue or make_issue()
    return Comment.objects.create(issue=issue, content=content)
