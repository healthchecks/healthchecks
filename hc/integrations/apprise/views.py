from __future__ import annotations

from uuid import UUID

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render

from hc.accounts.http import AuthenticatedHttpRequest
from hc.api.models import Channel
from hc.front.decorators import require_setting
from hc.front.views import _get_rw_project_for_user
from hc.integrations.apprise.forms import AppriseForm


@login_required
def apprise_form(request: AuthenticatedHttpRequest, channel: Channel) -> HttpResponse:
    adding = channel._state.adding
    if request.method == "POST":
        form = AppriseForm(request.POST)
        if form.is_valid():
            channel.value = form.cleaned_data["url"]
            channel.save()

            if adding:
                channel.assign_all_checks()
                messages.success(request, "The Apprise integration has been added!")
            return redirect("hc-channels", channel.project.code)
    else:
        form = AppriseForm({"url": channel.value})

    ctx = {"page": "channels", "project": channel.project, "form": form}
    return render(request, "apprise_form.html", ctx)


@require_setting("APPRISE_ENABLED")
@login_required
def add(request: AuthenticatedHttpRequest, code: UUID) -> HttpResponse:
    project = _get_rw_project_for_user(request, code)
    channel = Channel(project=project, kind="apprise")
    return apprise_form(request, channel)
