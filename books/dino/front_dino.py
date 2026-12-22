import os
# The dedication name is kept out of the public repo. Put it in dedication_name.txt (git-ignored).
GIFT_NAME = open(os.path.join(os.path.dirname(__file__), 'dedication_name.txt')).read().strip() if os.path.exists(os.path.join(os.path.dirname(__file__), 'dedication_name.txt')) else ''
import html, math, cairosvg
from fontTools.ttLib import TTFont
import sys; sys.path.insert(0,'/home/claude/book')
import html, cairosvg
import build_page as b
W, H = 612, 792
F = 'font-family="Fredoka"'
A = 'font-family="Andika"'

def outlined(x, y, text, size, sw):
    at = f'x="{x}" y="{y}" text-anchor="middle" {F} font-size="{size}" letter-spacing="{size*0.08:.1f}"'
    return (f'<text {at} fill="#000" stroke="#000" stroke-width="{sw}" stroke-linejoin="round">{html.escape(text)}</text>'
            f'<text {at} fill="#fff">{html.escape(text)}</text>')

def deco(x, y, s, kind):
    if kind == 'heart':
        d = f'M{x},{y+s*0.3} C{x},{y-s*0.2} {x-s},{y-s*0.2} {x-s},{y+s*0.25} C{x-s},{y+s*0.7} {x},{y+s} {x},{y+s*1.1} C{x},{y+s} {x+s},{y+s*0.7} {x+s},{y+s*0.25} C{x+s},{y-s*0.2} {x},{y-s*0.2} {x},{y+s*0.3}Z'
    else:  # star
        import math
        pts = []
        for i in range(10):
            r = s if i % 2 == 0 else s * 0.45
            a = -math.pi / 2 + i * math.pi / 5
            pts.append(f'{x + r*math.cos(a):.1f},{y + r*math.sin(a):.1f}')
        d = 'M' + ' L'.join(pts) + 'Z'
    return f'<path d="{d}" fill="#fff" stroke="#000" stroke-width="3" stroke-linejoin="round"/>'

def page(svg_body, out):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#fff"/>{svg_body}</svg>'
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=out)


import build_page as b

W, H = 612, 792
AF = TTFont(os.path.expanduser('~/.fonts/')+'Anton-Regular.ttf')
UPM, CAP = AF['head'].unitsPerEm, AF['OS/2'].sCapHeight
CMAP, HMTX = AF.getBestCmap(), AF['hmtx']
A = 'font-family="Andika"'
TITLE = 'DINOSAURS COLORING BOOK WITH FUN FACTS'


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
for text, gap in [('DINOSAURS', 16), ('COLORING BOOK', 30)]:
    s, cap = fit(text, 54, y, 504, 0.02)
    body += s
    y += cap + gap
s21, cap21 = fit('50', 54, y, 215)
body += s21
stack = ['CUTE DINOS', 'TO COLOR', 'WITH A FUN', 'FACT EACH!']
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
         f'letter-spacing="3">FOR KIDS AGES 4-7</text>')
for i, f in enumerate(['prep/trex.png', 'prep/triceratops.png', 'prep/stegosaurus.png']):
    body += b.vectorize(f, box=(54 + i * 172, y + 22, 160, 150))
page(body, 'pages/f1_title.pdf')
print('title cap rows end at', y)

def wavy0(x0, x1, y, amp=2.6, wl=11):
    d = f'M{x0},{y}'
    x, up = x0, True
    while x < x1:
        d += f' q{wl / 2},{-amp * 2 if up else amp * 2} {wl},0'
        x += wl
        up = not up
    return f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.6"/>'


# 2. Dedication + copyright page (back of the title page)
body = ''
body += f'<text x="306" y="230" text-anchor="middle" font-family="Fredoka" font-size="40" letter-spacing="1">Dinosaurs Coloring Book</text>'
body += f'<text x="306" y="282" text-anchor="middle" font-family="Fredoka" font-size="40" letter-spacing="1">with Fun Facts</text>'
body += wavy0(150, 462, 318)
HEART = ('<path transform="translate(306,372) scale(1.3)" d="M0,8 C-14,-4 -10,-16 0,-9 C10,-16 14,-4 0,8 Z" '
         'fill="none" stroke="#000" stroke-width="2.2" stroke-linejoin="round"/>')
