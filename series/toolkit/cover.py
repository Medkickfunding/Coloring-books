"""Front, back and full-wrap cover for a series book.

Front styles (book.json cover.style):
  "scene": full-bleed painted art, title on a navy panel (Things That Go look)
  "flat":  one solid background color, characters cut out from a white-background picture,
           title straight on the color (what most best sellers do, see kids-coloring-cover-design skill)

Back cover: headline, blurb panel, 3 inside pages, feature pills, then the series shelf
(3 other books in the series, plus a QR code once series.json has qr_url), barcode box, copyright.
"""
import html, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from common import SERIES, SPINE_PER_PAGE, load_series
import covers
from covers import W, H, PUR, adv, text, pill, badge, render, bubbly_title, shadow_from, prep_art, page_thumb

NAVY = '#1d2a6b'


def _hex(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _cutout(path, max_w, max_h):
    """Picture on white -> RGBA with the outside white made transparent."""
    import cv2
    im = cv2.imread(path)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    white = (g > 238).astype(np.uint8)
    n, lab = cv2.connectedComponents(white)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    alpha = (~bg).astype(np.uint8) * 255
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    rgba = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA'); rgba.putalpha(Image.fromarray(alpha))
    bb = rgba.getbbox(); rgba = rgba.crop(bb)
    s = min(max_w / rgba.width, max_h / rgba.height)
    return rgba.resize((int(rgba.width * s), int(rgba.height * s)), Image.LANCZOS)


def title_layer(t, top, maxw, maxcap, palette, outline=(29, 42, 107), stretch=1.15):
    """Big glossy title with no box behind it: each letter its own bright color, white ring,
    thick dark outline and a soft shadow. Works on busy backgrounds (skill rule 3)."""
    import cv2
    from scipy import ndimage as ndi
    from covers import CAP, UPM, disk
    ls = 0.03
    size = min(maxw / adv(t, ls), maxcap / (CAP / UPM * stretch))
    cap = size * CAP / UPM * stretch; ty = top + cap
    body = text(t, W / 2, ty, size, '#000', ls=ls,
                extra=f'transform="translate(0 {ty}) scale(1 {stretch}) translate(0 {-ty})"')
    A = np.array(render(body).split()[3]).astype(np.float32) / 255
    Ab = A > 0.5; Fh = ndi.binary_fill_holes(Ab)
    rw, rp = max(12, int(size * 0.075)), max(24, int(size * 0.15))
    white = cv2.dilate(Fh.astype(np.uint8), disk(rw)).astype(bool)
    dark = cv2.dilate(Fh.astype(np.uint8), disk(rp)).astype(bool)
    soft = lambda m, s=1.2: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
    lay = np.zeros((H, W, 4), np.float32)

    def put(ma, rgb):
        a = ma[..., None]; lay[..., :3] = lay[..., :3] * (1 - a) + np.array(rgb, np.float32) * a
        lay[..., 3:] = lay[..., 3:] * (1 - a) + a
    put(soft(dark), outline); put(soft(white), (255, 255, 255))
    # one color per letter, left to right (letters = connected blobs of the filled shape)
    lab, n = ndi.label(cv2.dilate(Fh.astype(np.uint8), disk(3)))
    order = sorted(range(1, n + 1), key=lambda i: np.where(lab == i)[1].min())
    y0, y1 = np.where(Ab.any(1))[0][[0, -1]]
    tt = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    fill = np.zeros((H, W, 3), np.float32)
    for j, i in enumerate(order):
        c = np.array(_hex(palette[j % len(palette)]), np.float32)
        light = c + (255 - c) * 0.45
        m = lab == i
        col = light[None, :] * (1 - tt) + c[None, :] * tt          # H x 3 vertical gloss
        fill[m] = np.broadcast_to(col[:, None, :], (H, W, 3))[m]
    a = A[..., None]; lay[..., :3] = lay[..., :3] * (1 - a) + fill * a; lay[..., 3:] = np.maximum(lay[..., 3:], a)
    hi = Ab & ~np.roll(Ab, int(size * 0.08), axis=0); hi = cv2.erode(hi.astype(np.uint8), disk(5)).astype(bool)
    ha = cv2.GaussianBlur(hi.astype(np.float32), (0, 0), 5) * 0.6 * A
    lay[..., :3] = lay[..., :3] * (1 - ha[..., None]) + 255 * ha[..., None]
    TL = Image.fromarray((lay * np.array([1, 1, 1, 255], np.float32)).clip(0, 255).astype(np.uint8), 'RGBA')
    sh = Image.fromarray((soft(dark, 1) * 255).astype(np.uint8))
    return TL, sh, ty + 0.16 * size * stretch


def _glow(alpha, radius=28, strength=1.0):
    """White halo around a shape (alpha mask, full canvas size)."""
    g = alpha.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(radius))
    g = g.point(lambda v: min(255, int(v * 2.2 * strength)))
    out = Image.new('RGBA', alpha.size, (255, 255, 255, 0)); out.putalpha(g); return out


