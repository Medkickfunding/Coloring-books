import html
import numpy as np
from PIL import Image, ImageFilter
import covers
from covers import (W, H, PUR, CAP, UPM, adv, text, pill, badge, render, bubbly_title,
                    shadow_from, prep_art, page_thumb)

src = open('run_covers.py').read(); exec(src[:src.index('arts = ')])
spec = dict(books['veh'])
P = '/home/claude/books/veh/pages/'
NAVY = '#1d2a6b'


def front2(art, spec, out):
    base = prep_art(art)
    TL, sh, sub_y = bubbly_title(spec['title'], 300, 2230, spec.get('maxcap', 330), spec['c_top'], spec['c_bot'])
    ss = min(120, 1900 / adv(spec['subtitle'], 0.01))
    al = np.array(TL.split()[3]); ys = np.where(al.max(1) > 40)[0]; xs = np.where(al.max(0) > 40)[0]
    top, bot = ys[0] - 50, sub_y + ss + 60
    x0, x1 = xs[0] - 60, xs[-1] + 60
    panel = (f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="{bot - top}" rx="70" '
             f'fill="{NAVY}" fill-opacity="0.88" stroke="#fff" stroke-width="12"/>')
    P_ = render(panel)
    base.alpha_composite(shadow_from(P_.split()[3], 0, 24, 30, 0.45))
    base.alpha_composite(P_)
    over = (pill(W / 2, 165, spec.get('pillw', 1000), 150, spec['pill'], 76)
            + text(spec['subtitle'], W / 2, sub_y + ss, ss, '#FFE066', [], 0.01)
            + pill(445, 3070, 660, 150, spec['ages'], 84)
            + badge(2230, 2960, 235, spec['badge'], 64))
    O = render(over)
    base.alpha_composite(TL); base.alpha_composite(O)
    base.convert('RGB').save(out)


def back2(art, spec, pages, out):
    bg = prep_art(art).convert('RGB')
    bg = Image.blend(bg, Image.new('RGB', (W, H), (255, 255, 255)), 0.10).convert('RGBA')
    hs = min(150, 2200 / adv(spec['headline'], 0.01))
    head = text(spec['headline'], W / 2, 300, hs, spec['head_fill'], [(PUR, 0.2 * hs), ('#ffffff', 0.1 * hs)], 0.01)
    n = len(spec['blurb']); bw_ = max(adv(l, 0) for l in spec['blurb']) * 58 * 1.08 + 160
    y = 500
    body = (f'<rect x="{W/2 - bw_/2:.0f}" y="{y - 82}" width="{bw_:.0f}" height="{n * 80 + 60}" rx="44" '
            f'fill="{NAVY}" fill-opacity="0.88" stroke="#fff" stroke-width="8"/>')
    for ln in spec['blurb']:
        body += (f'<text x="{W/2}" y="{y}" text-anchor="middle" font-family="Andika" font-weight="bold" '
                 f'font-size="58" fill="#fff">{html.escape(ln)}</text>')
        y += 80
    pills = ''.join(pill(cx, 1985, 640, 140, lab, 64, fill=f, dash=d)
                    for cx, lab, f, d in zip((520, 1275, 2030), spec['features'],
                                             ('#FFC2DA', '#BDE7FF', '#FFE066'), ('#E05A92', '#3A9BD9', '#E0A800')))
    barcode = '<rect x="1830" y="2825" width="690" height="440" rx="24" fill="#fff"/>'
    copy = (f'<rect x="120" y="3120" width="760" height="78" rx="39" fill="#ffffff"/>'
            f'<text x="500" y="3172" text-anchor="middle" font-family="Andika" font-weight="bold" font-size="38" fill="{PUR}">'
            f'Copyright © All rights reserved.</text>')
    O = render(head + body + pills + barcode + copy)
    bg.alpha_composite(shadow_from(O.split()[3], 6, 14, 14, 0.3)); bg.alpha_composite(O)
    tw = 520
    for i, (p, rot) in enumerate(zip(pages, (-5, 0, 5))):
        c = page_thumb(p, tw).rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = Image.new('RGBA', c.size, (40, 0, 60, 0))
        sh.putalpha(c.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .35)))
        x = int(W / 2 + (i - 1) * 700 - c.width / 2); yy = 1430 - c.height // 2 + (30 if i != 1 else 0)
        bg.alpha_composite(sh, (x + 12, yy + 20)); bg.alpha_composite(c, (x, yy))
    bg.convert('RGB').save(out)


front2('veh_a.webp', spec, 'veh2_front.png')
back2('veh_back.webp', spec, [P + 'p01.pdf', P + 'p05.pdf', P + 'p31.pdf'], 'veh2_back.png')
Image.open('veh2_back.png').resize((W // 5, H // 5)).save('/tmp/b5.png')
a = Image.open('veh2_back.png').resize((W // 5, H // 5)); b = Image.open('veh2_front.png').resize((W // 5, H // 5))
s = Image.new('RGB', (2 * W // 5, H // 5)); s.paste(a, (0, 0)); s.paste(b, (W // 5, 0)); s.save('/tmp/v2pair.png')
print('ok')
