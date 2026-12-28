"""
The views
"""

__lazy_modules__ = ["allianceauth.authentication.models"]

# Standard Library
import json
from typing import TYPE_CHECKING, cast

# Django
from django.conf import settings
from django.contrib.auth.decorators import login_required, permission_required
from django.core.handlers.wsgi import WSGIRequest
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

# Alliance Auth
from allianceauth.services.hooks import get_extension_logger

# AA Fleet Pings
from fleetpings import __title__
from fleetpings.app_settings import (
    can_add_srp_links,
    fittings_installed,
    optimer_installed,
    srp_module_installed,
    srp_module_is,
    use_fittings_module_for_doctrines,
)
from fleetpings.form import FleetPingForm
from fleetpings.helper.discord_webhook import ping_discord_webhook
from fleetpings.helper.ping_context import get_ping_context_from_form_data
from fleetpings.helper.urls import reverse_absolute
from fleetpings.models import (
    DiscordPingTarget,
    FleetComm,
    FleetDoctrine,
    FleetType,
    FormupLocation,
    Setting,
    Webhook,
)
from fleetpings.providers.applogger import AppLogger
from fleetpings.types import PingContext, SRPResult

if TYPE_CHECKING:
    # Alliance Auth
    from allianceauth.authentication.models import User

    # AA Fleet Pings
    from fleetpings.types import FleetPingFormData


