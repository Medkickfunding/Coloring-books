"""KDP paperback full-wrap cover: back | spine | front, with 0.125in bleed.
42 interior pages, white paper, B&W -> spine 42 * 0.002252 in."""
import sys
from PIL import Image, ImageFilter
import numpy as np

DPI = 300
PAGES = 46
SPINE = PAGES * 0.002252
BLEED = 0.125
TRIM_W, TRIM_H = 8.5, 11.0
W_IN = BLEED + TRIM_W + SPINE + TRIM_W + BLEED
H_IN = BLEED + TRIM_H + BLEED
px = lambda inch: int(round(inch * DPI))


def panel(path, outer):
    """Place the 8.5x11 cover at exact trim size (no scaling, so nothing near the edges
    moves) and fill the bleed by mirroring the edge pixels outward."""
    im = Image.open(path).convert('RGB').resize((px(TRIM_W), px(TRIM_H)), Image.LANCZOS)
    a = np.asarray(im)
    bl = px(BLEED)
    pad_x = (bl, 0) if outer == 'left' else (0, bl)
    a = np.pad(a, ((bl, bl), pad_x, (0, 0)), mode='reflect')
    return Image.fromarray(a)


def build(back_path, front_path, out_pdf, out_png=None):
    W, H = px(W_IN), px(H_IN)
    canvas = Image.new('RGB', (W, H), 'white')
    back, front = panel(back_path, 'left'), panel(front_path, 'right')
    canvas.paste(back, (0, 0))
    spine_x0 = back.width
    spine_x1 = W - front.width
    # spine: blend of the two inner edge columns (no text allowed under 79 pages)
    lcol = np.asarray(back)[:, -6:].mean(axis=1)
    rcol = np.asarray(front)[:, :6].mean(axis=1)
    sw = spine_x1 - spine_x0
    for i in range(sw):
        t = (i + 0.5) / sw
        col = ((1 - t) * lcol + t * rcol).astype(np.uint8)
        canvas.paste(Image.fromarray(col[:, None, :].repeat(1, axis=1)), (spine_x0 + i, 0))
    canvas.paste(front, (spine_x1, 0))
    canvas.save(out_pdf, 'PDF', resolution=DPI)
    if out_png:
        canvas.resize((W // 6, H // 6)).save(out_png)
    print(f'cover {W_IN:.4f} x {H_IN:.4f} in, {W}x{H}px, spine {SPINE:.4f} in')


if __name__ == '__main__':
    build(*sys.argv[1:])
