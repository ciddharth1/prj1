from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    """
    Multiply the value by the argument.
    
    Usage: {{ value|multiply:arg }}
    Example: {{ 0.5|multiply:100 }} -> 50.0
    """
    try:
        # Convert to float to handle both int and float inputs
        result = float(value) * float(arg)
        # Return as integer if the result is a whole number
        return int(result) if result.is_integer() else result
    except (ValueError, TypeError):
        # Return original value if multiplication fails
        return value

@register.filter
def percentage(value, total=100):
    """
    Convert a decimal value to percentage.
    
    Usage: {{ value|percentage }} or {{ value|percentage:total }}
    Example: {{ 0.75|percentage }} -> 75%
    """
    try:
        result = (float(value) / float(total)) * 100
        return f"{result:.1f}%"
    except (ValueError, TypeError, ZeroDivisionError):
        return "0%"

@register.filter
def width_percentage(value, total=100):
    """
    Convert a decimal value to percentage for CSS width.
    
    Usage: {{ value|width_percentage }} or {{ value|width_percentage:total }}
    Example: {{ 0.75|width_percentage }} -> 75
    """
    try:
        result = (float(value) / float(total)) * 100
        return f"{result:.1f}"
    except (ValueError, TypeError, ZeroDivisionError):
        return "0"


@register.filter
def has_attr(obj, attr_name):
    """
    Safe hasattr for templates.
    Usage: {% if user|has_attr:'volunteer_profile' %} ... {% endif %}
    """
    try:
        return hasattr(obj, attr_name)
    except Exception:
        return False



