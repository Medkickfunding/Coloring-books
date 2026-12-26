"""Coloring book factory: research, plan, picture, check, build, package and track
Little Artist Coloring Club books, 2 a week, across 4 niches.

  python3 factory/factory.py status                  # every book, its niche, stage and KDP status
  python3 factory/factory.py scout PAGE.txt|.json    # Scout: rank the 4 niches from an Amazon best seller pull
  python3 factory/factory.py next [--n 2]            # Planner: pick the next titles and start their folders
  python3 factory/factory.py ready                   # name the next book whose words are filled in and that needs pictures
  python3 factory/factory.py prompts KEY             # picture prompts (50 pages + cover art) -> prompts.json
  python3 factory/factory.py images KEY [--live]     # Artist: make the pictures with Qwen-Image (needs HF_TOKEN)
  python3 factory/factory.py qc KEY                  # Inspector: flag frames, black fill, gray, empty pictures
  python3 factory/factory.py build KEY               # Builder: interior, cover, listing (series toolkit)
  python3 factory/factory.py package KEY             # Packer: upload zip + KDP click steps
  python3 factory/factory.py set KEY STAGE [--paperback S] [--asin A] [--url U]
  python3 factory/factory.py jarvis [--out PATH]     # Ledger: summary file for the Jarvis dashboard

Nothing here publishes. Publishing on KDP is always Sadik's own click.
images runs as a dry run (lists what it would make) unless --live is given.
"""
import argparse, datetime as dt, json, math, os, re, shutil, subprocess, sys, time

FACTORY = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(FACTORY)
BOOKS = os.path.join(REPO, 'books')
TOOLKIT = os.path.join(REPO, 'series', 'toolkit')
NICHES = os.path.join(FACTORY, 'niches.json')
TRACKER = os.path.join(FACTORY, 'tracker.json')
# proofed = Checker passed every page; reviewed = Reviewer (a separate session) passed it;
# awaiting_approval = in Drive and ready for Sadik to look over and upload to KDP himself.
# approved / uploading / uploaded are kept only for older records: Sadik uploads by hand now.
STAGES = ['idea', 'planned', 'pictures', 'checked', 'built', 'packaged', 'proofed', 'reviewed', 'saved', 'awaiting_approval',
          'approved', 'rejected', 'uploading', 'uploaded', 'in_review', 'live']
DONE = {'built', 'packaged', 'proofed', 'reviewed', 'saved', 'awaiting_approval', 'approved', 'uploading', 'uploaded',
        'in_review', 'live'}
CALENDAR = os.path.join(FACTORY, 'calendar.json')
STRATEGY_LINE = os.path.join(FACTORY, 'strategy_today.json')  # one idea a day, no numbers (public repo)
PUBLISH_DAYS = (0, 2, 4)  # Monday, Wednesday, Friday: one book every 2 days, weekend off
DRIVE_BOOKS = 'AI business > Books'  # one folder per book, named with the book's title
ICLOUD_BOOKS = 'iCloud Drive > Business AI > Books'  # copy of each book folder, done on Sadik's Mac (waits on Claude Duet Computer use)
SPACE = os.environ.get('QWEN_SPACE', 'mcp-tools/Qwen-Image')
STEPS = int(os.environ.get('QWEN_STEPS', '16'))
LEGACY = {'dinosaurs', 'things-that-go'}  # older books: the run only redraws pages, legacy.py rebuilds them
LEAD_WEEKS = 3          # start a seasonal book this many weeks before its live_by date

# Picture rules come from skills/kids-coloring-interior-style and skills/coloring-page-checker.
STYLE = ("Children's coloring book page, black and white line art only. A single {what}, big head, huge round "
         "eyes with big pupils and a small white shine in each eye, a happy smiling mouth, chubby simple body, large "
         "and centered. Very thick bold clean smooth black outlines, big simple shapes, large open white areas for "
         "coloring, no shading, no gray, no hatching, no solid black fills except the pupils{extra}. Pure white "
         "background, flat vector style, polished professional illustration.")
# Dec 25: Sadik rejected the clip-art prompt's pages as primitive (two-dot eyes, wrong leg counts, scribbled feathers).
# This is the wording the first Dinosaurs pages were drawn with (the faces he likes, e.g. Deinonychus), plus the eyes
# spelled out. Leg and arm counts go in each subject's text. isolate() cleans the frames this wording sometimes adds.
# Dec 19: "children's coloring book ... wide white margin" made Qwen draw frames and patterned borders around most
# pictures, so the style no longer says coloring, page or margin, and isolate() cleans up what still comes back.
# Dec 18: the old style text ("kids coloring book page ... wheels and legs left white") made Qwen draw wheels on
# dinosaurs, paper sheets, book mockups and sticker outlines. "wheels" is added to the negative for any picture
# whose prompt does not ask for wheels (see images()).
NEG = ('dot eyes, tiny eyes, small eyes, missing pupils, extra legs, missing legs, three legs, extra arms, two hands on one side, scribbled feathers, sketchy lines, crude, childish scribble, gray, grey background, shading, shadow, gray fill, color, screentone, solid black fill, black background, '
       'sticker, white halo outline, border, frame, paper sheet, book, page mockup, photo, 3D render, text, letters, '
       'numbers, watermark, silhouette, cropped, cut off, extra limbs, missing legs, extra eyes, uneven eyes, '
       'broken lines, scary face')
COVER = ('{what}, cute kawaii cartoon characters, flat 2D vector style, bright cheerful colors, bold dark outlines, '
         'group of characters, plain pure white background, no text, no letters')


def today():
    return dt.date.today()


def load(p):
    with open(p) as f:
        return json.load(f)


