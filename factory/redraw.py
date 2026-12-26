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

WHOLE = 'the whole body from head to tail and every foot visible'
DINO = {
    'baryonyx': 'cute baby baryonyx dinosaur with a long crocodile-like snout, standing on two strong legs with two small arms, one arm on each side, beside a small river',
    'pachyrhinosaurus': 'cute baby pachyrhinosaurus dinosaur with a big bony bump on its nose and a small frill, standing on four sturdy legs, all four feet visible',
    'argentinosaurus': 'cute baby argentinosaurus, a huge long-necked dinosaur with a long tail, standing on four sturdy legs, all four feet visible',
    'triceratops': 'cute baby triceratops dinosaur with exactly three horns (two long horns above the eyes and one small horn on the nose) and a round frill, standing on four sturdy legs, all four feet visible',
    'edmontosaurus': 'cute baby edmontosaurus, a duck-billed dinosaur with a wide flat beak, standing on four sturdy legs, all four feet visible, on grass',
    'gallimimus': 'cute baby gallimimus dinosaur shaped like an ostrich with a long neck and a small beak, running on two long legs, two small arms',
    'psittacosaurus': 'cute baby psittacosaurus dinosaur with a parrot-like beak, standing on two strong legs with two small arms, one arm on each side',
    'coelophysis': 'cute baby coelophysis, a slim little dinosaur with a long neck and long tail, standing on two strong legs with two small arms, one arm on each side',
    'pachycephalosaurus': 'cute baby pachycephalosaurus dinosaur with a thick round dome on top of its head, standing on two strong legs with two small arms, one arm on each side',
    'saurolophus': 'cute baby saurolophus dinosaur with one pointed spike crest on the back of its head, standing on four sturdy legs, all four feet visible',
    'amargasaurus': 'cute baby amargasaurus, a long-necked dinosaur with two rows of tall spines along its neck, standing on four sturdy legs, all four feet visible',
    'corythosaurus': 'cute baby corythosaurus dinosaur with a round helmet-shaped crest on its head, standing on four sturdy legs, all four feet visible',
    'dilophosaurus': 'cute baby dilophosaurus dinosaur with two thin rounded crests side by side on top of its head, standing on two strong legs with two small arms, one arm on each side',
    'parasaurolophus': 'cute baby parasaurolophus dinosaur with one long curved tube crest going back from its head, standing on four sturdy legs, all four feet visible',
    'styracosaurus': 'cute baby styracosaurus dinosaur with one nose horn and long spikes around its frill, standing on four sturdy legs, all four feet visible',
    'therizinosaurus': 'cute baby therizinosaurus dinosaur with a round belly and long gentle claws on its two arms, standing upright on two legs',
    'archaeopteryx': 'cute baby archaeopteryx, a small feathered dinosaur bird with two wings made of a few big clean rounded feathers, two legs and a long feathered tail, perched on a short branch',
    'maiasaura': 'cute mother maiasaura dinosaur, standing on four sturdy legs, all four feet visible, beside a nest with three eggs',
    'ichthyosaurus': 'cute baby ichthyosaurus, a sea reptile with a long narrow snout, four flippers and a tall tail fin, swimming among a few bubbles, no legs',
    'compsognathus': 'cute baby compsognathus, a small chicken-sized dinosaur, standing on two strong legs with two small arms, one arm on each side',
    'lambeosaurus': 'cute baby lambeosaurus dinosaur with a hatchet-shaped crest on its head, standing on four sturdy legs, all four feet visible',
    'stegosaurus': 'cute baby stegosaurus dinosaur with a row of big plates on its back and four spikes on its tail, standing on four sturdy legs, all four feet visible',
    'carnotaurus': 'cute baby carnotaurus dinosaur with two short horns above its eyes, standing on two strong legs with two small arms, one arm on each side',
    'velociraptor': 'cute baby velociraptor dinosaur, standing on two strong legs with two small arms, one arm on each side, running',
    'giganotosaurus': 'cute baby giganotosaurus dinosaur, standing on two strong legs with two small arms, one arm on each side, next to one small palm tree',
    'protoceratops': 'cute baby protoceratops dinosaur with a small frill and a parrot beak, standing on four sturdy legs, all four feet visible',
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
