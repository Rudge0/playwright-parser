from asgiref.sync import sync_to_async
from playwright.async_api import Page
from playwright_parser_app.models import Product, ProductPhoto, ProductCharacteristic

def parse_price(text: str):
    clean = (
        text.replace("₴", "")
            .replace("грн", "")
            .replace("ГРН", "")
            .replace(" ", "")
            .strip()
    )
    try:
        return float(clean)
    except:
        return None


async def scrape_product(page: Page):

    # waiting for opening page
    await page.wait_for_selector("//h1[@class='desktop-only-title']")

    # Product name
    name_el = page.locator("//h1[@class='main-title']")
    full_name = (await name_el.inner_text()).strip()

    # Color + memory
    color = None
    memory = None
    parts = full_name.split()

    for p in parts:
        if "gb" in p.lower():
            memory = p.upper()
        if p.lower() in ["black", "white", "blue", "gold", "titanium", "green"]:
            color = p.capitalize()

    # Regular price
    price_regular_el = page.locator(
        "//div[@class='br-pr-price main-price-block']//div[@class='price-wrapper']//span[not(@class='red-price')]"
    )
    price_regular = parse_price(await price_regular_el.inner_text())

    # Discount price
    discount_el = page.locator("//span[@class='red-price']")
    if await discount_el.count() > 0:
        price_discount = parse_price(await discount_el.inner_text())
    else:
        price_discount = None

    # Product code
    code_el = page.locator("//span[@class='br-pr-code-val']")
    if await code_el.count() > 0:
        product_code = (await code_el.inner_text()).strip()
    else:
        product_code = None

    # Amount of reviews
    reviews_el = page.locator("//a[@class='scroll-to-element']//span")
    if await reviews_el.count() > 0:
        reviews_raw = (await reviews_el.inner_text()).strip()
        reviews_count = int(
            reviews_raw.replace("Відгуки (", "").replace(")", "").strip()
        )
    else:
        reviews_count = 0

    # Open all characteristics
    chr_button = page.locator("//div[@class='br-pr-tblock br-pr-chr-wrap']//button")
    if await chr_button.count() > 0:
        await chr_button.click()

    # Characteristics
    characteristics = {}

    items = page.locator("(//div//div//div[@class='br-pr-chr-item']//div//span)")
    total = await items.count()

    for i in range(0, total, 2):
        name = (await items.nth(i).inner_text()).strip()
        value = (await items.nth(i + 1).inner_text()).strip().replace(",  ", ", ")
        characteristics[name] = value

    # Extract required fields
    screen_diagonal = characteristics.get("Діагональ екрану")
    screen_resolution = characteristics.get("Роздільна здатність екрану")
    manufacturer = characteristics.get("Виробник")

    # Photos
    photo_urls = []

    slides = page.locator("//div[contains(@class,'slick-slide')]//img[contains(@class,'br-main-img')]")
    slide_count = await slides.count()

    for i in range(slide_count):
        src = await slides.nth(i).get_attribute("src")

        if not src:
            continue

        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/"):
            src = "https://brain.com.ua" + src

        if src not in photo_urls:
            photo_urls.append(src)


    # Saving product
    product = await sync_to_async(Product.objects.create)(
        name=full_name,
        color=color,
        memory=memory,
        brand=manufacturer,
        price_regular=price_regular,
        price_discount=price_discount,
        product_code=product_code,
        reviews_count=reviews_count,
        screen_diagonal=screen_diagonal,
        screen_resolution=screen_resolution,
    )

    # Saving characteristics
    for n, v in characteristics.items():
        await sync_to_async(ProductCharacteristic.objects.create)(
            product=product,
            name=n,
            value=v
        )

    # Saving photos
    for src in photo_urls:
        await sync_to_async(ProductPhoto.objects.create)(
            product=product,
            url=src
        )

    print(f"Created product: {full_name}")
    return product
