"""Raster line art -> potrace vector -> 8.5x11 page SVG/PDF with speech bubble."""
import sys, textwrap, html
import numpy as np, cv2, potrace, cairosvg

W, H = 612, 792            # 8.5 x 11 in, points
ART = dict(x=36, y=204, s=540)   # square art box inside 0.5in margins


def vectorize(png_path, up=3, thresh=150, thicken=0, crop=None, hollow=False, box=None, frame=True):
    img = cv2.imread(png_path, cv2.IMREAD_GRAYSCALE)
    h, w = img.shape
    side = min(h, w)                       # center square crop
    img = img[(h - side) // 2:(h - side) // 2 + side, (w - side) // 2:(w - side) // 2 + side]
    if crop:
        x0, y0, x1, y1 = [int(v * side) for v in crop]
        img = img[y0:y1, x0:x1]
    img = cv2.resize(img, (img.shape[1] * up, img.shape[0] * up), interpolation=cv2.INTER_CUBIC)
    img = cv2.GaussianBlur(img, (5, 5), 0)
    bw = img < thresh
    if thicken:
        k_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (thicken, thicken))
        bw = cv2.dilate(bw.astype(np.uint8), k_).astype(bool)
    # remove anything touching the outer 1% (stray frames)
    pad = int(side * up * 0.01)
    bw[:pad, :] = bw[-pad:, :] = False
    bw[:, :pad] = bw[:, -pad:] = False
    if hollow:  # turn big solid black areas into thick outlines (colorable)
        r = 0.010 * bw.shape[1]
        dist = cv2.distanceTransform(bw.astype(np.uint8), cv2.DIST_L2, 5)
        inner = (dist > r).astype(np.uint8)
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(inner, connectivity=8)
        for i in range(1, n2):
            if st2[i, 4] > (0.08 * bw.shape[1]) ** 2:
                bw[lab2 == i] = False
    # drop any frame/border: connected ink spanning most of the width AND height
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw.astype(np.uint8), connectivity=8)
    H_, W_ = bw.shape
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if frame and w > 0.85 * W_ and h > 0.85 * H_ and area < 0.12 * W_ * H_:
            bw[lab == i] = False
    bm = potrace.Bitmap(~bw)  # potracer treats False as ink
    plist = bm.trace(turdsize=60, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY,
                     alphamax=1.0, opticurve=True, opttolerance=0.3)
    ys, xs = np.nonzero(bw)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    bw_w, bw_h = x1 - x0, y1 - y0
    BX, BY, BW, BH = box or (36, 186, 540, 512)  # art box: below bubble, inside 0.5in margins
    k = min(BW / bw_w, BH / bw_h)
    ox = BX + (BW - bw_w * k) / 2 - x0 * k
    oy = BY + (BH - bw_h * k) / 2 - y0 * k
    P = lambda p: f"{ox + p.x * k:.2f},{oy + p.y * k:.2f}"
    parts = []
    for curve in plist:
        d = [f"M{P(curve.start_point)}"]
        for seg in curve.segments:
            if seg.is_corner:
                d.append(f"L{P(seg.c)}L{P(seg.end_point)}")
            else:
                d.append(f"C{P(seg.c1)} {P(seg.c2)} {P(seg.end_point)}")
        d.append("Z")
        parts.append("".join(d))
    return f'<path fill="#000" fill-rule="evenodd" d="{" ".join(parts)}"/>'


def bubble(name, fact):
    lines = textwrap.wrap(fact, 34)
    n = len(lines)
    for w in range(33, 14, -1):           # balance line lengths, avoid one-word orphans
        if len(textwrap.wrap(fact, w)) > n:
            break
        lines = textwrap.wrap(fact, w)
    top, left, right = 30, 70, 542
    h = 66 + 26 * len(lines)
    bottom = top + h
    cx = 306
    r = 34
    # rounded box with a tail pointing down at the animal
    d = (f"M{left + r},{top} H{right - r} Q{right},{top} {right},{top + r} V{bottom - r} "
         f"Q{right},{bottom} {right - r},{bottom} H{cx + 26} L{cx + 4},{bottom + 30} L{cx - 22},{bottom} "
         f"H{left + r} Q{left},{bottom} {left},{bottom - r} V{top + r} Q{left},{top} {left + r},{top} Z")
    out = [f'<path d="{d}" fill="#fff" stroke="#000" stroke-width="4.5" stroke-linejoin="round"/>']
    name_attrs = (f'x="{cx}" y="{top + 50}" text-anchor="middle" font-family="Fredoka" '
                  f'font-size="40" letter-spacing="3.5"')
    # two layers: thick black stroke underneath, clean white fill on top -> even outline, no overlaps
    out.append(f'<text {name_attrs} fill="#000" stroke="#000" stroke-width="5" '
               f'stroke-linejoin="round">{html.escape(name)}</text>')
    out.append(f'<text {name_attrs} fill="#fff">{html.escape(name)}</text>')
    for i, ln in enumerate(lines):
        out.append(f'<text x="{cx}" y="{top + 82 + 26 * i}" text-anchor="middle" font-family="Andika" '
                   f'font-weight="bold" font-size="20" fill="#000">{html.escape(ln)}</text>')
    return "\n".join(out), bottom + 30


COPYRIGHT = "Copyright \u00a9 All rights reserved."


def scallop(cx, cy, r, bumps=10, depth=2.6):
    """Bubbly flower-shaped badge outline."""
    import math
    pts = []
    for i in range(bumps):
        a0 = 2 * math.pi * i / bumps
        a1 = 2 * math.pi * (i + 1) / bumps
        am = (a0 + a1) / 2
        p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
        p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
        c = (cx + (r + depth * 2.2) * math.cos(am), cy + (r + depth * 2.2) * math.sin(am))
        if i == 0:
            pts.append(f"M{p0[0]:.2f},{p0[1]:.2f}")
        pts.append(f"Q{c[0]:.2f},{c[1]:.2f} {p1[0]:.2f},{p1[1]:.2f}")
    return "".join(pts) + "Z"


def footer(page_no):
    cy = 727
    return (f'<path d="{scallop(306, cy, 13)}" fill="#fff" stroke="#000" stroke-width="2.2" '
            f'stroke-linejoin="round"/>'
            f'<text x="306" y="{cy + 5.5}" text-anchor="middle" font-family="Fredoka" '
            f'font-size="15" fill="#000">{page_no}</text>'
            f'<text x="306" y="{cy + 30}" text-anchor="middle" font-family="Andika" font-size="6.5" '
            f'fill="#000">{html.escape(COPYRIGHT)}</text>')


def build(png_path, name, fact, out_pdf, out_svg=None, page_no=1, thicken=0, crop=None, hollow=False, frame=True):
    b, tail_y = bubble(name, fact)
    b += footer(page_no)
    art = vectorize(png_path, thicken=thicken, crop=crop, hollow=hollow, frame=frame)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="#fff"/>{art}{b}</svg>')
    if out_svg:
        open(out_svg, "w").write(svg)
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=out_pdf)


if __name__ == "__main__":
    build(*sys.argv[1:5], page_no=sys.argv[5] if len(sys.argv) > 5 else 1)
