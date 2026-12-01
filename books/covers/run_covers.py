from covers import front, back, SHIFT
SHIFT['veh_c.webp'] = 330
S = '/home/claude/books/samples/'
books = {
 'ft': dict(title='FIRST THINGS', subtitle='My Big Coloring Book of Words', pill='50 BIG PICTURES', pillw=980,
            ages='AGES 2-4', badge=['Learn a', 'new word', 'on every', 'page!'], c_top=(255, 236, 140), c_bot=(255, 150, 40),
            headline='Color, Point & Say!', head_fill='#FFC93C',
            blurb=['50 big, simple pictures made for tiny hands:', 'animals, toys, food and things that go.',
                   'Each page shows the word in big letters,', 'so little ones learn new words as they color.',
                   'Every picture has a blank back. No bleed-through!'],
            features=['Ages 2-4', '50 Pictures', 'First Words'],
            pages=[S + 'p_duck.pdf', S + 'p_bus.pdf', S + 'p_apple.pdf']),
 'dino': dict(title='DINOSAURS', subtitle='Coloring Book with Fun Facts', pill='50 CUTE DINOS', pillw=900,
            ages='AGES 4-7', badge=['A fun', 'fact on', 'every', 'page!'], c_top=(190, 245, 120), c_bot=(40, 170, 70),
            headline='Color, Learn & Roar!', head_fill='#7ED957',
            blurb=['Meet 50 cute dinosaurs, from a tiny T. rex', 'to a spiky stegosaurus!',
                   'Every page has bold lines, big shapes and', 'a true fun fact to read together.',
                   'Every picture has a blank back. No bleed-through!'],
            features=['Ages 4-7', '50 Dinosaurs', 'Fun Facts'],
            pages=[S + 'p_trex.pdf', S + 'p_triceratops.pdf', S + 'p_stegosaurus.pdf']),
 'veh': dict(title='THINGS THAT GO', subtitle='Trucks, Trains, Planes & More', pill='50 PICTURES', pillw=860,
            ages='AGES 4-7', badge=['A fun', 'fact on', 'every', 'page!'], c_top=(255, 140, 120), c_bot=(225, 30, 40), maxcap=300,
            headline='Ready, Set, Color!', head_fill='#FF6B5B',
            blurb=['Fire trucks, diggers, trains, planes and more:', '50 vehicles to color, one per page.',
                   'Every page has bold lines, big shapes and', 'a true fun fact to read together.',
                   'Every picture has a blank back. No bleed-through!'],
            features=['Ages 4-7', '50 Vehicles', 'Fun Facts'],
            pages=[S + 'p_firetruck.pdf', S + 'p_train.pdf', S + 'p_airplane.pdf']),
}
arts = {'ft': ['ft_a_fix.png', 'ft_b_fix.png', 'ft_c.webp'], 'dino': ['dino_a.webp', 'dino_b.webp', 'dino_c.webp'],
        'veh': ['veh_a.webp', 'veh_b.webp', 'veh_c.webp']}
import sys
only = sys.argv[1:] or list(books)
for k in only:
    for i, a in enumerate(arts[k], 1):
        front(a, books[k], f'{k}_front_{i}.png')
        back(a, books[k], books[k]['pages'], f'{k}_back_{i}.png')
        print(k, i)
