"""
Tests for model FleetType
"""

# Alliance Auth
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Pings
from fleetpings.models import FleetType


class TestFleetType(NoSocketsTestCase):
    """
    Testing the FleetType model
    """

    def test_should_return_fleettype_model_string_name(self):
        """
        Test should return FleetType model string name

        :return:
        :rtype:
        """

        fleet_type = FleetType(name="Fun Fleet")
        fleet_type.save()

        self.assertEqual(first=str(fleet_type), second="Fun Fleet")