body += HEART
body += f'<text x="306" y="420" text-anchor="middle" {A} font-size="18">This book is lovingly gifted to</text>'
if GIFT_NAME:
    body += f'<text x="306" y="462" text-anchor="middle" font-family="Fredoka" font-size="27" letter-spacing="1">{html.escape(GIFT_NAME)}</text>'
else:
    # No private name file: leave a line for whoever gives the book to write a name on.
    body += '<line x1="186" y1="466" x2="426" y2="466" stroke="#000" stroke-width="1.6"/>'
body += f'<text x="306" y="498" text-anchor="middle" {A} font-size="16">With love, always.</text>'
lines = [('Dinosaurs Coloring Book with Fun Facts', 11, 'bold'),
         ('Copyright © All rights reserved.', 10, 'normal'),
         ('No part of this book may be reproduced without permission.', 10, 'normal')]
for i, (t, sz, wt) in enumerate(lines):
    body += f'<text x="306" y="{690 + i * 18}" text-anchor="middle" {A} font-size="{sz}" font-weight="{wt}">{html.escape(t)}</text>'
page(body, 'pages/f2_copyright.pdf')

# 3. This book belongs to: two dinos holding the name banner, bodies fading out
body = outlined(306, 128, 'This Book', 56, 6) + outlined(306, 198, 'Belongs To:', 56, 6)
IX, IY, IW = 40, 236, 532
sc = IW / 1024
body += b.vectorize('prep/belongs_dino_sq.png', box=(IX, IY, IW, 567 * sc), frame=False)
body += ('<defs><linearGradient id="fb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>'
         '<linearGradient id="fl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="1"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         '<linearGradient id="fr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient></defs>')
by = IY + 470 * sc
body += f'<rect x="0" y="{by:.1f}" width="612" height="{IY + 567*sc - by + 2:.1f}" fill="url(#fb)"/>'
body += f'<rect x="{IX-2}" y="{IY}" width="46" height="{567*sc+2:.1f}" fill="url(#fl)"/>'
body += f'<rect x="{IX+IW-44}" y="{IY}" width="46" height="{567*sc+2:.1f}" fill="url(#fr)"/>'
ly = IY + 425 * sc
body += f'<line x1="{IX + 215*sc:.1f}" y1="{ly:.1f}" x2="{IX + 780*sc:.1f}" y2="{ly:.1f}" stroke="#000" stroke-width="2" stroke-dasharray="8 8"/>'
for (x, yy, s_, k) in [(110, 610, 16, 'heart'), (500, 615, 18, 'star'), (200, 680, 12, 'star'), (412, 685, 12, 'heart'), (306, 650, 16, 'star')]:
    body += deco(x, yy, s_, k)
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
paras = [['Dinosaurs lived millions of years ago.', 'Some were as small as a chicken!'],
         ['Every page has a fun fact.', 'Read it together before you color.'],
         ['Ask a question:', 'What color do you think this dino was?'],
         ['Nobody knows for sure,', 'so any color is the right color!'],
         ['Using markers? Every picture has a blank back,', 'so colors that bleed through will not spoil the next one.'],
         ['When a page is done, say the', 'dinosaur name out loud. ROAR!'],
         ['Our dinos are drawn cute and simple for little hands.', 'Real dinosaurs looked a bit different!']]
y = 170
for p in paras:
    for ln in p:
        body += f'<text x="306" y="{y}" text-anchor="middle" {A} font-size="19">{html.escape(ln)}</text>'
        y += 26
    y += 20
# running footer like a trade book
body += '<line x1="54" y1="738" x2="558" y2="738" stroke="#000" stroke-width="1.4"/>'
body += f'<text x="54" y="757" font-family="Anton" font-size="13">4</text>'
body += f'<text x="306" y="756" text-anchor="middle" font-family="Anton" font-size="9.5" letter-spacing="0.6">{html.escape(TITLE)}</text>'
page(body, 'pages/f4_intro.pdf')
print('intro text ends at', y)
