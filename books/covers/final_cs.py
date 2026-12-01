import covers
from covers import front, back
src=open('run_covers.py').read(); exec(src[:src.index('arts = ')])
covers.BLEND = 0.25
covers.CLEAR_COUNTERS = True
covers.DARK_BLURB = True
spec = dict(books['ft'])
spec.update(title='COLOR & SAY!', subtitle='50 First Words to Color', ages='AGES 2-5',
            features=['Ages 2-5', '50 Pictures', 'First Words'])
spec['blurb'] = spec['blurb'][:4] + ['Thick lines and big shapes, easy for little hands.']
P='/home/claude/books/cs/pages/'
front('ft_a_fix.png', spec, 'cs2_front.png')
back('ft_a_fix.png', spec, [P+'p01.pdf', P+'p16.pdf', P+'p26.pdf'], 'cs2_back.png')
print('ok')