logger = AppLogger(my_logger=get_extension_logger(name=__name__))


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def index(request: WSGIRequest) -> HttpResponse:
    """
    Index view

    :param request:
    :type request:
    :return:
    :rtype:
    """

    logger.info(msg=f"Fleet pings view called by user {request.user}")

    srp_module_available_to_user = srp_module_installed() and any(
        can_add_srp_links(request=request, module_name=module_name)
        for module_name in ["aasrp", "allianceauth.srp"]
    )

    webhook_group_ids = request.user.groups.values_list("pk", flat=True)
    webhook_restriction = Webhook.restricted_to_group.through
    allowed_webhook_ids = webhook_restriction.objects.filter(
        group_id__in=webhook_group_ids
    ).values_list("webhook_id", flat=True)
    restricted_webhook_ids = webhook_restriction.objects.values_list(
        "webhook_id",
        flat=True,
    )

    context = {
        "title": __title__,
        "webhooks_configured": Webhook.objects.filter(
            Q(pk__in=allowed_webhook_ids) | ~Q(pk__in=restricted_webhook_ids),
            is_enabled=True,
        ).exists(),
        "site_url": settings.SITE_URL,
        "optimer_installed": optimer_installed(),
        "fittings_installed": fittings_installed(),
        "main_character": request.user.profile.main_character,
        "srp_module_available_to_user": srp_module_available_to_user,
        "form": FleetPingForm,
    }

    return render(
        request=request, template_name="fleetpings/index.html", context=context
    )


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def ajax_get_ping_targets(request: WSGIRequest) -> HttpResponse:
    """
    Get ping targets for the current user

    :param request:
    :type request:
    :return:
    :rtype:
    """

    logger.info(msg=f"Getting ping targets for user {request.user}")

    additional_discord_ping_targets = (
        DiscordPingTarget.objects.filter(
            Q(restricted_to_group__in=request.user.groups.all())
            | Q(restricted_to_group__isnull=True),
            is_enabled=True,
        )
        .distinct()
        .order_by("name")
    )

    return render(
        request=request,
        template_name="fleetpings/partials/form/segments/ping-targets.html",
        context={
            "ping_targets": additional_discord_ping_targets,
            "use_default_ping_targets": Setting.objects.get_setting(
                setting_key=Setting.Field.USE_DEFAULT_PING_TARGETS
            ),
        },
    )


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def ajax_get_webhooks(request: WSGIRequest) -> HttpResponse:
    """
    Get webhooks for current user

    :param request:
    :type request:
    :return:
    :rtype:
    """

    logger.info(msg=f"Getting webhooks for user {request.user}")

    webhooks = (
        Webhook.objects.filter(
            Q(restricted_to_group__in=request.user.groups.all())
            | Q(restricted_to_group__isnull=True),
            is_enabled=True,
        )
        .distinct()
        .order_by("name")
    )

    return render(
        request=request,
        template_name="fleetpings/partials/form/segments/ping-channel.html",
        context={"webhooks": webhooks},
    )


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def ajax_get_fleet_types(request: WSGIRequest) -> HttpResponse:
    """
    Get fleet types for current user

    :param request:
    :type request:
    :return:
    :rtype:
    """

    logger.info(msg=f"Getting fleet types for user {request.user}")

    fleet_types = (
        FleetType.objects.filter(
            Q(restricted_to_group__in=request.user.groups.all())
            | Q(restricted_to_group__isnull=True),
            is_enabled=True,
        )
        .distinct()
        .order_by("name")
    )

    return render(
        request=request,
        template_name="fleetpings/partials/form/segments/fleet-type.html",
        context={
            "fleet_types": fleet_types,
            "use_default_fleet_types": Setting.objects.get_setting(
                setting_key=Setting.Field.USE_DEFAULT_FLEET_TYPES
            ),
        },
    )


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def ajax_get_formup_locations(request: WSGIRequest) -> HttpResponse:
    """
    Get formup locations for current user

    :param request:
    :type request:
    :return:
    :rtype:
    """

    logger.info(msg=f"Getting formup locations for user {request.user}")

    formup_locations = FormupLocation.objects.filter(is_enabled=True).order_by("name")

    return render(
        request=request,
        template_name="fleetpings/partials/form/segments/fleet-formup-location.html",
        context={"formup_locations": formup_locations},
    )


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def ajax_get_fleet_comms(request: WSGIRequest) -> HttpResponse:
    """
    Get fleet comms for current user

    :param request:
    :type request:
    :return:
    :rtype:
    """

    logger.info(msg=f"Getting formup locations for user {request.user}")

    fleet_comms = FleetComm.objects.filter(is_enabled=True).order_by("name")

    return render(
        request=request,
        template_name="fleetpings/partials/form/segments/fleet-comms.html",
        context={"fleet_comms": fleet_comms},
    )


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def ajax_get_fleet_doctrines(request: WSGIRequest) -> HttpResponse:
    """
    Get fleet doctrines for current user

    :param request:
    :type request:
    :return:
    :rtype:
    """

    logger.info(msg=f"Getting fleet doctrines for user {request.user}")

    # Get doctrines
    if use_fittings_module_for_doctrines() is True:
        # Third Party
        from fittings.views import (  # pylint: disable=import-outside-toplevel
            _get_docs_qs,
        )

        groups = request.user.groups.all()
        doctrines = _get_docs_qs(request, groups).order_by("name")
    else:
        doctrines = (
            FleetDoctrine.objects.filter(
                Q(restricted_to_group__in=request.user.groups.all())
                | Q(restricted_to_group__isnull=True),
                is_enabled=True,
            )
            .distinct()
            .order_by("name")
        )

    return render(
        request=request,
        template_name="fleetpings/partials/form/segments/fleet-doctrine.html",
        context={
            "doctrines": doctrines,
            "use_fleet_doctrines": use_fittings_module_for_doctrines(),
        },
    )


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def _create_optimer(request: WSGIRequest, ping_context: PingContext) -> None:
    """
    Create an optimer entry

    :param request:
    :type request:
    :param ping_context:
    :type ping_context:
    :return:
    :rtype:
    """

    # Alliance Auth
    from allianceauth.optimer.models import (  # pylint: disable=import-outside-toplevel
        OpTimer,
    )

    OpTimer(
        doctrine=ping_context["doctrine"]["name"],
        system=ping_context["formup_location"],
        start=ping_context["formup_time"]["datetime_string"],
        duration="N/A",
        operation_name=ping_context["fleet_name"],
        fc=ping_context["fleet_commander"],
        post_time=timezone.now(),
        eve_character=request.user.profile.main_character,
    ).save()

    logger.info(msg=f"Optimer created by user {request.user}")


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def _create_aasrp_link(request: WSGIRequest, ping_context: PingContext) -> SRPResult:
    """
    Create an SRP link in aasrp

    :param request:
    :type request:
    :param ping_context:
    :type ping_context:
    :return:
    :rtype:
    """

    # Third Party
    from aasrp.models import SrpLink  # pylint: disable=import-outside-toplevel

    # Django
    from django.utils.crypto import (  # pylint: disable=import-outside-toplevel
        get_random_string,
    )

    srp_code = get_random_string(length=16)

    SrpLink(
        srp_name=ping_context["fleet_name"],
        fleet_time=timezone.now(),
        fleet_doctrine=ping_context["doctrine"]["name"],
        srp_code=srp_code,
        creator=request.user,
    ).save()

    logger.info(msg=f"SRP Link created by user {request.user}")

    return {
        "success": True,
        "code": srp_code,
        "link": reverse_absolute(viewname="aasrp:request_srp", args=[srp_code]),
    }


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def _create_allianceauth_srp_link(
    request: WSGIRequest, ping_context: PingContext
) -> SRPResult:
    """
    Create an SRP link in allianceauth.srp

    :param request:
    :type request:
    :param ping_context:
    :type ping_context:
    :return:
    :rtype:
    """

    # Alliance Auth
    from allianceauth.srp.models import (  # pylint: disable=import-outside-toplevel
        SrpFleetMain,
    )
    from allianceauth.srp.views import (  # pylint: disable=import-outside-toplevel
        random_string,
    )

    srp_code = random_string(8)

    SrpFleetMain(
        fleet_name=ping_context["fleet_name"],
        fleet_doctrine=ping_context["doctrine"]["name"],
        fleet_time=timezone.now(),
        fleet_srp_code=srp_code,
        fleet_commander=request.user.profile.main_character,
    ).save()

    logger.info(msg=f"SRP Link created by user {request.user}")

    return {
        "success": True,
        "code": srp_code,
        "link": reverse_absolute(viewname="srp:request", args=[srp_code]),
    }


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def _create_srp_link(request: WSGIRequest, ping_context: PingContext) -> SRPResult:
    """
    Create an SRP link
    Conditions:
        - formup == now
        - SRP == yes
        - fleet_name and doctrine are given

    :param request:
    :type request:
    :param ping_context:
    :type ping_context:
    :return:
    :rtype:
    """

    if ping_context["fleet_name"] and ping_context["doctrine"]["name"]:
        # Create aasrp link (prioritized app)
        if srp_module_is(module_name="aasrp") and can_add_srp_links(
            request=request, module_name="aasrp"
        ):
            return _create_aasrp_link(request=request, ping_context=ping_context)

        # Create allianceauth.srp link
        if srp_module_is(module_name="allianceauth.srp") and can_add_srp_links(
            request=request, module_name="allianceauth.srp"
        ):
            return _create_allianceauth_srp_link(
                request=request, ping_context=ping_context
            )

    return {
        "success": False,
        "message": str(
            _("Not all mandatory information available to create an SRP link.")
        ),
    }


