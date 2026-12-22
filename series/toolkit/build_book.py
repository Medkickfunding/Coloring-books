"""Build a series book end to end.

  python3 series/toolkit/build_book.py KEY check       # what is missing (pictures, cover art, text)
  python3 series/toolkit/build_book.py KEY prompts     # write prompts.txt for Qwen-Image, one per subject
  python3 series/toolkit/build_book.py KEY pictures [k1 k2 ...]   # picture pages (all, or only these keys)
  python3 series/toolkit/build_book.py KEY front       # 4 front pages
  python3 series/toolkit/build_book.py KEY interior    # assemble interior PDF with blank backs
  python3 series/toolkit/build_book.py KEY cover       # front, back (with series shelf), full wrap
  python3 series/toolkit/build_book.py KEY sheets      # page sheets (10 pages each) for the Checker
  python3 series/toolkit/build_book.py KEY all         # pictures + front + interior (2 versions) + cover + zip + sheets

Outputs go to books/KEY/out/ (git-ignored PDFs). Picture sources: books/KEY/fixed/<k>.png wins over raw/<k>.webp|png.
"""
import os, sys, shutil, subprocess, zipfile
from concurrent.futures import ProcessPoolExecutor
from common import (BOOKS, SERIES, PAGE_COST_LIMIT, book_dir, load_book, load_subjects, load_series, save_series)

STYLE = ('kids coloring book page, {what}, kawaii, bold thick black outlines, big simple shapes, '
         'pure white background, no shading, no gray, no text{extra}')
NEG = 'border, frame, text, letters, shading, gray fill, black background, screentone, extra limbs, extra eyes'


def src_for(d, k):
    for p in (f'{d}/fixed/{k}.png', f'{d}/raw/{k}.webp', f'{d}/raw/{k}.png', f'{d}/raw/{k}.jpg'):
        if os.path.exists(p):
            return p


def _one(args):
    import cv2
    import build_page as b
    from deframe import deframe
    d, i, k, name, fact, frame, label_only = args
    t = f'{d}/prep/{k}.png'
    cv2.imwrite(t, cv2.imread(src_for(d, k)))
    lst = f'{d}/raw/cleaned.txt'  # pictures the factory already cleaned (factory.isolate): skip the frame cutter
    if not (os.path.exists(lst) and k in open(lst).read().split() and 'fixed' not in src_for(d, k)):
        deframe(t, t, frac=0.6, pad=34)
    b.build(t, name, '' if label_only else fact, f'{d}/pages/p{i+1:02d}.pdf', page_no=5 + 2 * i, frame=frame)
    return k


def pictures(key, only=()):
    d, bk, S = book_dir(key), load_book(key), load_subjects(key)
    os.makedirs(f'{d}/prep', exist_ok=True); os.makedirs(f'{d}/pages', exist_ok=True)
    noframe = set(bk.get('noframe', []))
    jobs = [(d, i, k, n, f, k not in noframe, bk.get('label_only', False))
            for i, (k, n, f) in enumerate(S) if (not only or k in only) and src_for(d, k)]
    with ProcessPoolExecutor(8) as ex:
        for k in ex.map(_one, jobs): print(k, end=' ', flush=True)
    print(f'\n{len(jobs)} picture pages built')


def front(key):
    import front_pages
    d = book_dir(key)
    os.makedirs(f'{d}/pages', exist_ok=True)
    front_pages.build(load_book(key), f'{d}/prep', f'{d}/pages')
    print('front pages built')


def slug(bk):
    return bk['title'].replace('&', 'and').replace('!', '').replace(' ', '_')


