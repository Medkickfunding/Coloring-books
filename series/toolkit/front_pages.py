"""The 4 front pages, driven by book.json "front":
1 title page (big stacked Anton type + 3 sample pictures), 2 copyright (optional dedication),
3 'This Book Belongs To', 4 Introduction."""
import html, math, os
import cairosvg
from fontTools.ttLib import TTFont
import build_page as b

W, H = 612, 792
F = 'font-family="Fredoka"'
A = 'font-family="Andika"'
AF = TTFont(os.path.expanduser('~/.fonts/Anton-Regular.ttf'))
UPM, CAP = AF['head'].unitsPerEm, AF['OS/2'].sCapHeight
CMAP, HMTX = AF.getBestCmap(), AF['hmtx']


def page(body, out):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="#fff"/>{body}</svg>')
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=out)


def adv(t):
    return sum(HMTX[CMAP[ord(c)]][0] for c in t)


def fit(t, x, top, width, ls=0.0):
    size = width * UPM / (adv(t) + ls * UPM * (len(t) - 1))
    cap = size * CAP / UPM
    return (f'<text x="{x}" y="{top + cap:.1f}" font-family="Anton" font-size="{size:.2f}" '
            f'letter-spacing="{ls * size:.2f}" fill="#000">{html.escape(t)}</text>'), cap


def outlined(x, y, t, size, sw):
    at = f'x="{x}" y="{y}" text-anchor="middle" {F} font-size="{size}" letter-spacing="{size*0.08:.1f}"'
    return (f'<text {at} fill="#000" stroke="#000" stroke-width="{sw}" stroke-linejoin="round">{html.escape(t)}</text>'
            f'<text {at} fill="#fff">{html.escape(t)}</text>')


def deco(x, y, s, kind):
    if kind == 'heart':
        d = (f'M{x},{y+s*0.3} C{x},{y-s*0.2} {x-s},{y-s*0.2} {x-s},{y+s*0.25} C{x-s},{y+s*0.7} {x},{y+s} {x},{y+s*1.1} '
             f'C{x},{y+s} {x+s},{y+s*0.7} {x+s},{y+s*0.25} C{x+s},{y-s*0.2} {x},{y-s*0.2} {x},{y+s*0.3}Z')
    else:
        pts = [f'{x + (s if i % 2 == 0 else s*.45)*math.cos(-math.pi/2 + i*math.pi/5):.1f},'
               f'{y + (s if i % 2 == 0 else s*.45)*math.sin(-math.pi/2 + i*math.pi/5):.1f}' for i in range(10)]
        d = 'M' + ' L'.join(pts) + 'Z'
    return f'<path d="{d}" fill="#fff" stroke="#000" stroke-width="3" stroke-linejoin="round"/>'


def wavy(x0, x1, y, amp=2.6, wl=11):
    d, x, up = f'M{x0},{y}', x0, True
    while x < x1:
        d += f' q{wl / 2},{-amp * 2 if up else amp * 2} {wl},0'; x += wl; up = not up
    return f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.6"/>'


