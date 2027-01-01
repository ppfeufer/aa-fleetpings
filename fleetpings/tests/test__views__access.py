"""
Test checks for access to fleetpings
"""

# Standard Library
from http import HTTPStatus

# Django
from django.test import modify_settings
from django.urls import reverse

# Alliance Auth
from allianceauth.groupmanagement.models import Group
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings.tests.fixtures.randomise import random_id


class TestIndex(NoSocketsTestCase):
    """
    Tests for access control to the fleetpings views.
    """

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
        ]
        self.user_1003 = AuthUtils.add_permissions_to_user(
            perms=permissions,
            user=self.user_1003,
        )

    def test_has_no_access(self):
        """
        Test that a user without access gets redirected

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:index"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_has_access(self):
        """
        Test that a user with access gets to see it

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(path=reverse(viewname="fleetpings:index"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    @modify_settings(
        INSTALLED_APPS={
            "remove": [
                "allianceauth.srp",
                "aasrp",
                "timezones",
                "allianceauth.optimer",
                "fittings",
            ]
        }
    )
    def test_has_access_without_additional_modules(self):
        """
        Test that a user with access gets to see it (without additional modules)

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        response = self.client.get(path=reverse(viewname="fleetpings:index"))

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

        # context data
        self.assertEqual(first=response.context["optimer_installed"], second=False)
        self.assertEqual(first=response.context["fittings_installed"], second=False)
        self.assertEqual(
            first=response.context["srp_module_available_to_user"], second=False
        )

    @modify_settings(
        INSTALLED_APPS={
            "remove": [
                "allianceauth.srp",
                "aasrp",
                "timezones",
                "allianceauth.optimer",
                "fittings",
            ],
            "append": "aasrp",
        }
    )
    def test_has_access_with_aasrp(self):
        """
        Test that a user with access gets to see it (aasrp access)

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1003)

        # when
        response = self.client.get(path=reverse(viewname="fleetpings:index"))

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

        # context data
        self.assertEqual(first=response.context["optimer_installed"], second=False)
        self.assertEqual(first=response.context["fittings_installed"], second=False)
        self.assertEqual(
            first=response.context["srp_module_available_to_user"], second=True
        )

    @modify_settings(
        INSTALLED_APPS={
            "remove": [
                "allianceauth.srp",
                "aasrp",
                "timezones",
                "allianceauth.optimer",
                "fittings",
            ],
            "append": "allianceauth.srp",
        }
    )
    def test_has_access_with_allianceauth_srp(self):
        """
        Test that a user with access gets to see it (allianceauth.srp access)

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1003)

        # when
        response = self.client.get(path=reverse(viewname="fleetpings:index"))

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

        # context data
        self.assertEqual(first=response.context["optimer_installed"], second=False)
        self.assertEqual(first=response.context["fittings_installed"], second=False)
        self.assertEqual(
            first=response.context["srp_module_available_to_user"], second=True
        )

    @modify_settings(
        INSTALLED_APPS={
            "remove": [
                "allianceauth.srp",
                "aasrp",
                "timezones",
                "allianceauth.optimer",
                "fittings",
            ],
            "append": "timezones",
        }
    )
    def test_has_access_with_timezones(self):
        """
        Test that a user with access gets to see it (timezones access)

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1003)

        # when
        response = self.client.get(path=reverse(viewname="fleetpings:index"))

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

        # context data
        self.assertEqual(first=response.context["optimer_installed"], second=False)
        self.assertEqual(first=response.context["fittings_installed"], second=False)
        self.assertEqual(
            first=response.context["srp_module_available_to_user"], second=False
        )

    @modify_settings(
        INSTALLED_APPS={
            "remove": [
                "allianceauth.srp",
                "aasrp",
                "timezones",
                "allianceauth.optimer",
                "fittings",
            ],
            "append": "allianceauth.optimer",
        }
    )
    def test_has_access_with_allianceauth_optimer(self):
        """
        Test that a user with access gets to see it (allianceauth.optimer access)

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_1003)

        # when
        response = self.client.get(path=reverse(viewname="fleetpings:index"))

        # then
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)

        # context data
        self.assertEqual(first=response.context["optimer_installed"], second=True)
        self.assertEqual(first=response.context["fittings_installed"], second=False)
        self.assertEqual(
            first=response.context["srp_module_available_to_user"], second=False
        )
