from __future__ import annotations

from datetime import timedelta as td
from unittest.mock import Mock

from django.contrib.auth.models import User
from django.utils.timezone import now

from hc.accounts.management.commands.pruneusers import Command
from hc.accounts.models import Project
from hc.api.models import Check
from hc.test import BaseTestCase


class PruneUsersTestCase(BaseTestCase):
    year_ago = now() - td(days=365)

    def test_it_removes_old_never_logged_in_users(self) -> None:
        self.charlie.date_joined = self.year_ago
        self.charlie.save()

        # Charlie has one demo check
        charlies_project = Project.objects.create(owner=self.charlie)
        Check(project=charlies_project).save()

        Command(stdout=Mock()).handle()

        self.assertFalse(User.objects.filter(username="charlie").exists())
        self.assertFalse(Check.objects.exists())

    def test_it_skips_never_logged_in_users_with_memberships(self) -> None:
        self.bob.date_joined = self.year_ago
        self.bob.save()

        Command(stdout=Mock()).handle()

        # Bob belongs to a team so should not get removed
        self.assertTrue(User.objects.filter(username="bob").exists())

    def test_it_removes_user_with_deletion_notice_date(self) -> None:
        self.alice.last_login = now() - td(days=60)
        self.alice.save()

        self.profile.deletion_notice_date = now() - td(days=31)
        self.profile.save()

        Command(stdout=Mock()).handle()

        self.assertFalse(User.objects.filter(username="alice").exists())

    def test_it_skips_user_with_login_since_the_deletion_notice_date(self) -> None:
        self.alice.last_login = now() - td(days=15)
        self.alice.save()

        self.profile.deletion_notice_date = now() - td(days=31)
        self.profile.save()

        Command(stdout=Mock()).handle()

        self.assertTrue(User.objects.filter(username="alice").exists())

    def test_it_skips_user_with_activity_since_the_deletion_notice_date(self) -> None:
        self.alice.last_login = now() - td(days=60)
        self.alice.save()

        self.profile.deletion_notice_date = now() - td(days=31)
        self.profile.last_active_date = now() - td(days=15)
        self.profile.save()

        Command(stdout=Mock()).handle()

        self.assertTrue(User.objects.filter(username="alice").exists())
