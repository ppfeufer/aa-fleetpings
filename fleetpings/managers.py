"""
Managers for the fleetpings app
"""

# Standard Library
from typing import override

# Django
from django.db import models


class SettingQuerySet(models.QuerySet):
    """
    SettingQuerySet
    """

    @override
    def delete(
        self, *args, **kwargs  # pylint: disable=unused-argument
    ) -> tuple[int, dict[str, int]]:
        """
        Prevent deletion of the singleton setting object.

        :return:
        :rtype:
        """

        return 0, {}


class SettingManager(models.Manager):
    """
    SettingManager
    """

    def get_setting(self, setting_key: str) -> bool | str:
        """
        Get a setting

        :param setting_key:
        :type setting_key:
        :return:
        :rtype:
        """

        return getattr(self.first(), setting_key)

    @override
    def get_queryset(self) -> SettingQuerySet:
        """
        Get the queryset

        :return:
        :rtype:
        """

        return SettingQuerySet(self.model)
