import sys, os, cv2
sys.path.insert(0, '/home/claude/book')
import build_page as b
from deframe import deframe
# Pages the factory redrew are already cleaned (factory.isolate); the old frame cutters would cut into them.
CLEAN = set(open('raw/cleaned.txt').read().split()) if os.path.exists('raw/cleaned.txt') else set()
from dinolist import D
from concurrent.futures import ProcessPoolExecutor
os.makedirs('prep', exist_ok=True); os.makedirs('pages', exist_ok=True)
FIXED = {'diplodocus', 'kentrosaurus', 'maiasaura', 'stegosaurus', 'mosasaurus', 'gallimimus', 'ichthyosaurus', 'utahraptor', 'babydino'} & {f[:-4] for f in os.listdir('fixed') if f.endswith('.png')}
NOFRAME = {'diplodocus', 'lambeosaurus', 'utahraptor', 'babydino', 'mosasaurus', 'ichthyosaurus', 'gallimimus', 'stegosaurus'}

def one(i):
    k, n, f = D[i]
    t = f'prep/{k}.png'
    src = f'fixed/{k}.png' if k in FIXED else f'raw/{k}.webp'
    cv2.imwrite(t, cv2.imread(src))
    if k not in CLEAN:
        deframe(t, t, frac=0.35, pad=34)
    b.build(t, n, f, f'pages/p{i+1:02d}.pdf', page_no=5 + 2 * i, frame=(k not in NOFRAME and k not in CLEAN))
    return k

if __name__ == '__main__':
    keys = sys.argv[1:]
    idx = [i for i, d in enumerate(D) if not keys or d[0] in keys]
    with ProcessPoolExecutor(8) as ex:
        for k in ex.map(one, idx): print(k, end=' ', flush=True)
    print()
