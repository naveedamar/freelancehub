"""Optional browser checks in a temporary Django test database."""
import os
from unittest import skipUnless

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.test import override_settings


@skipUnless(os.getenv("FH_BROWSER") == "1", "Enable with FH_BROWSER=1 and Playwright")
@override_settings(DEBUG=True)
class BrowserWorkflow(StaticLiveServerTestCase):
    def test_responsive_workflow(self):
        from playwright.sync_api import sync_playwright

        call_command("seed_demo")
        self.client.force_login(self.demo_user())
        errors = []
        with sync_playwright() as driver:
            browser = driver.chromium.launch()
            page = browser.new_page()
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.on("response", lambda response: errors.append(
                response.url) if response.status >= 400 else None)
            page.context.add_cookies([{"url": self.live_server_url, "name": "sessionid",
                                       "value": self.client.cookies["sessionid"].value}])
            for width in (1920, 1440, 1366, 1024, 768, 390, 360):
                page.set_viewport_size({"width": width, "height": 900})
                for route in ("/", "/dashboard/", "/clients/", "/projects/", "/projects/board/", "/billing/",
                              "/billing/new/", "/messages/", "/notifications/", "/accounts/settings/"):
                    response = page.goto(self.live_server_url + route)
                    self.assertEqual(response.status, 200)
                    self.assertEqual(page.url, self.live_server_url + route)
                    self.assertTrue(page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth"), (route, width))
                    self.assertTrue(page.evaluate(
                        "Array.from(document.images).every(i=>i.naturalWidth>0)"))
                if width <= 768:
                    page.locator("#menu").click()
                    self.assertTrue(page.locator("#side").is_visible())
            page.locator("#id_dark").check()
            page.get_by_role("button", name="Save settings").click()
            page.wait_for_selector("html.dark")
            page.reload()
            self.assertTrue(page.locator("html.dark").count())
            page.goto(self.live_server_url + "/billing/new/")
            page.locator("#id_items-0-quantity").fill("1.5")
            page.locator("#id_items-0-unit_price").fill("2.01")
            page.locator("#id_tax_rate").fill("10")
            self.assertIn("3.32", page.locator("#totals").inner_text())
            page.locator("#add-line").click()
            self.assertEqual(page.locator(".line").count(), 2)
            page.goto(self.live_server_url + "/billing/?status=Pending")
            page.locator("tbody a").first.click()
            page.get_by_role("button", name="Record payment").click()
            self.assertTrue(page.locator("dialog").is_visible())
            page.get_by_role("button", name="Cancel").click()
            self.assertFalse(page.locator("dialog").is_visible())
            browser.close()
        self.assertEqual(errors, [])

    def demo_user(self):
        from django.contrib.auth.models import User
        return User.objects.get(username="demo@freelancehub.example")
