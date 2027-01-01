"""
Model fixtures.
"""

# AA Fleet Pings
from fleetpings.models import Setting


def create_setting(**kwargs) -> Setting:
    """
    Create a Setting fixture.

    :param kwargs: Attributes for the Setting instance
    :type kwargs: dict
    :return: The created Setting instance
    :rtype: Setting
    """

    return Setting.objects.create(**kwargs)
