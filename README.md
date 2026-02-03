# Product Scraper (Amazon & Walmart)

This project scrapes product details (price, title, description, number of reviews) for a list of SKUs from Amazon and Walmart using Playwright.

Files
- `skus.json`: Input SKUs.
- `scrape.py`: Main runner to execute scraping.
- `scrapers/amazon.py`: Amazon-specific scraping logic.
- `scrapers/walmart.py`: Walmart-specific scraping logic.
- `utils/io.py`: CSV writing and logging helpers.
- `requirements.txt`: Python dependencies.
- `product_data.csv`: Output CSV (created at runtime).
- `errors.log`: Error log (created at runtime).

How to run

1. Create and activate a virtualenv (optional but recommended):

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
playwright install
```

3. Run the scraper:

```bash
python scrape.py
```

The output will be written to `product_data.csv`. Errors will be appended to `errors.log`.

Assumptions

- The provided SKUs are valid identifiers for products on the respective sites.
- We use simple SKU-to-URL mapping:
  - Amazon: `https://www.amazon.com/dp/{SKU}`
  - Walmart: `https://www.walmart.com/ip/{SKU}`
- Anti-bot/CAPTCHA: Basic detection is implemented; full bypass of sophisticated anti-bot systems is out of scope.

Limitations

- Amazon and Walmart actively block scraping; this script may fail if requests trigger anti-bot defenses.
- HTML structure changes on the websites may break selectors.
- No rotating proxies or advanced captchas solving included.
