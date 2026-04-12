from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Return dictionary value for key, or empty string if missing."""
    return dictionary.get(key, {})