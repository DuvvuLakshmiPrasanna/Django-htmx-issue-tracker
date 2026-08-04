from django import template

from tracker.models import Issue

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Allow `{{ some_dict|get_item:some_key }}` lookups in templates,
    since Django's template language has no native `dict[key]` syntax when
    the key is a variable rather than a literal.
    """
    return dictionary.get(key, [])


@register.filter
def other_statuses(issue):
    """Return (value, label) pairs for every status the issue is NOT in.

    Used to render "Move to X" buttons on the issue card without offering a
    no-op button for the current status.
    """
    return [
        (value, label)
        for value, label in Issue.Status.choices
        if value != issue.status
    ]