def build(book, prep_dir, pages_dir):
    fr = book['front']
    # 1. Title page
    body, y = '', 64
    for t, gap in [(fr['title_lines'][0], 16), (fr['title_lines'][1], 30)]:
        s, cap = fit(t, 54, y, 504, 0.02); body += s; y += cap + gap
    s, capn = fit(str(book['pictures']), 54, y, 215); body += s
    stack, rw = fr['stack'], 504 - 215 - 24
    while True:
        caps = [CAP * rw / adv(t) for t in stack]
        gap = (capn - sum(caps)) / (len(stack) - 1)
        if gap >= 12: break
        rw -= 4
    ry = y
    for t in stack:
        s, c = fit(t, 558 - rw, ry, rw); body += s; ry += c + gap
    y += capn + 50
    body += (f'<text x="306" y="{y:.0f}" text-anchor="middle" font-family="Anton" font-size="30" '
             f'letter-spacing="3">FOR KIDS AGES {book["ages"]}</text>')
    for i, k in enumerate(fr['title_samples'][:3]):
        body += b.vectorize(os.path.join(prep_dir, k + '.png'), box=(54 + i * 172, y + 22, 160, 150))
    page(body, os.path.join(pages_dir, 'f1_title.pdf'))

    # 2. Copyright page (+ optional dedication, the name comes from dedication_name.txt, git-ignored)
    body = ''
    ded = fr.get('dedication')
    name_file = os.path.join(os.path.dirname(prep_dir), 'dedication_name.txt')
    if ded and os.path.exists(name_file):
        name = open(name_file).read().strip()
        body += f'<text x="306" y="250" text-anchor="middle" {F} font-size="38">{html.escape(book["title"])}</text>'
        body += f'<text x="306" y="300" text-anchor="middle" {F} font-size="26">{html.escape(fr["subtitle_line"])}</text>'
        body += f'<text x="306" y="420" text-anchor="middle" {A} font-size="18">{html.escape(ded.get("line1", "This book is lovingly gifted to"))}</text>'
        body += f'<text x="306" y="462" text-anchor="middle" {F} font-size="27">{html.escape(name)}</text>'
        body += f'<text x="306" y="500" text-anchor="middle" {A} font-size="18">{html.escape(ded.get("line2", "With love, always"))}</text>'
    else:
        body += f'<text x="306" y="360" text-anchor="middle" {F} font-size="40" letter-spacing="1">{html.escape(book["title"])}</text>'
        body += f'<text x="306" y="412" text-anchor="middle" {F} font-size="30" letter-spacing="1">{html.escape(fr["subtitle_line"])}</text>'
    for i, (t, sz, wt) in enumerate([(book['title'] + ' ' + fr['subtitle_line'], 12, 'bold'),
                                     ('Copyright © All rights reserved.', 11, 'normal'),
                                     ('No part of this book may be reproduced without permission.', 11, 'normal')]):
        body += f'<text x="306" y="{640 + i * 22}" text-anchor="middle" {A} font-size="{sz}" font-weight="{wt}">{html.escape(t)}</text>'
    page(body, os.path.join(pages_dir, 'f2_copyright.pdf'))

    # 3. This book belongs to
    body = outlined(306, 230, 'This Book', 56, 6) + outlined(306, 300, 'Belongs To:', 56, 6)
    body += '<rect x="96" y="380" width="420" height="110" rx="40" fill="#fff" stroke="#000" stroke-width="5"/>'
    body += '<line x1="130" y1="455" x2="482" y2="455" stroke="#000" stroke-width="2" stroke-dasharray="8 8"/>'
    for (x, yy, s, k) in [(110, 120, 18, 'star'), (500, 130, 16, 'heart'), (80, 560, 16, 'heart'), (530, 560, 20, 'star'),
                          (200, 620, 12, 'star'), (412, 625, 12, 'heart'), (306, 590, 16, 'star'), (140, 680, 12, 'heart'),
                          (470, 690, 14, 'star')]:
        body += deco(x, yy, s, k)
    page(body, os.path.join(pages_dir, 'f3_belongs.pdf'))

    # 4. Introduction
    body = '<text x="306" y="96" text-anchor="middle" font-family="Fredoka" font-size="44" letter-spacing="1">Introduction</text>'
    body += wavy(70, 542, 124)
    y = 180
    for p in fr['intro']:
        for ln in p:
            body += f'<text x="306" y="{y}" text-anchor="middle" {A} font-size="19">{html.escape(ln)}</text>'; y += 26
        y += 20
    if y > 720:
        raise SystemExit(f'Introduction is too long (ends at y={y}, limit 720). Shorten front.intro in book.json.')
    run = (book['title'] + ' ' + fr['subtitle_line']).upper()
    body += '<line x1="54" y1="738" x2="558" y2="738" stroke="#000" stroke-width="1.4"/>'
    body += '<text x="54" y="757" font-family="Anton" font-size="13">4</text>'
    body += (f'<text x="306" y="756" text-anchor="middle" font-family="Anton" font-size="9.5" '
             f'letter-spacing="0.6">{html.escape(run)}</text>')
    page(body, os.path.join(pages_dir, 'f4_intro.pdf'))
