# Little Artist Coloring Club

Build scripts for the KDP kids coloring book series (8.5 x 11, black and white interior).

- `book/` Baby Animals: page builder (`build_page.py`), interior (`build_all.py`), cover wrap (`make_cover.py`).
- `books/cs/` Color & Say!
- `books/dino/` Dinosaurs
- `books/veh/` Things That Go
- `books/covers/` front and back cover art and cover scripts (`covers.py`, `final_*.py`).

Each book folder has `raw/` (AI line art from Qwen-Image), `fixed/` (hand-corrected pictures that override raw), a list file with names and fun facts, a `build_*.py` for picture pages and a `front_*.py` for the front pages. Built pages and PDFs are not stored here; rerun the scripts to make them.

The Dinosaurs dedication name lives in `books/dino/dedication_name.txt`, which is git-ignored so it stays private.
