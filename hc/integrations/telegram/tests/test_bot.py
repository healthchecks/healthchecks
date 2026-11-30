from __future__ import annotations

from unittest.mock import Mock, patch

from django.test.utils import override_settings

from hc.lib.typealias import JSONList
from hc.test import BaseTestCase


@override_settings(TELEGRAM_TOKEN="fake-token", TELEGRAM_BOT_NAME="ExampleBot")
class BotTestCase(BaseTestCase):
    bot_url = "/integrations/telegram/bot/"

    @patch("hc.api.transports.curl.request", autospec=True)
    def test_bot_sends_invite(self, mock_request: Mock) -> None:
        mock_request.return_value.status_code = 200

        data = {
            "message": {
                "chat": {"id": 123, "title": "My Group", "type": "group"},
                "text": "/start",
            }
        }
        r = self.client.post(self.bot_url, data, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        mock_request.assert_called_once()
        kwargs = mock_request.call_args.kwargs
        self.assertEqual(kwargs["json"]["chat_id"], 123)
        self.assertIsNone(kwargs["json"]["message_thread_id"])

    @override_settings(TELEGRAM_WEBHOOK_TOKEN="test-token")
    def test_bot_checks_webhook_token(self) -> None:
        data = {
            "message": {
                "chat": {"id": 123, "title": "My Group", "type": "group"},
                "text": "/start",
            }
        }
        r = self.client.post(
            self.bot_url,
            data,
            content_type="application/json",
            headers={"X-Telegram-Bot-Api-Secret-Token": "surprise"},
        )
        self.assertEqual(r.status_code, 403)

    @patch("hc.api.transports.curl.request", autospec=True)
    def test_bot_sends_invite_to_thread(self, mock_request: Mock) -> None:
        mock_request.return_value.status_code = 200

        data = {
            "message": {
                "chat": {"id": 123, "title": "My Group", "type": "supergroup"},
                "text": "/start",
                "message_thread_id": 456,
            }
        }
        r = self.client.post(self.bot_url, data, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        mock_request.assert_called_once()
        kwargs = mock_request.call_args.kwargs
        self.assertEqual(kwargs["json"]["chat_id"], 123)
        self.assertEqual(kwargs["json"]["message_thread_id"], 456)

    @patch("hc.api.transports.curl.request", autospec=True)
    def test_bot_handles_channel_post(self, mock_request: Mock) -> None:
        mock_request.return_value.status_code = 200

        data = {
            "channel_post": {
                "chat": {"id": 123, "title": "My Group", "type": "channel"},
                "text": "/start",
            }
        }
        r = self.client.post(self.bot_url, data, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        mock_request.assert_called_once()

    @patch("hc.api.transports.curl.request", autospec=True)
    def test_bot_handles_bad_message(self, mock_get: Mock) -> None:
        samples: JSONList = ["", "{}"]

        # text is missing
        samples.append({"message": {"chat": {"id": 123, "type": "group"}}})

        # bad chat type
        samples.append(
            {"message": {"chat": {"id": 123, "type": "invalid"}, "text": "/start"}}
        )

        # bad message_thread_id
        samples.append(
            {
                "message": {
                    "chat": {"id": 123, "type": "group"},
                    "text": "/start",
                    "message_thread_id": "not-integer",
                }
            }
        )

        for sample in samples:
            r = self.client.post(self.bot_url, sample, content_type="application/json")
            if sample == "":
                # Bad JSON payload
                self.assertEqual(r.status_code, 400)
            else:
                # JSON decodes but message structure not recognized
                self.assertEqual(r.status_code, 200)

        # It should not have sent an invite for any of the samples
        mock_get.assert_not_called()

    @patch("hc.api.transports.curl.request", autospec=True)
    def test_bot_handles_send_failure(self, mock_request: Mock) -> None:
        mock_request.return_value.status_code = 403

        data = {
            "message": {
                "chat": {"id": 123, "title": "My Group", "type": "group"},
                "text": "/start",
            }
        }
        r = self.client.post(self.bot_url, data, content_type="application/json")

        self.assertEqual(r.status_code, 200)
        mock_request.assert_called()
