import os
import io, html, cv2, numpy as np, cairosvg, subprocess
BLEND = 0.45
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as ndi
from fontTools.ttLib import TTFont

W, H = 2550, 3300
PUR = '#4b064d'
F = TTFont(os.path.expanduser('~/.fonts/')+'Fredoka-Bold.ttf'); UPM = F['head'].unitsPerEm
CM = F.getBestCmap(); HM = F['hmtx']; CAP = F['OS/2'].sCapHeight


def adv(t, ls=0):
    return sum(HM[CM[ord(c)]][0] for c in t) / UPM + ls * (len(t) - 1)


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{body}</svg>'


def render(body):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg(body).encode()))).convert('RGBA')


def text(t, cx, y, size, fill, strokes=(), ls=0.02, extra='', anchor='middle', weight=''):
    a = (f'x="{cx}" y="{y}" text-anchor="{anchor}" font-family="Fredoka" font-size="{size}" '
         f'letter-spacing="{ls*size:.1f}" {extra}')
    out = ''
    for col, w in strokes:
        out += f'<text {a} fill="{col}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round">{html.escape(t)}</text>'
    return out + f'<text {a} fill="{fill}">{html.escape(t)}</text>'


def pill(cx, cy, w, h, label, size, fill='#FFE066', dash='#E0A800', ink=PUR):
    x, y, r = cx - w / 2, cy - h / 2, h / 2
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{ink}" stroke-width="9"/>'
    s += (f'<rect x="{x+16}" y="{y+16}" width="{w-32}" height="{h-32}" rx="{r-16}" fill="none" '
          f'stroke="{dash}" stroke-width="5" stroke-dasharray="16 12"/>')
    return s + text(label, cx, cy + size * CAP / UPM / 2, size, ink, ls=0.04)


def badge(cx, cy, r, lines, size, fill='#1FB5B0'):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff"/><circle cx="{cx}" cy="{cy}" r="{r-14}" fill="{fill}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r-32}" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="14 10"/>'
    lh = size * 1.08; y0 = cy - lh * (len(lines) - 1) / 2 + size * 0.35
    for i, ln in enumerate(lines):
        s += text(ln, cx, y0 + i * lh, size, '#fff', ls=0.02)
    return s


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def bubbly_title(t, top, maxw, maxcap, c_top, c_bot, outline=(75, 6, 77), stretch=1.15):
    ls = 0.03
    size = min(maxw / adv(t, ls), maxcap / (CAP / UPM * stretch))
    cap = size * CAP / UPM * stretch; ty = top + cap
    body = text(t, W / 2, ty, size, '#000', ls=ls,
                extra=f'transform="translate(0 {ty}) scale(1 {stretch}) translate(0 {-ty})"')
    A = np.array(render(body).split()[3]).astype(np.float32) / 255
    Ab = A > 0.5; Fh = ndi.binary_fill_holes(Ab); cnt = Fh & ~Ab
    rw, rp = max(10, int(size * 0.065)), max(18, int(size * 0.115))
    white = cv2.dilate(Fh.astype(np.uint8), disk(rw)).astype(bool)
    purp = cv2.dilate(Fh.astype(np.uint8), disk(rp)).astype(bool)
    soft = lambda m, s=1.2: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
    lay = np.zeros((H, W, 4), np.float32)

    def put(ma, rgb):
        a = ma[..., None]; lay[..., :3] = lay[..., :3] * (1 - a) + np.array(rgb, np.float32) * a
        lay[..., 3:] = lay[..., 3:] * (1 - a) + a
    if CLEAR_COUNTERS:
        hole = cnt & ~cv2.dilate(Ab.astype(np.uint8), disk(rp)).astype(bool)
        ring = cnt & ~cv2.dilate(Ab.astype(np.uint8), disk(rw)).astype(bool)
        purp = purp & ~cnt; white = white & ~ring
        put(soft(purp), outline); put(soft(white), (255, 255, 255))
    else:
        put(soft(purp), outline); put(soft(white & ~cnt), (255, 255, 255)); put(soft(cnt), (255, 255, 255))
    y0, y1 = np.where(Ab.any(1))[0][[0, -1]]
    tt = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    grad = np.array(c_top, np.float32) * (1 - tt) + np.array(c_bot, np.float32) * tt
    a = A[..., None]; lay[..., :3] = lay[..., :3] * (1 - a) + grad * a; lay[..., 3:] = np.maximum(lay[..., 3:], a)
    hi = Ab & ~np.roll(Ab, int(size * 0.08), axis=0); hi = cv2.erode(hi.astype(np.uint8), disk(5)).astype(bool)
    ha = cv2.GaussianBlur(hi.astype(np.float32), (0, 0), 5) * 0.7 * A
    lay[..., :3] = lay[..., :3] * (1 - ha[..., None]) + 255 * ha[..., None]
    TL = Image.fromarray((lay * np.array([1, 1, 1, 255], np.float32)).clip(0, 255).astype(np.uint8), 'RGBA')
    sh = Image.fromarray((soft(purp, 1) * 255).astype(np.uint8))
    return TL, sh, ty + 0.13 * size * stretch