@login_required
@permission_required(perm="fleetpings.basic_access", raise_exception=True)
def ajax_create_fleet_ping(request: WSGIRequest) -> HttpResponse:
    """
    Create a fleet ping

    :param request:
    :type request:
    :return:
    :rtype:
    """

    context = {"success": False, "message": ""}

    if request.method == "POST":
        form = FleetPingForm(data=json.loads(request.body))

        logger.debug(msg=f"Fleet ping form data: {form.data}")

        if form.is_valid():
            logger.info(msg="Fleet ping information received")

            # Get ping context
            ping_context = get_ping_context_from_form_data(
                form_data=cast("FleetPingFormData", form.cleaned_data)
            )

            logger.debug(msg=f"Ping context: {ping_context}")

            # Create optimer is requested
            if optimer_installed() and ping_context["create_optimer"]:
                _create_optimer(
                    request=request,
                    ping_context=ping_context,
                )

                context["message"] = str(_("Fleet operations timer has been created…"))

            # Create an SRP link if requested
            if srp_module_installed() and ping_context["srp"]["create_srp_link"]:
                ping_context["srp"]["link"] = _create_srp_link(
                    request=request,
                    ping_context=ping_context,
                )

                context["message"] = str(_("SRP link has been created…"))

            # If we have a Discord webhook, ping it
            if ping_context["ping_channel"]["webhook"]:
                ping_discord_webhook(
                    ping_context=ping_context, user=cast("User", request.user)
                )

            logger.info(msg=f"Fleet ping created by user {request.user}")

            ping_context["request"] = request

            context["ping_context"] = render_to_string(
                template_name="fleetpings/partials/ping/copy-paste-text.html",
                context=ping_context,
                request=request,
            )
            context["success"] = True
        else:
            context["message"] = str(_("Form invalid. Please check your input."))
    else:
        context["message"] = str(_("No form data submitted."))

    return HttpResponse(content=json.dumps(context), content_type="application/json")