def save(p, data):
    with open(p, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def tracker():
    return load(TRACKER)


def niches():
    return load(NICHES)


def book_row(T, key):
    for b in T['books']:
        if b['key'] == key:
            return b


def set_stage(key, stage, by='factory', **extra):
    T = tracker()
    b = book_row(T, key)
    if not b:
        raise SystemExit(f'{key} is not in the tracker')
    if stage not in STAGES:
        raise SystemExit(f'stage must be one of {STAGES}')
    b['stage'] = stage
    for k, v in extra.items():
        if v is not None:
            b[k] = v
    b.setdefault('history', []).append({'date': str(today()), 'stage': stage, 'by': by})
    site_fields(b)
    T['updated'] = str(today())
    save(TRACKER, T)
    refresh_agents(T['books'], ran=by)                            # agents.json, read live by book.sireenai.com
    save(os.path.join(FACTORY, 'jarvis_feed.json'), summary())  # Ledger keeps the Jarvis feed current
    save(os.path.join(FACTORY, 'mo_feed.json'), mo_feed())        # and the feed Mo reads for WhatsApp nudges
    stats()                                                        # daily counts for the dashboard
    pipeline(argparse.Namespace(out=None))                         # the pipeline sheet's source
    return b


# ---------------------------------------------------------------- status

def status(_a=None):
    T, N = tracker(), niches()
    names = {n['id']: n['name'] for n in N['niches']}
    print(f"{'key':22} {'niche':30} {'stage':10} {'paperback':12} title")
    for b in T['books']:
        print(f"{b['key']:22} {names.get(b['niche'], b['niche'])[:30]:30} {b['stage']:10} {b.get('paperback', ''):12} {b['title']}")
    s = summary()
    print(f"\n{s['live']} live, {s['in_review']} in review, {s['done']} built or further, goal {s['goal']}."
          f" At {N['books_per_week']} a week the rest takes about {s['weeks_left']} weeks (done around {s['finish_by']}).")


# ---------------------------------------------------------------- Scout

def parse_bestsellers(path):
    """Accepts the JSON list this script writes, or the plain text of the Amazon best seller page
    (the line that starts with "Best Sellers in Children's Coloring Books#1...")."""
    if path.endswith('.json'):
        return load(path)
    rows = []
    for line in open(path, encoding='utf-8', errors='ignore'):
        if "Coloring Books#" not in line:
            continue
        for m in re.finditer(r'#(\d+)(.*?)(?=#\d+[A-Z(]|←|$)', line):
            r, body = m.groups()
            rat = re.search(r'(\d\.\d)\s*out\s+of\s+5\s+stars\s*([\d,]+)', body)
            pr = re.search(r'\$(\d+\.\d\d)', body)
            rows.append({'rank': int(r), 'title': re.split(r'\d\.\d\s*out\s+of\s+5\s+stars', body)[0].strip()[:200],
                         'stars': float(rat.group(1)) if rat else None,
                         'ratings': int(rat.group(2).replace(',', '')) if rat else None,
                         'price': float(pr.group(1)) if pr else None})
    return rows


SKIP = ['official', 'bluey', 'disney', 'minecraft', 'mario', 'kpop', 'frozen', 'star wars', 'seuss', 'grinch',
        'sticker', 'mad libs', 'joke', 'board book', 'how to draw', 'pokemon', 'paw patrol']


def scout(a):
    rows = parse_bestsellers(a.file)
    N = niches()
    groups = N['niches'] + N.get('watch', [])
    score = {n['id']: {'books': 0, 'score': 0.0, 'examples': []} for n in groups}
    other, skipped = [], 0
    for r in rows:
        t = r['title'].lower()
        if any(s in t for s in SKIP):
            skipped += 1
            continue
        w = 1 / math.sqrt(r['rank']) * math.log10(10 + (r['ratings'] or 0))
        hit = [n['id'] for n in groups if any(re.search(r'\b' + re.escape(m) + r's?\b', t) for m in n['match'])]
        for h in hit:
            score[h]['books'] += 1
            score[h]['score'] += w / len(hit)
            if len(score[h]['examples']) < 4:
                score[h]['examples'].append(f"#{r['rank']} {r['title'][:70]} ({r['ratings'] or 0} ratings)")
        if not hit:
            other.append(r)
    ranked = sorted(score.items(), key=lambda kv: -kv[1]['score'])
    words = {}
    for r in other:
        for w_ in re.findall(r'[a-z]{4,}', r['title'].lower()):
            words[w_] = words.get(w_, 0) + 1
    stop = {'coloring', 'book', 'books', 'kids', 'adults', 'with', 'ages', 'children', 'that', 'from', 'your', 'designs',
            'featuring', 'pages', 'simple', 'spaces', 'more', 'easy'}
    hot = [w for w, c in sorted(words.items(), key=lambda kv: -kv[1]) if w not in stop][:12]
    stamp = str(today())
    out = {'date': stamp, 'source': os.path.basename(a.file), 'titles_read': len(rows), 'skipped_licensed_or_sticker': skipped,
           'ranking': [{'niche': k, **v} for k, v in ranked], 'unmatched_words': hot,
           'unmatched_top': [f"#{r['rank']} {r['title'][:80]}" for r in other[:10]]}
    os.makedirs(os.path.join(FACTORY, 'research'), exist_ok=True)
    save(os.path.join(FACTORY, 'research', f'scout-{stamp}.json'), out)
    print(f"Read {len(rows)} best sellers, skipped {skipped} licensed or sticker books.")
    watch = {w['id'] for w in N.get('watch', [])}
    for i, (k, v) in enumerate(ranked, 1):
        print(f"{i}. {k}{' (watch list, not one of the 4)' if k in watch else ''}: {v['books']} books, score {v['score']:.2f}")
        for e in v['examples']:
            print('     ', e)
    print('Words in the best sellers that fit no niche (watch for a new niche):', ', '.join(hot))


# ---------------------------------------------------------------- Planner

def monday(d):
    return d + dt.timedelta(days=(7 - d.weekday()) % 7 or 7)


def next_titles(a):
    T, N = tracker(), niches()
    have = {b['key'] for b in T['books']}
    week = monday(today()) if not a.week else dt.date.fromisoformat(a.week)
    count = {n['id']: sum(1 for b in T['books'] if b['niche'] == n['id']) for n in N['niches']}
    picks = []
    # 1. seasonal books whose start date has arrived and that are not started
    for n in N['niches']:
        for s in n['slots']:
            if s['key'] in have or 'live_by' not in s:
                continue
            start = dt.date.fromisoformat(s['live_by']) - dt.timedelta(weeks=LEAD_WEEKS + 2)
            if start <= week:
                picks.append((dt.date.fromisoformat(s['live_by']), n, s))
    picks.sort(key=lambda x: x[0])
    chosen = [(n, s) for _, n, s in picks][:a.n]
    # 2. fill the rest from the niche with the fewest books, in slot order, skipping seasonal slots not yet due
    while len(chosen) < a.n:
        taken = {s['key'] for _, s in chosen}
        options = []
        for n in N['niches']:
            for s in n['slots']:
                if s['key'] in have or s['key'] in taken or 'live_by' in s:
                    continue
                options.append((count[n['id']] + sum(1 for m, _ in chosen if m['id'] == n['id']), n, s))
                break
        if not options:
            break
        options.sort(key=lambda x: x[0])
        chosen.append(options[0][1:])
    if not chosen:
        print('Nothing left to plan. Every slot in niches.json has a book.')
        return
    for n, s in chosen:
        print(f"next: {s['title']} ({n['name']}, ages {n['ages']}) for week of {week}")
        if a.dry_run:
            continue
        if not os.path.isdir(os.path.join(BOOKS, s['key'])):
            cmd = [sys.executable, os.path.join(TOOLKIT, 'new_book.py'), s['key'], s['title'], '--ages', n['ages']]
            if n['style'] == 'toddler':
                cmd.append('--toddler')
            subprocess.run(cmd, check=True, cwd=REPO)
        T = tracker()
        T['books'].append({'key': s['key'], 'title': s['title'], 'niche': n['id'], 'ages': n['ages'],
                           'stage': 'planned', 'paperback': 'not_uploaded', 'kindle': 'skip', 'price': N['price'],
                           'asin': '', 'amazon_url': '', 'planned_week': str(week), 'season': s.get('season', ''),
                           'live_by': s.get('live_by', ''), 'notes': '',
                           'history': [{'date': str(today()), 'stage': 'planned', 'by': 'planner'}]})
        T['updated'] = str(today())
        save(TRACKER, T)
    if not a.dry_run:
        print('\nPlanner next: fill every TODO in books/<key>/subjects.py and book.json, check each fun fact with a web search,'
              '\nthen run: python3 factory/factory.py prompts <key>')


def ready_key(a):
    """Print the next book the picture run should make: started, words filled in, prompts written."""
    T = tracker()
    horizon = str(today() + dt.timedelta(days=getattr(a, 'days', 6) or 6))
    order = sorted((b for b in T['books'] if b['stage'] in ('planned', 'pictures', 'checked', 'rejected')
                    and (b.get('publish_date') or b.get('planned_week') or '9999') <= horizon),
                   key=lambda b: (b.get('publish_date') or b.get('planned_week') or '9999', b['key']))
    for b in order:
        d = os.path.join(BOOKS, b['key'])
        words = ''.join(open(os.path.join(d, f)).read() for f in ('book.json', 'subjects.py') if os.path.exists(os.path.join(d, f)))
        if os.path.exists(os.path.join(d, 'prompts.json')) and 'TODO' not in words:
            print(b['key'])
            return
    print('No book is ready for pictures. Run the Planner and fill in the words first.', file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------- Artist

def sys_path_toolkit():
    if TOOLKIT not in sys.path:
        sys.path.insert(0, TOOLKIT)


def prompts(a):
    sys_path_toolkit()
    from common import load_book, load_subjects
    bk, S = load_book(a.key), load_subjects(a.key)
    todo = [k for k, n, f in S if 'TODO' in k + n + f]
    if todo:
        raise SystemExit(f'{len(todo)} subjects still say TODO in books/{a.key}/subjects.py')
    toddler = bk.get('label_only')
    extra = (', one object only, centered, no background, no ground line' if toddler
             else ', simple scene with a ground line and one or two background items, small stars and hearts in the sky')
    pics = [{'key': k, 'name': n, 'prompt': STYLE.format(what=bk.get('prompt_subject', '{name}').format(name=n), extra=extra)}
            for k, n, _ in S]
    art = bk['cover'].get('art') or 'front_art.png'
    what = bk['cover'].get('art_prompt') or f"a happy group of {bk['title'].lower()} characters"
    data = {'book': a.key, 'space': SPACE, 'negative': NEG, 'aspect_ratio': '1:1', 'steps': STEPS,
            'pictures': pics, 'cover_art': {'file': art, 'prompt': COVER.format(what=what)}}
    save(os.path.join(BOOKS, a.key, 'prompts.json'), data)
    print(f'wrote books/{a.key}/prompts.json: {len(pics)} pictures + cover art')


def _client():
    tok = os.environ.get('HF_TOKEN')
    if not tok:
        raise SystemExit('HF_TOKEN is not set. Add it as a GitHub secret named HF_TOKEN (see factory/README.md, step 1).')
    from gradio_client import Client
    try:
        c = Client(SPACE, token=tok)  # gradio_client 1.x and later
    except TypeError:
        c = Client(SPACE, hf_token=tok)  # older gradio_client
    eps = c.view_api(return_format='dict', print_info=False)['named_endpoints']
    api = next((e for e in eps if 'generate' in e or 'infer' in e), next(iter(eps)))
    params = {p['parameter_name'] for p in eps[api]['parameters']}
    return c, api, params


def _save_result(res, dest):
    import urllib.request
    if isinstance(res, (list, tuple)):
        res = res[0]
    if isinstance(res, dict):
        res = res.get('path') or res.get('url') or res.get('image', {}).get('path')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if isinstance(res, str) and res.startswith('http'):
        urllib.request.urlretrieve(res, dest)
    elif isinstance(res, str) and os.path.exists(res):
        shutil.copyfile(res, dest)
    else:
        raise RuntimeError(f'unexpected result from the Space: {str(res)[:200]}')


def images(a):
    d = os.path.join(BOOKS, a.key)
    P = load(os.path.join(d, 'prompts.json'))
    jobs = [(p['prompt'], os.path.join(d, 'raw', f"{p['key']}.webp")) for p in P['pictures']]
    jobs.append((P['cover_art']['prompt'], os.path.join(d, 'cover_art', P['cover_art']['file'])))
    redo = set(a.only or [])
    todo = [(p, f) for p, f in jobs if (os.path.basename(f).rsplit('.', 1)[0] in redo) or (not redo and not os.path.exists(f))]
    print(f'{len(todo)} pictures to make for {a.key} ({len(jobs) - len(todo)} already there)')
    if not a.live:
        for p, f in todo[:3]:
            print('  would make', os.path.relpath(f, REPO), ':', p[:90])
        print('Dry run. Add --live to make them.')
        return
    # One book is about 51 pictures, roughly 15 to 20 minutes of GPU time. His PRO plan gives 40
    # free minutes a day, so one book per run stays free. The cap keeps a run from going past it.
    cap = int(os.environ.get('MAX_PICTURES_PER_RUN', '55'))
    if len(todo) > cap:
        print(f'Making {cap} now; the next run makes the other {len(todo) - cap}.')
        todo = todo[:cap]
    c, api, params = _client()
    ok = fail = 0
    for p, f in todo:
        neg = NEG if 'cover_art' not in f else 'text, letters, watermark, black background, photo'
        if 'cover_art' not in f and not any(w in p.lower() for w in ('wheel', 'truck', 'car ', 'bus', 'train', 'bike', 'tractor')):
            neg += ', wheels, vehicle, toy on wheels'
        kw = {'prompt': p}
        for k, v in (('negative_prompt', neg), ('aspect_ratio', '1:1'), ('num_inference_steps', STEPS),
                     ('randomize_seed', True), ('guidance_scale', 4)):
            if k in params:
                kw[k] = v
        for attempt in range(3):
            try:
                _save_result(c.predict(api_name=api, **kw), f)
                probs = [] if 'cover_art' in f else clean_and_check(f)
                if probs and attempt < 2:
                    # Machine check failed (gray patches, black fills, frames): draw it again, up to 3 tries.
                    print(f'  try {attempt + 1} for {os.path.basename(f)} flagged: {", ".join(probs)}; drawing again', flush=True)
                    continue
                ok += 1
                print('made', os.path.relpath(f, REPO), ('(still flagged: ' + ', '.join(probs) + ')') if probs else '', flush=True)
                break
            except Exception as e:
                msg = str(e)
                print(f'  try {attempt + 1} failed for {os.path.basename(f)}: {msg[:160]}', flush=True)
                if any(w in msg.lower() for w in ('quota', 'credit', 'billing', 'payment', 'pro subscribers')):
                    print('Daily Hugging Face GPU quota is used up. The next run picks up where this one stopped.')
                    print(f'made {ok}, stopped early'); return finish_images(a.key, ok, len(todo))
                time.sleep(20 * (attempt + 1))
        else:
            fail += 1
    print(f'made {ok}, failed {fail}')
    finish_images(a.key, ok, len(todo))


def finish_images(key, ok, want):
    d = os.path.join(BOOKS, key)
    P = load(os.path.join(d, 'prompts.json'))
    have = all(os.path.exists(os.path.join(d, 'raw', f"{p['key']}.webp")) or os.path.exists(os.path.join(d, 'fixed', f"{p['key']}.png"))
               for p in P['pictures'])
    if have and key in LEGACY:
        set_stage(key, 'built', by='artist', notes='Redrawn pages are in. Rebuild with factory/redraw.py apply, then Checker')
    elif have:
        set_stage(key, 'pictures', by='artist')


# ---------------------------------------------------------------- Inspector

def isolate(src, dst=None, size=1024):
    import numpy as np, cv2
    """Keep the main drawing, drop frames, patterned borders and edge clutter. Returns (ok, note)."""
    g = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
    g = cv2.resize(g, (size, size), interpolation=cv2.INTER_AREA)
    ink = (g < 140).astype(np.uint8)
    H, W = ink.shape
    # merge strokes of one figure; small gaps only
    m = cv2.dilate(ink, np.ones((9, 9), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    e = int(0.02 * W)
    keep = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 40:
            continue
        touches = x <= e or y <= e or x + w >= W - e or y + h >= H - e
        frame_like = False
        if w > 0.70 * W and h > 0.70 * H:
            # a frame keeps its ink at the edges of its box; a big drawing has ink in the middle too
            inner = (lab[y + h // 5:y + h - h // 5, x + w // 5:x + w - w // 5] == i).sum()
            frame_like = inner < 0.05 * a
        if touches or frame_like:
            continue
        keep.append(i)
    if not keep:
        return False, 'nothing left after removing frames'
    big = max(keep, key=lambda i: st[i][4])
    bx, by, bw, bh = st[big][:4]
    if max(bw, bh) < 0.40 * W:
        return False, 'main drawing too small or broken into pieces'
    # keep parts near the main figure (eggs, ground, leaves), drop far specks
    pad = int(0.12 * W)
    sel = [i for i in keep if st[i][0] < bx + bw + pad and st[i][0] + st[i][2] > bx - pad and
           st[i][1] < by + bh + pad and st[i][1] + st[i][3] > by - pad]
    def inside(i):
        x, y, w, h = st[i][:4]
        return x >= bx and y >= by and x + w <= bx + bw and y + h <= by + bh
    # parts inside the main figure (eyes, spots) stay; outside it only real objects (eggs, trees), no specks
    sel = [i for i in sel if inside(i) or st[i][4] >= 0.03 * st[big][4]]
    mask = np.isin(lab, sel) & (ink > 0)
    if st[big][4] < 0.35 * sum(st[i][4] for i in sel) and len(sel) > 12:
        return False, 'drawing broken into many pieces'
    out = np.full_like(g, 255)
    out[mask] = g[mask]
    ys, xs = np.where(mask)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    fw, fh = x1 - x0, y1 - y0
    if max(fw, fh) < 0.35 * W:
        note = 'drawing is small after cleanup'
    else:
        note = ''
    # re-center with a white margin
    s = int(max(fw, fh) * 1.3)  # drawing fills about 77%: the page builders treat anything over 85% as a frame
    canvas = np.full((s, s), 255, np.uint8)
    ox, oy = (s - fw) // 2, (s - fh) // 2
    canvas[oy:oy + fh + 1, ox:ox + fw + 1] = out[y0:y1 + 1, x0:x1 + 1]
    canvas = cv2.resize(canvas, (size, size), interpolation=cv2.INTER_CUBIC)
    if dst:
        cv2.imwrite(dst, canvas)
    return True, note


def clean_and_check(f):
    """Cut away frames, borders and specks (isolate), keep the cleaned picture if it passes, return problems."""
    import cv2
    tmp = f + '.clean.png'
    ok, note = isolate(f, tmp)
    probs = qc_one(tmp) if ok else []
    if ok and not note and not probs:
        cv2.imwrite(f, cv2.imread(tmp, cv2.IMREAD_GRAYSCALE), [cv2.IMWRITE_WEBP_QUALITY, 95])
        os.remove(tmp)
        # tell the page builders this picture is already cleaned, so their frame cutters leave it alone
        lst = os.path.join(os.path.dirname(f), 'cleaned.txt')
        have = set(open(lst).read().split()) if os.path.exists(lst) else set()
        key = os.path.basename(f).rsplit('.', 1)[0]
        if key not in have:
            with open(lst, 'a') as fh:
                fh.write(key + '\n')
        return []
    if os.path.exists(tmp):
        os.remove(tmp)
    return [note] if note else (probs or qc_one(f))


def qc_one(path, final=False):
    """Checks a machine can do. Returns a list of problems.

    The full list of what a person checks by eye is in skills/coloring-page-checker/SKILL.md.
    These catch the problems Dr. Bizanti flagged on the first books that show up as numbers:
    frames, solid black fills, gray patches, pictures that end in a hard cut line, and the gray
    paper edge Qwen sometimes leaves around the page. final=True checks a finished page from
    prep/ (after the frame was cropped), so a gray edge there is a problem, not something to crop.
    """
    import numpy as np
    from PIL import Image
    from scipy import ndimage as ndi
    g = np.asarray(Image.open(path).convert('L').resize((512, 512)), dtype=np.float32)
    probs = []
    rim = np.r_[g[:16].ravel(), g[-16:].ravel(), g[:, :16].ravel(), g[:, -16:].ravel()]
    if ((rim > 60) & (rim < 200)).mean() > 0.5:
        if final:
            probs.append('gray paper edge left around the picture')
        # Qwen often draws the page as a sheet of paper on a gray table. The toolkit's deframe step
        # crops that away, so judge only the middle of the sheet.
        g = g[103:409, 103:409]
    dark = g < 100
    mid = (g >= 100) & (g < 200)
    ink = dark.mean()
    if ink < 0.015:
        probs.append('almost empty')
    if ink > 0.30:
        probs.append(f'too much black ({ink:.0%})')
    if mid.mean() > 0.10:
        probs.append(f'gray shading ({mid.mean():.0%})')
    b = 12
    edges = [dark[:b].mean(1), dark[-b:].mean(1), dark[:, :b].mean(0), dark[:, -b:].mean(0)]
    if sum(1 for e in edges if e.max() > 0.6) >= 3:
        probs.append('frame or border')
    # Solid black: what is left after shaving 7 pixels off every line. Outlines vanish, filled
    # wheels, legs, trees and windows stay. (His notes: Utahraptor legs, tractor wheel, mud puddle.)
    er = ndi.binary_erosion(dark, structure=np.ones((15, 15)))
    lab, n = ndi.label(er)
    if n and np.bincount(lab.ravel())[1:].max() / dark.size > 0.009:
        probs.append('large solid black area (wheel, leg, tree or window filled in?)')
    # Gray patches: flat gray areas a child cannot color over cleanly. The pink-gray cheek blush is
    # lighter than 205 and passes.
    gray = ndi.binary_erosion((g >= 110) & (g < 205), structure=np.ones((5, 5)))
    lab, n = ndi.label(gray)
    if n and np.bincount(lab.ravel())[1:].max() / dark.size > 0.0015:
        probs.append('gray patch inside the drawing')
    # Hard cut line: the drawing stops in a straight line short of the page edge, cutting through
    # legs, grass or wheels. (His notes: tractor top, school bus and crane bottoms, palm tree top.)
    h = dark.shape[0]
    for side, M in (('bottom', dark), ('top', dark[::-1]), ('right', dark.T), ('left', dark.T[::-1])):
        rows = np.where(M.any(1))[0]
        if not len(rows) or rows[-1] >= h - 6:
            continue
        last = rows[-1]
        cuts = max(int((np.diff(M[r].astype(int)) == 1).sum() + M[r][0]) for r in (last, last - 1))
        if cuts >= 6:
            probs.append(f'cut off in a straight line at the {side}')
    return probs


def recheck(a):
    """Final check of a built book: every page in prep/ with final=True. Writes qc_final.json."""
    d = os.path.join(BOOKS, a.key, 'prep')
    if not os.path.isdir(d):
        raise SystemExit(f'No finished pages for {a.key} yet. Run build first.')
    rep = {}
    for f in sorted(os.listdir(d)):
        if f.endswith('.png'):
            p = qc_one(os.path.join(d, f), final=True)
            if p:
                rep[f[:-4]] = p
    save(os.path.join(BOOKS, a.key, 'qc_final.json'), {'date': str(today()), 'flagged': rep,
         'note': 'Machine flags only. Do the full-size eye check in skills/coloring-page-checker/SKILL.md too.'})
    print(f'{len(rep)} pages flagged in {a.key}')
    for k, v in rep.items():
        print(f'  {k}: {", ".join(v)}')
    return rep


def qc(a):
    if a.key in LEGACY:
        print(f'{a.key}: redrawn pages only; the Checker looks at them after factory/redraw.py apply rebuilds the book')
        return
    d = os.path.join(BOOKS, a.key)
    sys_path_toolkit()
    from common import load_subjects
    rep, bad, missing = {}, [], []
    for k, _, _ in load_subjects(a.key):
        src = next((p for p in (f'{d}/fixed/{k}.png', f'{d}/raw/{k}.webp', f'{d}/raw/{k}.png') if os.path.exists(p)), None)
        if not src:
            missing.append(k); continue
        p = qc_one(src)
        rep[k] = p
        if p:
            bad.append(k)
    save(os.path.join(d, 'qc.json'), {'date': str(today()), 'missing': missing, 'flagged': {k: rep[k] for k in bad}})
    print(f'{len(rep)} checked, {len(bad)} flagged, {len(missing)} missing')
    for k in bad:
        print(f'  {k}: {", ".join(rep[k])}')
    if not missing and not bad:
        set_stage(a.key, 'checked', by='inspector')
    elif bad:
        print('Redo the flagged ones: python3 factory/factory.py images', a.key, '--live --only', ' '.join(bad))
    return bad, missing


# ---------------------------------------------------------------- Builder and Packer

def build(a):
    subprocess.run([sys.executable, os.path.join(TOOLKIT, 'build_book.py'), a.key, 'all'], check=True, cwd=REPO)
    set_stage(a.key, 'built', by='builder')


UPLOAD_STEPS = """How to put "{title}" on Amazon KDP (about 20 minutes)

Before you start: download this book's folder and unzip it. You need 2 files from it:
  {interior}
  {cover}
and the text file Listing_text.txt (copy and paste from it).

1. Go to kdp.amazon.com and sign in.
2. Click "+ Create" at the top, then under Paperback click "Create paperback".

Tab 1, Paperback Details
3. Language: English.
4. Book Title: paste the TITLE line from Listing_text.txt. Subtitle: paste the SUBTITLE line (leave empty if there is none).
5. Series: click "Add series details", choose "Little Artist Coloring Club" from your existing series, then Add.
6. Author: your pen name, the same as on your other books.
7. Description: paste everything under DESCRIPTION.
8. Publishing Rights: "I own the copyright and I hold necessary publishing rights."
9. Primary audience: Sexually explicit content "No". Reading age: {ages_from} to {ages_to}.
10. Categories: click "Choose categories" and pick the 3 under CATEGORIES (use the search box in that window).
11. Keywords: paste the 7 lines under KEYWORDS, one per box.
12. Leave "Low-content book" unticked. Click "Save and Continue".

Tab 2, Paperback Content
13. Print ISBN: "Get a free KDP ISBN", then "Assign ISBN".
14. Print Options: Black & white interior with White paper. Trim size: 8.5 x 11 in. Bleed: "No Bleed". Cover finish: Glossy.
15. Manuscript: "Upload paperback manuscript" and pick {interior}.
16. Book Cover: "Upload a cover you already have" and pick {cover}.
17. AI-Generated Content: "Yes". Images: tick it, choose "Many AI-generated images with extensive editing", tool: Qwen-Image.
18. Click "Launch Previewer". Wait for it to load. If it lists no problems, click "Approve". Then "Save and Continue".

Tab 3, Paperback Rights & Pricing
19. Territories: All territories. Primary marketplace: Amazon.com.
20. Price: {price} in USD. Let the other countries fill in by themselves.
21. Leave "Expanded Distribution" off.
22. Click "Publish Your Paperback Book" when you are ready. This step is yours. Amazon reviews it in up to 72 hours.

When it is done, tell me "uploaded {title}" and I'll mark it in the tracker.
"""


def package(a):
    if a.key in LEGACY:
        print(f'{a.key}: built by factory/redraw.py apply (it needs the private dedication), not here')
        return
    sys_path_toolkit()
    from common import load_book, book_dir
    subprocess.run([sys.executable, os.path.join(TOOLKIT, 'build_book.py'), a.key, 'all'] if a.rebuild else
                   [sys.executable, '-c', f"import sys; sys.path.insert(0, {TOOLKIT!r}); import build_book as b; b.package({a.key!r})"],
                   check=True, cwd=REPO)
    bk, d = load_book(a.key), book_dir(a.key)
    s = bk['title'].replace('&', 'and').replace('!', '').replace(' ', '_')
    lo, hi = (bk['ages'].split('-') + [''])[:2]
    steps = UPLOAD_STEPS.format(title=bk['title'], interior=f'{s}_KDP_Interior_8.5x11.pdf', cover=f'{s}_KDP_Cover_Full_Wrap.pdf',
                                ages_from=lo, ages_to=hi, price=bk['listing'].get('price', '$9.99'))
    with open(os.path.join(d, 'out', 'KDP_Upload_Steps.txt'), 'w') as f:
        f.write(steps)
    import zipfile
    z = os.path.join(d, 'out', f'{bk["title"]} - FINAL.zip')
    with zipfile.ZipFile(z, 'a') as zf:
        if f'{s}/KDP_Upload_Steps.txt' not in zf.namelist():
            zf.write(os.path.join(d, 'out', 'KDP_Upload_Steps.txt'), f'{s}/KDP_Upload_Steps.txt')
    set_stage(a.key, 'packaged', by='packer')
    print('package ready:', os.path.relpath(z, REPO))


# ---------------------------------------------------------------- Ledger

def summary():
    T, N = tracker(), niches()
    goal = N['goal_books']
    books = T['books']
    by = lambda st: sum(1 for b in books if b['stage'] == st)
    done = sum(1 for b in books if b['stage'] in DONE)
    left = max(0, goal - done)
    weeks = math.ceil(left / N['books_per_week'])
    nm = {n['id']: n for n in N['niches']}
    per = []
    for n in N['niches']:
        bs = [b for b in books if b['niche'] == n['id']]
        per.append({'id': n['id'], 'name': n['name'], 'ages': n['ages'], 'target': len(n['slots']),
                    'live': sum(1 for b in bs if b['stage'] == 'live'),
                    'in_review': sum(1 for b in bs if b['stage'] == 'in_review'),
                    'started': len(bs)})
    nxt = [b for b in books if b['stage'] in ('planned', 'pictures', 'checked')]
    waiting = [b for b in books if b['stage'] in ('built', 'packaged')]
    return {'updated': T['updated'], 'goal': goal, 'books_per_week': N['books_per_week'],
            'live': by('live'), 'in_review': by('in_review'), 'uploaded': by('uploaded'), 'done': done,
            'waiting_for_upload': [{'key': b['key'], 'title': b['title']} for b in waiting],
            'in_progress': [{'key': b['key'], 'title': b['title'], 'stage': b['stage'], 'week': b.get('planned_week', '')} for b in nxt],
            'weeks_left': weeks, 'finish_by': str(today() + dt.timedelta(weeks=weeks)),
            'niches': per,
            'books': [{k: b.get(k, '') for k in ('key', 'title', 'niche', 'ages', 'stage', 'paperback', 'kindle', 'price',
                                                 'asin', 'amazon_url', 'planned_week', 'publish_date', 'live_by', 'drive_url',
                                                 'pdf_url')}
                      | {'niche_name': nm.get(b['niche'], {}).get('name', b['niche']),
                         'cover': f"series/shelf/{b['key']}.jpg" if os.path.exists(os.path.join(REPO, 'series', 'shelf', f"{b['key']}.jpg")) else ''}
                      for b in books],
            'agents': agents_now(books),
            'calendar': load(CALENDAR)['books'] if os.path.exists(CALENDAR) else []}


def agents_now(books):
    path = os.path.join(FACTORY, 'agents.json')
    if not os.path.exists(path):
        return []
    A = load(path)
    out = []
    for ag in A['agents']:
        mine = [b for b in books if b['stage'] in ag.get('stage', [])]
        mine.sort(key=lambda b: b.get('publish_date') or '9999')
        job = f"{mine[0]['title']} ({mine[0]['stage']})" if mine else 'idle'
        if len(mine) > 1:
            job += f" and {len(mine) - 1} more"
        out.append({k: ag.get(k, '') for k in ('id', 'name', 'role', 'runs', 'schedule', 'status', 'doing', 'book', 'last_run')} | {'current_job': job, 'boss': ag['id'] == A.get('boss')})
    return out


def site_fields(b):
    """Extra fields book.sireenai.com shows: a phone-sized cover, subtitle, kind."""
    thumb = os.path.join('series', 'shelf', f"{b['key']}.jpg")
    if os.path.exists(os.path.join(REPO, thumb)):
        b['cover_thumb'] = thumb
    b.setdefault('kind', 'coloring')
    bj = os.path.join(BOOKS, b['key'], 'book.json')
    if os.path.exists(bj) and not b.get('subtitle'):
        sub = load(bj).get('subtitle', '')
        if sub and 'TODO' not in sub:
            b['subtitle'] = sub


AGENT_BUSY = {'idea', 'planned', 'pictures', 'checked', 'built', 'packaged', 'proofed', 'reviewed', 'saved', 'rejected'}


def refresh_agents(books=None, ran=None):
    """Write factory/agents.json in the shape the book site reads:
    status is working, idle, waiting, off or needs_you; doing is one plain line; book is a tracker key."""
    path = os.path.join(FACTORY, 'agents.json')
    if not os.path.exists(path):
        return
    A = load(path)
    books = books if books is not None else tracker()['books']
    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    for ag in A['agents']:
        mine = [b for b in books if b['stage'] in ag.get('stage', [])]
        mine.sort(key=lambda b: b.get('publish_date') or '9999')
        blocked = ag.get('blocked_by', '')
        if ag['id'] == 'mo':
            wait = [b for b in books if b['stage'] == 'awaiting_approval']
            ag['status'] = 'needs_you' if wait else 'idle'
            ag['doing'] = (f"{wait[0]['title']} is ready for you to upload" + (f" and {len(wait) - 1} more" if len(wait) > 1 else '')) if wait \
                else 'Watching the chain; nothing waits for you'
            ag['book'] = wait[0]['key'] if wait else ''
        elif blocked:
            ag['status'], ag['doing'], ag['book'] = 'waiting', blocked, (mine[0]['key'] if mine else '')
        elif mine:
            b = mine[0]
            ag['status'] = 'working' if b['stage'] in AGENT_BUSY or ag['id'] == 'tally' else 'idle'
            ag['doing'] = ag.get('verb', 'Working on') + f" {b['title']}" + (f" and {len(mine) - 1} more" if len(mine) > 1 else '')
            ag['book'] = b['key']
        else:
            ag['status'], ag['doing'], ag['book'] = 'idle', 'Nothing to do right now', ''
        if ran and ran == ag['id']:
            ag['last_run'] = now
        ag.setdefault('last_run', '')
    A['updated'] = now
    save(path, A)


def agent_block(a):
    """Mark an agent as waiting on something (or clear it with an empty reason)."""
    path = os.path.join(FACTORY, 'agents.json')
    A = load(path)
    ag = next((x for x in A['agents'] if x['id'] == a.agent), None)
    if not ag:
        raise SystemExit(f"no agent {a.agent}")
    ag['blocked_by'] = a.reason
    save(path, A)
    refresh_agents(ran=a.agent if a.ran else None)
    print(a.agent, '->', a.reason or 'unblocked')


def jarvis(a):
    T = tracker()
    for b in T['books']:
        site_fields(b)
    save(TRACKER, T)
    refresh_agents(T['books'])
    s = summary()
    out = a.out or os.path.join(FACTORY, 'jarvis_feed.json')
    save(out, s)
    stats()
    print('wrote', out, 'and factory/stats.json')


# ---------------------------------------------------------------- Calendar (3 books a week)

def publish_dates(start, weeks):
    d = start
    out = []
    while len(out) < weeks * len(PUBLISH_DAYS):
        if d.weekday() in PUBLISH_DAYS:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def mark_standby(rows):
    """3 built a week, 2 published (the KDP paperback limit). In each week with 3 books, the last book
    with no season becomes 'standby': built and checked like the rest, then kept to publish in a week
    with no new book. Seasonal books always publish."""
    weeks = {}
    for r in rows:
        d = dt.date.fromisoformat(r['date'])
        weeks.setdefault(d - dt.timedelta(days=d.weekday()), []).append(r)
    for wk in weeks.values():
        for r in wk:
            r['plan'] = 'publish'
        if len(wk) >= 3:
            spare = [r for r in wk if not r.get('season')]
            if spare:
                spare[-1]['plan'] = 'standby'
            elif len(wk) > 2:
                wk[-1]['plan'] = 'standby'  # all seasonal: still only 2 uploads a week
    return rows


def calendar(a):
    """Lay out one book per publish day (Mon, Wed, Fri) for the next N weeks.
    Order: books already built but not uploaded, then books already planned, then seasonal books
    in their window, then the niche with the fewest books. Titles come from niches.json, so when the
    strategy changes niches.json, run this again and the open dates refill."""
    T, N = tracker(), niches()
    start = dt.date.fromisoformat(a.start) if a.start else monday(today())
    dates = publish_dates(start, a.weeks)
    nm = {n['id']: n for n in N['niches']}
    rows = []
    # 1. built, not uploaded; 2. planned or in progress
    first = [b for b in T['books'] if b['stage'] in ('built', 'packaged', 'proofed', 'reviewed', 'saved', 'awaiting_approval', 'approved')]
    then = [b for b in T['books'] if b['stage'] in ('planned', 'pictures', 'checked', 'rejected')]
    queue = [(b['key'], b['title'], b['niche'], b.get('season', ''), b.get('live_by', ''), b['stage']) for b in first + then]
    used = {b['key'] for b in T['books']}
    count = {n['id']: sum(1 for b in T['books'] if b['niche'] == n['id']) for n in N['niches']}
    seasonal = []
    for n in N['niches']:
        for s in n['slots']:
            if s['key'] not in used and s.get('live_by'):
                seasonal.append((dt.date.fromisoformat(s['live_by']), n, s))
    seasonal.sort(key=lambda x: x[0])
    qi = 0
    for d in dates:
        if qi < len(queue):
            k, t, niche, season, live_by, stage = queue[qi]; qi += 1
            rows.append({'date': str(d), 'day': d.strftime('%a'), 'key': k, 'title': t, 'niche': niche,
                         'niche_name': nm.get(niche, {}).get('name', niche), 'season': season, 'live_by': live_by,
                         'stage': stage})
            continue
        pick = None
        for i, (lb, n, s) in enumerate(seasonal):
            # due if the publish date sits between 6 weeks and 1 week before the season's live-by date
            if lb - dt.timedelta(weeks=6) <= d <= lb - dt.timedelta(days=7):
                pick = (n, s); seasonal.pop(i); break
        if not pick:
            opts = []
            for n in N['niches']:
                for s in n['slots']:
                    if s['key'] in used or s.get('live_by'):
                        continue
                    opts.append((count[n['id']], N['niches'].index(n), n, s)); break
            if not opts:
                rows.append({'date': str(d), 'day': d.strftime('%a'), 'key': '', 'title': 'OPEN: add titles to niches.json',
                             'niche': '', 'niche_name': '', 'season': '', 'live_by': '', 'stage': 'idea'})
                continue
            opts.sort(key=lambda x: x[:2])
            pick = opts[0][2:]
        n, s = pick
        used.add(s['key']); count[n['id']] += 1
        rows.append({'date': str(d), 'day': d.strftime('%a'), 'key': s['key'], 'title': s['title'], 'niche': n['id'],
                     'niche_name': n['name'], 'season': s.get('season', ''), 'live_by': s.get('live_by', ''), 'stage': 'idea'})
    mark_standby(rows)
    for r in rows:
        d = dt.date.fromisoformat(r['date'])
        b = d - dt.timedelta(days=4)
        if b.weekday() == 6:
            b -= dt.timedelta(days=1)
        r['build'], r['review'] = str(b), str(d - dt.timedelta(days=1))  # factory draws; Sadik reviews; date = KDP upload
    cal = {'made': str(today()), 'start': str(start), 'weeks': a.weeks, 'publish_days': 'Mon, Wed, Fri',
           'publish_per_week': 2, 'books': rows}
    if a.dry_run:
        for r in rows:
            print(r['date'], r['day'], r['key'] or '-', '|', r['title'], '|', r['niche_name'], r['season'])
        return cal
    save(CALENDAR, cal)
    # stamp publish dates on books already in the tracker
    T = tracker()
    for r in rows:
        b = book_row(T, r['key']) if r['key'] else None
        if b:
            b['publish_date'] = r['date']
    save(TRACKER, T)
    write_calendar_md(cal)
    print(f"calendar: {len(rows)} books from {rows[0]['date']} to {rows[-1]['date']} -> factory/calendar.json, factory/CALENDAR.md")
    return cal


def write_calendar_md(cal):
    lines = ['# Book calendar', '',
             f"One book built every build day (Mon, Wed, Fri), {cal['weeks']} weeks from {cal['start']}. Made {cal['made']}.",
             'Amazon takes 2 new paperbacks a week, so 2 books a week are published and the third is Standby:',
             'built and checked, then kept to publish in a week with no new book. Seasonal books always publish.',
             'The date is the day the book should reach you. Seasonal books are placed so they are live',
             'at least a week before their season. Run `python3 factory/factory.py calendar --weeks 13` to refill.', '',
             '| Date | Day | Book | Niche | Plan | Note |', '|---|---|---|---|---|---|']
    for r in cal['books']:
        note = r['season'] and f"{r['season']}, live by {r['live_by']}" or ''
        if r['stage'] not in ('idea',):
            note = (note + '; ' if note else '') + f"now {r['stage']}"
        plan = 'Standby' if r.get('plan') == 'standby' else 'Publish'
        lines.append(f"| {r['date']} | {r['day']} | {r['title']} | {r['niche_name']} | {plan} | {note} |")
    open(os.path.join(FACTORY, 'CALENDAR.md'), 'w').write('\n'.join(lines) + '\n')


def due(a):
    """Planner: start every calendar book whose date is within --days and is not in the tracker yet."""
    if not os.path.exists(CALENDAR):
        raise SystemExit('No calendar yet. Run: python3 factory/factory.py calendar --weeks 13')
    cal, N = load(CALENDAR), niches()
    nm = {n['id']: n for n in N['niches']}
    horizon = str(today() + dt.timedelta(days=a.days))
    started = []
    for r in cal['books']:
        if not r['key'] or r['date'] > horizon:
            continue
        T = tracker()
        if book_row(T, r['key']):
            continue
        n = nm[r['niche']]
        if not os.path.isdir(os.path.join(BOOKS, r['key'])):
            cmd = [sys.executable, os.path.join(TOOLKIT, 'new_book.py'), r['key'], r['title'], '--ages', n['ages']]
            if n['style'] == 'toddler':
                cmd.append('--toddler')
            if a.dry_run:
                print('would start', r['key'], r['date']); continue
            subprocess.run(cmd, check=True, cwd=REPO)
        T = tracker()
        T['books'].append({'key': r['key'], 'title': r['title'], 'niche': r['niche'], 'ages': n['ages'],
                           'stage': 'planned', 'paperback': 'not_uploaded', 'kindle': 'skip', 'price': N['price'],
                           'asin': '', 'amazon_url': '', 'planned_week': str(monday(dt.date.fromisoformat(r['date'])) - dt.timedelta(days=7)),
                           'publish_date': r['date'], 'season': r.get('season', ''), 'live_by': r.get('live_by', ''),
                           'notes': '', 'history': [{'date': str(today()), 'stage': 'planned', 'by': 'planner'}]})
        T['updated'] = str(today())
        save(TRACKER, T)
        started.append(r['key'])
    print('started:', ' '.join(started) if started else 'nothing new')
    todo = []
    for b in tracker()['books']:
        if b['stage'] != 'planned':
            continue
        d = os.path.join(BOOKS, b['key'])
        words = ''.join(open(os.path.join(d, f)).read() for f in ('book.json', 'subjects.py') if os.path.exists(os.path.join(d, f)))
        if 'TODO' in words or not os.path.exists(os.path.join(d, 'prompts.json')):
            todo.append(f"{b['key']} (publish {b.get('publish_date', '?')})")
    if todo:
        print('Writer next, fill the words for:', ', '.join(todo))


# ---------------------------------------------------------------- Checker, approval, Drive

OUT_FILES = [  # (file pattern in books/KEY/out, name in the Drive folder)
    ('{s}_KDP_Interior_8.5x11.pdf', '{t} - Print PDF (blank page behind each picture).pdf'),
    ('{s}_Interior_No_Blank_Pages_8.5x11.pdf', '{t} - Digital PDF (no blank pages).pdf'),
    ('{s}_KDP_Cover_Full_Wrap.pdf', '{t} - Cover full wrap (paperback).pdf'),
    ('{s}_KDP_Cover_Full_Wrap_No_Blank_Pages.pdf', '{t} - Cover full wrap (no-blank version).pdf'),
    ('{s}_Front_Cover.png', '{t} - Front cover.png'),
    ('{s}_Front_Cover.jpg', '{t} - Front cover.jpg'),
    ('{s}_Back_Cover.png', '{t} - Back cover.png'),
    ('{s}_Back_Cover.jpg', '{t} - Back cover.jpg'),
    ('{s}_Cover_Preview.png', '{t} - Cover preview.png'),
    ('Listing_text.txt', '{t} - Listing text.txt'),
    ('KDP_Upload_Steps.txt', '{t} - KDP upload steps.txt'),
]


def files(a):
    """Print the files the Saver uploads to Drive, with their Drive names, as JSON."""
    sys_path_toolkit()
    from common import load_book, book_dir
    d = book_dir(a.key)
    try:
        bk = load_book(a.key)
    except Exception:  # older books (Dinosaurs, Things That Go) have no book.json
        bk = {'title': book_row(tracker(), a.key)['title']}
    s = bk['title'].replace('&', 'and').replace('!', '').replace(' ', '_')
    title = bk['title']
    rows = []
    for src, name in OUT_FILES:
        f = os.path.join(d, 'out', src.format(s=s))
        rows.append({'file': os.path.relpath(f, REPO), 'drive_name': name.format(t=bk['title']), 'exists': os.path.exists(f)})
    print(json.dumps({'book': a.key, 'drive_folder': f"{DRIVE_BOOKS} > {title}", 'files': rows}, indent=2))


def approve(a):
    """Sadik uploads by hand now (factory/KDP_UPLOAD.md). When he says he uploaded a book, mark it in review."""
    b = set_stage(a.key, 'in_review', by='sadik', paperback='in_review')
    print(f"{b['title']}: uploaded by Sadik, now in KDP review. Mark it live with: set {a.key} live --asin ASIN --url URL")


def reject(a):
    b = set_stage(a.key, 'rejected', by='sadik', notes=a.note)
    print(f"{b['title']}: sent back. Note: {a.note}")


def mo_feed():
    """What Mo needs: books waiting for Sadik's yes (with the Drive link) and the latest sales line."""
    T = tracker()
    wait = [{'key': b['key'], 'title': b['title'], 'drive_url': b.get('drive_url', ''), 'pdf_url': b.get('pdf_url', ''),
             'since': next((h['date'] for h in reversed(b.get('history', [])) if h['stage'] == 'awaiting_approval'), '')}
            for b in T['books'] if b['stage'] == 'awaiting_approval']
    last = load(STRATEGY_LINE) if os.path.exists(STRATEGY_LINE) else {}
    return {'updated': str(today()), 'waiting_for_your_yes': wait, 'strategy_day': last.get('date', ''),
            'strategy_today': last.get('line', ''),
            'message_hint': 'If waiting_for_your_yes is not empty, WhatsApp Sadik once per book: title, the drive_url of its '
                            'folder, that it is ready for him to look over and upload to KDP, and the checklist '
                            'factory/KDP_UPLOAD.md. He tells the book-ai-projects chat "uploaded <title>" when done.'}


# ---------------------------------------------------------------- Pipeline sheet and daily counts

PLAIN = {'idea': 'Idea', 'planned': 'Pages written', 'pictures': 'Drawing pictures', 'checked': 'Pictures pass machine check',
         'built': 'Built', 'packaged': 'Built, waiting for Checker', 'proofed': 'Checker passed, waiting for Reviewer',
         'reviewed': 'Reviewer passed, saving to Drive', 'saved': 'In Drive', 'awaiting_approval': 'Ready for you to upload',
         'approved': 'Ready for you to upload', 'rejected': 'Sent back for redraw', 'uploading': 'Uploading',
         'uploaded': 'Uploaded, in KDP review', 'in_review': 'Uploaded, in KDP review', 'live': 'Live on Amazon'}
NEXT = {'idea': 'Scout and Writer start it 6 days before its date', 'planned': 'Artist draws it on the next 6 AM run',
        'pictures': 'Artist finishes drawing', 'checked': 'Builder makes the PDFs and covers',
        'built': 'Checker looks at every page', 'packaged': 'Checker looks at every page',
        'proofed': 'Reviewer gives it a second look', 'reviewed': 'Saver puts it in Drive',
        'saved': 'Mo tells you it is ready', 'awaiting_approval': 'You look it over and upload it on KDP',
        'approved': 'You upload it on KDP', 'rejected': 'Artist redraws the pages on the next 6 AM run',
        'uploading': 'You finish the upload', 'uploaded': 'Amazon reviews it (up to 72 hours)',
        'in_review': 'Amazon reviews it (up to 72 hours)', 'live': 'Tally tracks sales daily'}
FMT = {'not_uploaded': 'Not yet', 'skip': 'Not planned', 'in_review': 'In review', 'live': 'Live'}
OLD_DIRS = {'dinosaurs': 'dino', 'things-that-go': 'veh'}


def picture_count(key):
    d = os.path.join(BOOKS, OLD_DIRS.get(key, key))
    for sub in ('prep', 'raw'):
        f = os.path.join(d, sub)
        if os.path.isdir(f):
            n = sum(1 for x in os.listdir(f) if x.lower().endswith(('.png', '.webp', '.jpg')) and 'cover' not in x.lower())
            if n:
                return min(n, 50)
    return 0


def pipeline_rows():
    T, N = tracker(), niches()
    nm = {n['id']: n for n in N['niches']}
    tb = {b['key']: b for b in T['books']}
    cal = load(CALENDAR)['books'] if os.path.exists(CALENDAR) else []
    in_cal = {c['key'] for c in cal}
    first = [b for b in T['books'] if b['key'] not in in_cal]
    first.sort(key=lambda b: (b.get('history') or [{}])[0].get('date', ''))
    order = [(b.get('publish_date', ''), b['key']) for b in first] + [(c['date'], c['key']) for c in cal]
    art = next((a for a in load(os.path.join(FACTORY, 'agents.json'))['agents'] if a['id'] == 'artist'), {}) \
        if os.path.exists(os.path.join(FACTORY, 'agents.json')) else {}
    rows = []
    for i, (date, key) in enumerate(order, 1):
        b = tb.get(key) or next(c for c in cal if c['key'] == key)
        st = b.get('stage', 'idea')
        hist = {h['stage'] for h in b.get('history', [])}
        d = dt.date.fromisoformat(date) if date else None
        n = nm.get(b.get('niche', ''), {})
        note = NEXT.get(st, '')
        soon = d is not None and (d - today()).days <= 6
        if art.get('blocked_by') and (st in ('planned', 'pictures', 'rejected') or (st == 'idea' and soon)):
            note = 'Waiting for the Hugging Face token on GitHub'
        if b.get('notes') and st not in ('live', 'in_review'):
            note = b['notes']
        cplan = next((c.get('plan', '') for c in cal if c['key'] == key), '')
        if cplan == 'standby' and st not in ('live', 'in_review', 'uploaded'):
            note = 'Standby: build and check, then keep it to publish in a week with no new book. ' + note
        if d and d < today() and st not in ('awaiting_approval', 'approved', 'uploaded', 'in_review', 'live'):
            note = 'Behind its date. ' + note
        rows.append({
            'No': i, 'Publish date': date, 'Day': d.strftime('%a') if d else '',
            'Plan': 'Standby' if cplan == 'standby' else ('Publish' if cplan else ''),
            'Book': b.get('title', key), 'Key': key,
            'Series': n.get('name', b.get('niche', '')), 'Ages': b.get('ages') or n.get('ages', ''),
            'Season': b.get('season', ''), 'Price': b.get('price', '$9.99'),
            'Stage': PLAIN.get(st, st), 'Pictures (of 50)': picture_count(key) or ('' if st in ('live', 'in_review') else 0),
            'Checker': 'Passed' if hist & {'proofed', 'reviewed', 'saved', 'awaiting_approval'} else
                       ('Made before the checker' if st in ('live', 'in_review') else ''),
            'Reviewer': 'Passed' if hist & {'reviewed', 'saved', 'awaiting_approval'} else
                        ('Made before the reviewer' if st in ('live', 'in_review') else ''),
            'Drive folder': b.get('drive_url', ''), 'Paperback': FMT.get(b.get('paperback', ''), b.get('paperback', '')),
            'Kindle': FMT.get(b.get('kindle', ''), b.get('kindle', '')),
            'ASIN': b.get('asin', ''), 'Amazon link': b.get('amazon_url', ''), 'Next step': note})
    return rows


def pipeline(a):
    """factory/pipeline.csv: every book, live and planned, one row each, for the pipeline sheet."""
    import csv
    rows = pipeline_rows()
    out = a.out or os.path.join(FACTORY, 'pipeline.csv')
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print('wrote', out, len(rows), 'books')


def stats(a=None):
    """factory/stats.json: daily counts for the dashboard. Counts only; sales and money go to sireenai-hub."""
    T, N = tracker(), niches()
    books = T['books']
    cal = load(CALENDAR)['books'] if os.path.exists(CALENDAR) else []
    tb = {b['key']: b for b in books}
    st = lambda k: tb.get(k, {}).get('stage') or next((c['stage'] for c in cal if c['key'] == k), 'idea')
    keys = list(dict.fromkeys([b['key'] for b in books] + [c['key'] for c in cal]))
    group = {'live': {'live'}, 'in_review': {'in_review', 'uploaded'},
             'ready_to_upload': {'awaiting_approval', 'approved', 'saved'},
             'in_progress': {'planned', 'pictures', 'checked', 'built', 'packaged', 'proofed', 'reviewed', 'rejected'},
             'ideas': {'idea'}}
    count = lambda ks, g: sum(1 for k in ks if st(k) in group[g])
    series = []
    for n in N['niches']:
        ks = [k for k in keys if (tb.get(k) or next((c for c in cal if c['key'] == k), {})).get('niche') == n['id']]
        series.append({'id': n['id'], 'name': n['name'], 'ages': n['ages'], 'total': len(ks)} | {g: count(ks, g) for g in group})
    t = today()
    wk = t - dt.timedelta(days=t.weekday())
    this_week = [{'date': c['date'], 'title': c['title'], 'stage': PLAIN.get(st(c['key']), st(c['key']))}
                 for c in cal if wk <= dt.date.fromisoformat(c['date']) < wk + dt.timedelta(days=7)]
    behind = [c['title'] for c in cal if dt.date.fromisoformat(c['date']) < t
              and st(c['key']) not in group['live'] | group['in_review'] | group['ready_to_upload']]
    nxt = next((c for c in cal if dt.date.fromisoformat(c['date']) >= t), None)
    S = {'updated': str(t), 'books_per_week': N.get('books_per_week', 3), 'publish_per_week': 2,
         'total_planned': len(keys),
         'standby': sum(1 for c in cal if c.get('plan') == 'standby' and st(c['key']) not in group['live'] | group['in_review'])}
    S |= {g: count(keys, g) for g in group}
    S |= {'series': series, 'due_this_week': this_week, 'behind': behind,
          'next_due': {'date': nxt['date'], 'title': nxt['title']} if nxt else {},
          'note': 'Counts only. Copies sold and money are in the private sireenai-hub book/public/data/sales.json.'}
    save(os.path.join(FACTORY, 'stats.json'), S)
    if a is not None:
        print(json.dumps({k: S[k] for k in ('live', 'in_review', 'ready_to_upload', 'in_progress', 'ideas', 'behind')}))
    return S


# ---------------------------------------------------------------- Sales

def sales(a):
    """Add one day of Amazon numbers for one book. Sales and money never go in this public repo:
    pass --hub with the path of sireenai-hub's book/public/data/sales.json (private, password-locked site).
    The history lives next to it as sales_history.json. Only the day's strategy line goes to mo_feed.json here."""
    if not a.hub:
        raise SystemExit('pass --hub /path/to/sireenai-hub/book/public/data/sales.json (sales stay out of this public repo)')
    hist_path = os.path.join(os.path.dirname(a.hub), 'sales_history.json')
    S = load(hist_path) if os.path.exists(hist_path) else {'days': []}
    day = a.date or str(today())
    row = next((r for r in S['days'] if r['date'] == day), None)
    if not row:
        row = {'date': day, 'books': {}, 'summary': ''}
        S['days'].append(row)
    rec = row['books'].setdefault(a.key, {})
    for k in ('bsr', 'reviews', 'rating', 'price', 'units', 'royalty'):
        v = getattr(a, k)
        if v is not None:
            rec[k] = v
    if a.summary:
        row['summary'] = a.summary
    save(hist_path, S)
    # the shape book.sireenai.com reads, from each book's latest numbers
    latest = {}
    for r in S['days']:
        for k, v in r['books'].items():
            latest.setdefault(k, {}).update(v)
    units = {k: sum(r['books'].get(k, {}).get('units', 0) or 0 for r in S['days']) for k in latest}
    roy = {k: round(sum(r['books'].get(k, {}).get('royalty', 0) or 0 for r in S['days']), 2) for k in latest}
    rows = [{'key': k, 'units': units[k], 'royalty_usd': roy[k], 'reviews': v.get('reviews', 0), 'rating': v.get('rating', 0),
             'bsr': v.get('bsr', 0)} for k, v in latest.items()]
    out = {'updated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'totals': {'units': sum(r['units'] for r in rows), 'royalty_usd': round(sum(r['royalty_usd'] for r in rows), 2),
                      'reviews': sum(r['reviews'] for r in rows)},
           'books': rows, 'strategy_today': S['days'][-1].get('summary', '') if S['days'] else ''}
    save(a.hub, out)
    if a.summary:
        M = load(STRATEGY_LINE) if os.path.exists(STRATEGY_LINE) else {}
        M.update({'date': day, 'line': a.summary})
        save(STRATEGY_LINE, M)
        save(os.path.join(FACTORY, 'mo_feed.json'), mo_feed())
    refresh_agents(ran='tally')
    print(day, a.key, rec)


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest='cmd', required=True)
    sp.add_parser('status')
    x = sp.add_parser('scout'); x.add_argument('file')
    x = sp.add_parser('next'); x.add_argument('--n', type=int, default=2); x.add_argument('--week'); x.add_argument('--dry-run', action='store_true')
    x = sp.add_parser('ready'); x.add_argument('--days', type=int, default=6)
    x = sp.add_parser('calendar'); x.add_argument('--weeks', type=int, default=13); x.add_argument('--start'); x.add_argument('--dry-run', action='store_true')
    x = sp.add_parser('due'); x.add_argument('--days', type=int, default=6); x.add_argument('--dry-run', action='store_true')
    x = sp.add_parser('files'); x.add_argument('key')
    x = sp.add_parser('approve'); x.add_argument('key')
    x = sp.add_parser('uploaded', help='Sadik uploaded it to KDP: mark it in review'); x.add_argument('key')
    x = sp.add_parser('reject'); x.add_argument('key'); x.add_argument('--note', required=True)
    x = sp.add_parser('sales'); x.add_argument('key'); x.add_argument('--date')
    for k in ('bsr', 'reviews', 'units'): x.add_argument('--' + k, type=int)
    for k in ('rating', 'price', 'royalty'): x.add_argument('--' + k, type=float)
    x.add_argument('--summary'); x.add_argument('--hub', help="path to sireenai-hub's book/public/data/sales.json")
    x = sp.add_parser('agent', help='mark an agent as waiting on something; empty reason clears it')
    x.add_argument('agent'); x.add_argument('reason'); x.add_argument('--ran', action='store_true')
    x = sp.add_parser('prompts'); x.add_argument('key')
    x = sp.add_parser('images'); x.add_argument('key'); x.add_argument('--live', action='store_true'); x.add_argument('--only', nargs='*')
    x = sp.add_parser('qc'); x.add_argument('key')
    x = sp.add_parser('recheck'); x.add_argument('key')
    x = sp.add_parser('build'); x.add_argument('key')
    x = sp.add_parser('package'); x.add_argument('key'); x.add_argument('--rebuild', action='store_true')
    x = sp.add_parser('set'); x.add_argument('key'); x.add_argument('stage')
    x.add_argument('--paperback'); x.add_argument('--kindle'); x.add_argument('--asin'); x.add_argument('--url')
    x.add_argument('--drive-url'); x.add_argument('--pdf-url'); x.add_argument('--note'); x.add_argument('--by', default='sadik')
    x = sp.add_parser('jarvis'); x.add_argument('--out')
    x = sp.add_parser('pipeline'); x.add_argument('--out')
    sp.add_parser('stats')
    a = p.parse_args()
    if a.cmd == 'set':
        b = set_stage(a.key, a.stage, by=a.by, paperback=a.paperback, kindle=a.kindle, asin=a.asin, amazon_url=a.url,
                      drive_url=a.drive_url, pdf_url=a.pdf_url, notes=a.note)
        print(f"{b['title']}: {b['stage']}")
        return
    {'status': status, 'scout': scout, 'next': next_titles, 'prompts': prompts, 'images': images, 'qc': qc, 'recheck': recheck,
     'build': build, 'package': package, 'jarvis': jarvis, 'ready': ready_key, 'calendar': calendar, 'due': due,
     'files': files, 'approve': approve, 'uploaded': approve, 'pipeline': pipeline, 'stats': stats, 'reject': reject, 'sales': sales, 'agent': agent_block}[a.cmd](a)


if __name__ == '__main__':
    main()
