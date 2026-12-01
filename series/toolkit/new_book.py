"""Start a new book in the series.

  python3 series/toolkit/new_book.py KEY "Title" --ages 4-7 [--toddler]

Creates books/KEY/ with book.json (all text and cover settings), subjects.py (50 rows to fill),
raw/ (AI pictures go here, named <subject key>.webp), fixed/ (hand-fixed pictures), cover_art/.
Fill every TODO, then run build_book.py KEY check.
"""
import argparse, json, os
from common import book_dir

p = argparse.ArgumentParser()
p.add_argument('key'); p.add_argument('title'); p.add_argument('--ages', default='4-7')
p.add_argument('--toddler', action='store_true', help='ages 2-4 style: word only under the picture, no fun fact')
p.add_argument('--pictures', type=int, default=50)
a = p.parse_args()

d = book_dir(a.key)
if os.path.exists(d):
    raise SystemExit(f'books/{a.key} already exists')
for sub in ('raw', 'fixed', 'cover_art'):
    os.makedirs(f'{d}/{sub}')

T = a.title
book = {
    "key": a.key, "title": T, "ages": a.ages, "pictures": a.pictures, "label_only": a.toddler,
    "prompt_subject": "a cute {name}",
    "noframe": [],
    "front": {
        "title_lines": [T.upper(), "COLORING BOOK"],
        "subtitle_line": "Coloring Book" if a.toddler else "Coloring Book with Fun Facts",
        "stack": ["TODO LINE 1", "TODO LINE 2", "AND MORE WITH", "A FUN FACT!"],
        "title_samples": ["TODO_key1", "TODO_key2", "TODO_key3"],
        "dedication": None,
        "intro": [["TODO opening line, fun sound or greeting", "TODO what this book is full of."],
                  ["Every page has a fun fact.", "Read it together before you color."],
                  ["TODO a question to ask:", "TODO"],
                  ["Using markers? Every picture has a blank back,", "so colors that bleed through will not spoil the next one."],
                  ["When a page is done, ask:", "TODO a closing question?"]]
    },
    "cover": {
        "style": "flat",
        "bg": "#1FA7E0",
        "art": "front_art.png",
        "back_art": None,
        "title": T.upper(), "subtitle": "TODO 4 to 7 words",
        "pill": f"{a.pictures} PICTURES", "pillw": 860,
        "badge": ["A fun", "fact on", "every", "page!"],
        "c_top": [255, 236, 140], "c_bot": [255, 150, 40],
        "headline": "TODO short headline!", "head_fill": "#FFE066",
        "blurb": ["TODO line 1", "TODO line 2", "Every page has bold lines, big shapes and",
                  "a true fun fact to read together.", "Every picture has a blank back. No bleed-through!"],
        "features": [f"Ages {a.ages}", f"{a.pictures} Pictures", "Fun Facts"],
        "sample_pages": ["TODO_key1", "TODO_key2", "TODO_key3"],
        "shelf": []
    },
    "listing": {
        "title": f"{T} Coloring Book for Kids Ages {a.ages}: {a.pictures} TODO with Fun Facts, Big Simple Pages with Blank Backs",
        "subtitle": "", "price": "$9.99",
        "keywords": ["TODO"] * 7,
        "categories": ["TODO"] * 3,
        "description": "TODO"
    },
    "amazon_url": ""
}
if a.toddler:
    book['front']['stack'] = ['TODO LINE 1', 'TODO LINE 2', 'BIG AND SIMPLE', 'FIRST WORDS!']
    book['cover']['badge'] = ['Big and', 'simple', 'pictures!']
    book['cover']['features'] = [f"Ages {a.ages}", f"{a.pictures} Pictures", "First Words"]
json.dump(book, open(f'{d}/book.json', 'w'), indent=2, ensure_ascii=False)
rows = ',\n'.join(f" ('TODO{i+1}', 'TODO name', 'TODO one true fun fact, checked with a search.')" for i in range(a.pictures))
open(f'{d}/subjects.py', 'w').write(f'# (key, name shown on the page, fun fact)\nS = [\n{rows},\n]\n')
print(f'Created books/{a.key}. Next: fill subjects.py and book.json, then\n'
      f'  python3 series/toolkit/build_book.py {a.key} prompts\n'
      f'  (make the pictures, save them as books/{a.key}/raw/<key>.webp)\n'
      f'  python3 series/toolkit/build_book.py {a.key} check\n'
      f'  python3 series/toolkit/build_book.py {a.key} all')
