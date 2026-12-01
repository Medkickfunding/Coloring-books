"""Shared paths and helpers for the series toolkit."""
import json, os, sys

SERIES = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../series
REPO = os.path.dirname(SERIES)
BOOKS = os.path.join(REPO, 'books')
for p in (os.path.join(REPO, 'book'), os.path.join(BOOKS, 'covers'), os.path.dirname(os.path.abspath(__file__))):
    if p not in sys.path:
        sys.path.insert(0, p)

PAGE_COST_LIMIT = 110          # KDP flat print price for 24-110 pages (8.5x11, black ink)
SPINE_PER_PAGE = 0.002252      # inches per page, white paper


def load_series():
    with open(os.path.join(SERIES, 'series.json')) as f:
        return json.load(f)


def save_series(data):
    with open(os.path.join(SERIES, 'series.json'), 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def book_dir(key):
    return os.path.join(BOOKS, key)


def load_book(key):
    with open(os.path.join(book_dir(key), 'book.json')) as f:
        return json.load(f)


def load_subjects(key):
    """subjects.py holds S = [(key, name, fact), ...]."""
    ns = {}
    with open(os.path.join(book_dir(key), 'subjects.py')) as f:
        exec(f.read(), ns)
    return [tuple(s[:3]) for s in ns['S']]
