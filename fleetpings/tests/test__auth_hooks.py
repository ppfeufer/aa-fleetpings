"""
Test auth_hooks
"""

# Standard Library
from http import HTTPStatus

# Django
from django.urls import reverse

# Alliance Auth
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings.tests.fixtures.randomise import random_id


class TestFleetPingsMenuItemRender(NoSocketsTestCase):
    """
    Test the app hook into allianceauth
    """

    def setUp(self) -> None:
        """
        Set up test users and permissions for the Fleet Pings menu item render tests.

        :return:
        """

        super().setUp()

        # User cannot access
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

        # User can access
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

        self.html_menu = f"""
            <li class="d-flex flex-wrap m-2 p-2 pt-0 pb-0 mt-0 mb-0 me-0 pe-0">
                <i class="nav-link fa-regular fa-bell fa-fw align-self-center me-3 "></i>
                <a class="nav-link flex-fill align-self-center me-auto" href="{reverse('fleetpings:index')}">
                    Fleet Pings
                </a>
            </li>
        """

    def test_render_hook_success(self) -> None:
        """
        Test should show the link to the app

        :return:
        :rtype:
        """

        self.client.force_login(user=self.user_1002)

        response = self.client.get(path=reverse(viewname="authentication:dashboard"))

        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertContains(response=response, text=self.html_menu, html=True)

    def test_render_hook_fail(self) -> None:
        """
        Test should not show the link to the app

        :return:
        :rtype:
        """

        self.client.force_login(user=self.user_1001)

        response = self.client.get(path=reverse(viewname="authentication:dashboard"))

        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertNotContains(response=response, text=self.html_menu, html=True)
