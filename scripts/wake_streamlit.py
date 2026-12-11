"""Keep-alive and health check for the live Streamlit Community Cloud app.

Opens the app in headless Chromium, wakes it up if Streamlit Cloud put it to
sleep, and fails if the expected title does not render or a Streamlit
exception is shown. Run by .github/workflows/keep-alive.yml.
"""

from __future__ import annotations

import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

APP_URL = os.environ.get("STREAMLIT_APP_URL", "https://cyclistic-bike-share-analysis.streamlit.app/")
EXPECTED_TEXT = os.environ.get("STREAMLIT_EXPECTED_TEXT", "Cyclistic bike-share: casual riders vs. annual members")
BOOT_TIMEOUT_SECONDS = int(os.environ.get("STREAMLIT_BOOT_TIMEOUT", "120"))


def _find_and_click_wake_button(page) -> bool:
    """Click Streamlit Cloud's sleep recovery button if it is on the page or in a frame."""
    wake_pattern = re.compile(r"yes,\s*get this app back up|get this app back up", re.I)
    for frame in [page.main_frame, *page.frames]:
        try:
            button = frame.get_by_role("button", name=wake_pattern)
            if button.count() > 0 and button.first.is_visible():
                print("App is asleep. Clicking the wake-up button...")
                button.first.click()
                return True
        except Exception:
            continue
    return False


def _app_state(page) -> tuple[bool, bool]:
    """Return (expected text found, Streamlit exception found) across the page and its frames."""
    has_expected = False
    has_exception = False
    for frame in [page.main_frame, *page.frames]:
        try:
            if frame.get_by_text(EXPECTED_TEXT, exact=False).count() > 0:
                has_expected = True
            if frame.locator("[data-testid='stException']").count() > 0:
                has_exception = True
        except Exception:
            continue
    return has_expected, has_exception


def main() -> int:
    print(f"Checking app at: {APP_URL}")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_context(viewport={"width": 1280, "height": 800}).new_page()
        page.goto(APP_URL, wait_until="domcontentloaded", timeout=60_000)

        woke_up = False
        deadline = time.monotonic() + BOOT_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            ready, has_exception = _app_state(page)
            if has_exception:
                print("ERROR: a Streamlit exception is shown on the live app.")
                browser.close()
                return 1
            if ready:
                # Keep the WebSocket session open briefly so the visit counts as activity.
                time.sleep(8)
                status = "woken up and verified" if woke_up else "awake and verified"
                print(f"OK: '{EXPECTED_TEXT}' {status} at {APP_URL}")
                browser.close()
                return 0
            if not woke_up and _find_and_click_wake_button(page):
                woke_up = True
            time.sleep(3)

        print(f"ERROR: timed out after {BOOT_TIMEOUT_SECONDS}s waiting for '{EXPECTED_TEXT}'.")
        print("Current page title:", page.title())
        browser.close()
        return 1


if __name__ == "__main__":
    sys.exit(main())
