from django import forms

from .models import Comment, Issue


class IssueForm(forms.ModelForm):
    class Meta:
        model = Issue
        fields = ["title", "description", "status"]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "input", "placeholder": "Issue title"}
            ),
            "description": forms.Textarea(
                attrs={"class": "textarea", "rows": 4, "placeholder": "Describe the issue"}
            ),
            "status": forms.Select(attrs={"class": "select"}),
        }


class IssueStatusForm(forms.ModelForm):
    """Minimal form used solely to update an issue's status."""

    class Meta:
        model = Issue
        fields = ["status"]
        widgets = {
            "status": forms.Select(attrs={"class": "select"}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "textarea",
                    "rows": 3,
                    "placeholder": "Write a comment...",
                }
            ),
        }
