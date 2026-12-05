# The book chain: 3 books a week

One book reaches Sadik for approval every Monday, Wednesday and Friday. Weekends are off.
`factory/CALENDAR.md` lists which book is due on which day for the next 13 weeks.
Mo sits on top: when a book waits for Sadik's yes, Mo WhatsApps him the PDF link.

```
Scout + Planner + Writer  ->  Artist + Inspector + Builder  ->  Checker + Saver  ->  Mo nudge  ->  Sadik's yes  ->  Uploader  ->  Tally
 (app routine, Sun/Tue/Thu)    (GitHub, every morning Mon-Sat)   (app routine, daily)  (WhatsApp)   (in the app)    (his Chrome)   (daily)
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
| Checker | Looks at every page and both covers against the cleanup rules | Book checker routine | stage `packaged` -> `saved`, or `rejected` |
| Saver | Makes Drive folder AI business > Books > Title and puts every file in it | Book checker routine | stage `awaiting_approval` + links |
| Uploader | After Sadik's yes, fills KDP in his Chrome, stops at his steps | A thread the channel starts on his yes | stage `uploaded` |
| Tally | Daily sales rank, reviews, estimated sales, one new idea | Book sales routine | private sireenai-hub `book/public/data/sales.json` |
| Ledger | Tracker and feeds (Jarvis, Mo, book site) | every stage change | `jarvis_feed.json`, `mo_feed.json` |

Stages: idea, planned, pictures, checked, built, packaged, saved, awaiting_approval, approved, rejected, uploading,
uploaded, in_review, live.

Prompts for each piece: `1_planner.md`, `2_checker.md`, `3_uploader.md`, `4_sales.md`.
Feeds anyone can read (the repo is public):
- https://raw.githubusercontent.com/Medkickfunding/Coloring-books/main/factory/jarvis_feed.json (books, covers, agents, calendar)
- https://raw.githubusercontent.com/Medkickfunding/Coloring-books/main/factory/agents.json (each agent: status, doing, book, schedule, last_run; book.sireenai.com reads it live)
- https://raw.githubusercontent.com/Medkickfunding/Coloring-books/main/factory/mo_feed.json (what waits for Sadik, plus today's idea)
Sales and money are never written here: they go to the private repo sireenai-hub, book/public/data/sales.json.
Mark an agent as stuck with `python3 factory/factory.py agent artist "Waiting for ..."`, clear it with an empty reason.

Drive: AI business (id 1usudYn-tGUmSPTZ-u_PabnVUg7M0H80f) > Books (id 1kOpZV0Jxt1lTD_f5mJYfiIGGIELqaFd3) > one folder per book.
