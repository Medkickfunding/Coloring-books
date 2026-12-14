# Book factory

The factory turns the Little Artist Coloring Club into 3 new books a week: one every Monday, Wednesday and Friday.
`CALENDAR.md` has the next 13 weeks. `agents/README.md` shows the whole chain, from research to KDP upload and daily sales.
Each book comes with two interiors: one WITH a blank page behind every picture (paperback) and one with NO blank pages (ebook).
Pressing Publish on KDP stays with you.

## What each helper does

Scout reads the Amazon kids coloring best seller list once a month and scores the niches.
Planner picks the next title: seasonal books first (Valentine, Easter, Halloween, Christmas), then the niche with the fewest books.
Writer (the app's twice-a-week routine) fills in the 50 picture names and one checked fun fact or silly line per page, plus the listing.
Artist makes the 50 pictures and the cover art with Qwen-Image on Hugging Face.
Inspector checks every picture: empty pages, too much black, gray shading and gray patches, frames, solid black fills, pictures cut off in a hard line. After the build it checks the finished pages again (`factory.py recheck KEY`). The full rules are in skills/coloring-page-checker.
Builder makes the interior PDF, the full-wrap cover PDF and the listing text with the series toolkit.
Packer zips it all with step-by-step KDP upload notes.
Ledger keeps `factory/tracker.json` (every book, its niche and stage) and writes `factory/jarvis_feed.json` for Jarvis.

Stages: idea, planned, pictures, checked, built, packaged, uploaded, in_review, live.

## Setup (once, about 5 minutes)

Nothing makes pictures until you do steps 1 and 2. After that, GitHub makes the next book's pictures by itself
every morning Monday to Saturday at 6 AM New York. Before that, those runs stop with nothing made.

1. Make a Hugging Face token.
   - Go to huggingface.co and sign in as drbizanti.
   - Click your picture (top right), then Settings, then Access Tokens.
   - Click Create new token. Pick Read. Name it book-factory. Click Create token.
   - Click the copy button next to the token. Do not paste it in a chat or email.
2. Put the token in GitHub.
   - Open github.com/Medkickfunding/coloring-books.
   - Click Settings (top bar of the repo), then Secrets and variables, then Actions.
   - Click New repository secret. Name: HF_TOKEN. Secret: paste the token. Click Add secret.
3. Try one run by hand.
   - In the same repo click Actions, then Book factory on the left, then Run workflow.
   - Type ocean-animals in the Book key box and click the green Run workflow button.
   - To rebuild Dinosaurs and Things That Go (no token needed): Run workflow, type both in the "Rebuild the older books" box.
   - It takes 30 to 90 minutes. When it shows a green check, open the run and download kdp-package-ocean-animals at the bottom.

Pictures use your Hugging Face PRO free GPU time (about 40 minutes a day). If one book needs more than a day's free time,
the run stops when the day's time is used and the next run picks up where it stopped. Nothing is charged.
Going faster costs money, so it only happens if you say yes.

## Your part for each book (about 15 minutes)

1. Open the package zip and look through the preview PDF.
2. Open KDP_Upload_Steps.txt in the zip and follow it on kdp.amazon.com. Step 22 (Publish) is yours.
3. Tell Claude "uploaded ocean-animals" (or run `python3 factory/factory.py set ocean-animals uploaded --paperback in_review`).
   When Amazon emails that it is live, say "ocean-animals is live" and paste the Amazon link.

## Commands

```
python3 factory/factory.py status
python3 factory/factory.py scout research/bestsellers.txt
python3 factory/factory.py next --n 1
python3 factory/factory.py prompts KEY
python3 factory/factory.py ready
python3 factory/factory.py images KEY            # add --live to really make them
python3 factory/factory.py qc KEY
python3 factory/factory.py package KEY --rebuild
python3 factory/factory.py set KEY live --url https://www.amazon.com/dp/...
python3 factory/factory.py jarvis
```

## Files

- `niches.json`: the 4 niches, why each was picked, and the 12 titles in each. Change titles here.
- `tracker.json`: every book and its stage. Jarvis reads `jarvis_feed.json`, which updates every time a stage changes.
- `ROUTINE.md`: what the twice-a-week app routine does.
- `STRATEGY.md`: how the series earns more.
- `research/`: Scout's best seller reads.
