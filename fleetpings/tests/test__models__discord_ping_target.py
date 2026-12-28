"""
Tests for model DiscordPingTargets
"""

# Standard Library
import importlib
import warnings
from unittest.mock import patch

# Third Party
from requests.exceptions import HTTPError

# Django
from django.core.exceptions import ValidationError
from django.test import modify_settings
from django.test.utils import isolate_apps

# Alliance Auth
from allianceauth.groupmanagement.models import Group
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings.models import DiscordPingTarget, _get_discord_group_info


class TestModelsModuleImport(NoSocketsTestCase):
    """
    Test DiscordUser import behavior in the models module.
    """

    @modify_settings(INSTALLED_APPS={"remove": "allianceauth.services.modules.discord"})
    @isolate_apps("fleetpings")
    def test_discord_service_false_does_not_import_discord_user(self):
        """
        Test that DiscordUser is not imported when Discord service detection is False.

        :return:
        """

        # AA Fleet Pings
        import fleetpings.models as models_module

        models_module.__dict__.pop("DiscordUser", None)

        try:
            with (
                patch(
                    "fleetpings.models.discord_service_installed",
                    return_value=False,
                ),
                warnings.catch_warnings(),
            ):
                warnings.simplefilter("ignore", RuntimeWarning)
                reloaded_module = importlib.reload(models_module)

            self.assertFalse(
                expr=hasattr(reloaded_module, "DiscordUser"),
            )
        finally:
            with (
                patch(
                    "fleetpings.models.discord_service_installed",
                    return_value=True,
                ),
                warnings.catch_warnings(),
            ):
                warnings.simplefilter("ignore", RuntimeWarning)
                importlib.reload(models_module)


class TestDiscordPingTarget(NoSocketsTestCase):
    """
    Testing the DiscordPingTarget model
    """

    def test_saves_discord_id_when_discord_service_is_active(self):
        """
        Test that the discord_id is saved when the Discord service is active

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Starfleet")
        discord_ping_target = DiscordPingTarget(name=group)

        with (
            patch(
                "fleetpings.models._get_discord_group_info",
                return_value={"id": "12345"},
            ),
            patch("fleetpings.models.discord_service_installed", return_value=True),
        ):
            discord_ping_target.save()

        self.assertEqual(discord_ping_target.discord_id, "12345")

    def test_raises_validation_error_when_discord_service_is_inactive(self):
        """
        Test that a ValidationError is raised when the Discord service is inactive

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Starfleet")
        discord_ping_target = DiscordPingTarget(name=group)

        with patch("fleetpings.models.discord_service_installed", return_value=False):
            # Django
            from django.core.exceptions import ValidationError

            with self.assertRaises(ValidationError):
                discord_ping_target.clean()

    def test_string_representation_returns_group_name(self):
        """
        Test that the string representation of DiscordPingTarget returns the group name

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Starfleet")

        discord_ping_target = DiscordPingTarget(name=group)

        self.assertEqual(str(discord_ping_target), "Starfleet")

    def test_synced_discord_ping_target_passes_model_clean(self):
        """
        Test that a synced Discord ping target passes model validation.

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Starfleet Command")
        discord_ping_target = DiscordPingTarget(name=group)

        with patch(
            "fleetpings.models._get_discord_group_info",
            return_value={"id": "12345"},
        ):
            self.assertIsNone(obj=discord_ping_target.clean())

    def test_unsynced_discord_ping_target_fails_model_clean(self):
        """
        Test that model validation rejects an unsynced Discord group.

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Defiant Crew")
        discord_ping_target = DiscordPingTarget(name=group)

        with patch(
            "fleetpings.models._get_discord_group_info",
            side_effect=ValidationError(
                "This group has not been synced to Discord yet."
            ),
        ):
            with self.assertRaisesMessage(
                expected_exception=ValidationError,
                expected_message="This group has not been synced to Discord yet.",
            ):
                discord_ping_target.clean()

    def test_discord_link_error_fails_model_clean(self):
        """
        Test that model validation rejects a Discord link lookup failure.

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Voyager Crew")
        discord_ping_target = DiscordPingTarget(name=group)

        with patch(
            "fleetpings.models._get_discord_group_info",
            side_effect=ValidationError(
                "Are you sure you have your Discord linked to your Alliance Auth?"
            ),
        ):
            with self.assertRaisesMessage(
                expected_exception=ValidationError,
                expected_message=(
                    "Are you sure you have your Discord linked to your Alliance Auth?"
                ),
            ):
                discord_ping_target.clean()

    def test_saves_without_discord_id_when_discord_service_is_inactive(self):
        """
        Test that saving does not resolve or store a Discord role ID when the Discord service is inactive.

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Enterprise Crew")
        discord_ping_target = DiscordPingTarget(name=group)

        with (
            patch("fleetpings.models.discord_service_installed", return_value=False),
            patch(
                "fleetpings.models._get_discord_group_info"
            ) as get_discord_group_info,
        ):
            discord_ping_target.save()

        get_discord_group_info.assert_not_called()
        self.assertEqual(first=discord_ping_target.discord_id, second="")


class TestGetDiscordGroupInfo(NoSocketsTestCase):
    """
    Testing the _get_discord_group_info helper function
    """

    def test_raises_validation_error_when_discord_service_not_installed(self):
        """
        Test that a ValidationError is raised when the Discord service is not installed

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Starfleet")

        with patch("fleetpings.models.discord_service_installed", return_value=False):
            with self.assertRaises(ValidationError) as context:
                _get_discord_group_info(group)

            self.assertIn(
                "You might want to install the Discord service first…",
                str(context.exception),
            )

    def test_raises_validation_error_when_discord_group_not_synced(self):
        """
        Test that a ValidationError is raised when the Discord group is not synced

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Unsynced Group")

        with (
            patch("fleetpings.models.discord_service_installed", return_value=True),
            patch(
                "fleetpings.models.DiscordUser.objects.group_to_role", return_value=None
            ),
        ):
            with self.assertRaises(ValidationError) as context:
                _get_discord_group_info(group)

            self.assertIn(
                "This group has not been synced to Discord yet.", str(context.exception)
            )

    def test_raises_validation_error_when_http_error_occurs(self):
        """
        Test that a ValidationError is raised when an HTTPError occurs

        :return:
        :rtype:
        """

        group = Group.objects.create(name="Starfleet")

        with (
            patch("fleetpings.models.discord_service_installed", return_value=True),
            patch(
                "fleetpings.models.DiscordUser.objects.group_to_role",
                side_effect=HTTPError,
            ),
        ):
            with self.assertRaises(ValidationError) as context:
                _get_discord_group_info(group)

            self.assertIn(
                "Are you sure you have your Discord linked to your Alliance Auth?",
                str(context.exception),
            )

    def test_returns_discord_group_info_when_valid(self):
        """
        Test that the Discord group info is returned when valid.

        :return:
        """

        group = Group.objects.create(name="Synced Group")
        mock_discord_info = {"id": "12345"}

        with (
            patch("fleetpings.models.discord_service_installed", return_value=True),
            patch(
                "fleetpings.models.DiscordUser.objects.group_to_role",
                return_value=mock_discord_info,
            ),
        ):
            result = _get_discord_group_info(group)
            self.assertEqual(result, mock_discord_info)
