"""
Type definitions for Fleet Pings data structures.
"""

# Standard Library
from typing import NotRequired, TypedDict

# Django
from django.core.handlers.wsgi import WSGIRequest


class FleetPingFormData(TypedDict):
    """
    Cleaned and validated data returned by the FleetPingForm.
    """

    ping_target: str
    pre_ping: bool
    ping_channel: str
    fleet_type: str
    fleet_commander: str
    fleet_name: str
    formup_location: str
    formup_time: str
    formup_timestamp: str
    formup_now: bool
    fleet_comms: str
    fleet_doctrine: str
    fleet_doctrine_url: str
    webhook_embed_color: str
    srp: bool
    srp_link: bool
    additional_information: str
    optimer: bool
    fleet_duration: str


class PingTargetContext(TypedDict):
    """
    Discord ping target details.
    """

    group_id: int | None
    group_name: str
    at_mention: str


class PingChannelContext(TypedDict):
    """
    Discord webhook channel details.
    """

    webhook: str | None
    embed_color: str


class DoctrineContext(TypedDict):
    """
    Fleet doctrine details.
    """

    name: str
    link: str


class SRPContext(TypedDict):
    """
    SRP options and optional SRP link details.
    """

    has_srp: bool
    create_srp_link: bool
    link: NotRequired["SRPResult"]


class FormupTimeContext(TypedDict):
    """
    Fleet form-up time details.
    """

    datetime_string: str
    timestamp: str


class PingContext(TypedDict):
    """
    Structured context used to build and send fleet pings.
    """

    ping_target: PingTargetContext
    ping_channel: PingChannelContext
    fleet_type: str
    fleet_commander: str
    fleet_name: str
    fleet_duration: str
    formup_location: str
    is_pre_ping: bool
    is_formup_now: bool
    formup_time: FormupTimeContext
    fleet_comms: str
    doctrine: DoctrineContext
    srp: SRPContext
    create_optimer: bool
    additional_information: str
    timezones_installed: bool
    optimer_installed: bool
    fittings_installed: bool
    request: NotRequired[WSGIRequest]


class WebhookPingContext(TypedDict):
    """
    Rendered Discord webhook payload sections.
    """

    target: str
    header: str
    content: str
    footer: str


class SRPResult(TypedDict, total=False):
    """
    Result returned by the SRP link helper.
    """

    success: bool
    code: str
    link: str
    message: str
