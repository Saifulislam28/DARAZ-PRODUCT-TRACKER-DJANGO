from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import re

DARAZ_SELECTORS = [
    ".notranslate.pdp-price.pdp-price_type_normal.pdp-price_color_orange.pdp-price_size_xl",
    ".pdp-price",
    ".price",
    "span.price",
    '[itemprop="price"]',
]

def clean_price_text(txt: str):
    txt = txt.replace(",", "").replace("₨", "").replace("$", "").replace("Rs.", "")
    txt = txt.replace("\n", "").strip()
    if txt.endswith("."):
        txt = txt[:-1]

    m = re.search(r'[\d]+(?:\.\d+)?', txt)
    if m:
        return float(m.group(0))
    try:
        return float(txt)
    except:
        return None

def scrape_price(url, timeout_ms=120000):
    """
    Playwright-based scraper for Daraz (returns float price or None).
    Uses networkidle + multiple selectors + error handling.
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            try:
                page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")
            except PlaywrightTimeout:

                try:
                    page.goto(url, timeout=timeout_ms, wait_until="networkidle")
                except PlaywrightTimeout:
                    browser.close()
                    print("Scraping error: Page.goto timeout")
                    return None

            try:
                page.wait_for_load_state("networkidle", timeout=60000)
            except PlaywrightTimeout:

                pass

            price_text = None
            for sel in DARAZ_SELECTORS:
                try:
                    el = page.query_selector(sel)
                    if el:
                        price_text = el.inner_text().strip()
                        if price_text:
                            break
                except Exception:
                    continue

            if not price_text:
                try:
                    el = page.query_selector("[class*='pdp-price']")
                    if el:
                        price_text = el.inner_text().strip()
                except:
                    pass

            browser.close()

            if not price_text:
                print("❌ Price not found on page")
                return None

            return clean_price_text(price_text)

    except Exception as e:
        print("Scraping error:", e)
        return None
