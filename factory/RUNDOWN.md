# How we build the coloring books

The same text is in the Claude Doc "How we build the coloring books". This copy lives with the code.

## What you do now

1. Put your Hugging Face token in GitHub (5 minutes). Steps 1 and 2 in factory/README.md. Until then every morning run stops before making a single picture; 7 runs since Dec 5 made nothing.
2. Run the factory once by hand: github.com/Medkickfunding/coloring-books > Actions > Book factory > Run workflow, type ocean-animals, press the green button.
3. Answer one question in the chat: should the third book each week go out as a hardcover? Amazon lets a new account add 2 paperbacks a week.
4. The book website sign-in (Vercel) is handled in the website task. It tells you when the code box is on your screen.

## The 3-month plan

- 3 books a week, Monday, Wednesday and Friday, 39 books from Dec 16 2026 to Mar 13 2027. Weekends off.
- First: Dinosaurs (Dec 16) and Things That Go (Dec 18), after the redraws in factory/rechecks.
- Valentine books reach you Dec 25 and Dec 28 so they are live by Jan 20. Easter books Jan 11 and Jan 13, live by Feb 20.
- The rest rotates through 4 niches so no niche gets two books in a row: cute animals, unicorns and magic, toddler first coloring, dinosaurs trucks and space.
- Amazon lets us add 2 new paperbacks a week. The third book each week goes live as a Kindle ebook (and a hardcover if you say yes), and its paperback goes up in the next open slot.
- Each book: paperback $9.99, Kindle $4.99 in KDP Select.
- Full list: factory/CALENDAR.md.

## The chain

```
Scout -> Planner -> Writer -> Artist -> Inspector -> Builder -> Checker -> Reviewer -> Saver -> Mo -> You -> Tally
research  picks     names,    50        machine      PDFs,      eye check  second     Drive     WhatsApp  look   sales,
niche     the book  prompts   pictures  check        covers     every page opinion    folder    nudge     over,  numbers,
                                                                                                          upload sheet
```

The Artist, Inspector and Builder run on GitHub every morning Monday to Saturday at 6 AM New York. The Writer, Checker, Reviewer and Tally run as scheduled Claude routines that post in this chat. The Reviewer runs in its own session at 3 PM, after the Checker at 1 PM, so it judges the book with fresh eyes. You upload to KDP yourself, using factory/KDP_UPLOAD.md.

## Step by step

