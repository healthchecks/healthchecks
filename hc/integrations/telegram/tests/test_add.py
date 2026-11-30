from __future__ import annotations

from django.core import signing
from django.test.utils import override_settings

from hc.api.models import Channel
from hc.test import BaseTestCase


@override_settings(TELEGRAM_TOKEN="fake-token", TELEGRAM_BOT_NAME="ExampleBot")
class AddTelegramTestCase(BaseTestCase):
    url = "/integrations/add_telegram/"

    def test_instructions_work(self) -> None:
        self.client.login(username="alice@example.org", password="password")
        r = self.client.get(self.url)
        self.assertContains(r, "start@ExampleBot")

    @override_settings(TELEGRAM_TOKEN=None)
    def test_it_requires_token(self) -> None:
        payload = signing.dumps({"id": 123, "type": "group", "name": "My Group"})

        self.client.login(username="alice@example.org", password="password")
        r = self.client.get(self.url + "?" + payload)
        self.assertEqual(r.status_code, 404)

    def test_it_shows_confirmation(self) -> None:
        payload = signing.dumps({"id": 123, "type": "group", "name": "My Group"})

        self.client.login(username="alice@example.org", password="password")
        r = self.client.get(self.url + "?" + payload)
        self.assertContains(r, "My Group")

    def test_it_works(self) -> None:
        payload = signing.dumps({"id": 123, "type": "group", "name": "My Group"})

        self.client.login(username="alice@example.org", password="password")
        form = {"project": str(self.project.code)}
        r = self.client.post(self.url + "?" + payload, form)
        self.assertRedirects(r, self.channels_url)

        c = Channel.objects.get()
        self.assertEqual(c.kind, "telegram")
        self.assertEqual(c.telegram.id, 123)
        self.assertEqual(c.telegram.type, "group")
        self.assertEqual(c.telegram.name, "My Group")
        self.assertEqual(c.telegram.thread_id, None)
        self.assertEqual(c.project, self.project)

    def test_post_requires_recipient(self) -> None:
        self.client.login(username="alice@example.org", password="password")
        form = {"project": str(self.project.code)}
        r = self.client.post(self.url, form)
        self.assertEqual(r.status_code, 400)

        self.assertFalse(Channel.objects.exists())

    def test_it_saves_thread_id(self) -> None:
        payload = signing.dumps(
            {"id": 123, "type": "group", "name": "My Group", "thread_id": 456}
        )

        self.client.login(username="alice@example.org", password="password")
        form = {"project": str(self.project.code)}
        r = self.client.post(self.url + "?" + payload, form)
        self.assertRedirects(r, self.channels_url)

        c = Channel.objects.get()
        self.assertEqual(c.kind, "telegram")
        self.assertEqual(c.telegram.id, 123)
        self.assertEqual(c.telegram.thread_id, 456)

    def test_it_handles_bad_signature(self) -> None:
        self.client.login(username="alice@example.org", password="password")
        r = self.client.get(self.url + "?bad-signature")
        self.assertContains(r, "Incorrect Link")

        self.assertFalse(Channel.objects.exists())

    def test_it_requires_rw_access(self) -> None:
        self.bobs_membership.role = "r"
        self.bobs_membership.save()

        payload = signing.dumps({"id": 123, "type": "group", "name": "My Group"})

        self.client.login(username="bob@example.org", password="password")
        form = {"project": str(self.project.code)}
        r = self.client.post(self.url + "?" + payload, form)
        self.assertEqual(r.status_code, 403)
