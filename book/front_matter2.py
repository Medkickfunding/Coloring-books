import os
import html, math, cairosvg
from fontTools.ttLib import TTFont
from front_matter import outlined, deco, page
import build_page as b

W, H = 612, 792
AF = TTFont(os.path.expanduser('~/.fonts/')+'Anton-Regular.ttf')
UPM, CAP = AF['head'].unitsPerEm, AF['OS/2'].sCapHeight
CMAP, HMTX = AF.getBestCmap(), AF['hmtx']
A = 'font-family="Andika"'
TITLE = 'BABY ANIMALS: MY MAGICAL COLORING BOOK'


def adv(text):
    return sum(HMTX[CMAP[ord(c)]][0] for c in text)


def fit(text, x, top, width, ls=0.0):
    """Anton line sized so its width equals `width`; returns (svg, cap height)."""
    n = len(text)
    size = width * UPM / (adv(text) + ls * UPM * (n - 1))
    cap = size * CAP / UPM
    svg = (f'<text x="{x}" y="{top + cap:.1f}" font-family="Anton" font-size="{size:.2f}" '
           f'letter-spacing="{ls * size:.2f}" fill="#000">{html.escape(text)}</text>')
    return svg, cap


# 1. Title page, big stacked type
body, y = '', 64
for text, gap in [('BABY ANIMALS', 16), ('COLORING BOOK', 30)]:
    s, cap = fit(text, 54, y, 504, 0.02)
    body += s
    y += cap + gap
s21, cap21 = fit('21', 54, y, 215)
body += s21
stack = ['CUTE BABY', 'ANIMALS', 'TO COLOR', 'AND LOVE!']
rw = 504 - 215 - 24
while True:
    caps = [CAP * rw / adv(t) for t in stack]
    gap = (cap21 - sum(caps)) / (len(stack) - 1)
    if gap >= 12: break
    rw -= 4
rx, ry = 558 - rw, y
for t in stack:
    s, c = fit(t, rx, ry, rw)
    body += s
    ry += c + gap
y += cap21 + 50
body += (f'<text x="306" y="{y:.0f}" text-anchor="middle" font-family="Anton" font-size="30" '
         f'letter-spacing="3">FOR KIDS AGES 3-5</text>')
for i, f in enumerate(['raw/01_bunny.webp', 'raw/09_panda.webp', 'raw/05_chick.webp']):
    body += b.vectorize(f, box=(54 + i * 172, y + 22, 160, 150))
page(body, 'pages/f1_title.pdf')
print('title cap rows end at', y)

# 2. Copyright page (back of the title page)
body = ''
lines = [('Baby Animals: My Magical Coloring Book', 12, 'bold'),
         ('Copyright © All rights reserved.', 11, 'normal'),
         ('No part of this book may be reproduced without permission.', 11, 'normal')]
for i, (t, sz, wt) in enumerate(lines):
    body += f'<text x="306" y="{640 + i * 22}" text-anchor="middle" {A} font-size="{sz}" font-weight="{wt}">{html.escape(t)}</text>'
page(body, 'pages/f2_copyright.pdf')

# 3. This book belongs to
body = outlined(306, 230, 'This Book', 56, 6) + outlined(306, 300, 'Belongs To:', 56, 6)
body += '<rect x="96" y="380" width="420" height="110" rx="40" fill="#fff" stroke="#000" stroke-width="5"/>'
body += '<line x1="130" y1="455" x2="482" y2="455" stroke="#000" stroke-width="2" stroke-dasharray="8 8"/>'
for (x, yy, s, k) in [(110, 120, 18, 'star'), (500, 130, 16, 'heart'), (80, 560, 16, 'heart'), (530, 560, 20, 'star'),
                      (200, 620, 12, 'star'), (412, 625, 12, 'heart'), (306, 590, 16, 'star'), (140, 680, 12, 'heart'), (470, 690, 14, 'star')]:
    body += deco(x, yy, s, k)
page(body, 'pages/f3_belongs.pdf')


# 4. Introduction
def wavy(x0, x1, y, amp=2.6, wl=11):
    d = f'M{x0},{y}'
    x, up = x0, True
    while x < x1:
        d += f' q{wl / 2},{-amp * 2 if up else amp * 2} {wl},0'
        x += wl
        up = not up
    return f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.6"/>'


body = '<text x="306" y="96" text-anchor="middle" font-family="Fredoka" font-size="44" letter-spacing="1">Introduction</text>'
body += wavy(70, 542, 124)
paras = [['What makes a baby animal so cute?'],
         ['Is it the long, floppy ears on a', 'baby bunny? I think that is very cute.'],
         ['Is it the way a puppy wiggles its', 'whole body when it is happy?', 'I think that is super cute.'],
         ['Or maybe it is the tiny paws, the round', 'tummies and the big, shiny eyes!'],
         ['In this book you will meet 21 baby animals.', 'Each one comes with a true fun fact', 'to read with a grown-up.'],
         ['When you finish a picture, turn the page.', 'The back is blank, so you can try to', 'draw that animal all by yourself!']]
y = 180
for p in paras:
    for ln in p:
        body += f'<text x="306" y="{y}" text-anchor="middle" {A} font-size="19">{html.escape(ln)}</text>'
        y += 26
    y += 20
body += (f'<text x="306" y="{y + 6}" text-anchor="middle" {A} font-size="13" font-style="italic">'
         f'Grown-ups: using markers? Slip a sheet of paper behind the page.</text>')
# running footer like a trade book
body += '<line x1="54" y1="738" x2="558" y2="738" stroke="#000" stroke-width="1.4"/>'
body += f'<text x="54" y="757" font-family="Anton" font-size="13">4</text>'
body += f'<text x="306" y="756" text-anchor="middle" font-family="Anton" font-size="9.5" letter-spacing="0.6">{html.escape(TITLE)}</text>'
page(body, 'pages/f4_intro.pdf')
print('intro text ends at', y)
