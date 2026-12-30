"""
Testing the template tags
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

# Django
from django.conf import settings
from django.template import Context, Template
from django.test import override_settings

# Alliance Auth
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings.templatetags.fleetpings import fleetpings_sri


class TestFleetpingsSri(NoSocketsTestCase):
    """
    Test the fleetpings_sri template tag
    """

    @patch("fleetpings.templatetags.fleetpings.sri")
    def test_uses_sri_attrs_when_available(self, mock_sri) -> None:
        """
        Test the django-sri >= 1 sri_attrs branch
        """

        mock_sri.sri_attrs.return_value = (
            'integrity="sha384-test" crossorigin="anonymous"'
        )

        result = fleetpings_sri(path="css/fleetpings.min.css")

        self.assertEqual(
            first=result,
            second='integrity="sha384-test" crossorigin="anonymous"',
        )
        mock_sri.sri_attrs.assert_called_once_with("css/fleetpings.min.css")

    @override_settings(USE_SRI=False)
    @patch(
        "fleetpings.templatetags.fleetpings.sri",
        new=SimpleNamespace(),
    )
    def test_returns_empty_when_sri_disabled(self) -> None:
        """
        Test the legacy branch with SRI disabled
        """

        result = fleetpings_sri(path="css/fleetpings.min.css")

        self.assertEqual(first=result, second="")

    @override_settings(USE_SRI=True)
    @patch("fleetpings.templatetags.fleetpings.flatatt")
    def test_returns_integrity_attributes_when_sri_enabled(self, mock_flatatt) -> None:
        """
        Test the legacy branch with SRI enabled
        """

        mock_flatatt.return_value = 'integrity="sha384-test" crossorigin="anonymous"'
        mock_sri_integrity_static = MagicMock(return_value="sha384-test")
        legacy_sri = SimpleNamespace(sri_integrity_static=mock_sri_integrity_static)

        with patch(
            "fleetpings.templatetags.fleetpings.sri",
            new=legacy_sri,
        ):
            result = fleetpings_sri(path="css/fleetpings.min.css")

        self.assertEqual(
            first=result,
            second='integrity="sha384-test" crossorigin="anonymous"',
        )
        mock_sri_integrity_static.assert_called_once_with("css/fleetpings.min.css")
        mock_flatatt.assert_called_once_with(
            {"integrity": "sha384-test", "crossorigin": "anonymous"}
        )


class TestReverseUrl(NoSocketsTestCase):
    """
    Test fleetpings_reverse_url template tag
    """

    def test_reverse_url(self):
        """
        Test should return a reversed URL

        :return:
        :rtype:
        """

        context = Context(dict_={"doctrine_pk": "1"})
        template_to_render = Template(
            template_string=(
                "{% load fleetpings %}"
                "{% fleetpings_reverse_url 'fittings:view_doctrine' doctrine_pk %}"
            )
        )

        rendered_template = template_to_render.render(context=context)

        self.assertInHTML(
            needle=f'{settings.SITE_URL}/fittings/doctrine/{context["doctrine_pk"]}/',
            haystack=rendered_template,
        )
