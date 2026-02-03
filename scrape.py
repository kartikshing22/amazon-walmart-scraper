import asyncio
import json
import csv
import logging
from pathlib import Path

from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

from scrapers.amazon import scrape_amazon
from scrapers.walmart import scrape_walmart
from utils.io import append_row, init_csv, log_error

INPUT = Path(__file__).parent / 'skus.json'
OUTPUT = Path(__file__).parent / 'product_data.csv'
ERRORS = Path(__file__).parent / 'errors.log'

logging.basicConfig(filename=str(ERRORS), level=logging.INFO)


async def process_sku(playwright, sku_entry, semaphore):
    source = sku_entry.get('Type')
    sku = sku_entry.get('SKU')

    async with semaphore:
        try:
            if source.lower() == 'amazon':
                data = await scrape_amazon(playwright, sku)
            elif source.lower() == 'walmart':
                data = await scrape_walmart(playwright, sku)
            else:
                raise ValueError(f'Unknown source: {source}')

            if data is None:
                log_error(f'{source} {sku} - not found or blocked')
                return

            row = {
                'SKU': sku,
                'Source': source,
                'Title': data.get('title', ''),
                'Description': data.get('description', ''),
                'Price': data.get('price', ''),
                'Number of Reviews and rating': data.get('reviews', ''),
            }
            append_row(OUTPUT, row)

        except Exception as e:
            log_error(f'Error processing {source} {sku}: {e}')


async def main():
    init_csv(OUTPUT)

    with open(INPUT) as f:
        payload = json.load(f)

    skus = payload.get('skus', [])
    if not skus:
        print('No SKUs found in skus.json')
        return

    semaphore = asyncio.Semaphore(3)  # limit concurrency

    async with async_playwright() as p:
        # use chromium by default
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()

        tasks = [process_sku(context, s, semaphore) for s in skus]
        
        # run tasks with limited concurrency
        await asyncio.gather(*tasks)
        print(tasks)

        await browser.close()


if __name__ == '__main__':
    asyncio.run(main())