def _title_block(c):
    if c.get('palette'):
        TL, sh, sub_y = title_layer(c['title'], 290, 2300, c.get('maxcap', 340), c['palette'])
    else:
        TL, sh, sub_y = bubbly_title(c['title'], 300, 2230, c.get('maxcap', 330), tuple(c['c_top']), tuple(c['c_bot']))
    ss = min(120, 1900 / adv(c['subtitle'], 0.01))
    return TL, sh, sub_y, ss


def front(book, out, art_dir):
    c = book['cover']
    TL, sh, sub_y, ss = _title_block(c)
    if c.get('style', 'flat') == 'scene':
        base = prep_art(os.path.join(art_dir, c['art']))
        # no box behind the title (skill rule 2): darken the sky a little at the top instead
        depth = int(sub_y + ss + 200)
        g = np.zeros((H, W), np.float32); g[:depth] = np.linspace(0.38, 0, depth)[:, None]
        tint = Image.new('RGBA', (W, H), _hex(c.get('sky_tint', '#0b3a8a')) + (0,))
        tint.putalpha(Image.fromarray((g * 255).astype(np.uint8))); base.alpha_composite(tint)
        sub = text(c['subtitle'], W / 2, sub_y + ss, ss, '#ffffff', [(NAVY, 0.26 * ss)], 0.01)
    else:
        base = Image.new('RGBA', (W, H), _hex(c['bg']) + (255,))
        # soft lighter circle behind the characters
        glow = render(f'<ellipse cx="{W/2}" cy="2350" rx="1250" ry="900" fill="#ffffff" fill-opacity="0.22"/>')
        base.alpha_composite(glow)
        art = _cutout(os.path.join(art_dir, c['art']), 2300, 3300 - int(sub_y + ss + 120) - 60)
        ax, ay = (W - art.width) // 2, H - art.height - 60
        sa = Image.new('L', (W, H), 0); sa.paste(art.split()[3], (ax, ay))
        base.alpha_composite(shadow_from(sa, 0, 20, 26, 0.35))
        base.alpha_composite(art, (ax, ay))
        sub = text(c['subtitle'], W / 2, sub_y + ss, ss, '#ffffff', [(PUR, 0.22 * ss)], 0.01)
    over = (pill(W / 2, 165, c.get('pillw', 900), 150, c['pill'], 76) + sub
            + pill(445, 3070, 660, 150, 'AGES ' + book['ages'], 84)
            + badge(2230, 2960, 235, c['badge'], 64))
    O = render(over)
    base.alpha_composite(shadow_from(Image.fromarray(np.maximum(np.array(sh), np.array(O.split()[3])))))
    base.alpha_composite(TL); base.alpha_composite(O)
    base.convert('RGB').save(out)


