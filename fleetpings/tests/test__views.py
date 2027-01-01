"""
Test ajax calls
"""

# Standard Library
import importlib
import inspect
import json
from http import HTTPStatus
from unittest.mock import MagicMock, patch

# Django
from django.test import RequestFactory, modify_settings
from django.urls import reverse

# Alliance Auth
from allianceauth.groupmanagement.models import Group
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
import fleetpings.views as fleetpings_views
from fleetpings.tests.fixtures.randomise import random_id
from fleetpings.views import (
    _create_optimer,
    _create_srp_link,
    ajax_create_fleet_ping,
)


class FleetPingViewTestMixin:
    """Shared fixtures for Fleet Pings view tests."""

    def setUp(self) -> None:
        """
        Setup

        :return:
        :rtype:
        """

        super().setUp()

        self.group = Group.objects.create(name="Starfleet Officers")

        # User cannot access fleetpings
        self.user_1001 = AuthUtils.create_user(
            username="Miles O'Brien",
            disconnect_signals=True,
        )
        AuthUtils.add_main_character_2(
            user=self.user_1001,
            name="Miles O'Brien",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
            disconnect_signals=True,
        )

        # User can access fleetpings
        self.user_1002 = AuthUtils.create_user(
            username="Jean-Luc Picard",
            disconnect_signals=True,
        )
        AuthUtils.add_main_character_2(
            user=self.user_1002,
            name="Jean-Luc Picard",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
            disconnect_signals=True,
        )
        permission = AuthUtils.get_permission_by_name(perm="fleetpings.basic_access")
        self.user_1002 = AuthUtils.add_permissions_to_user(
            perms=[permission],
            user=self.user_1002,
        )

        # User can add srp (aasrp)
        self.user_1003 = AuthUtils.create_user(
            username="William Riker",
            disconnect_signals=True,
        )
        AuthUtils.add_main_character_2(
            user=self.user_1003,
            name="William Riker",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
            disconnect_signals=True,
        )
        permissions = [
            AuthUtils.get_permission_by_name(perm="fleetpings.basic_access"),
            AuthUtils.get_permission_by_name(perm="aasrp.create_srp"),
            AuthUtils.get_permission_by_name(perm="srp.add_srpfleetmain"),
        ]
        self.user_1003 = AuthUtils.add_permissions_to_user(
            perms=permissions,
            user=self.user_1003,
        )


class TestAjaxGetPingTargets(FleetPingViewTestMixin, NoSocketsTestCase):
    """Tests for the corresponding Fleet Pings AJAX view."""

    def test_ajax_get_ping_targets_no_access(self):
        """
        Test ajax call to get ping targets are not available for the current user
        without access to it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_ping_targets"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_ajax_get_ping_targets_general(self):
        """
        Test ajax call to get ping targets available for the current user

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_ping_targets"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)


class TestAjaxGetWebhooks(FleetPingViewTestMixin, NoSocketsTestCase):
    """Tests for the corresponding Fleet Pings AJAX view."""

    def test_ajax_get_webhooks_no_access(self):
        """
        Test ajax call to get webhooks available for
        the current user without access to it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_webhooks"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_ajax_get_webhooks_general(self):
        """
        Test ajax call to get webhooks available for the current user

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_webhooks"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)


class TestAjaxGetFleetTypes(FleetPingViewTestMixin, NoSocketsTestCase):
    """Tests for the corresponding Fleet Pings AJAX view."""

    def test_ajax_get_fleet_types_no_access(self):
        """
        Test ajax call to get fleet types available for
        the current user without access to it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_fleet_types"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_ajax_get_fleet_types_general(self):
        """
        Test ajax call to get fleet types available for the current user

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_fleet_types"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)


class TestAjaxGetFormupLocations(FleetPingViewTestMixin, NoSocketsTestCase):
    """Tests for the corresponding Fleet Pings AJAX view."""

    def test_ajax_get_formup_locations_no_access(self):
        """
        Test ajax call to get formup locations available for
        a user without access to it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(
            path=reverse(viewname="fleetpings:ajax_get_formup_locations")
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_ajax_get_formup_locations_general(self):
        """
        Test ajax call to get formup locations available for the current user

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(
            path=reverse(viewname="fleetpings:ajax_get_formup_locations")
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)


