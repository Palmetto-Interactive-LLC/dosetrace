"""Export the five article figures from a temporary loopback-only server."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


def capture():
    Path("figures").mkdir(exist_ok=True)
    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="web")
        ) as server,
        sync_playwright() as p,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        browser = p.chromium.launch(channel="chrome")
        for width in [1440, 390]:
            page = browser.new_page(
                viewport={"width": width, "height": 1000}, device_scale_factor=2
            )
            errors = []
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.wait_for_selector("#chart svg")
            assert page.evaluate("document.body.scrollWidth<=innerWidth")
            assert not errors, errors
            if width == 1440:
                with page.expect_download() as download:
                    page.click("#export")
                download.value.save_as("results/match-rate.svg")
                for section in page.locator("section").all():
                    section.screenshot(
                        path="figures/" + section.get_attribute("id") + ".png"
                    )
            page.close()
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    capture()
