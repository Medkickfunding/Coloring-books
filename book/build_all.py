import build_page as b
from animals import ANIMALS
from concurrent.futures import ProcessPoolExecutor
THICK = {'kitten': 9}
CROP = {'turtle': (0.065, 0.06, 0.935, 0.895)}
def one(i):
    k, n, f, d = ANIMALS[i-1]
    import os
    src = f'fixed/{i:02d}_{k}.png' if os.path.exists(f'fixed/{i:02d}_{k}.png') else f'raw/{i:02d}_{k}.webp'
    b.build(src, n, f, f'pages/p{i:02d}.pdf', page_no=2*i+3,
            thicken=THICK.get(k, 0), crop=CROP.get(k), hollow=(k == 'piglet'), frame=(k != 'koala'))
    return i
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for i in ex.map(one, range(1, 22)): print('done', i, flush=True)