def interior(key):
    d, bk, S = book_dir(key), load_book(key), load_subjects(key)
    os.makedirs(f'{d}/out', exist_ok=True)
    blank = f'{d}/pages/blank.pdf'
    import cairosvg
    cairosvg.svg2pdf(bytestring=b'<svg xmlns="http://www.w3.org/2000/svg" width="612pt" height="792pt" viewBox="0 0 612 792">'
                     b'<rect width="612" height="792" fill="#fff"/></svg>', write_to=blank)
    parts = [f'{d}/pages/f{i}_{n}.pdf' for i, n in ((1, 'title'), (2, 'copyright'), (3, 'belongs'), (4, 'intro'))]
    for i in range(len(S)):
        parts += [f'{d}/pages/p{i+1:02d}.pdf', blank]
    missing = [p for p in parts if not os.path.exists(p)]
    if missing:
        raise SystemExit(f'{len(missing)} pages missing, e.g. {missing[:3]}. Run pictures and front first.')
    out = f'{d}/out/{slug(bk)}_KDP_Interior_8.5x11.pdf'
    subprocess.run(['qpdf', '--empty', '--pages', *parts, '--', out], check=True)
    n = len(parts)
    print(f'interior: {n} pages -> {out}')
    # second version with no blank pages behind the pictures (ebook, or a thinner print run)
    nob = [p for p in parts if p != blank]
    out2 = f'{d}/out/{slug(bk)}_Interior_No_Blank_Pages_8.5x11.pdf'
    subprocess.run(['qpdf', '--empty', '--pages', *nob, '--', out2], check=True)
    print(f'interior without blank pages: {len(nob)} pages -> {out2}')
    if n > PAGE_COST_LIMIT:
        print(f'WARNING: {n} pages is over {PAGE_COST_LIMIT}; KDP print cost goes up. Use fewer pictures.')
    return out, n


def cover(key, pages=None):
    import cover as cv
    from PIL import Image
    d, bk, S = book_dir(key), load_book(key), load_subjects(key)
    pages = pages or 4 + 2 * len(S)
    idx = {k: i for i, (k, _, _) in enumerate(S)}
    samples = [f'{d}/pages/p{idx[k]+1:02d}.pdf' for k in bk['cover']['sample_pages']]
    os.makedirs(f'{d}/out', exist_ok=True)
    fpng, bpng = f'{d}/out/front.png', f'{d}/out/back.png'
    cv.front(bk, fpng, f'{d}/cover_art')
    cv.back(bk, samples, bpng, f'{d}/cover_art')
    s = slug(bk)
    w, h, spine = cv.wrap(bpng, fpng, pages, f'{d}/out/{s}_KDP_Cover_Full_Wrap.pdf', f'{d}/out/{s}_Cover_Preview.png')
    Image.open(fpng).convert('RGB').save(f'{d}/out/{s}_Front_Cover.jpg', quality=92)
    shutil.copyfile(fpng, f'{d}/out/{s}_Front_Cover.png')
    shutil.copyfile(bpng, f'{d}/out/{s}_Back_Cover.png')
    Image.open(bpng).convert('RGB').save(f'{d}/out/{s}_Back_Cover.jpg', quality=92)
    # matching wrap for the no-blank-pages interior (thinner spine)
    nob_pages = 4 + len(S)
    if nob_pages >= 24:
        cv.wrap(bpng, fpng, nob_pages, f'{d}/out/{s}_KDP_Cover_Full_Wrap_No_Blank_Pages.pdf')
    print(f'cover {w:.4f} x {h:.4f} in, spine {spine:.4f} in ({pages} pages)')
    # keep the series shelf up to date with this book's front cover
    im = Image.open(fpng).convert('RGB'); im = im.resize((700, int(im.height * 700 / im.width)), Image.LANCZOS)
    im.save(f'{SERIES}/shelf/{key}.jpg', quality=90)
    ser = load_series()
    if not any(b['key'] == key for b in ser['books']):
        ser['books'].append({'key': key, 'title': bk['title'], 'ages': bk['ages'], 'cover': f'shelf/{key}.jpg', 'amazon_url': ''})
        save_series(ser)


def listing(key):
    d, bk = book_dir(key), load_book(key)
    L = bk['listing']
    txt = [f"TITLE: {L['title']}", f"SUBTITLE: {L.get('subtitle', '')}", f"SERIES: {load_series()['series']}",
           'TRIM: 8.5 x 11 in, black & white interior, white paper, no bleed, glossy cover',
           f"PAGES: {4 + 2 * len(load_subjects(key))} (4 front pages + {len(load_subjects(key))} pictures, each with a blank back)",
           f"PRICE: {L.get('price', '$9.99')}", f"READING AGE: {bk.get('ages', '').replace('-', ' to ')}", '', 'KEYWORDS:', *L['keywords'], '', 'CATEGORIES:', *L['categories'],
           '', 'DESCRIPTION:', L['description']]
    open(f'{d}/out/Listing_text.txt', 'w').write('\n'.join(txt) + '\n')


