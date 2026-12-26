"""Export the six article figures from a temporary loopback-only server."""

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
        for width in [1440, 1024, 768, 390, 320]:
            page = browser.new_page(
                viewport={"width": width, "height": 1000}, device_scale_factor=2
            )
            errors = []
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.wait_for_selector("#chart svg")
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.body.scrollWidth<=innerWidth"), width
            assert page.locator("#delivered").inner_text() == "$39.75"
            assert page.locator("#reference").inner_text() == "$85.40"
            assert page.locator(".map a[href]").count() == 3
            page.locator("summary").click()
            assert page.locator("dd").all_inner_texts() == [
                "$0.98",
                "$1.33",
                "$2.85",
                "$11.93",
            ]
            assert not page.evaluate(r"/\$[0-9]+\.\d{3}/.test(document.body.innerText)")
            page.locator("summary").click()
            assert page.locator("main section").count() == 6
            assert page.locator(".quarter").count() == 4
            assert not errors, errors
            if width == 1440:
                with page.expect_download() as download:
                    page.click("#export")
                download.value.save_as("results/match-rate.svg")
                page.add_style_tag(
                    content="details, button {display:none} a {text-decoration:none} .map a span:first-child:after {display:none}"
                )
                for section in page.locator("section").all():
                    section.screenshot(
                        path="figures/" + section.get_attribute("id") + ".png"
                    )
            page.close()
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    capture()
