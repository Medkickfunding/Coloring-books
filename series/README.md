# Series toolkit: making a new Little Artist Coloring Club book

Everything a new book needs lives in one folder, `books/<key>/`, and is driven by two text files:
`book.json` (titles, cover words, colors, listing) and `subjects.py` (the 50 pictures with names and fun facts).

## Steps

1. One-time setup on a new machine: `bash series/setup.sh`
2. Start the book: `python3 series/toolkit/new_book.py ocean "Ocean Animals" --ages 4-7`
   (add `--toddler` for ages 2-4 books: word only under each picture, no fun fact).
3. Fill every TODO in `books/ocean/subjects.py` and `books/ocean/book.json`.
   Check each fun fact with a web search.
4. Write the picture prompts: `python3 series/toolkit/build_book.py ocean prompts` (makes `prompts.txt`).
5. Make the 50 pictures in Qwen-Image and save each as `books/ocean/raw/<key>.webp`.
   Put any hand-fixed version in `books/ocean/fixed/<key>.png`; it wins over raw.
6. Put the cover art in `books/ocean/cover_art/` (name it as in book.json `cover.art`).
7. See what is missing: `python3 series/toolkit/build_book.py ocean check`
8. Build everything: `python3 series/toolkit/build_book.py ocean all`
   Output in `books/ocean/out/`: interior PDF, full-wrap cover PDF, front JPG, preview, listing text and a ready zip.
   You can also run one step at a time: `pictures`, `front`, `interior`, `cover`.

## Rules the toolkit follows

- 4 front pages, then each picture on a right-hand page with a blank back. 50 pictures = 104 pages,
  under KDP's 110-page flat print price ($2.84 at 8.5 x 11, black ink). It warns if you go over.
- Spine width = pages x 0.002252 in, cover has 0.125 in bleed.
- Cover style: `"flat"` (solid color + cut-out characters, the best-seller look) or `"scene"` (full painted art with the title on a navy panel).
  See the kids-coloring-cover-design skill in `skills/`.

## Series shelf and QR code (back cover)

Every back cover shows 3 other books from `series/series.json` under "Collect the whole Little Artist Coloring Club!".
- Pick which 3 with `cover.shelf` in book.json (list of keys); empty means the first 3 others.
- Building a cover also saves its front to `series/shelf/<key>.jpg` and adds the book to series.json.
- QR code: leave `qr_url` empty for now and no QR is printed. When the Amazon series page or author page is ready,
  paste its link into `qr_url` and rebuild the covers; a QR code with "Scan to see every book" appears next to the 3 books.
- Add each book's Amazon link to its `amazon_url` once it is live.

## Private details

A gift dedication name goes in `books/<key>/dedication_name.txt` (git-ignored, never pushed), and `front.dedication` in book.json turns it on.
