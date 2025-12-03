import django
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "playwright_parser.settings")
django.setup()

import asyncio
from playwright.async_api import async_playwright
from playwright_parser_app.playwrignt_parser import scrape_product


async def main():
    print("Launch Playwright…")

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=False)
        page = await browser.new_page()

        # Open browser
        await page.goto("https://brain.com.ua")

        # Waiting
        await page.wait_for_selector("//div[@class='header-bottom-in']//input[@class='quick-search-input']")

        # Searching
        await page.locator(
            "//div[@class='header-bottom-in']//input[@class='quick-search-input']"
        ).fill("Apple iPhone 15 128GB Black")

        # Clicking bottom to search
        await page.wait_for_selector("//div[@class='qsr-header']//input[@type='submit']")
        await page.locator(
            "//div[@class='qsr-header']//input[@type='submit']"
        ).click()

        # Choosing first product
        await page.wait_for_selector("(//div[contains(@class,'product-wrapper')]//a)[1]", timeout=15000)
        await page.locator("(//div[contains(@class,'product-wrapper')]//a)[1]").click()

        # Launching scraper
        await scrape_product(page)

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
