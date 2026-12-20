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
        from playwright.sync_api import expect, sync_playwright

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
            page.set_viewport_size({"width": 320, "height": 720})
            page.goto(self.live_server_url)
            root = page.locator("html")
            toggle = page.get_by_role("button", name="Dark mode")
            expect(root).to_have_attribute("data-theme", "dark")
            expect(root).to_have_css("background-color", "rgb(11, 17, 32)")
            toggle.press("Space")
            expect(root).to_have_attribute("data-theme", "light")
            page.reload()
            expect(toggle).to_have_attribute("aria-pressed", "false")
            expect(root).to_have_css("background-color", "rgb(248, 250, 252)")
            menu = page.locator("#public-toggle")
            menu.press("Enter")
            page.locator("#public-nav").get_by_role("link", name="Features").press("Enter")
            page.wait_for_function("document.activeElement.id === 'features'")
            self.assertEqual(menu.get_attribute("aria-expanded"), "false")
            expect(page.locator("#public-nav [aria-current]")).to_have_text("Features")

            page.goto(self.live_server_url + "/accounts/signup/")
            names = [page.get_by_label("First name"), page.get_by_label("Last name")]
            self.assertLess(names[0].bounding_box()["y"], names[1].bounding_box()["y"])
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            page.set_viewport_size({"width": 1024, "height": 900})
            self.assertEqual(names[0].bounding_box()["y"], names[1].bounding_box()["y"])
            eye = page.locator('[aria-controls="id_password1"]')
            for password_type, pressed in (("text", "true"), ("password", "false")):
                eye.press("Space")
                self.assertEqual(page.locator("#id_password1").get_attribute("type"), password_type)
                self.assertEqual(eye.get_attribute("aria-pressed"), pressed)

            page.context.add_cookies([{"url": self.live_server_url, "name": "sessionid",
                                       "value": self.client.cookies["sessionid"].value}])
            for width in (1920, 1440, 1366, 1024, 768, 390, 360):
                page.set_viewport_size({"width": width, "height": 900})
                for route in ("/", "/dashboard/", "/clients/", "/projects/", "/projects/board/", "/billing/",
                              "/billing/new/", "/messages/", "/notifications/", "/accounts/settings/"):
                    response = page.goto(self.live_server_url + route)
                    self.assertEqual(response.status, 200)
                    self.assertEqual(page.url, self.live_server_url + route)
                    expect(root).to_have_attribute("data-theme", "dark")
                    self.assertTrue(page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth"), (route, width))
                    self.assertTrue(page.evaluate(
                        "Array.from(document.images).every(i=>i.naturalWidth>0)"))
                if width <= 768:
                    page.locator("#menu").click()
                    self.assertTrue(page.locator("#side").is_visible())
            page.emulate_media(color_scheme="light")
            page.get_by_label("Appearance").select_option("system")
            page.get_by_role("button", name="Save settings").click()
            expect(root).to_have_attribute("data-account-theme", "system")
            expect(root).to_have_attribute("data-theme", "light")
            page.reload()
            expect(root).to_have_attribute("data-theme", "light")
            page.emulate_media(color_scheme="dark")
            expect(root).to_have_attribute("data-theme", "dark")
            toggle.press("Space")
            expect(root).to_have_attribute("data-theme", "light")
            page.reload()
            expect(root).to_have_attribute("data-account-theme", "light")
            page.goto(self.live_server_url + "/billing/new/")
            page.locator("#id_issue").fill("2028-03-04")
            page.locator("#id_due").fill("2028-03-15")
            expect(page.locator("#id_issue")).to_have_value("2028-03-04")
            expect(page.locator("#recipient")).to_contain_text("04/03/2028 · 15/03/2028")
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
            toggle.press("Space")
            expect(root).to_have_attribute("data-theme", "dark")
            page.emulate_media(media="print")
            expect(root).to_have_css("background-color", "rgb(255, 255, 255)")
            expect(page.locator(".invoice")).to_have_css("background-color", "rgb(255, 255, 255)")
            browser.close()
        self.assertEqual(errors, [])

    def demo_user(self):
        from django.contrib.auth.models import User
        return User.objects.get(username="demo@freelancehub.example")