def _qr(url, size):
    import qrcode
    q = qrcode.QRCode(border=1, box_size=10, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    return q.make_image(fill_color='black', back_color='white').convert('RGBA').resize((size, size), Image.NEAREST)


def shelf(bg, this_key, picks=None, top=1990):
    """Series shelf on the back cover: 3 other books fanned out like a hand of cards,
    overlapping, each with a glowing white halo. No box behind them. QR code to the right once
    series.json has qr_url."""
    s = load_series()
    others = [b for b in s['books'] if b['key'] != this_key and os.path.exists(os.path.join(SERIES, b['cover']))]
    if picks:
        others = sorted([b for b in others if b['key'] in picks], key=lambda b: picks.index(b['key'])) or others
    others = others[:3]
    if not others:
        return
    qr = s.get('qr_url', '').strip()
    cx_fan = 900 if qr else 1060         # keep clear of the barcode box (bottom right)
    head_cx = cx_fan
    hs = min(76, 1500 / adv(s.get('shelf_heading', ''), 0.01))
    H1 = render(text(s.get('shelf_heading', 'More books in the series'), head_cx, top, hs, '#ffffff',
                     [(PUR, 0.16 * hs)], 0.02))
    bg.alpha_composite(_glow(H1.split()[3], 22, 0.8)); bg.alpha_composite(H1)
    cw, ch = 470, 608
    n = len(others)
    rots = {1: [0], 2: [-6, 6], 3: [-9, 0, 9]}[n]
    dx = {1: [0], 2: [-260, 260], 3: [-400, 0, 400]}[n]
    dy = {1: [0], 2: [30, 30], 3: [50, 0, 50]}[n]
    order = [0, 2, 1] if n == 3 else list(range(n))     # middle card on top
    cards = {}
    for i, b in enumerate(others):
        im = Image.open(os.path.join(SERIES, b['cover'])).convert('RGBA').resize((cw, ch), Image.LANCZOS)
        card = Image.new('RGBA', (cw + 20, ch + 20), (255, 255, 255, 255)); card.paste(im, (10, 10))
        cards[i] = card.rotate(rots[i], expand=True, resample=Image.BICUBIC)
    for i in order:
        c = cards[i]
        x, y = int(cx_fan + dx[i] - c.width / 2), int(top + 60 + dy[i])
        a = Image.new('L', (W, H), 0); a.paste(c.split()[3], (x, y))
        bg.alpha_composite(_glow(a, 30, 1.0))
        bg.alpha_composite(shadow_from(a, 6, 16, 16, 0.35))
        bg.alpha_composite(c, (x, y))
    if qr:
        q = _qr(qr, 380)
        qx, qy = 2080 - 190, top + 120
        qa = Image.new('L', (W, H), 0); qa.paste(Image.new('L', q.size, 255), (qx, qy))
        bg.alpha_composite(_glow(qa, 26, 1.0)); bg.alpha_composite(q, (qx, qy))
        L = render(text(s.get('qr_label', 'Scan to see every book'), 2080, qy + 450, 46, '#ffffff', [(PUR, 12)], 0))
        bg.alpha_composite(L)


def back(book, page_pdfs, out, art_dir):
    c = book['cover']
    if c.get('style', 'flat') == 'scene' and c.get('back_art'):
        bg = prep_art(os.path.join(art_dir, c['back_art'])).convert('RGB')
        if c.get('back_blur'):
            bg = bg.filter(ImageFilter.GaussianBlur(c['back_blur']))
        bg = Image.blend(bg, Image.new('RGB', (W, H), (255, 255, 255)), c.get('back_fade', 0.10)).convert('RGBA')
    else:
        col = np.array(_hex(c['bg']), float); col = (col * 0.75 + 255 * 0.25).astype(int)
        bg = Image.new('RGBA', (W, H), tuple(col) + (255,))
    hs = min(150, 2200 / adv(c['headline'], 0.01))
    head = text(c['headline'], W / 2, 290, hs, c.get('head_fill', '#FFE066'), [(PUR, 0.2 * hs), ('#ffffff', 0.1 * hs)], 0.01)
    n = len(c['blurb']); bw_ = max(adv(l, 0) for l in c['blurb']) * 56 * 1.08 + 160
    y = 470
    body = (f'<rect x="{W/2 - bw_/2:.0f}" y="{y - 80}" width="{bw_:.0f}" height="{n * 78 + 56}" rx="44" '
            f'fill="{NAVY}" fill-opacity="0.9" stroke="#fff" stroke-width="8"/>')
    for ln in c['blurb']:
        body += (f'<text x="{W/2}" y="{y}" text-anchor="middle" font-family="Andika" font-weight="bold" '
                 f'font-size="56" fill="#fff">{html.escape(ln)}</text>')
        y += 78
    pills = ''.join(pill(cx, 1700, 640, 130, lab, 60, fill=f, dash=d)
                    for cx, lab, f, d in zip((520, 1275, 2030), c['features'],
                                             ('#FFC2DA', '#BDE7FF', '#FFE066'), ('#E05A92', '#3A9BD9', '#E0A800')))
    barcode = '<rect x="1830" y="2825" width="690" height="440" rx="24" fill="#fff"/>'
    copy = (f'<rect x="120" y="3120" width="760" height="78" rx="39" fill="#ffffff"/>'
            f'<text x="500" y="3172" text-anchor="middle" font-family="Andika" font-weight="bold" font-size="38" fill="{PUR}">'
            f'Copyright © All rights reserved.</text>')
    O = render(head + body + pills + barcode + copy)
    bg.alpha_composite(shadow_from(O.split()[3], 6, 14, 14, 0.3)); bg.alpha_composite(O)
    tw = 440
    for i, (p, rot) in enumerate(zip(page_pdfs[:3], (-5, 0, 5))):
        card = page_thumb(p, tw).rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = Image.new('RGBA', card.size, (40, 0, 60, 0))
        sh.putalpha(card.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .35)))
        x = int(W / 2 + (i - 1) * 650 - card.width / 2); yy = 1235 - card.height // 2 + (25 if i != 1 else 0)
        bg.alpha_composite(sh, (x + 12, yy + 20)); bg.alpha_composite(card, (x, yy))
    shelf(bg, book['key'], c.get('shelf'))
    bg.convert('RGB').save(out)


