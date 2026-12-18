# Books page on ai.sireenai.com/moneymaker#books (spec, Dec 18)

Sadik's ask: one Books section under Moneymaker with tabs. The page code lives in the site repo, not here. This file says what the page shows and where each piece comes from.

## Tabs
1. Books (default)
   - In progress table on top: every book not yet published. Columns: front cover thumbnail, title, publish date, plan (Publish or Standby), stage, next step, Drive folder, Print PDF, Digital PDF, Review button.
   - Completed table under it: built, checked and ready to upload, not yet published.
   - Published and making money table at the bottom: KDP published is ticked. Columns: cover, title, ASIN link, sold this week, royalties this month (from the private sales file only).
   - KDP published checkbox on every row. Ticking it moves the row to the bottom table and writes TRUE to the KDP published column of the Book pipeline sheet, so the 6:42 PM daily update and the Friday strategy pick it up.
2. Strategy: the coloring book strategy doc.
3. Money plan: the money plan doc (Etsy, Spanish, ads).
4. Rundown: idea to KDP, step by step.
5. KDP upload checklist (already on the page).
6. What I need to connect: Sadik's open steps, click by click (see below).

## Data
- Book list and links: Book pipeline sheet, Pipeline tab. Columns used: Book, Key, Publish date, Plan, Stage, Next step, Drive folder (O), Front cover (U), Print PDF (V), Digital PDF (W), KDP published (X, checkbox), Review notes (Y).
- Sales and royalties: the private sales file in the site repo only. Never in this public repo.

## Review button
- Opens a box with a microphone button (browser speech to text) and a text field, plus a pick list: front cover, back cover, Print PDF, Digital PDF, page number.
- Save adds a row to the Reviews tab of the Book pipeline sheet: Date, Book key, What, Feedback, Status = new.
- The Reviewer agent reads rows with Status new, makes the fix (words, layout, cover text, or a page redraw once the Hugging Face token is in), rebuilds the files, replaces them in the book's Drive folder, updates the links in the Pipeline tab, and sets Status done with the new file link.

## What I need to connect (current list)
1. Hugging Face token as a GitHub secret named HF_TOKEN on the Coloring-books repo. Without it no new pictures get drawn.
2. Claude Duet on the Mac: turn on Computer use and "Use this Mac from your other devices", and leave the Mac on overnight. Needed for the free picture test and the iCloud copy.
3. Vercel sign-in for book.sireenai.com.
