# The book chain: 3 books a week

## Start of every routine run (fresh session)
1. Attach the repo (add_repo Medkickfunding/Coloring-books with push), clone it, work on main, `git pull` first.
2. `bash series/setup.sh` (fonts and Python packages). Then `sudo mkdir -p /home/claude && sudo ln -sfn "$PWD/book" /home/claude/book`
   (use plain mkdir/ln if there is no sudo). `pdftoppm` is enough to look at pages. If `qpdf` is missing, do not rebuild
   a book here: send it back with `set KEY rejected --note ...` and the GitHub run rebuilds it.
3. A book's files come from the GitHub run, not the repo (PDFs are not committed). Find the newest artifact named
   `kdp-package-KEY`: `gh api "repos/Medkickfunding/Coloring-books/actions/artifacts?name=kdp-package-KEY&per_page=1"`,
   download it with `gh api repos/Medkickfunding/Coloring-books/actions/artifacts/ID/zip > /tmp/KEY.zip`, and unzip it
   into `books/KEY/` (it holds `out/` and `qc.json`; `out/` is git-ignored). Then `factory.py files KEY` finds the files.
   GitHub keeps these 30 days. If there is none for a book at stage `packaged`, post one line and stop for that book.
4. Never start GitHub runs (Run workflow is Sadik's button). Never put sales or money in this repo.

Routine times (New York): planner Sun/Tue/Thu 3:51 PM, checker Mon-Sat 12:47 PM, reviewer Mon-Sat 2:49 PM.
The GitHub factory run is scheduled for 6 AM but GitHub often starts it hours late; a book it finishes after the
checker's time waits for the next day's checker.

One book reaches Sadik for approval every Monday, Wednesday and Friday. Weekends are off.
`factory/CALENDAR.md` lists which book is due on which day for the next 13 weeks.
Mo sits on top: when a book is in Drive and ready, Mo WhatsApps him the folder link. Sadik looks it over and uploads
it to KDP by hand (factory/KDP_UPLOAD.md, about 15 minutes), then tells the chat "uploaded [title]".

```
Scout + Planner + Writer  ->  Artist + Inspector + Builder  ->  Checker  ->  Reviewer + Saver  ->  Mo nudge  ->  Sadik uploads  ->  Tally
 (app routine, Sun/Tue/Thu)    (GitHub, every morning Mon-Sat)   (1 PM)      (3 PM, own session)   (WhatsApp)   (by hand, KDP)    (daily)
                                         ^-------------- any failed page goes back to the Artist ---------------|
```

| Agent | Job | Where it runs | Hands off by |
|---|---|---|---|
| Mo | Boss. WhatsApps Sadik when a book waits for his yes | Mo's hourly check | reads `factory/mo_feed.json` |
| Scout | Reads Amazon best sellers for the next niche, names 3 books to match or beat | Book planner routine | writes `books/KEY/research.md` |
| Planner | Starts each calendar book 6 days before its date | Book planner routine | `factory.py due` |
| Writer | New name, 50 subjects, checked fun facts, listing, cover idea | Book planner routine | `prompts.json` committed to main |
| Artist | 50 pages + cover art with Qwen-Image | GitHub Actions, 6 AM | pictures in `books/KEY/raw` |
| Inspector | Machine check of each picture | GitHub Actions | `qc.json` |
| Builder | Front/back cover, interior WITH blank pages, interior with NO blank pages, page sheets, listing | GitHub Actions | `kdp-package-KEY` artifact |
| Checker | Looks at every page and both covers against the cleanup rules | Book checker routine, 1 PM | stage `packaged` -> `proofed`, or `rejected` |
| Reviewer | Fresh session: complete lines, alignment, page order, accuracy, sellable, print quality; fixes or sends back | Book reviewer routine, 3 PM | stage `proofed` -> `reviewed`, or `rejected` |
| Saver | Makes Drive folder AI business > Books > Title and puts every file in it | Book reviewer routine | stage `awaiting_approval` (ready for Sadik to upload) |
| Sadik | Looks it over, uploads to KDP by hand, says "uploaded [title]" | factory/KDP_UPLOAD.md | `factory.py uploaded KEY` -> `in_review` |
| Tally | Daily counts (published, per series, pipeline), sales rank, reviews, copies, money, one new idea | Book sales routine, 7 PM | `factory/stats.json` (counts) and private sireenai-hub `book/public/data/sales.json` (money) |
| Ledger | Tracker and feeds (Jarvis, Mo, book site) | every stage change | `jarvis_feed.json`, `mo_feed.json` |

Stages: idea, planned, pictures, checked, built, packaged, proofed, reviewed, saved, awaiting_approval (ready for Sadik
to upload), rejected, in_review, live. (approved, uploading, uploaded remain only in older records.)

Pipeline sheet: `python3 factory/factory.py pipeline` writes factory/pipeline.csv, one row per book, live and planned.
Every stage change rewrites it, and factory/stats.json, by itself. The Google Sheet "Book pipeline" in the Drive Books folder
is refreshed from it by the sales routine each evening.

Prompts for each piece: `1_planner.md`, `2_checker.md`, `3_reviewer.md`, `4_sales.md`. Sadik's upload checklist: `factory/KDP_UPLOAD.md`.
Feeds anyone can read (the repo is public):
- https://raw.githubusercontent.com/Medkickfunding/Coloring-books/main/factory/jarvis_feed.json (books, covers, agents, calendar)
- https://raw.githubusercontent.com/Medkickfunding/Coloring-books/main/factory/agents.json (each agent: status, doing, book, schedule, last_run; book.sireenai.com reads it live)
- https://raw.githubusercontent.com/Medkickfunding/Coloring-books/main/factory/mo_feed.json (what waits for Sadik, plus today's idea)
Sales and money are never written here: they go to the private repo sireenai-hub, book/public/data/sales.json.
Mark an agent as stuck with `python3 factory/factory.py agent artist "Waiting for ..."`, clear it with an empty reason.

Drive: AI business (id 1usudYn-tGUmSPTZ-u_PabnVUg7M0H80f) > Books (id 1kOpZV0Jxt1lTD_f5mJYfiIGGIELqaFd3) > one folder per book.

## For Mo (master agent)
The schedule lives in factory/calendar.json (raw: https://raw.githubusercontent.com/Medkickfunding/Coloring-books/main/factory/calendar.json).
Each entry in `books`: `build` = the day the factory draws it, `review` = Sadik's review day, `date` = his KDP upload day,
`plan` = publish or standby (standby books are built and checked, then wait for a week with a free upload slot).
Where a book stands right now: factory/tracker.json `stage` (rejected = being redrawn, awaiting_approval = waiting for his review).
Written feedback for each draft: books/KEY/feedback.md.
