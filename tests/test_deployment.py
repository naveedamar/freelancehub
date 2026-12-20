import os
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.exceptions import ImproperlyConfigured
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase, override_settings

from accounts.access import provision
from config.environment import database, flag, hosts


class DeploymentSettings(SimpleTestCase):
    def test_health_needs_no_database(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertEqual(self.client.head("/health/").status_code, 200)

    @patch.dict(os.environ, {}, clear=True)
    def test_debug_and_legacy_names(self):
        for raw in ("0", "False", "OFF", "no"):
            os.environ["DJANGO_DEBUG"] = raw
            self.assertFalse(flag("DEBUG", True))
        os.environ["DEBUG"] = "yes"
        self.assertTrue(flag("DEBUG", False))
        os.environ["DEBUG"] = "mistyped"
        with self.assertRaises(ImproperlyConfigured):
            flag("DEBUG", True)

    @patch.dict(os.environ, {}, clear=True)
    def test_host_validation(self):
        self.assertEqual(hosts("demo.onrender.com", True),
                         (["demo.onrender.com"], ["https://demo.onrender.com"]))
        for invalid in ("*", ".example.org", "https://example.org"):
            os.environ["ALLOWED_HOSTS"] = invalid
            with self.assertRaises(ImproperlyConfigured):
                hosts("", True)
        os.environ["ALLOWED_HOSTS"] = "example.org"
        os.environ["CSRF_TRUSTED_ORIGINS"] = "http://example.org"
        with self.assertRaises(ImproperlyConfigured):
            hosts("", True)

    @patch.dict(os.environ, {}, clear=True)
    def test_production_never_uses_sqlite(self):
        self.assertEqual(database(Path("."), False, False)["ENGINE"], "django.db.backends.sqlite3")
        for url in ("", "sqlite://:memory:", "postgresql://localhost", "invalid"):
            os.environ["DATABASE_URL"] = url
            with self.assertRaises(ImproperlyConfigured):
                database(Path("."), True, False)

    @patch.dict(os.environ, {}, clear=True)
    def test_pool_and_direct_connections(self):
        pooled = "postgresql://example:placeholder@ep-test-pooler.example.org/app?sslmode=disable"
        os.environ["DATABASE_URL"] = pooled
        runtime = database(Path("."), True, False)
        self.assertEqual(runtime["CONN_MAX_AGE"], 0)
        self.assertTrue(runtime["DISABLE_SERVER_SIDE_CURSORS"])
        self.assertIsNone(runtime["OPTIONS"]["prepare_threshold"])
        self.assertEqual(runtime["OPTIONS"]["sslmode"], "require")
        for bad in ("", pooled, pooled.replace("-pooler", "-other")):
            os.environ["DIRECT_DATABASE_URL"] = bad
            with self.assertRaises(ImproperlyConfigured):
                database(Path("."), True, True)
        os.environ["DIRECT_DATABASE_URL"] = pooled.replace("-pooler", "")
        self.assertEqual(database(Path("."), True, True)["HOST"], "ep-test.example.org")
        self.assertEqual(database(Path("."), True, False)["HOST"], "ep-test-pooler.example.org")


class DeploymentSafeguards(TestCase):
    @override_settings(PRODUCTION=True, ON_RENDER=True)
    def test_hosted_demo_refused(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo", confirm_neon_demo=True)
        self.assertFalse(User.objects.exists())

    @override_settings(DEBUG=True)
    def test_existing_demo_email_is_protected(self):
        user = User.objects.create_user("real", email="DEMO@freelancehub.example")
        call_command("seed_demo")
        self.assertEqual(list(User.objects.all()), [user])

    @override_settings(PROFILE_UPLOADS=False)
    def test_disabled_uploads_do_not_block_profile_updates(self):
        user = User.objects.create_user("owner@example.org", email="owner@example.org")
        provision(user)
        self.client.force_login(user)
        path = "/accounts/settings/"
        data = dict(first_name="Owner", email=user.email, tax="0", currency="PKR")
        self.assertNotContains(self.client.get(path), 'type="file"')
        self.assertContains(self.client.post(path, dict(data, photo=SimpleUploadedFile("photo.jpg", b"test"))),
                            "Photo uploads are unavailable")
        self.assertRedirects(self.client.post(path, data), path)
        self.assertEqual(self.client.get("/accounts/photo/").status_code, 404)
        user.refresh_from_db()
        self.assertEqual(user.first_name, "Owner")
        self.assertFalse(user.profile.photo)

    @override_settings(DEBUG=False, SECURE_SSL_REDIRECT=True, SESSION_COOKIE_SECURE=True,
                       CSRF_COOKIE_SECURE=True, SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"))
    def test_login_behind_proxy(self):
        from uuid import uuid4
        from django.test import Client

        browser = Client(enforce_csrf_checks=True, HTTP_HOST="testserver", HTTP_X_FORWARDED_PROTO="https")
        password = uuid4().hex
        user = User.objects.create_user("demo@example.org", email="demo@example.org", password=password)
        provision(user)
        path = "/accounts/login/"
        self.assertEqual(browser.get(path).status_code, 200)
        self.assertTrue(browser.cookies["csrftoken"]["secure"])
        response = browser.post(path, {"username": user.username, "password": password,
                                      "csrfmiddlewaretoken": browser.cookies["csrftoken"].value},
                                HTTP_ORIGIN="https://testserver")
        self.assertRedirects(response, "/dashboard/")
        self.assertTrue(browser.cookies["sessionid"]["secure"])
