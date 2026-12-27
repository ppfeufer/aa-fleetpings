"""
Initialize the tests
"""

# Standard Library
import secrets

# AA Fleet Pings
from fleetpings.models import Setting


def random_id(n: int = 26) -> int:
    """Generate a random EVE ID."""

    return secrets.randbits(n)


def create_setting(**kwargs) -> Setting:
    """Create a Setting fixture."""

    return Setting.objects.create(**kwargs)
