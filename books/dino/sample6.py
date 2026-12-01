import sys, cv2
sys.path.insert(0, '/home/claude/book')
import build_page as b
from deframe import deframe
D = [('trex', 'T. Rex', 'A T. rex had teeth as big as bananas.'),
     ('triceratops', 'Triceratops', 'Triceratops had three horns on its face.'),
     ('stegosaurus', 'Stegosaurus', 'Stegosaurus had big plates on its back and spikes on its tail.'),
     ('brachiosaurus', 'Brachiosaurus', 'Brachiosaurus was taller than a three-story building.'),
     ('pteranodon', 'Pteranodon', 'Pteranodon was a flying reptile, not a dinosaur!'),
     ('ankylosaurus', 'Ankylosaurus', 'Ankylosaurus swung a heavy club on the end of its tail.')]
import os; os.makedirs('prep', exist_ok=True); os.makedirs('pages', exist_ok=True)
for i, (k, n, f) in enumerate(D):
    t = f'prep/{k}.png'; cv2.imwrite(t, cv2.imread(f'raw/{k}.webp'))
    deframe(t, t, frac=0.35, pad=34)
    b.build(t, n, f, f'pages/s_{k}.pdf', page_no=i + 5)
print('ok')
