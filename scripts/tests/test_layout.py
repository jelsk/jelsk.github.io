"""Optional browser tests. Set BROWSER_TESTS=chrome or BROWSER_TESTS=chromium."""
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_layout import inspect_page


@unittest.skipUnless(os.environ.get("BROWSER_TESTS"), "set BROWSER_TESTS to enable Playwright")
class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        channel = "chrome" if os.environ["BROWSER_TESTS"] == "chrome" else None
        cls.browser = driver.chromium.launch(channel=channel)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 390, "height": 820})
        self.addCleanup(self.page.close)

        def serve(route):
            if route.request.url.endswith(".css"):
                route.fulfill(content_type="text/css", body=".d-flex{display:flex}")
            else:
                route.fulfill(content_type="text/html", body="""
                    <!doctype html>
                    <link rel="stylesheet" href="/jekyll-theme-chirpy.css">
                    <link rel="stylesheet" href="/custom.css">
                    <main><h1>Title</h1>
                      <img loading="lazy" alt="Example" width="80" height="40"
                        src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 40'/%3E">
                    </main>""")

        self.page.route("**/*", serve)
        self.page.goto("http://127.0.0.1/")

    def test_decoded_zero_size_image(self):
        self.assertEqual(inspect_page(self.page), [])
        self.page.add_style_tag(content="img{width:0;height:0}")
        self.assertIn("invisible image 0x0", inspect_page(self.page)[0])

    def test_css_and_overflow_reported_separately(self):
        self.page.add_style_tag(content="main{width:2000px}")
        self.assertIn("page overflow", inspect_page(self.page))
        self.page.locator("link").first.evaluate("el => el.remove()")
        self.assertIn("missing required CSS", inspect_page(self.page)[0])
