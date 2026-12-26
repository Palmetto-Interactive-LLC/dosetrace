"""Export the seven article figures from a temporary loopback-only server."""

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
            page.wait_for_selector("#network svg circle")
            assert page.locator("main section a").count() == 0
            assert page.locator("#order-count").inner_text() == "328 of 1,423"
            assert page.locator("#state-count").inner_text() == "2,152"
            assert page.locator("#states-count").inner_text() == "32"
            assert page.locator("#overview img").evaluate("img => !!img.naturalWidth")
            graph = page.locator("#network svg").text_content()
            for value in ("Teva", "Laurus", "$0.72", "$9.24", "$0.78", "$5.94"):
                assert value in graph
            page.locator("summary").click()
            assert page.locator("dd").all_inner_texts() == [
                "$0.98",
                "$1.33",
                "$2.85",
                "$11.93",
            ]
            assert not page.evaluate(r"/\$[0-9]+\.\d{3}/.test(document.body.innerText)")
            page.locator("summary").click()
            assert page.locator("main section").count() == 7
            assert page.locator(".quarter").count() == 4
            assert not errors, errors
            if width == 1440:
                with page.expect_download() as download:
                    page.click("#export")
                download.value.save_as("results/match-rate.svg")
                page.add_style_tag(content="details, button {display:none}")
                for section in page.locator("section").all():
                    section.screenshot(
                        path="figures/" + section.get_attribute("id") + ".png"
                    )
            page.close()
        for width in (320, 390, 1440):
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
            assert "December 25, 2026" in offline.inner_text(".frozen")
            offline.click("#search")
            offline.wait_for_selector(".result")
            assert offline.is_hidden("#answer")
            assert offline.locator(".result").count() == 3
            assert offline.locator("#drug").count() == 0
            offline.fill("#search", "00093-7704-56")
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
            assert offline.is_hidden("#switch-size")
            offline.select_option("#package", "42385095330")
            assert "$19.24" in offline.inner_text("#breakdown")
            offline.fill("#search", "imatinib")
            assert offline.locator(".result").count() == 2
            offline.locator(".result").filter(has_text="400 mg").click()
            assert "$39.75" in offline.inner_text("#breakdown")
            offline.fill("#search", "amlodipine")
            offline.locator(".result").filter(
                has_text="amlodipine 5 mg Oral Tablet"
            ).first.click()
            assert "$10.46" in offline.inner_text("#breakdown")
            offline.click("#switch-size")
            assert "90 tablets" in offline.inner_text("#order-size")
            assert "$10.87" in offline.inner_text("#breakdown")
            with offline.expect_download() as download:
                offline.click("#csv")
            with download.value.path().open() as f:
                record = next(csv.DictReader(f))
                assert (record["sample_quantity"], record["delivered"]) == (
                    "90",
                    "10.87",
                )
            offline.click("#switch-size")
            assert "30 tablets" in offline.inner_text("#order-size")
            offline.fill("#search", "galantamine 16mg")
            assert offline.locator(".result").count() == 1
            offline.press("#search", "ArrowDown")
            offline.keyboard.press("Enter")
            assert offline.input_value("#package") == "47335083683"
            assert "16 mg" in offline.inner_text("#matches")
            assert "$25.40" in offline.inner_text("#breakdown")
            assert offline.locator("#compare dd").all_inner_texts() == [
                "$0.85",
                "$1.00",
                "$1.34",
            ]
            assert offline.is_hidden("#state-label")
            assert offline.evaluate("document.body.scrollWidth<=innerWidth")
            offline.fill("#search", "tablet")
            offline.click("#suggestions .more")
            assert offline.locator(".result").count() == 12
            offline.fill("#search", "unmatched test string")
            assert offline.is_hidden("#answer")
            offline.press("#search", "Escape")
            assert offline.is_hidden("#lookup")
            assert not traffic, traffic
            offline.close()
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    capture()