def package(key):
    d, bk = book_dir(key), load_book(key)
    s = slug(bk)
    listing(key)
    z = f'{d}/out/{bk["title"]} - FINAL.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in (f'{s}_KDP_Interior_8.5x11.pdf', f'{s}_Interior_No_Blank_Pages_8.5x11.pdf', f'{s}_KDP_Cover_Full_Wrap.pdf',
                  f'{s}_KDP_Cover_Full_Wrap_No_Blank_Pages.pdf', f'{s}_Front_Cover.jpg', f'{s}_Front_Cover.png',
                  f'{s}_Back_Cover.png', f'{s}_Back_Cover.jpg', f'{s}_Cover_Preview.png', 'Listing_text.txt'):
            if os.path.exists(f'{d}/out/{f}'):
                zf.write(f'{d}/out/{f}', f'{s}/{f}')
    print('zip:', z)


def sheets(key):
    """Render every page of the no-blank interior to small images, 10 pages per sheet, for the Checker to look at."""
    from PIL import Image, ImageDraw
    d, bk = book_dir(key), load_book(key)
    pdf = f'{d}/out/{slug(bk)}_Interior_No_Blank_Pages_8.5x11.pdf'
    tmp, out = f'{d}/prep/sheets', f'{d}/out/check'
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); os.makedirs(out, exist_ok=True)
    subprocess.run(['pdftoppm', '-r', '40', '-png', pdf, f'{tmp}/pg'], check=True)
    pages = sorted(os.listdir(tmp))
    for n in range(0, len(pages), 10):
        ims = [Image.open(f'{tmp}/{p}').convert('RGB') for p in pages[n:n + 10]]
        w, h = ims[0].size
        sheet = Image.new('RGB', (5 * w + 60, 2 * (h + 40) + 20), 'white')
        dr = ImageDraw.Draw(sheet)
        for i, im in enumerate(ims):
            x, y = 10 + (i % 5) * (w + 10), 10 + (i // 5) * (h + 40)
            sheet.paste(im, (x, y + 30)); dr.rectangle([x - 1, y + 29, x + w, y + 30 + h], outline='#999')
            dr.text((x, y + 8), f'page {n + i + 1}', fill='black')
        sheet.save(f'{out}/sheet_{n // 10 + 1:02d}.jpg', quality=85)
    print(f'{len(pages)} pages -> {out}/sheet_*.jpg')


def check(key):
    d, bk, S = book_dir(key), load_book(key), load_subjects(key)
    miss = [k for k, _, _ in S if not src_for(d, k)]
    todo = [k for k, n, f in S if 'TODO' in (k + n + f)]
    print(f'{len(S)} subjects, {len(S) - len(miss)} pictures found, {len(miss)} missing')
    if miss: print('missing pictures:', ' '.join(miss))
    if todo: print('subjects still marked TODO:', len(todo))
    c = bk['cover']
    for f in [c.get('art'), c.get('back_art')]:
        if f and not os.path.exists(f'{d}/cover_art/{f}'): print('missing cover art:', f)
    flat = str(bk)
    if 'TODO' in flat: print('book.json still has TODO fields')
    print('pages if built:', 4 + 2 * len(S), '(KDP flat price up to', PAGE_COST_LIMIT, ')')


def prompts(key):
    d, bk, S = book_dir(key), load_book(key), load_subjects(key)
    extra = ', small stars and hearts around' if not bk.get('label_only') else ', one object only, no background'
    with open(f'{d}/prompts.txt', 'w') as f:
        f.write(f'Qwen-Image settings: 1:1 ratio. Negative prompt: {NEG}\n\n')
        for k, n, _ in S:
            what = bk.get('prompt_subject', '{name}').format(name=n)
            f.write(f'{k}: {STYLE.format(what=what, extra=extra)}\n')
    print('wrote', f'{d}/prompts.txt')


if __name__ == '__main__':
    key, step, *rest = sys.argv[1:]
    if not os.path.isdir(book_dir(key)):
        raise SystemExit(f'No book folder books/{key}. Make one with new_book.py first.')
    if step == 'check': check(key)
    elif step == 'prompts': prompts(key)
    elif step == 'pictures': pictures(key, rest)
    elif step == 'front': front(key)
    elif step == 'interior': interior(key)
    elif step == 'cover': cover(key)
    elif step == 'sheets': sheets(key)
    elif step == 'all':
        pictures(key); front(key); _, n = interior(key); cover(key, n); package(key); sheets(key)
    else:
        raise SystemExit(__doc__)