1. Idea. The Scout reads Amazon's kids coloring best sellers and scores niches. The Planner picks the next book from factory/CALENDAR.md six days before its date (seasonal books first).
2. Words. The Writer gives the book a new name and 50 subjects, one checked fun fact or silly line per page, and the Amazon listing. Saved in books/KEY/book.json and subjects.py.
3. Prompts. `factory.py prompts KEY` writes one picture prompt per page into books/KEY/prompts.json. The words come from skills/kids-coloring-interior-style: flat 2D kawaii cartoon, thick outlines, whole subject inside the picture, no black fills. Ages 2-4 get one object and no background; ages 4-8 get a simple scene.
4. Pictures. `factory.py images KEY --live` sends each prompt to Qwen-Image (Alibaba's free picture model) on the Hugging Face page mcp-tools/Qwen-Image, using your token. Pictures land in books/KEY/raw.
5. Machine check. `factory.py qc KEY` flags frames, gray shading and gray patches, solid black fills, hard cut lines and near-empty pages. Flagged pictures are redrawn next run.
6. Interior. The Builder cleans each picture, traces it into sharp lines, places it on an 8.5 x 11 in page with the name and page badge, and adds the 4 front pages. It makes two PDFs: WITH a blank page behind every picture (paperback) and with NO blank pages (ebook).
7. Covers. One more Qwen picture for the cover art, then the cover builder adds the title, badges and back cover with sample pages, following skills/kids-coloring-cover-design. It saves the front and back as PNG and JPG and the full wrap PDF with the spine sized to the page count.
8. Eye check. The Checker runs `factory.py recheck KEY` and looks at every page and both covers at full size against skills/coloring-page-checker (your corrections). Any failure goes back for a redraw.
9. Review. The Reviewer scores six things: lines complete, nothing misaligned, page order and blank backs, accuracy of subjects and words, whether it can sell next to the top 40, and print quality. A fail goes back for a redraw or a rebuild.
10. Drive. The Saver puts every file in Google Drive.
11. Nudge. Mo WhatsApps you that the book is ready to upload, with the Drive folder.
12. KDP. You look it over and upload it yourself, about 15 minutes, following factory/KDP_UPLOAD.md. Then type "uploaded [book]".
13. Tracking. The Ledger moves the book through its stages; Tally posts the daily numbers and refreshes the pipeline sheet.

## Why pictures cost $0

- You already pay for Hugging Face PRO. It includes 40 minutes of free GPU time a day on pages like mcp-tools/Qwen-Image.
- One book is 51 pictures. At about 15 to 25 seconds each that is roughly 15 to 20 minutes, so one book a day fits. (Estimate; the first real run will show the true time.)
- The factory makes at most 55 pictures a run and stops the moment Hugging Face says the day's time is used, or mentions credits or billing. The next morning's run picks up where it stopped. It never buys credits.
- 3 books a week need 3 run days out of 6, which leaves room for redraws.

## The laptop question

Qwen-Image is a 20-billion-part model. It needs a graphics card with about 40 GB of memory, far more than a laptop has, so a laptop would be very slow or fail. The free online route is faster and runs while your laptop is off. The laptop stays a backup: if Hugging Face is down you can open the same Qwen page in your browser and make pictures by hand.

## Where the files go

Google Drive: AI business > Books > [Book title] > 
- [Title] - Interior WITH blank pages (paperback).pdf
- [Title] - Interior NO blank pages (ebook).pdf
- [Title] - Cover full wrap (paperback).pdf
- [Title] - Cover full wrap (no-blank version).pdf
- [Title] - Front cover.png and .jpg
- [Title] - Back cover.png and .jpg
- [Title] - Cover preview.png
- [Title] - Listing text.txt
- [Title] - KDP upload steps.txt

GitHub (public repo Medkickfunding/coloring-books): books/KEY/ holds book.json, subjects.py, prompts.json, raw/ (pictures as made), fixed/ (hand fixes), prep/ (cleaned pages), qc.json and qc_final.json. PDFs are built fresh each run and saved as the run's download (kdp-package-KEY), not in the repo.

## KDP upload

You do this by hand every 2 days. The one-page checklist is factory/KDP_UPLOAD.md (also a Claude Doc). Each book's Drive folder has the 3 files you need: the paperback interior, the full wrap cover and the listing text. Signing in, the rights box, the AI-content answer and the Publish button are all yours.

## Tracking

- factory/tracker.json: every book and its stage (idea, planned, pictures, checked, built, packaged, proofed by the Checker, reviewed by the Reviewer, saved, ready for you to upload, in review, live).
- Google Sheet "Book pipeline" in AI business > Books: every book with its date, stage, picture count, check results, Drive link and next step. Tally refreshes it each evening from factory/pipeline.csv.
- factory/stats.json: the daily counts (live, in review, ready to upload, being made, behind, per series) that the dashboard reads.
- book.sireenai.com shows the chain, the agents and each book's stage. It is password-locked because it shows money.
- Sales, reviews and royalties go only to the private repo sireenai-hub, never to this public repo.
- Each evening Tally posts sales, reviews and money plus one new idea, once you say yes to that routine.
- Amazon's KDP emails ("live", "in review") are read to confirm each stage.

## The skills each step follows

| Step | Skill |
|---|---|
| Research, plan, build | skills/kdp-coloring-book-builder |
| Picture prompts and page layout | skills/kids-coloring-interior-style |
| Covers | skills/kids-coloring-cover-design |
| Every check | skills/coloring-page-checker |
| All words he reads | skills/human-writing-rules |

## Book folders (Dec 17)
- Google Drive: AI business > Books > [book title]. One folder per book, named with the title.
- Each folder holds: front cover image, back cover image, Print PDF (a blank page behind each picture, for the paperback) and Digital PDF (no blank pages, for the ebook), plus the cover wraps and listing text.
- 2 books a week are published (Amazon's paperback limit). The third book each week is Standby: built and checked, then kept for a week with no new book. Seasonal books always publish.
- iCloud copy: the same folder also goes to iCloud Drive > Business AI > Books > [book title]. This step runs on Sadik's Mac and waits until Claude Duet has Computer use there.
