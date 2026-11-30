from __future__ import annotations

from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand

from hc.lib import curl
from hc.lib.urls import absolute_reverse

SETWEBHOOK_TMPL = "https://api.telegram.org/bot%s/setWebhook"


class Command(BaseCommand):
    help = "Set up telegram bot's webhook address"

    def handle(self, **options: Any) -> str:
        if settings.TELEGRAM_TOKEN is None:
            return "Abort: settings.TELEGRAM_TOKEN is not set"

        form = {
            "url": absolute_reverse("hc-telegram-webhook"),
            "allowed_updates": ["message", "channel_post"],
        }

        if settings.TELEGRAM_WEBHOOK_TOKEN:
            form["secret_token"] = settings.TELEGRAM_WEBHOOK_TOKEN

        url = SETWEBHOOK_TMPL % settings.TELEGRAM_TOKEN
        r = curl.post(url, json=form)

        if r.status_code != 200:
            return f"Fail: status={r.status_code}, {r.text}"

        return "Done, Telegram's webhook set to: %s" % form["url"]
