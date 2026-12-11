"""Capture dashboard screenshots into docs/assets (needs a running app on :8501).

pip install playwright   # uses the installed Google Chrome
streamlit run app/streamlit_app.py
python scripts/capture_screenshots.py docs/assets
"""

import sys

from playwright.sync_api import sync_playwright

out = sys.argv[1]
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    page.goto("http://localhost:8501", wait_until="networkidle")
    page.wait_for_selector("text=Casual demand is seasonal", timeout=60000)
    page.wait_for_timeout(2500)
    page.screenshot(path=f"{out}/app_overview.png")
    page.get_by_role("tab", name="Stations & map").click()
    page.wait_for_timeout(6000)
    page.mouse.wheel(0, 330)
    page.wait_for_timeout(2500)
    page.screenshot(path=f"{out}/app_map.png")
    page.get_by_role("tab", name="Opportunity & recommendations").click()
    page.wait_for_timeout(3000)
    page.screenshot(path=f"{out}/app_opportunity.png")
    browser.close()
print("ok")
