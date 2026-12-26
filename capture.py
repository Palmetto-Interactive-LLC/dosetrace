"""Export the six article figures from a temporary loopback-only server."""

import csv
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
        for width in (390, 1440):
            offline = browser.new_page(viewport={"width": width, "height": 1000})
            offline.context.set_offline(True)
            traffic = []
            offline.on(
                "request",
                lambda r, traffic=traffic: (
                    traffic.append(r.url) if r.url.startswith("http") else None
                ),
            )
            offline.goto(Path("DoseTrace.html").resolve().as_uri())
            offline.fill("#search", "00093770456")
            offline.wait_for_selector("#ledger tbody")
            assert "$561.93" in offline.inner_text("#ledger")
            assert "$46.01" in offline.inner_text("#ledger")
            assert offline.evaluate("document.body.scrollWidth<=innerWidth")
            offline.select_option("#ledger select", "size")
            assert "61.35" in offline.inner_text("#ledger")
            offline.select_option("#ledger select", "unit")
            assert "$9.16" in offline.inner_text("#ledger")
            with offline.expect_download() as download:
                offline.click("#csv")
            with download.value.path().open() as f:
                rows = list(csv.DictReader(f))
                assert len(rows) == 4 and rows[1]["ndc11"] == "00093770456"
                assert rows[1]["plan_total_usd"] == "293329.71"
            offline.select_option("#package", "42385095330")
            assert "$19.24" in offline.inner_text("#breakdown")
            offline.fill("#search", "imatinib")
            assert offline.locator("#drug option").count() == 2
            offline.fill("#search", "unmatched test string")
            assert offline.is_hidden("#answer")
            assert not traffic, traffic
            offline.close()
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    capture()
