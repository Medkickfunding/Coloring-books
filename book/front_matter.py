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

# 1. Title page
body = outlined(306, 150, 'Baby Animals', 64, 7)
body += f'<text x="306" y="200" text-anchor="middle" {A} font-weight="bold" font-size="24">My First Magical Coloring Book</text>'
body += b.vectorize('raw/01_bunny.webp', box=(56, 240, 240, 300)) + b.vectorize('raw/09_panda.webp', box=(316, 240, 240, 300))
body += f'<text x="306" y="640" text-anchor="middle" {A} font-size="18">21 cute baby animals to color, with a fun fact on every page</text>'
for (x, y, s, k) in [(90, 680, 14, 'star'), (160, 700, 10, 'heart'), (452, 700, 10, 'heart'), (522, 680, 14, 'star'), (306, 715, 12, 'star')]:
    body += deco(x, y, s, k)
page(body, 'pages/f1_title.pdf')

# 2. This book belongs to
body = outlined(306, 230, 'This Book', 56, 6) + outlined(306, 300, 'Belongs To:', 56, 6)
body += '<rect x="96" y="380" width="420" height="110" rx="40" fill="#fff" stroke="#000" stroke-width="5"/>'
body += '<line x1="130" y1="455" x2="482" y2="455" stroke="#000" stroke-width="2" stroke-dasharray="8 8"/>'
for (x, y, s, k) in [(110, 120, 18, 'star'), (500, 130, 16, 'heart'), (80, 560, 16, 'heart'), (530, 560, 20, 'star'),
                     (200, 620, 12, 'star'), (412, 625, 12, 'heart'), (306, 590, 16, 'star'), (140, 680, 12, 'heart'), (470, 690, 14, 'star')]:
    body += deco(x, y, s, k)
page(body, 'pages/f2_belongs.pdf')

# 3. Copyright + grown-ups tip
body = outlined(306, 250, 'Hello, Little Artist!', 40, 4.5)
tips = ['Pick a page you love and color it any way you like.',
        'Ask a grown-up to read the fun fact with you.',
        'Using markers? Slip a sheet of paper behind the page.']
for i, t in enumerate(tips):
    body += f'<text x="306" y="{320 + i*34}" text-anchor="middle" {A} font-size="17">{html.escape(t)}</text>'
for (x, y, s, k) in [(150, 470, 14, 'heart'), (306, 480, 18, 'star'), (462, 470, 14, 'heart')]:
    body += deco(x, y, s, k)
body += f'<text x="306" y="700" text-anchor="middle" {A} font-size="10">Copyright © All rights reserved.</text>'
body += f'<text x="306" y="716" text-anchor="middle" {A} font-size="10">No part of this book may be reproduced without permission.</text>'
page(body, 'pages/f3_hello.pdf')
print('front matter done')
