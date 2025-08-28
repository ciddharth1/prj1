from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    """
    Multiply the value by the argument.
    
    Usage: {{ value|multiply:arg }}
    Examples: 
        {{ 0.5|multiply:100 }} -> 50.0
        {{ 2|multiply:3 }} -> 6
        {{ 0.75|multiply:100 }} -> 75.0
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
def divide(value, arg):
    """
    Divide the value by the argument.
    
    Usage: {{ value|divide:arg }}
    Examples:
        {{ 100|divide:2 }} -> 50.0
        {{ 75|divide:100 }} -> 0.75
    """
    try:
        if float(arg) == 0:
            return 0  # Avoid division by zero
        result = float(value) / float(arg)
        return int(result) if result.is_integer() else result
    except (ValueError, TypeError):
        return value

@register.filter
def add(value, arg):
    """
    Add the argument to the value.
    
    Usage: {{ value|add:arg }}
    Examples:
        {{ 5|add:3 }} -> 8
        {{ 10.5|add:2.5 }} -> 13.0
    """
    try:
        result = float(value) + float(arg)
        return int(result) if result.is_integer() else result
    except (ValueError, TypeError):
        return value

@register.filter
def subtract(value, arg):
    """
    Subtract the argument from the value.
    
    Usage: {{ value|subtract:arg }}
    Examples:
        {{ 10|subtract:3 }} -> 7
        {{ 5.5|subtract:2.5 }} -> 3.0
    """
    try:
        result = float(value) - float(arg)
        return int(result) if result.is_integer() else result
    except (ValueError, TypeError):
        return value



