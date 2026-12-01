import sys
from covers import front, back, SHIFT
src=open('run_covers.py').read(); exec(src[:src.index('arts = ')])
spec = dict(books['dino'])
spec['blurb'] = spec['blurb'][:4] + ['Great for home, car trips and rainy days.']
P='/home/claude/books/dino/pages/'
front('dino_a.webp', spec, 'dino_final_front.png')
back('dino_a.webp', spec, [P+'p01.pdf', P+'p02.pdf', P+'p03.pdf'], 'dino_final_back.png')
print('ok')
