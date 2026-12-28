"""
Test the app settings helpers
"""

# Django
from django.test import modify_settings, override_settings

# Alliance Auth
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings.app_settings import (
    debug_enabled,
    discord_service_installed,
    fittings_installed,
    optimer_installed,
    srp_module_installed,
    srp_module_is,
    timezones_installed,
)


class TestDebugEnabled(NoSocketsTestCase):
    """
    Test the debug_enabled helper function.
    """

    @override_settings(DEBUG=True)
    def test_debug_enabled_with_debug_true(self) -> None:
        """
        Test that debug_enabled returns True when DEBUG is set to True.

        :return:
        """

        self.assertTrue(expr=debug_enabled())

    @override_settings(DEBUG=False)
    def test_debug_enabled_with_debug_false(self) -> None:
        """
        Test that debug_enabled returns False when DEBUG is set to False.

        :return:
        """

        self.assertFalse(expr=debug_enabled())


class TestTimezonesInstalled(NoSocketsTestCase):
    """
    Test the timezones_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"append": "timezones"})
    def test_timezones_installed(self) -> None:
        """
        Test that timezones_installed returns True when the timezones app is installed.

        :return:
        """

        self.assertTrue(expr=timezones_installed())

    @modify_settings(INSTALLED_APPS={"remove": "timezones"})
    def test_timezones_not_installed(self) -> None:
        """
        Test that timezones_installed returns False when the timezones app is not installed.

        :return:
        """

        self.assertFalse(expr=timezones_installed())


class TestOptimerInstalled(NoSocketsTestCase):
    """
    Test the optimer_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"append": "allianceauth.optimer"})
    def test_optimer_installed(self) -> None:
        """
        Test that optimer_installed returns True when the optimer app is installed.

        :return:
        """

        self.assertTrue(expr=optimer_installed())

    @modify_settings(INSTALLED_APPS={"remove": "allianceauth.optimer"})
    def test_optimer_not_installed(self) -> None:
        """
        Test that optimer_installed returns False when the optimer app is not installed.

        :return:
        """

        self.assertFalse(expr=optimer_installed())


class TestFittingsInstalled(NoSocketsTestCase):
    """
    Test the fittings_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"append": "fittings"})
    def test_fittings_installed(self) -> None:
        """
        Test that fittings_installed returns True when the fittings app is installed.

        :return:
        """

        self.assertTrue(expr=fittings_installed())

    @modify_settings(INSTALLED_APPS={"remove": "fittings"})
    def test_fittings_not_installed(self) -> None:
        """
        Test that fittings_installed returns False when the fittings app is not installed.

        :return:
        """

        self.assertFalse(expr=fittings_installed())


class TestSrpModuleInstalled(NoSocketsTestCase):
    """
    Test the srp_module_installed and srp_module_is helper functions.
    """

    @modify_settings(INSTALLED_APPS={"append": "allianceauth.srp", "remove": "aasrp"})
    def test_srp_module_allianceauth_srp_installed(self) -> None:
        """
        Test that srp_module_installed returns True and srp_module_is correctly identifies
        the installed module when allianceauth.srp is installed.

        :return:
        """

        self.assertTrue(expr=srp_module_installed())
        self.assertTrue(expr=srp_module_is(module_name="allianceauth.srp"))
        self.assertFalse(expr=srp_module_is(module_name="aasrp"))

    @modify_settings(INSTALLED_APPS={"remove": ["allianceauth.srp", "aasrp"]})
    def test_srp_module_allianceauth_srp_not_installed(self) -> None:
        """
        Test that srp_module_installed returns False when allianceauth.srp is not installed.

        :return:
        """

        self.assertFalse(expr=srp_module_installed())

    @modify_settings(INSTALLED_APPS={"append": "aasrp", "remove": "allianceauth.srp"})
    def test_srp_module_aasrp_installed(self) -> None:
        """
        Test that srp_module_installed returns True and srp_module_is correctly identifies
        the installed module when aasrp is installed.

        :return:
        """

        self.assertTrue(expr=srp_module_installed())
        self.assertTrue(expr=srp_module_is(module_name="aasrp"))
        self.assertFalse(expr=srp_module_is(module_name="allianceauth.srp"))

    @modify_settings(INSTALLED_APPS={"remove": ["aasrp", "allianceauth.srp"]})
    def test_srp_module_aasrp_not_installed(self) -> None:
        """
        Test that srp_module_installed returns False when aasrp is not installed.

        :return:
        """

        self.assertFalse(expr=srp_module_installed())


class TestDiscordServiceInstalled(NoSocketsTestCase):
    """
    Test the discord_service_installed helper function.
    """

    @modify_settings(INSTALLED_APPS={"append": "allianceauth.services.modules.discord"})
    def test_discord_service_installed(self) -> None:
        """
        Test that discord_service_installed returns True when the discord service is installed.

        :return:
        """

        self.assertTrue(expr=discord_service_installed())

    @modify_settings(INSTALLED_APPS={"remove": "allianceauth.services.modules.discord"})
    def test_discord_service_not_installed(self) -> None:
        """
        Test that discord_service_installed returns False when the discord service is not installed.

        :return:
        """

        self.assertFalse(expr=discord_service_installed())
