"""Rebuild the two older books (Dinosaurs, Things That Go) into the same files the factory makes,
so they go through the same Checker, Drive folder, approval and KDP upload as new books.

  python3 factory/legacy.py dinosaurs
  python3 factory/legacy.py things-that-go

Needs the series toolkit setup (series/setup.sh), qpdf, pdftoppm, and /home/claude/book pointing at this repo's book/ folder
(the old scripts import from there). The GitHub workflow sets all of that up.
"""
import os, shutil, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'series', 'toolkit'))

OLD = {
    'dinosaurs': {'dir': 'books/dino', 'build': 'build_dino.py', 'front': 'front_dino.py', 'title': 'Dinosaurs',
                  'listing': 'listings/Dinosaurs.txt', 'cover_front': 'books/covers/dino_final_front.png',
                  'cover_back': 'books/covers/dino_final_back.png'},
    'things-that-go': {'dir': 'books/veh', 'build': 'build_veh.py', 'front': 'front_veh.py', 'title': 'Things That Go',
                       'listing': 'listings/Things_That_Go.txt', 'cover_front': 'books/covers/veh2_front.png',
                       'cover_back': 'books/covers/veh2_back.png'},
}


def run(key):
    o = OLD[key]
    src = os.path.join(REPO, o['dir'])
    out = os.path.join(REPO, 'books', key, 'out')
    os.makedirs(out, exist_ok=True)
    subprocess.run([sys.executable, o['build']], cwd=src, check=True)
    subprocess.run([sys.executable, o['front']], cwd=src, check=True)
    pg = os.path.join(src, 'pages')
    import cairosvg
    blank = os.path.join(pg, 'blank.pdf')
    cairosvg.svg2pdf(bytestring=b'<svg xmlns="http://www.w3.org/2000/svg" width="612pt" height="792pt" viewBox="0 0 612 792">'
                     b'<rect width="612" height="792" fill="#fff"/></svg>', write_to=blank)
    front = [os.path.join(pg, f) for f in ('f1_title.pdf', 'f2_copyright.pdf', 'f3_belongs.pdf', 'f4_intro.pdf')]
    pics = sorted(f for f in os.listdir(pg) if f.startswith('p') and f[1:3].isdigit() and f.endswith('.pdf'))
    pics = [os.path.join(pg, f) for f in pics]
    s = o['title'].replace(' ', '_')
    with_blank = front + [x for p in pics for x in (p, blank)]
    subprocess.run(['qpdf', '--empty', '--pages', *with_blank, '--', f'{out}/{s}_KDP_Interior_8.5x11.pdf'], check=True)
    subprocess.run(['qpdf', '--empty', '--pages', *front, *pics, '--', f'{out}/{s}_Interior_No_Blank_Pages_8.5x11.pdf'], check=True)
    import cover as cv
    from PIL import Image
    fpng, bpng = os.path.join(REPO, o['cover_front']), os.path.join(REPO, o['cover_back'])
    cv.wrap(bpng, fpng, len(with_blank), f'{out}/{s}_KDP_Cover_Full_Wrap.pdf', f'{out}/{s}_Cover_Preview.png')
    cv.wrap(bpng, fpng, len(front) + len(pics), f'{out}/{s}_KDP_Cover_Full_Wrap_No_Blank_Pages.pdf')
    shutil.copyfile(fpng, f'{out}/{s}_Front_Cover.png')
    shutil.copyfile(bpng, f'{out}/{s}_Back_Cover.png')
    Image.open(fpng).convert('RGB').save(f'{out}/{s}_Front_Cover.jpg', quality=92)
    shutil.copyfile(os.path.join(REPO, o['listing']), f'{out}/Listing_text.txt')
    print(f'{key}: {len(with_blank)} pages with blank backs, {len(front) + len(pics)} without -> {out}')
    # page sheets for the Checker
    import build_book as bb
    bb.book_dir = lambda k: os.path.join(REPO, 'books', key)
    bb.load_book = lambda k: {'title': o['title']}
    bb.sheets(key)


if __name__ == '__main__':
    for k in sys.argv[1:] or list(OLD):
        run(k)
