"""Redraw single pages of the two older books (Dinosaurs, Things That Go) without touching the rest.

  python3 factory/redraw.py prompts dinosaurs      # writes books/dinosaurs/prompts.json for the pages on the redraw list
  python3 factory/factory.py images dinosaurs --live   # the GitHub run does this with HF_TOKEN (Qwen-Image Space)
  python3 factory/redraw.py apply dinosaurs        # puts the new pictures into books/dino and rebuilds the book

The redraw lists come from factory/rechecks/2026-12-14-dinosaurs-and-things-that-go.md.
apply needs the private dedication file (books/dino/dedication_name.txt, git-ignored) for Dinosaurs,
so it runs on Claude's machine, never in GitHub. It refuses to build Dinosaurs without it.
"""
import json, os, shutil, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'factory'))
import factory as F

WHOLE = 'the whole body from head to tail and all feet visible, not a close-up'
DINO = {
    'baryonyx': 'a friendly baryonyx dinosaur with a long snout standing by a river, legs left white',
    'pachyrhinosaurus': 'a friendly pachyrhinosaurus dinosaur with a bumpy nose and frill, two small leafy trees drawn as outlines only',
    'argentinosaurus': 'a huge friendly long-necked argentinosaurus dinosaur, legs and tree trunk left white',
    'triceratops': 'a friendly triceratops dinosaur with three horns and a frill',
    'edmontosaurus': 'a friendly duck-billed edmontosaurus dinosaur walking on grass',
    'gallimimus': 'a friendly gallimimus dinosaur running like an ostrich',
    'psittacosaurus': 'a small friendly psittacosaurus dinosaur with a parrot beak',
    'coelophysis': 'a slim friendly coelophysis dinosaur running',
    'pachycephalosaurus': 'a friendly pachycephalosaurus dinosaur with a round dome head',
    'saurolophus': 'a friendly saurolophus dinosaur with a pointed crest on its head',
    'amargasaurus': 'a friendly amargasaurus dinosaur with two rows of spines along its neck',
    'corythosaurus': 'a friendly corythosaurus dinosaur with a round helmet crest',
    'dilophosaurus': 'a friendly dilophosaurus dinosaur with two crests on its head',
    'parasaurolophus': 'a friendly parasaurolophus dinosaur with a long tube crest',
    'styracosaurus': 'a friendly styracosaurus dinosaur with long spikes around its frill',
    'therizinosaurus': 'a friendly therizinosaurus dinosaur with long claws, standing upright',
    'archaeopteryx': 'a friendly archaeopteryx with feathered wings folded, perched on a short branch, both wings fully inside the picture',
    'maiasaura': 'a friendly maiasaura mother dinosaur beside a nest of eggs',
    'ichthyosaurus': 'a prehistoric ichthyosaurus sea reptile with a long narrow toothy snout, a big round eye, four flippers and a tall tail fin, swimming among bubbles, clearly a reptile and not a dolphin',
    'compsognathus': 'a small friendly compsognathus dinosaur the size of a chicken',
    'lambeosaurus': 'a friendly lambeosaurus dinosaur with a hatchet-shaped crest, belly and legs left white',
    'stegosaurus': 'a friendly stegosaurus with plates on its back and tail spikes, belly and legs left white',
}
VEH = {
    'firetruck': 'a fire truck with a ladder',
    'hotairballoon': 'a hot air balloon with wide stripes left white, basket underneath, a few clouds',
    'monstertruck': 'a monster truck with giant tires on a small hill, hill and tires left white',
    'motorcycle': 'a motorcycle, both tires left white with simple spokes',
    'trolley': 'a trolley car on rails, two small round trees drawn as outlines only',
    'subway': 'a subway train coming out of a tunnel, windows and tunnel left white',
    'train': 'a train engine with a puff of smoke, plain sky with nothing written in it',
    'taxi': 'one taxi car parked on a street, one small building behind it, the whole car inside the picture',
    'towtruck': 'a tow truck pulling a small car, bold dark outlines',
    'combine': 'a combine harvester in a field, the whole machine inside the picture',
    'ambulance': 'an ambulance, the whole vehicle inside the picture',
    'canoe': 'a canoe on a small pond, the water drawn as a closed round pond shape with white space around it',
}
LISTS = {'dinosaurs': (DINO, 'books/dino'), 'things-that-go': (VEH, 'books/veh')}


def prompts(key):
    subjects, _ = LISTS[key]
    d = os.path.join(F.BOOKS, key)
    pics = []
    for k, what in subjects.items():
        extra = ', ' + WHOLE if key == 'dinosaurs' else ', the whole vehicle visible, wheels drawn as white circles with black outlines'
        pics.append({'key': k, 'name': k, 'prompt': F.STYLE.format(what=what, extra=extra)})
    # The run always adds the cover art job; point it at a file that already exists so nothing is drawn for it.
    os.makedirs(os.path.join(d, 'cover_art'), exist_ok=True)
    keep = os.path.join(d, 'cover_art', 'not_needed.png')
    if not os.path.exists(keep):
        from PIL import Image
        Image.new('RGB', (1, 1), 'white').save(keep)
    F.save(os.path.join(d, 'prompts.json'), {'book': key, 'space': F.SPACE, 'negative': F.NEG, 'aspect_ratio': '1:1',
            'steps': F.STEPS, 'redraw': True, 'pictures': pics, 'cover_art': {'file': 'not_needed.png', 'prompt': 'none'}})
    print(f'wrote books/{key}/prompts.json: {len(pics)} pages to redraw')


def apply(key):
    subjects, old = LISTS[key]
    if key == 'dinosaurs' and not os.path.exists(os.path.join(REPO, old, 'dedication_name.txt')):
        print('No books/dino/dedication_name.txt: the gift page gets a blank line to write a name on.')
    new = os.path.join(F.BOOKS, key, 'raw')
    done = []
    for k in subjects:
        src = os.path.join(new, f'{k}.webp')
        if not os.path.exists(src):
            continue
        shutil.copyfile(src, os.path.join(REPO, old, 'raw', f'{k}.webp'))
        fx = os.path.join(REPO, old, 'fixed', f'{k}.png')
        if os.path.exists(fx):
            os.remove(fx)
        done.append(k)
    with open(os.path.join(REPO, old, 'raw', 'cleaned.txt'), 'w') as fh:
        fh.write('\n'.join(sorted(subjects)) + '\n')
    print(f'{key}: {len(done)} new pages put in {old}/raw')
    import legacy
    legacy.run(key)


if __name__ == '__main__':
    cmd, key = sys.argv[1], sys.argv[2]
    {'prompts': prompts, 'apply': apply}[cmd](key)
