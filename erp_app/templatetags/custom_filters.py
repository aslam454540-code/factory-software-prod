from django import template

register = template.Library()

@register.filter
def format_qty(value):
    """Format quantity to 2 decimal places"""
    try:
        if value is None:
            return "0.00"
        return f"{float(value):.2f}"
    except (ValueError, TypeError):
        return str(value) if value else "0.00"