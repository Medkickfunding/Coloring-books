import sys, html, cairosvg
sys.path.insert(0, '/home/claude/book')
import build_page as b
def outlined(x, y, text, size, sw):
    at = f'x="{x}" y="{y}" text-anchor="middle" font-family="Fredoka" font-size="{size}" letter-spacing="{size*0.08:.1f}"'
    return (f'<text {at} fill="#000" stroke="#000" stroke-width="{sw}" stroke-linejoin="round">{html.escape(text)}</text>'
            f'<text {at} fill="#fff">{html.escape(text)}</text>')
W, H = 612, 792

def toddler(png, word, out_pdf, page_no):
    art = b.vectorize(png, thicken=4, box=(66, 48, 480, 560))
    txt = outlined(306, 680, word.upper(), 72, 8)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="#fff"/>{art}{txt}{b.footer(page_no)}</svg>')
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=out_pdf)

T = [('duck', 'Duck', 5), ('bus', 'Bus', 7), ('apple', 'Apple', 9)]
D = [('trex', 'T. Rex', 'A T. rex had teeth as big as bananas.', 5),
     ('triceratops', 'Triceratops', 'Triceratops had three horns on its face.', 7),
     ('stegosaurus', 'Stegosaurus', 'A stegosaurus had a brain about the size of a walnut.', 9)]
V = [('firetruck', 'Fire Truck', 'Fire trucks carry water, hoses and tall ladders.', 5),
     ('train', 'Train', 'Some fast trains can go over 200 miles an hour.', 7),
     ('airplane', 'Airplane', 'Big airplanes fly higher than the tallest mountain.', 9)]
for k, w, p in T:
    toddler(f'{k}_d.png', w, f'p_{k}.pdf', p)
for k, n, f, p in D + V:
    b.build(f'{k}_d.png', n, f, f'p_{k}.pdf', page_no=p)
print('ok')
