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
TITLE = 'THINGS THAT GO COLORING BOOK WITH FUN FACTS'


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
for text, gap in [('THINGS THAT GO', 16), ('COLORING BOOK', 30)]:
    s, cap = fit(text, 54, y, 504, 0.02)
    body += s
    y += cap + gap
s21, cap21 = fit('50', 54, y, 215)
body += s21
stack = ['TRUCKS, TRAINS', 'PLANES, BOATS', 'AND MORE WITH', 'A FUN FACT!']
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
for i, f in enumerate(['prep/firetruck.png', 'prep/train.png', 'prep/airplane.png']):
    body += b.vectorize(f, box=(54 + i * 172, y + 22, 160, 150))
page(body, 'pages/f1_title.pdf')
print('title cap rows end at', y)

# 2. Copyright page (back of the title page)
body = ''
lines = [('Things That Go Coloring Book with Fun Facts', 12, 'bold'),
         ('Copyright © All rights reserved.', 11, 'normal'),
         ('No part of this book may be reproduced without permission.', 11, 'normal')]
for i, (t, sz, wt) in enumerate(lines):
    body += f'<text x="306" y="{640 + i * 22}" text-anchor="middle" {A} font-size="{sz}" font-weight="{wt}">{html.escape(t)}</text>'
body += '<text x="306" y="360" text-anchor="middle" font-family="Fredoka" font-size="40" letter-spacing="1">Things That Go</text>'
body += '<text x="306" y="412" text-anchor="middle" font-family="Fredoka" font-size="30" letter-spacing="1">Coloring Book with Fun Facts</text>'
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
paras = [['Beep beep! Choo choo! Vroom!', 'This book is full of things that go.'],
         ['Every page has a fun fact.', 'Read it together before you color.'],
         ['Ask a question:', 'Does it go on roads, rails, water or sky?'],
         ['Make the sounds together', 'while you color. Honk honk!'],
         ['Using markers? Every picture has a blank back,', 'so colors that bleed through will not spoil the next one.'],
         ['When a page is done, ask:', 'Where would you like to go in it?']]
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
