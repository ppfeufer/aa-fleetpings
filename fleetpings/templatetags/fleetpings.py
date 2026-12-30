"""
Template tags
"""

# Third Party
from sri.templatetags import sri

# Django
from django.conf import settings
from django.forms.utils import flatatt
from django.template.defaulttags import register

# Alliance Auth
from allianceauth.services.hooks import get_extension_logger

# AA Fleet Pings
from fleetpings.helper.urls import reverse_absolute
from fleetpings.providers.applogger import AppLogger

logger = AppLogger(my_logger=get_extension_logger(name=__name__))


@register.simple_tag
def fleetpings_reverse_url(view: str, *args) -> str:
    """
    Reverse URL

    :param view:
    :type view:
    :param args:
    :type args:
    :return:
    :rtype:
    """

    return reverse_absolute(viewname=view, args=list(args))


@register.simple_tag
def fleetpings_sri(path: str) -> str:
    """
    Template tag :: get SRI attributes for a static file
    example: <script src="{% static 'js/app.js' %}" {% fleetpings_sri 'js/app.js' %}></script>

    :param path:
    :return:
    """

    if hasattr(sri, "sri_attrs"):
        return sri.sri_attrs(path)

    # AA 5 uses django-sri < 1, which provides the hash separately.
    if not getattr(settings, "USE_SRI", not settings.DEBUG):
        return ""

    return flatatt(
        {"integrity": sri.sri_integrity_static(path), "crossorigin": "anonymous"}
    )