SHIFT = {}
CLEAR_COUNTERS = False
DARK_BLURB = False
def prep_art(path):
    im = Image.open(path).convert('RGB')
    im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    d = SHIFT.get(path, 0)
    if d:
        canvas = Image.new('RGB', (W, im.height + d)); canvas.paste(im.crop((0, 0, W, 1)).resize((W, d)), (0, 0)); canvas.paste(im, (0, d)); im = canvas
    im = im.crop((0, 0, W, H)).filter(ImageFilter.UnsharpMask(3, 80, 2))
    return im.convert('RGBA')


def shadow_from(alpha, dx=10, dy=22, blur=18, op=0.45):
    sh = Image.new('RGBA', (W, H), (60, 0, 70, 0))
    sh.putalpha(alpha.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op)))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.alpha_composite(sh, (dx, dy)); return out


def front(art, spec, out):
    base = prep_art(art)
    TL, sh, sub_y = bubbly_title(spec['title'], 300, 2330, spec.get('maxcap', 330), spec['c_top'], spec['c_bot'])
    ss = min(132, 2050 / adv(spec['subtitle'], 0.01))
    over = (pill(W / 2, 165, spec.get('pillw', 1000), 150, spec['pill'], 76)
            + text(spec['subtitle'], W / 2, sub_y + ss, ss, PUR, [('#ffffff', 0.17 * ss)], 0.01)
            + pill(445, 3070, 660, 150, spec['ages'], 84)
            + badge(2230, 2960, 235, spec['badge'], 64))
    O = render(over)
    base.alpha_composite(shadow_from(Image.fromarray(np.maximum(np.array(sh), np.array(O.split()[3])))))
    base.alpha_composite(TL); base.alpha_composite(O)
    base.convert('RGB').save(out)


def page_thumb(pdf, w):
    subprocess.run(['pdftoppm', '-r', '110', '-png', '-singlefile', pdf, '/tmp/thumb'], check=True)
    im = Image.open('/tmp/thumb.png').convert('RGB'); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    card = Image.new('RGBA', (w + 24, im.height + 24), (255, 255, 255, 255)); card.paste(im, (12, 12))
    ImageDraw.Draw(card).rectangle((0, 0, card.width - 1, card.height - 1), outline=(200, 200, 210), width=3)
    return card


def back(art, spec, pages, out):
    bg = prep_art(art).convert('RGB').filter(ImageFilter.GaussianBlur(38))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (255, 255, 255)), BLEND).convert('RGBA')
    hs = min(150, 2200 / adv(spec['headline'], 0.01))
    head = text(spec['headline'], W / 2, 330, hs, spec['head_fill'], [(PUR, 0.2 * hs), ('#ffffff', 0.1 * hs)], 0.01)
    body = ''
    y = 520
    if DARK_BLURB:
        n = len(spec['blurb']); bw_ = max(adv(l, 0) for l in spec['blurb']) * 58 * 1.08 + 140
        body += (f'<rect x="{W/2 - bw_/2:.0f}" y="{y - 78}" width="{bw_:.0f}" height="{n * 80 + 56}" rx="44" '
                 f'fill="{PUR}" fill-opacity="0.9" stroke="#fff" stroke-width="8"/>')
    for ln in spec['blurb']:
        a = f'x="{W/2}" y="{y}" text-anchor="middle" font-family="Andika" font-weight="bold" font-size="58"'
        if DARK_BLURB:
            body += f'<text {a} fill="#fff">{html.escape(ln)}</text>'
        else:
            body += (f'<text {a} fill="#fff" stroke="#fff" stroke-width="14" stroke-linejoin="round">{html.escape(ln)}</text>'
                     f'<text {a} fill="{PUR}">{html.escape(ln)}</text>')
        y += 80
    pills = ''.join(pill(cx, 2700, 640, 140, lab, 64, fill=f, dash=d)
                    for cx, lab, f, d in zip((520, 1275, 2030), spec['features'],
                                             ('#FFC2DA', '#BDE7FF', '#FFE066'), ('#E05A92', '#3A9BD9', '#E0A800')))
    barcode = '<rect x="1830" y="2825" width="690" height="440" rx="24" fill="#fff"/>'
    copy = (f'<rect x="120" y="3120" width="760" height="78" rx="39" fill="#ffffff"/>'
            f'<text x="500" y="3172" text-anchor="middle" font-family="Andika" font-weight="bold" font-size="38" fill="{PUR}">'
            f'Copyright © All rights reserved.</text>')
    O = render(head + body + pills + barcode)
    bg.alpha_composite(shadow_from(O.split()[3], 6, 14, 14, 0.3)); bg.alpha_composite(O)
    bg.alpha_composite(render(copy))
    tw = 640
    for i, (p, rot) in enumerate(zip(pages, (-5, 0, 5))):
        c = page_thumb(p, tw).rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = Image.new('RGBA', c.size, (40, 0, 60, 0)); sh.putalpha(c.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .35)))
        x = int(W / 2 + (i - 1) * 780 - c.width / 2); yy = 1530 - c.height // 2 + (40 if i != 1 else 0)
        bg.alpha_composite(sh, (x + 12, yy + 20)); bg.alpha_composite(c, (x, yy))
    bg.convert('RGB').save(out)
