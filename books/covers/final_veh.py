import covers
from covers import front, back
src=open('run_covers.py').read(); exec(src[:src.index('arts = ')])
covers.BLEND = 0.25
spec = dict(books['veh'])
spec['blurb'] = spec['blurb'][:4] + ['Great for home, car trips and rainy days.']
P='/home/claude/books/veh/pages/'
front('veh_a.webp', spec, 'veh_final_front.png')
back('veh_a.webp', spec, [P+'p01.pdf', P+'p05.pdf', P+'p31.pdf'], 'veh_final_back.png')
print('ok')
