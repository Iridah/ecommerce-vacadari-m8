from django import template

register = template.Library()


@register.filter
def clp(value):
    """Formatea un número como precio chileno: $1.290"""
    try:
        return f'${int(value):,}'.replace(',', '.')
    except (ValueError, TypeError):
        return value


@register.filter
def multiply(value, arg):
    """Multiplica dos valores."""
    try:
        return int(value) * int(arg)
    except (ValueError, TypeError):
        return 0