class TestAjaxGetFleetComms(FleetPingViewTestMixin, NoSocketsTestCase):
    """Tests for the corresponding Fleet Pings AJAX view."""

    def test_ajax_get_fleet_comms_no_access(self):
        """
        Test ajax call to get fleet comms available for
        a user without access to it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_fleet_comms"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_ajax_get_fleet_comms_general(self):
        """
        Test ajax call to get fleet comms available for the current user

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:ajax_get_fleet_comms"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)


class TestAjaxGetFleetDoctrines(FleetPingViewTestMixin, NoSocketsTestCase):
    """Tests for the corresponding Fleet Pings AJAX view."""

    def test_ajax_get_fleet_doctrines_no_access(self):
        """
        Test ajax call to get fleet doctrines available for
        a user without access to it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(
            path=reverse(viewname="fleetpings:ajax_get_fleet_doctrines")
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_ajax_get_fleet_doctrines_general(self):
        """
        Test ajax call to get fleet doctrines available for the current user

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(
            path=reverse(viewname="fleetpings:ajax_get_fleet_doctrines")
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_ajax_get_fleet_doctrines_uses_fittings_module(self):
        """
        Test ajax call uses the Fittings module when doctrine integration is enabled.

        :return:
        :rtype:
        """

        self.client.force_login(user=self.user_1002)
        fitting_doctrines = MagicMock()
        fitting_doctrines.order_by.return_value = []

        with (
            patch(
                "fleetpings.views.use_fittings_module_for_doctrines",
                return_value=True,
            ),
            patch(
                "fittings.views._get_docs_qs",
                return_value=fitting_doctrines,
            ) as get_docs,
        ):
            response = self.client.get(
                path=reverse(viewname="fleetpings:ajax_get_fleet_doctrines")
            )

        get_docs.assert_called_once()
        fitting_doctrines.order_by.assert_called_once_with("name")
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertTemplateUsed(
            response=response,
            template_name="fleetpings/partials/form/segments/fleet-doctrine.html",
        )
        self.assertEqual(
            first=response.context["use_fleet_doctrines"],
            second=True,
        )


class TestAjaxCreateFleetPing(NoSocketsTestCase):
    """
    Tests for the ajax_create_fleet_ping function.
    """

    def setUp(self) -> None:
        """
        Create authorized and unauthorized fleet-ping users.
        """

        self.user_1001 = AuthUtils.create_user(username="Miles O'Brien")
        AuthUtils.add_main_character_2(
            user=self.user_1001,
            name="Miles O'Brien",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )

        self.user_1002 = AuthUtils.create_user(username="Jean-Luc Picard")
        AuthUtils.add_main_character_2(
            user=self.user_1002,
            name="Jean-Luc Picard",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        permission = AuthUtils.get_permission_by_name(perm="fleetpings.basic_access")
        self.user_1002 = AuthUtils.add_permissions_to_user(
            perms=[permission],
            user=self.user_1002,
        )

        self.user_1003 = AuthUtils.create_user(username="William Riker")
        AuthUtils.add_main_character_2(
            user=self.user_1003,
            name="William Riker",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        permissions = [
            permission,
            AuthUtils.get_permission_by_name(perm="aasrp.create_srp"),
            AuthUtils.get_permission_by_name(perm="srp.add_srpfleetmain"),
        ]
        self.user_1003 = AuthUtils.add_permissions_to_user(
            perms=permissions,
            user=self.user_1003,
        )

    def test_ajax_create_fleet_ping_no_access(self):
        """
        Test ajax call to create fleet pings available for
        a user without access to it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(
            path=reverse(viewname="fleetpings:ajax_create_fleet_ping")
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_ajax_create_fleet_ping_general(self):
        """
        Test ajax call to create fleet fleetpings for the current user

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(
            path=reverse(viewname="fleetpings:ajax_create_fleet_ping")
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_ajax_create_fleet_ping_general_with_form_data(self):
        """
        Test ajax call to create fleet pings for the current user with form data

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)
        form_data = {
            "ping_target": "@here",
            "pre_ping": 0,
            "ping_channel": "",
            "fleet_type": "CTA",
            "fleet_commander": "Jean-Luc Picard",
            "fleet_name": "Starfleet",
            "formup_location": "Utopia Planitia",
            "formup_time": "",
            "formup_timestamp": "",
            "formup_now": 1,
            "fleet_comms": "Mumble",
            "fleet_doctrine": "Federation Ships",
            "fleet_doctrine_url": "",
            "webhook_embed_color": "",
            "srp": 1,
            "srp_link": 1,
            "additional_information": "Borg to slaughter!",
        }

        # when
        response = self.client.post(
            path=reverse("fleetpings:ajax_create_fleet_ping"),
            data=json.dumps(form_data),
            content_type="application/json",
        )

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertTemplateUsed(
            response=response,
            template_name="fleetpings/partials/ping/copy-paste-text.html",
        )
        self.assertContains(response=response, text="@here")
        self.assertContains(response=response, text="**FC:** Jean-Luc Picard")
        self.assertContains(response=response, text="**Fleet Name:** Starfleet")
        self.assertContains(
            response=response, text="**Formup Location:** Utopia Planitia"
        )
        self.assertContains(response=response, text="**Comms:** Mumble")
        self.assertContains(
            response=response, text="**Ships / Doctrine:** Federation Ships"
        )
        self.assertContains(response=response, text="**SRP:** Yes")
        self.assertContains(response=response, text="Borg to slaughter!")

    @modify_settings(
        INSTALLED_APPS={
            "remove": ["allianceauth.srp", "aasrp"],  # Remove all SRP modules
            "append": "aasrp",  # Add allianceauth.srp
        }
    )
    def test_aasrp_link_creation(self):
        """
        Test if an SRP link is created when aasrp is installed

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1003)
        form_data = {
            "ping_target": "@here",
            "pre_ping": 0,
            "ping_channel": "",
            "fleet_type": "CTA",
            "fleet_commander": "Jean-Luc Picard",
            "fleet_name": "Starfleet",
            "formup_location": "Utopia Planitia",
            "formup_time": "",
            "formup_timestamp": "",
            "formup_now": 1,
            "fleet_comms": "Mumble",
            "fleet_doctrine": "Federation Ships",
            "fleet_doctrine_url": "",
            "webhook_embed_color": "",
            "srp": 1,
            "srp_link": 1,
            "additional_information": "Borg to slaughter!",
        }

        # when
        response = self.client.post(
            path=reverse("fleetpings:ajax_create_fleet_ping"),
            data=json.dumps(form_data),
            content_type="application/json",
        )

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertContains(response=response, text="*SRP:** Yes")
        self.assertContains(response=response, text="SRP Code:")

    @modify_settings(
        INSTALLED_APPS={
            "remove": ["allianceauth.srp", "aasrp"],  # Remove all SRP modules
            "append": "allianceauth.srp",  # Add allianceauth.srp
        }
    )
    def test_allianceauth_srp_link_creation(self):
        """
        Test if an SRP link is created when allianceauth.srp is installed

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1003)
        form_data = {
            "ping_target": "@here",
            "pre_ping": 0,
            "ping_channel": "",
            "fleet_type": "CTA",
            "fleet_commander": "Jean-Luc Picard",
            "fleet_name": "Starfleet",
            "formup_location": "Utopia Planitia",
            "formup_time": "",
            "formup_timestamp": "",
            "formup_now": 1,
            "fleet_comms": "Mumble",
            "fleet_doctrine": "Federation Ships",
            "fleet_doctrine_url": "",
            "webhook_embed_color": "",
            "srp": 1,
            "srp_link": 1,
            "additional_information": "Borg to slaughter!",
        }

        # when
        response = self.client.post(
            path=reverse("fleetpings:ajax_create_fleet_ping"),
            data=json.dumps(form_data),
            content_type="application/json",
        )

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertContains(response=response, text="*SRP:** Yes")
        self.assertContains(response=response, text="SRP Code:")

    def test_ajax_create_fleet_ping_calls_optimer_when_gate_is_true(self):
        """
        Test that ajax_create_fleet_ping calls _create_optimer when create_optimer is True.
        """
        request = RequestFactory().post(
            path=reverse(viewname="fleetpings:ajax_create_fleet_ping"),
            data=json.dumps({"fleet_name": "Starfleet"}),
            content_type="application/json",
        )
        request.user = MagicMock()
        ping_context = {
            "create_optimer": True,
            "srp": {"create_srp_link": False},
            "ping_channel": {"webhook": None},
        }
        with (
            patch("fleetpings.views.FleetPingForm") as fleet_ping_form,
            patch(
                "fleetpings.views.get_ping_context_from_form_data",
                return_value=ping_context,
            ),
            patch("fleetpings.views.optimer_installed", return_value=True),
            patch("fleetpings.views.srp_module_installed", return_value=False),
            patch("fleetpings.views._create_optimer") as create_optimer,
            patch("fleetpings.views.render_to_string", return_value="Fleet ping"),
        ):
            fleet_ping_form.return_value.is_valid.return_value = True
            response = inspect.unwrap(ajax_create_fleet_ping)(request=request)
        create_optimer.assert_called_once()
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

    def test_ajax_create_fleet_ping_skips_optimer_when_requested_is_false(self):
        """
        Test that ajax_create_fleet_ping skips _create_optimer when create_optimer is False.
        """
        request = RequestFactory().post(
            path=reverse(viewname="fleetpings:ajax_create_fleet_ping"),
            data=json.dumps({"fleet_name": "Starfleet"}),
            content_type="application/json",
        )
        request.user = MagicMock()
        ping_context = {
            "create_optimer": False,
            "srp": {"create_srp_link": False},
            "ping_channel": {"webhook": None},
        }
        with (
            patch("fleetpings.views.FleetPingForm") as fleet_ping_form,
            patch(
                "fleetpings.views.get_ping_context_from_form_data",
                return_value=ping_context,
            ),
            patch("fleetpings.views.optimer_installed", return_value=True),
            patch("fleetpings.views.srp_module_installed", return_value=False),
            patch("fleetpings.views._create_optimer") as create_optimer,
            patch("fleetpings.views.render_to_string", return_value="Fleet ping"),
        ):
            fleet_ping_form.return_value.is_valid.return_value = True
            response = inspect.unwrap(ajax_create_fleet_ping)(request=request)
        create_optimer.assert_not_called()
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

    def test_ajax_create_fleet_ping_skips_optimer_when_module_is_unavailable(self):
        """
        Test that ajax_create_fleet_ping skips _create_optimer when the optimer module is unavailable.
        """
        request = RequestFactory().post(
            path=reverse(viewname="fleetpings:ajax_create_fleet_ping"),
            data=json.dumps({"fleet_name": "Starfleet"}),
            content_type="application/json",
        )
        request.user = MagicMock()
        ping_context = {
            "create_optimer": True,
            "srp": {"create_srp_link": False},
            "ping_channel": {"webhook": None},
        }
        with (
            patch("fleetpings.views.FleetPingForm") as fleet_ping_form,
            patch(
                "fleetpings.views.get_ping_context_from_form_data",
                return_value=ping_context,
            ),
            patch("fleetpings.views.optimer_installed", return_value=False),
            patch("fleetpings.views.srp_module_installed", return_value=False),
            patch("fleetpings.views._create_optimer") as create_optimer,
            patch("fleetpings.views.render_to_string", return_value="Fleet ping"),
        ):
            fleet_ping_form.return_value.is_valid.return_value = True
            response = inspect.unwrap(ajax_create_fleet_ping)(request=request)
        create_optimer.assert_not_called()
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

    def test_invalid_form_returns_error_without_processing_ping_context(self):
        """
        Test that an invalid form returns an error without processing the ping context.

        :return:
        """

        request = RequestFactory().post(
            path=reverse(viewname="fleetpings:ajax_create_fleet_ping"),
            data=json.dumps({"fleet_name": ""}),
            content_type="application/json",
        )
        request.user = MagicMock()

        with (
            patch("fleetpings.views.FleetPingForm") as fleet_ping_form,
            patch("fleetpings.views.get_ping_context_from_form_data") as get_context,
            patch("fleetpings.views._create_optimer") as create_optimer,
            patch("fleetpings.views._create_srp_link") as create_srp_link,
            patch("fleetpings.views.ping_discord_webhook") as ping_webhook,
        ):
            fleet_ping_form.return_value.is_valid.return_value = False

            response = inspect.unwrap(ajax_create_fleet_ping)(request=request)

        get_context.assert_not_called()
        create_optimer.assert_not_called()
        create_srp_link.assert_not_called()
        ping_webhook.assert_not_called()
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertJSONEqual(
            raw=response.content,
            expected_data={
                "success": False,
                "message": "Form invalid. Please check your input.",
            },
        )

    def test_valid_form_sends_configured_discord_webhook(self):
        """
        Test that a valid ping sends the configured Discord webhook.

        :return:
        """

        request = RequestFactory().post(
            path=reverse(viewname="fleetpings:ajax_create_fleet_ping"),
            data=json.dumps({"fleet_name": "Starfleet"}),
            content_type="application/json",
        )
        request.user = MagicMock(name="Jean-Luc Picard")
        ping_context = {
            "create_optimer": False,
            "srp": {"create_srp_link": False},
            "ping_channel": {"webhook": {"id": 7}},
        }

        with (
            patch("fleetpings.views.FleetPingForm") as fleet_ping_form,
            patch(
                "fleetpings.views.get_ping_context_from_form_data",
                return_value=ping_context,
            ),
            patch("fleetpings.views.optimer_installed", return_value=False),
            patch("fleetpings.views.srp_module_installed", return_value=False),
            patch("fleetpings.views.ping_discord_webhook") as ping_webhook,
            patch(
                "fleetpings.views.render_to_string",
                return_value="Fleet ping",
            ),
        ):
            fleet_ping_form.return_value.is_valid.return_value = True

            response = inspect.unwrap(ajax_create_fleet_ping)(request=request)

        ping_webhook.assert_called_once()
        webhook_call = ping_webhook.call_args.kwargs
        self.assertEqual(
            first=webhook_call["ping_context"]["ping_channel"]["webhook"],
            second={"id": 7},
        )
        self.assertTrue(expr=webhook_call["user"] is request.user)
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)


class TestViewsLazyImports(NoSocketsTestCase):
    """
    Tests for lazy type-only imports in the views module.
    """

    def test_authentication_user_model_is_not_imported_at_runtime(self):
        """
        Test that the User model stays out of the views module at runtime.

        :return:
        """

        if hasattr(fleetpings_views, "User"):
            delattr(fleetpings_views, "User")
        self.assertIn(
            member="allianceauth.authentication.models",
            container=fleetpings_views.__lazy_modules__,
        )
        self.assertFalse(expr=hasattr(fleetpings_views, "User"))

    def test_authentication_user_model_is_imported_when_type_checking_is_enabled(self):
        """
        Test that the User model is imported when the type-checking branch is enabled.

        :return:
        """

        try:
            with patch("typing.TYPE_CHECKING", True):
                reloaded_module = importlib.reload(fleetpings_views)

            self.assertTrue(expr=hasattr(reloaded_module, "User"))
        finally:
            with patch("typing.TYPE_CHECKING", False):
                reloaded_module = importlib.reload(fleetpings_views)
            if hasattr(reloaded_module, "User"):
                delattr(reloaded_module, "User")


class TestCreateOptimer(NoSocketsTestCase):
    """
    Tests for the _create_optimer function.
    """

    def test_create_optimer_saves_timer_with_ping_context(self):
        """
        Test that _create_optimer saves an OpTimer instance with the correct ping context.

        :return:
        """

        request = MagicMock()
        request.user.profile.main_character = "Jean-Luc Picard"
        ping_context = {
            "doctrine": {"name": "Federation Ships"},
            "formup_location": "Utopia Planitia",
            "formup_time": {"datetime_string": "2026-12-27 19:00"},
            "fleet_name": "Starfleet",
            "fleet_commander": "Jean-Luc Picard",
        }

        with (
            patch("allianceauth.optimer.models.OpTimer") as op_timer,
            patch("fleetpings.views.timezone.now", return_value="2026-12-27 18:00"),
        ):
            result = inspect.unwrap(_create_optimer)(
                request=request,
                ping_context=ping_context,
            )

        op_timer.assert_called_once_with(
            doctrine="Federation Ships",
            system="Utopia Planitia",
            start="2026-12-27 19:00",
            duration="N/A",
            operation_name="Starfleet",
            fc="Jean-Luc Picard",
            post_time="2026-12-27 18:00",
            eve_character="Jean-Luc Picard",
        )
        op_timer.return_value.save.assert_called_once_with()
        self.assertIsNone(obj=result)

    def test_create_optimer_propagates_save_failure(self):
        """
        Test that _create_optimer propagates save failures as RuntimeError.

        :return:
        """

        request = MagicMock()
        request.user.profile.main_character = "Jean-Luc Picard"
        ping_context = {
            "doctrine": {"name": "Federation Ships"},
            "formup_location": "Utopia Planitia",
            "formup_time": {"datetime_string": "2026-12-27 19:00"},
            "fleet_name": "Starfleet",
            "fleet_commander": "Jean-Luc Picard",
        }

        with (
            patch("allianceauth.optimer.models.OpTimer") as op_timer,
            patch("fleetpings.views.timezone.now", return_value="2026-12-27 18:00"),
        ):
            op_timer.return_value.save.side_effect = RuntimeError(
                "Database unavailable"
            )

            with self.assertRaisesMessage(
                expected_exception=RuntimeError,
                expected_message="Database unavailable",
            ):
                inspect.unwrap(_create_optimer)(
                    request=request,
                    ping_context=ping_context,
                )


class TestCreateSrpLink(NoSocketsTestCase):
    """
    Tests for the _create_srp_link function.
    """

    def test_create_srp_link_skips_creation_when_fleet_name_is_missing(self):
        """
        Test that _create_srp_link skips creation when the fleet name is missing.

        :return:
        """

        request = MagicMock()
        ping_context = {
            "fleet_name": "",
            "doctrine": {"name": "Federation Ships"},
        }

        with (
            patch("fleetpings.views.srp_module_is", return_value=True) as srp_module_is,
            patch("fleetpings.views.can_add_srp_links", return_value=True),
            patch("fleetpings.views._create_aasrp_link") as create_aasrp_link,
            patch(
                "fleetpings.views._create_allianceauth_srp_link"
            ) as create_allianceauth_srp_link,
        ):
            result = inspect.unwrap(_create_srp_link)(
                request=request,
                ping_context=ping_context,
            )

        srp_module_is.assert_not_called()
        create_aasrp_link.assert_not_called()
        create_allianceauth_srp_link.assert_not_called()
        self.assertEqual(
            first=result,
            second={
                "success": False,
                "message": "Not all mandatory information available to create an SRP link.",
            },
        )

    def test_create_srp_link_skips_creation_when_doctrine_is_missing(self):
        """
        Test that _create_srp_link skips creation when the doctrine is missing.

        :return:
        """

        request = MagicMock()
        ping_context = {
            "fleet_name": "Starfleet",
            "doctrine": {"name": ""},
        }

        with (
            patch("fleetpings.views.srp_module_is", return_value=True) as srp_module_is,
            patch("fleetpings.views.can_add_srp_links", return_value=True),
            patch("fleetpings.views._create_aasrp_link") as create_aasrp_link,
            patch(
                "fleetpings.views._create_allianceauth_srp_link"
            ) as create_allianceauth_srp_link,
        ):
            result = inspect.unwrap(_create_srp_link)(
                request=request,
                ping_context=ping_context,
            )

        srp_module_is.assert_not_called()
        create_aasrp_link.assert_not_called()
        create_allianceauth_srp_link.assert_not_called()
        self.assertFalse(expr=result["success"])
        self.assertEqual(
            first=result["message"],
            second="Not all mandatory information available to create an SRP link.",
        )
