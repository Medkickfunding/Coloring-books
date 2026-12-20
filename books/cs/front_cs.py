import os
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
TITLE = 'COLOR & SAY! 50 FIRST WORDS TO COLOR'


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
for text, gap in [('COLOR & SAY!', 16), ('FIRST WORDS', 30)]:
    s, cap = fit(text, 54, y, 504, 0.02)
    body += s
    y += cap + gap
s21, cap21 = fit('50', 54, y, 215)
body += s21
stack = ['BIG PICTURES', 'TO COLOR', 'AND NAME', 'OUT LOUD!']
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
         f'letter-spacing="3">FOR TODDLERS AGES 2-5</text>')
for i, f in enumerate(['prep/duck.png', 'prep/bus.png', 'prep/apple.png']):
    body += b.vectorize(f, box=(54 + i * 172, y + 22, 160, 150))
page(body, 'pages/f1_title.pdf')
print('title cap rows end at', y)

# 2. Copyright page (back of the title page)
body = ''
lines = [('Color & Say! 50 First Words to Color', 12, 'bold'),
         ('Copyright © All rights reserved.', 11, 'normal'),
         ('No part of this book may be reproduced without permission.', 11, 'normal')]
for i, (t, sz, wt) in enumerate(lines):
    body += f'<text x="306" y="{640 + i * 22}" text-anchor="middle" {A} font-size="{sz}" font-weight="{wt}">{html.escape(t)}</text>'
page(body, 'pages/f2_copyright.pdf')

# 3. This book belongs to: two toddlers holding the name banner
import numpy as _np, cv2 as _cv2
body = outlined(306, 120, 'This Book', 50, 6) + outlined(306, 180, 'Belongs To:', 50, 6)
_g = _cv2.imread('prep/belongs.png', 0); _bw = _g < 150; _ys, _xs = _np.nonzero(_bw)
_x0, _x1, _y0, _y1 = _xs.min(), _xs.max(), _ys.min(), _ys.max()
BX, BY, BW, BH = 56, 215, 500, 500
_k = min(BW / (_x1 - _x0), BH / (_y1 - _y0))
_ox = BX + (BW - (_x1 - _x0) * _k) / 2 - _x0 * _k; _oy = BY + (BH - (_y1 - _y0) * _k) / 2 - _y0 * _k
body += b.vectorize('prep/belongs.png', box=(BX, BY, BW, BH), frame=False)
# banner inside is image x 43..978, y 63..345 -> dashed name line near its bottom
lx0, lx1 = _ox + 110 * _k, _ox + 910 * _k; ly = _oy + 290 * _k
body += f'<line x1="{lx0:.1f}" y1="{ly:.1f}" x2="{lx1:.1f}" y2="{ly:.1f}" stroke="#000" stroke-width="2" stroke-dasharray="8 8"/>'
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
paras = [['Little ones learn new words by hearing them,', 'saying them and touching them.'],
         ['Point to the picture and say the word together.', 'Duck! Bus! Apple!'],
         ['Then ask a question:', 'What color should the duck be?'],
         ['Let your child color any way they like.', 'Big scribbles count too!'],
         ['Using markers? Slip a sheet of paper', 'behind the page to keep the next one clean.'],
         ['When a page is done, hold it up', 'and say the word one more time!']]
y = 180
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
