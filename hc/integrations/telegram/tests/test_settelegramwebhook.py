from __future__ import annotations

from unittest.mock import Mock, patch

from django.test.utils import override_settings

from hc.integrations.telegram.management.commands.settelegramwebhook import Command
from hc.test import BaseTestCase

POST_PATH = "hc.integrations.telegram.management.commands.settelegramwebhook.curl.post"


@override_settings(
    TELEGRAM_TOKEN="fake-token",
    TELEGRAM_BOT_NAME="ExampleBot",
    TELEGRAM_WEBHOOK_TOKEN=None,
    SITE_ROOT="http://testserver",
)
class CommandTestCase(BaseTestCase):
    @patch(POST_PATH, autospec=True)
    def test_it_works(self, post: Mock) -> None:
        post.return_value.status_code = 200
        msg = Command().handle()
        self.assertTrue(msg.startswith("Done, "))

        args, kwargs = post.call_args
        self.assertEqual(args[0], "https://api.telegram.org/botfake-token/setWebhook")

        form = kwargs["json"]
        self.assertEqual(form["url"], "http://testserver/integrations/telegram/bot/")
        self.assertNotIn("secret_token", form)

    @override_settings(TELEGRAM_WEBHOOK_TOKEN="test-token")
    @patch(POST_PATH, autospec=True)
    def test_it_sends_token(self, post: Mock) -> None:
        post.return_value.status_code = 200
        Command().handle()

        form = post.call_args.kwargs["json"]
        self.assertEqual(form["secret_token"], "test-token")
