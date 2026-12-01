"""Cover set 3: Qwen-Image art + typeset rainbow title, rendered at 300 dpi (2550x3300)."""
import base64, io, html
import cairosvg
from PIL import Image, ImageFilter

W, H = 816, 1056            # design units (96 per inch)
OUT_W, OUT_H = 2550, 3300
RAINBOW = ['#FF4F8B', '#FF8C1A', '#F7B801', '#2BB673', '#2F80ED', '#8E44EC']
DARK = '#3B1F5C'
F = 'font-family="Fredoka"'


def bg(path):
    im = Image.open(path).convert('RGB')
    s = OUT_W / im.width
    im = im.resize((OUT_W, round(im.height * s)), Image.LANCZOS)
    top = (im.height - OUT_H) // 2
    im = im.crop((0, top, OUT_W, top + OUT_H)).filter(ImageFilter.UnsharpMask(2, 60, 2))
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=93)
    return f'<image href="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="none"/>'


from fontTools.ttLib import TTFont
import os
_ft = TTFont(os.path.expanduser('~/.fonts/Fredoka-Bold.ttf'))
_cmap, _hmtx, _upm = _ft.getBestCmap(), _ft['hmtx'], _ft['head'].unitsPerEm


def adv(ch, size):
    g = _cmap.get(ord(ch))
    return _hmtx[g][0] / _upm * size if g else size * 0.3


def rainbow_text(x, y, text, size, start=0):
    track = size * 0.04
    widths = [adv(c, size) + track for c in text]
    total = sum(widths) - track
    cx = x - total / 2
    sw1, sw2 = size * 0.22, size * 0.11
    under, mid, top = '', '', ''
    ci = 0
    for c, w in zip(text, widths):
        if c != ' ':
            col = RAINBOW[(ci + start) % len(RAINBOW)]; ci += 1
            at = f'x="{cx:.1f}" y="{y}" {F} font-size="{size}"'
            e = html.escape(c)
            under += f'<text {at} fill="{DARK}" stroke="{DARK}" stroke-width="{sw1:.1f}" stroke-linejoin="round">{e}</text>'
            mid += f'<text {at} fill="#fff" stroke="#fff" stroke-width="{sw2:.1f}" stroke-linejoin="round">{e}</text>'
            top += f'<text {at} fill="{col}">{e}</text>'
        cx += w
    return under + mid + top


def pill(cx, cy, w, h, text, size, fill='#FFFFFF', color=DARK):
    return (f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{DARK}" stroke-width="4"/>'
            f'<text x="{cx}" y="{cy+size*0.35}" text-anchor="middle" {F} font-size="{size}" fill="{color}">{html.escape(text)}</text>')


def render(body, out_png):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=out_png, output_width=OUT_W, output_height=OUT_H)


# FRONT
body = bg('cover3_front_art.webp')
body += pill(408, 74, 430, 58, 'Ages 3-5  •  21 Pictures', 30)
body += rainbow_text(408, 300, 'Baby', 150)
body += rainbow_text(408, 445, 'Animals', 150, start=3)
body += f'<text x="408" y="560" text-anchor="middle" {F} font-size="44" fill="{DARK}">My First Magical Coloring Book</text>'
body += pill(408, 620, 470, 52, 'A true fun fact on every page!', 27, fill='#FFF3A3')
render(body, 'cover3_front.png')

# BACK
body = bg('cover3_back_art.webp')
body += rainbow_text(408, 165, 'Inside This Book', 92)
body += f'<rect x="118" y="215" width="580" height="330" rx="36" fill="#FFFFFF" fill-opacity="0.93" stroke="{DARK}" stroke-width="4"/>'
items = ['21 cute baby animals to color', 'Thick, bold lines for little hands',
         'A true fun fact on every page', 'Perfect for ages 3 to 5']
for i, t in enumerate(items):
    y = 285 + i * 70
    c = RAINBOW[i % len(RAINBOW)]
    body += (f'<circle cx="172" cy="{y-12}" r="22" fill="{c}" stroke="{DARK}" stroke-width="3"/>'
             f'<path d="M161,{y-12} l8,9 l15,-18" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<text x="212" y="{y}" {F} font-size="33" fill="{DARK}">{html.escape(t)}</text>')
body += pill(408, 600, 520, 56, 'Ages 3-5  •  21 Pictures  •  Fun Facts', 27, fill='#FFF3A3')
body += '<rect x="556" y="882" width="214" height="128" rx="10" fill="#FFFFFF"/>'   # barcode area
render(body, 'cover3_back.png')
print('ok')
