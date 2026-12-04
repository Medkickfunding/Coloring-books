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
STAGES = ['idea', 'planned', 'pictures', 'checked', 'built', 'packaged', 'uploaded', 'in_review', 'live']
DONE = {'built', 'packaged', 'uploaded', 'in_review', 'live'}
SPACE = os.environ.get('QWEN_SPACE', 'mcp-tools/Qwen-Image')
STEPS = int(os.environ.get('QWEN_STEPS', '16'))
LEAD_WEEKS = 3          # start a seasonal book this many weeks before its live_by date

STYLE = ('kids coloring book page, {what}, kawaii, bold thick black outlines, big simple shapes, '
         'pure white background, no shading, no gray, no text{extra}')
NEG = 'border, frame, text, letters, shading, gray fill, black background, screentone, extra limbs, extra eyes'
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
    T['updated'] = str(today())
    save(TRACKER, T)
    save(os.path.join(FACTORY, 'jarvis_feed.json'), summary())  # Ledger keeps the Jarvis feed current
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
    order = sorted((b for b in T['books'] if b['stage'] in ('planned', 'pictures', 'checked')),
                   key=lambda b: (b.get('planned_week') or '9999', b['key']))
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
    extra = ', one object only, no background' if toddler else ', small stars and hearts around'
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
    c = Client(SPACE, hf_token=tok)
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
    c, api, params = _client()
    ok = fail = 0
    for p, f in todo:
        neg = NEG if 'cover_art' not in f else 'text, letters, watermark, black background, photo'
        kw = {'prompt': p}
        for k, v in (('negative_prompt', neg), ('aspect_ratio', '1:1'), ('num_inference_steps', STEPS),
                     ('randomize_seed', True), ('guidance_scale', 4)):
            if k in params:
                kw[k] = v
        for attempt in range(3):
            try:
                _save_result(c.predict(api_name=api, **kw), f)
                ok += 1
                print('made', os.path.relpath(f, REPO), flush=True)
                break
            except Exception as e:
                msg = str(e)
                print(f'  try {attempt + 1} failed for {os.path.basename(f)}: {msg[:160]}', flush=True)
                if 'quota' in msg.lower():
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
    if have:
        set_stage(key, 'pictures', by='artist')


# ---------------------------------------------------------------- Inspector

def qc_one(path):
    """Cheap checks a person would catch at a glance. Returns a list of problems."""
    import numpy as np
    from PIL import Image
    g = np.asarray(Image.open(path).convert('L').resize((512, 512)), dtype=np.float32)
    probs = []
    # Qwen often draws the page as a sheet of paper on a gray table. The toolkit's deframe step
    # crops that away, so judge only the middle of the sheet in that case.
    rim = np.r_[g[:16].ravel(), g[-16:].ravel(), g[:, :16].ravel(), g[:, -16:].ravel()]
    if ((rim > 60) & (rim < 200)).mean() > 0.5:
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
    return probs


def qc(a):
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
        per.append({'id': n['id'], 'name': n['name'], 'ages': n['ages'], 'target': N['books_per_niche'],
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
                                                 'asin', 'amazon_url', 'planned_week', 'live_by')} | {'niche_name': nm[b['niche']]['name']}
                      for b in books]}


def jarvis(a):
    s = summary()
    out = a.out or os.path.join(FACTORY, 'jarvis_feed.json')
    save(out, s)
    print('wrote', out)


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest='cmd', required=True)
    sp.add_parser('status')
    x = sp.add_parser('scout'); x.add_argument('file')
    x = sp.add_parser('next'); x.add_argument('--n', type=int, default=2); x.add_argument('--week'); x.add_argument('--dry-run', action='store_true')
    sp.add_parser('ready')
    x = sp.add_parser('prompts'); x.add_argument('key')
    x = sp.add_parser('images'); x.add_argument('key'); x.add_argument('--live', action='store_true'); x.add_argument('--only', nargs='*')
    x = sp.add_parser('qc'); x.add_argument('key')
    x = sp.add_parser('build'); x.add_argument('key')
    x = sp.add_parser('package'); x.add_argument('key'); x.add_argument('--rebuild', action='store_true')
    x = sp.add_parser('set'); x.add_argument('key'); x.add_argument('stage')
    x.add_argument('--paperback'); x.add_argument('--kindle'); x.add_argument('--asin'); x.add_argument('--url')
    x = sp.add_parser('jarvis'); x.add_argument('--out')
    a = p.parse_args()
    if a.cmd == 'set':
        b = set_stage(a.key, a.stage, by='sadik', paperback=a.paperback, kindle=a.kindle, asin=a.asin, amazon_url=a.url)
        print(f"{b['title']}: {b['stage']}")
        return
    {'status': status, 'scout': scout, 'next': next_titles, 'prompts': prompts, 'images': images, 'qc': qc,
     'build': build, 'package': package, 'jarvis': jarvis, 'ready': ready_key}[a.cmd](a)


if __name__ == '__main__':
    main()
