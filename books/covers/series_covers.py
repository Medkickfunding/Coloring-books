"""Rebuild the Dinosaurs and Things That Go covers with the series toolkit look:
title with no box (multicolor letters, thick outline), back cover = extension of the front scene,
3 other series books fanned out with a white glow.

  python3 books/covers/series_covers.py veh|dino  INTERIOR_PAGES  BOOK_PAGES_DIR  OUT_DIR
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'series', 'toolkit'))
import common  # noqa: sets sys.path
import cover as cv

PALETTE = ['#FF4D4D', '#FF9F1C', '#FFD23F', '#3BCEAC', '#2EA8FF', '#9B5DE5', '#F15BB5']
BOOKS = {
    'veh': dict(key='things-that-go', title='Things That Go', ages='4-7', cover=dict(
        style='scene', art='veh_a.webp', back_art='veh_back.webp', palette=PALETTE,
        title='THINGS THAT GO', subtitle='Trucks, Trains, Planes & More', pill='50 PICTURES', pillw=860,
        badge=['A fun', 'fact on', 'every', 'page!'], headline='Ready, Set, Color!', head_fill='#FF6B5B',
        blurb=['Fire trucks, diggers, trains, planes and more:', '50 vehicles to color, one per page.',
               'Every page has bold lines, big shapes and', 'a true fun fact to read together.',
               'Every picture has a blank back. No bleed-through!'],
        features=['Ages 4-7', '50 Vehicles', 'Fun Facts'], samples=['p01', 'p05', 'p31'],
        shelf=['dinosaurs', 'baby-animals', 'color-and-say'])),
    'dino': dict(key='dinosaurs', title='Dinosaurs', ages='4-7', cover=dict(
        style='scene', art='dino_a.webp', back_art='dino_a.webp', back_blur=30, back_fade=0.25, palette=PALETTE,
        title='DINOSAURS', subtitle='Coloring Book with Fun Facts', pill='50 CUTE DINOS', pillw=900,
        badge=['A fun', 'fact on', 'every', 'page!'], headline='Color, Learn & Roar!', head_fill='#7ED957',
        blurb=['Meet 50 cute dinosaurs, from a tiny T. rex', 'to a spiky stegosaurus!',
               'Every page has bold lines, big shapes and', 'a true fun fact to read together.',
               'Every picture has a blank back. No bleed-through!'],
        features=['Ages 4-7', '50 Dinosaurs', 'Fun Facts'], samples=['p01', 'p02', 'p03'],
        shelf=['things-that-go', 'baby-animals', 'color-and-say'])),
}

if __name__ == '__main__':
    which, pages, pages_dir, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    bk = BOOKS[which]
    os.makedirs(out, exist_ok=True)
    f, b = f'{out}/front.png', f'{out}/back.png'
    cv.front(bk, f, HERE)
    cv.back(bk, [f'{pages_dir}/{p}.pdf' for p in bk['cover']['samples']], b, HERE)
    name = bk['title'].replace(' ', '_')
    print(cv.wrap(b, f, pages, f'{out}/{name}_KDP_Cover_Full_Wrap.pdf', f'{out}/{name}_Cover_Preview.png'))