def wrap(back_png, front_png, pages, out_pdf, out_png=None, dpi=300, bleed=0.125):
    spine = pages * SPINE_PER_PAGE
    px = lambda i: int(round(i * dpi))

    def panel(path, outer):
        a = np.asarray(Image.open(path).convert('RGB').resize((px(8.5), px(11)), Image.LANCZOS))
        bl = px(bleed)
        return Image.fromarray(np.pad(a, ((bl, bl), (bl, 0) if outer == 'left' else (0, bl), (0, 0)), mode='reflect'))
    Wp, Hp = px(2 * bleed + 17 + spine), px(2 * bleed + 11)
    cv = Image.new('RGB', (Wp, Hp), 'white')
    b, f = panel(back_png, 'left'), panel(front_png, 'right')
    cv.paste(b, (0, 0)); s0, s1 = b.width, Wp - f.width
    lc, rc = np.asarray(b)[:, -6:].mean(1), np.asarray(f)[:, :6].mean(1)
    for i in range(s1 - s0):
        t = (i + 0.5) / (s1 - s0)
        cv.paste(Image.fromarray(((1 - t) * lc + t * rc).astype(np.uint8)[:, None, :]), (s0 + i, 0))
    cv.paste(f, (s1, 0))
    cv.save(out_pdf, 'PDF', resolution=dpi)
    if out_png:
        cv.resize((Wp // 6, Hp // 6)).save(out_png)
    return 2 * bleed + 17 + spine, 2 * bleed + 11, spine
