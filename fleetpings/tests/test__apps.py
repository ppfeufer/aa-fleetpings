"""
Test checks for installed modules.
"""

# Django
from django.test import modify_settings

# Alliance Auth
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings.app_settings import (
    discord_service_installed,
    optimer_installed,
    srp_module_installed,
    srp_module_is,
    timezones_installed,
)


class TestTimezonesInstalled(NoSocketsTestCase):
    """
    Test the timezones_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"remove": "timezones"})
    def test_timezones_installed_when_not_installed(self):
        """
        Test that timezones_installed returns False when the timezones app is not installed.

        :return:
        """

        self.assertFalse(expr=timezones_installed())

    @modify_settings(INSTALLED_APPS={"append": "timezones"})
    def test_timezones_installed_when_installed(self):
        """
        Test that timezones_installed returns True when the timezones app is installed.

        :return:
        """

        self.assertTrue(expr=timezones_installed())


class TestOptimerInstalled(NoSocketsTestCase):
    """
    Test the optimer_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"remove": "allianceauth.optimer"})
    def test_optimer_installed_when_not_installed(self):
        """
        Test that optimer_installed returns False when the optimer app is not installed.

        :return:
        """

        self.assertFalse(expr=optimer_installed())

    @modify_settings(INSTALLED_APPS={"append": "allianceauth.optimer"})
    def test_optimer_installed_when_installed(self):
        """
        Test that optimer_installed returns True when the optimer app is installed.

        :return:
        """

        self.assertTrue(expr=optimer_installed())


class TestDiscordServiceInstalled(NoSocketsTestCase):
    """
    Test the discord_service_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"remove": "allianceauth.services.modules.discord"})
    def test_discord_service_installed_when_not_installed(self):
        """
        Test that discord_service_installed returns False when the discord service is not installed.

        :return:
        """

        self.assertFalse(expr=discord_service_installed())

    @modify_settings(INSTALLED_APPS={"append": "allianceauth.services.modules.discord"})
    def test_discord_service_installed_when_installed(self):
        """
        Test that discord_service_installed returns True when the discord service is installed.

        :return:
        """

        self.assertTrue(expr=discord_service_installed())


class TestSrpModuleInstalled(NoSocketsTestCase):
    """
    Test the srp_module_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"remove": ["allianceauth.srp", "aasrp"]})
    def test_srp_module_installed_when_not_installed(self):
        """
        Test that srp_module_installed returns False when neither allianceauth.srp nor aasrp is installed.

        :return:
        """

        self.assertFalse(expr=srp_module_installed())

    @modify_settings(
        INSTALLED_APPS={"remove": ["allianceauth.srp", "aasrp"], "append": "aasrp"}
    )
    def test_srp_module_installed_when_aasrp_installed(self):
        """
        Test that srp_module_installed returns True when the aasrp module is installed.

        :return:
        """

        self.assertTrue(expr=srp_module_installed())
        self.assertTrue(expr=srp_module_is(module_name="aasrp"))

    @modify_settings(
        INSTALLED_APPS={
            "remove": ["allianceauth.srp", "aasrp"],
            "append": "allianceauth.srp",
        }
    )
    def test_srp_module_installed_when_allianceauth_srp_installed(self):
        """
        Test that srp_module_installed returns True when the allianceauth.srp module is installed.

        :return:
        """

        self.assertTrue(expr=srp_module_installed())
        self.assertTrue(expr=srp_module_is(module_name="allianceauth.srp"))
