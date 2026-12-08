#!/usr/bin/env python3
"""User-side proof for the weekly knowledge review.

Launches a throwaway Studio, finds the review from Story, opens it, enforces a
small reading budget, refreshes it and saves before/after screenshots.
"""
import os
import socket
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)
OUT = os.path.join(PIPE, "docs", "usability", "knowledge-health")


def main():
    import test_ui_tabs as base
    try:
        base.setup()
        playwright = base.get_playwright()
        if not playwright:
            if os.environ.get("LGC_SKIP_BROWSER") == "1":
                print("SKIP knowledge-health experience (browser deliberately skipped)")
                return 0
            print("FAIL knowledge-health experience needs Playwright with Chromium")
            return 1
        sock = socket.socket(); sock.bind(("127.0.0.1", 0)); port = sock.getsockname()[1]; sock.close()
        process = base.start_studio(port)
        os.makedirs(OUT, exist_ok=True)
        try:
            with playwright() as runtime:
                browser = runtime.chromium.launch()
                page = browser.new_page(viewport={"width": 1512, "height": 793})
                page.goto(f"http://127.0.0.1:{port}/?project=jiuweihu4&tab=story", wait_until="domcontentloaded")
                page.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
                summary = page.locator("#preproduction details.taste-health", has_text="knowledge review")
                assert summary.count() == 1, "weekly knowledge review is not findable on Story"
                summary.scroll_into_view_if_needed(); summary.click(); page.wait_for_timeout(200)
                page.screenshot(path=os.path.join(OUT, "01-story-summary.png"))
                button = page.locator("#knowledge-health-open")
                assert button.is_visible(), "review action is not visible after opening the summary"
                button.click(); page.locator("#modal.on #kh-close").wait_for(timeout=5000)
                modal = page.locator("#modal.on #mbox")
                assert "Knowledge knowledge" not in modal.inner_text(), "fallback title repeats the word knowledge"
                words = len(modal.inner_text().split())
                assert words <= 220, f"knowledge review is a text wall: {words} words before opening evidence"
                assert modal.bounding_box()["height"] <= 650, "knowledge review inherits an oversized empty approval window"
                assert modal.locator("#kh-refresh").is_visible(), "manual refresh is missing"
                assert modal.locator("details.review-section").count() == 1, "unused-file evidence is not collapsed"
                page.screenshot(path=os.path.join(OUT, "02-review-modal.png"))
                modal.locator("#kh-refresh").click()
                page.wait_for_function("!document.querySelector('#modal').classList.contains('on')", timeout=5000)
                browser.close()
        finally:
            process.terminate()
        print(f"PASS: Story review found, opened and refreshed; evidence in {OUT}")
        return 0
    finally:
        __import__("shutil").rmtree(base.TMP, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
