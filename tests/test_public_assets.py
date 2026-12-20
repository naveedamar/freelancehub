from io import BytesIO
from urllib.robotparser import RobotFileParser

from django.test import SimpleTestCase
from PIL import Image


class PublicAssetsTests(SimpleTestCase):
    def test_favicon(self):
        home = self.client.get("/")
        self.assertContains(home, 'href="/favicon.ico"')
        self.assertContains(home, "icons/favicon.svg")
        response = self.client.get("/favicon.ico")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/x-icon")
        with Image.open(BytesIO(b"".join(response.streaming_content))) as icon:
            self.assertEqual(icon.format, "ICO")
            self.assertEqual(icon.ico.sizes(), {(16, 16), (32, 32), (48, 48), (64, 64)})

    def test_robots_policy(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain; charset=utf-8")
        policy = RobotFileParser()
        policy.parse(response.content.decode().splitlines())
        for url in ("/", "/static/css/app.css", "/static/icons/favicon.svg", "/favicon.ico"):
            self.assertTrue(policy.can_fetch("ExampleBot", url), url)
        for url in ("/accounts/login/", "/dashboard/", "/clients/1/", "/billing/1/",
                    "/projects/board/", "/messages/", "/notifications/", "/media/", "/health/"):
            self.assertFalse(policy.can_fetch("ExampleBot", url), url)
