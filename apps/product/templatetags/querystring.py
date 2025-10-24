from django import template
from urllib.parse import urlencode

## funcion para formatear la url y no aparezca campos None o vacios
register = template.Library()
@register.simple_tag
def build_query(**kwargs):
    params = {k: v for k, v in kwargs.items() if v not in [None, '', 'None']}
    return urlencode(params)