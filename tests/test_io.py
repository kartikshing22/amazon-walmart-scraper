from pathlib import Path
from utils.io import init_csv, append_row


def test_csv_init_and_append(tmp_path):
    p = tmp_path / 'out.csv'
    init_csv(p)
    assert p.exists()
    append_row(p, {
        'SKU': 'X', 'Source': 'Amazon', 'Title': 'T', 'Description': 'D', 'Price': '$1', 'Number of Reviews and rating': '10 | 4.5'
    })
    text = p.read_text()
    assert 'X' in text
