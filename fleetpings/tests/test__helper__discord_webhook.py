"""
Tests for fleetpings.helper.discord_webhook
"""

# Standard Library
from unittest.mock import Mock, patch

# Alliance Auth
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings import __app_name_useragent__, __github_url__, __version__
from fleetpings.helper.discord_webhook import get_user_agent, ping_discord_webhook
from fleetpings.tests.fixtures.randomise import random_id


class TestGetUserAgent(NoSocketsTestCase):
    """
    Test the get_user_agent helper function.
    """

    def test_returns_correct_user_agent(self) -> None:
        """
        Test that get_user_agent returns the correct user agent object.

        :return:
        """

        user_agent = get_user_agent()

        self.assertEqual(first=user_agent.name, second=__app_name_useragent__)
        self.assertEqual(first=user_agent.url, second=__github_url__)
        self.assertEqual(first=user_agent.version, second=__version__)

    def test_string_representation(self) -> None:
        """
        Test that the string representation of the user agent is correct.

        :return:
        """

        user_agent = get_user_agent()

        self.assertEqual(
            first=str(user_agent),
            second=f"{__app_name_useragent__} ({__github_url__}, {__version__})",
        )


class TestPingDiscordWebhook(NoSocketsTestCase):
    """
    Test the ping_discord_webhook helper function.
    """

    def test_sends_ping_with_valid_context_and_user(self) -> None:
        """
        Test that ping_discord_webhook sends a ping with a valid context and user.

        :return:
        """

        ping_context = {
            "ping_channel": {
                "webhook": "https://discord.com/api/webhooks/12345",
                "embed_color": "#FF5733",
            },
            "ping_target": {
                "group_id": 1,
                "group_name": "Starfleet",
                "at_mention": "@Starfleet",
            },
            "is_pre_ping": False,
            "fleet_type": "PvP",
            "fleet_commander": "Jean-Luc Picard",
            "fleet_name": "Enterprise",
            "formup_location": "Jita",
            "is_formup_now": True,
            "formup_time": {
                "datetime_string": "2023-10-01 18:00",
                "timestamp": "1696173600",
            },
            "fleet_duration": "2 hours",
            "fleet_comms": "Discord",
            "doctrine": {"name": "Shield Doctrine", "link": "http://example.com"},
            "srp": {"has_srp": True, "create_srp_link": False},
            "additional_information": "Bring ammunition",
        }
        user = Mock()
        user.profile.main_character.character_name = "Jean-Luc Picard"
        user.profile.main_character.character_id = random_id()

        with (
            patch("fleetpings.helper.discord_webhook.Webhook.execute") as mock_execute,
            patch(
                "fleetpings.helper.discord_webhook.get_character_portrait_from_evecharacter",
                return_value="http://example.com/avatar.png",
            ),
        ):
            ping_discord_webhook(ping_context, user)

        mock_execute.assert_called_once()
