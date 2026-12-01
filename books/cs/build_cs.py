import sys, html, cv2, cairosvg
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, '/home/claude/book')
import build_page as b
from deframe import deframe
from subjects import S
W, H = 612, 792
MARG = {'train': (0.15, 0.05, 0.08, 0.05), 'chair': (0.04, 0.04, 0.04, 0.04), 'house': (0.04, 0.04, 0.04, 0.04), 'tractor': (0.06, 0.06, 0.06, 0.06), 'cup': (0.0, 0.04, 0.04, 0.04)}

NODEFRAME = {'tractor'}

def outlined(x, y, text, size, sw):
    at = f'x="{x}" y="{y}" text-anchor="middle" font-family="Fredoka" font-size="{size}" letter-spacing="{size*0.08:.1f}"'
    return (f'<text {at} fill="#000" stroke="#000" stroke-width="{sw}" stroke-linejoin="round">{html.escape(text)}</text>'
            f'<text {at} fill="#fff">{html.escape(text)}</text>')

def one(i):
    k, w, _ = S[i]
    import os; src = f'fixed/{k}.png' if os.path.exists(f'fixed/{k}.png') else f'raw/{k}.webp'; tmp = f'prep/{k}.png'
    cv2.imwrite(tmp, cv2.imread(src))
    if k not in NODEFRAME: deframe(tmp, tmp, frac=0.35)
    g = cv2.imread(tmp, 0); N = g.shape[1]
    t, bo, l, r = MARG.get(k, (0.05, 0.05, 0.05, 0.05))
    g[:int(t*N), :] = 255; g[N-int(bo*N):, :] = 255; g[:, :int(l*N)] = 255; g[:, N-int(r*N):] = 255; cv2.imwrite(tmp, g)
    art = b.vectorize(tmp, thicken=4, box=(66, 48, 480, 560))
    size = 72 if len(w) <= 8 else 60
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="#fff"/>{art}{outlined(306, 680, w.upper(), size, 8)}{b.footer(i+5)}</svg>')
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=f'pages/p{i+1:02d}.pdf')
    return k

if __name__ == '__main__':
    import os; os.makedirs('prep', exist_ok=True); os.makedirs('pages', exist_ok=True)
    with ProcessPoolExecutor(8) as ex:
        for k in ex.map(one, range(len(S))): pass
    print('done', len(S))
