import sys, subprocess, os
import build_page as b
from animals import ANIMALS
from PIL import Image
os.makedirs('pages', exist_ok=True)
THICK = {'kitten': 9}
CROP = {'turtle': (0.065, 0.06, 0.935, 0.895)}
idx = [int(x) for x in sys.argv[2:]]
ims = []
for i in idx:
    k, n, f, d = ANIMALS[i-1]
    b.build(f'raw/{i:02d}_{k}.webp', n, f, f'pages/p{i:02d}.pdf', page_no=2*i-1, thicken=THICK.get(k, 0), crop=CROP.get(k), hollow=(k == 'piglet'))
    subprocess.run(['pdftoppm','-r','30','-png','-singlefile',f'pages/p{i:02d}.pdf',f'pages/t{i:02d}'])
    ims.append(Image.open(f'pages/t{i:02d}.png'))
w,h = ims[0].size; cols = 4; rows = (len(ims)+cols-1)//cols
c = Image.new('RGB',(w*cols,h*rows),'white')
for j,im in enumerate(ims): c.paste(im,((j%cols)*w,(j//cols)*h))
c.save(sys.argv[1])
