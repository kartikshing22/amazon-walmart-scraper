import re
from playwright.async_api import Page, BrowserContext

AMAZON_BASE = 'https://www.amazon.com/dp/{sku}'

async def get_product_description(page: Page):
    """
    Extracts bullet-point product description from the
    #feature-bullets section.
    Returns a list of strings.
    """

    # Wait for section to load
    descriptions = []
    try:
        await page.wait_for_selector("#feature-bullets")

        bullets = page.locator("#feature-bullets li span.a-list-item")

        count = await bullets.count()
        

        for i in range(count):
            text = (await bullets.nth(i).inner_text()).strip()
            if text:
                descriptions.append(text)
    except Exception as e:
        print(f"Error extracting description bullets: {e}")
        
    return descriptions

async def scrape_amazon(context: BrowserContext, sku: str):
    url = AMAZON_BASE.format(sku=sku)
    try:
        page: Page = await context.new_page()
        await page.goto(url, timeout=30000)
        

        # Basic anti-bot detection: check for captcha
        if await page.query_selector('form[action*="/errors/validateCaptcha"]'):
            await page.close()
            return None

        # Wait for title
        await page.wait_for_selector('#productTitle', timeout=10000)

        title = (await page.locator('#productTitle').first.inner_text()).strip()

        # Price may be in different selectors
        price = ''
        price_selectors = ['#priceblock_ourprice', '#priceblock_dealprice', '#price_inside_buybox','.a-price-whole']
        for sel in price_selectors:
            el = await page.query_selector(sel)
            if el:
                price = (await page.evaluate('(e) => e.innerText', el)).strip()
                break
        

        # Description: try productDescription or feature bullets
        desc = ''
        desc_list = await get_product_description(page)
        if desc_list:
            desc = '\n'.join(desc_list)
        
        # Reviews and rating
        reviews = ''
        await page.wait_for_selector('span[data-hook="total-review-count"]')

        # total_reviews = (await page.locator('span[data-hook="total-review-count"]').first.inner_text()).strip()
        review_el = await page.query_selector('#acrCustomerReviewText')
        rating_el = await page.query_selector('i[data-hook="average-star-rating"] span')
        if review_el:
            reviews = (await page.evaluate('(e) => e.innerText', review_el)).strip()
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
        try:
            await page.close()
        except Exception:
            pass
        raise
