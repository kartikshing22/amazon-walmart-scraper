import csv
from pathlib import Path
import logging


def init_csv(path: Path):
    headers = ['SKU', 'Source', 'Title', 'Description', 'Price', 'Number of Reviews and rating']
    if not path.exists():
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()


def append_row(path: Path, row: dict):
    headers = ['SKU', 'Source', 'Title', 'Description', 'Price', 'Number of Reviews and rating']
    with path.open('a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writerow(row)


def log_error(msg: str):
    logging.getLogger().error(msg)
    # also append to errors.log explicitly
    with open('errors.log', 'a', encoding='utf-8') as f:
        f.write(msg + '\n')
