from playwright.async_api import BrowserContext,Page

WALMART_BASE = 'https://www.walmart.com/ip/{sku}'


async def get_key_item_features(page: Page):
    """
    Extracts bullet points from the 'Key item features' section.
    Returns a list of strings.
    """

    # Locate the section by its header label
    section = page.locator(
        '//section[contains(@class,"expand-collapse-section")][.//div[@aria-label="Key item features"]]'
    )

    await section.wait_for()

    # Find all list items inside this section
    bullets = section.locator("ul li")

    features = []
    count = await bullets.count()

    for i in range(count):
        text = (await bullets.nth(i).inner_text()).strip()
        if text:
            features.append(text)

    return features

async def scrape_walmart(context: BrowserContext, sku: str):
    url = WALMART_BASE.format(sku=sku)
    page = None
    try:
        page = await context.new_page()
        await page.goto(url, timeout=30000)

        # Detect not found
        if await page.query_selector('div.error-page'):
            await page.close()
            return None

        await page.wait_for_selector('h1', timeout=10000)
        
        title = (await page.locator('h1').first.inner_text()).strip()

        # Price
        price = ''
        
        price_el = await page.wait_for_selector('span[itemprop="price"]')
        if price_el:
            price = (await page.locator('span[itemprop="price"]').first.inner_text()).strip()
        else:
            # fallback
            p2 = await page.query_selector('span[class*="price"]')
            if p2:
                price = (await page.evaluate('(e) => e.innerText', p2)).strip()

        # Description
        desc = ''
        features = await get_key_item_features(page)

        for i, f in enumerate(features, 1):
            desc += f"{f}\n"
        desc = desc.strip()

        # Reviews and rating
        reviews = ''
        rev_el = await page.wait_for_selector('a[link-identifier="seeAllReviewsStarRating"]')
        rating_el = await page.query_selector('.f-headline')
        if rev_el:
            reviews = (
                await page.locator('a[link-identifier="seeAllReviewsStarRating"]')
                .first
                .inner_text()
            ).strip()
        if rating_el:
            rating_text = (await page.evaluate('(e) => e.innerText', rating_el)).strip()
            if reviews:
                reviews = f"{reviews} | {rating_text}"
            else:
                reviews = rating_text

        await page.close()

        return {
            'title': title,
            'price': price,
            'description': desc,
            'reviews': reviews,
        }

    except Exception:
        if page:
            try:
                await page.close()
            except Exception:
                pass
        raise
