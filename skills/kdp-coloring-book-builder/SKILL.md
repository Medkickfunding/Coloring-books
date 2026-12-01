---
name: "kdp-coloring-book-builder"
description: "Research, build and publish a kids' coloring book for Amazon KDP: niche check, AI line art, interior PDF with blank backs, wrap cover, cloud folder, KDP listing."
---

# KDP Coloring Book Builder

Use this every time Sadik wants a new coloring book, or wants to update one. He is not a tech person: give him click-by-click steps, and follow his writing rules (no em dashes, plain words).

## Series rules (apply to every book)

- Size 8.5 x 11 in, black and white interior, white paper, no bleed, glossy cover.
- 50 pictures, one per page, blank back behind each picture. 4 front pages + 100 = 104 pages. KDP print cost is flat from 24 to 108 pages (about $2.84), so 50 pictures cost the same as 21.
- Price $9.99 (60% royalty, about $3.15 per copy). Never below $9.99 unless he asks; below it the royalty drops to 50%.
- Title always states the picture count and age range, e.g. "Dinosaurs Coloring Book: 50 Cute Dinos with Fun Facts, for Kids Ages 4-7".
- One series name and one publisher name on every book so Amazon links them.
- Covers follow the kids-coloring-cover-design skill (flat bright background, big title straight on it, flat 2D characters matching the inside pages, age and count badges, back cover with a grid of inside pages). Load that skill before building any cover.
- Interior footer: page number in a scalloped bubble, copyright line under it. No name or year in the copyright.
- Ages 2-4: thickest lines, one object, no background, only the word in big letters under the picture. Ages 4-7: bold lines, simple scene, name plus one true fun fact in a speech bubble.

## Step 1: Research (before any new subject)

1. Open Amazon in Chrome: Children's Coloring Books best sellers (zgbs/books/3374) and a search for "coloring book [subject] ages [x-y]" sorted by reviews.
2. Pull title, stars, rating count, price for the top results with javascript (keep each output short; Amazon truncates long results).
3. If Amazon shows an "I am human" box, stop and ask Sadik to tick it. Never click it.
4. Note: picture counts in titles, age ranges, price band, series brands, and review complaints (bleed-through, thin lines, double-sided).
5. Skip licensed characters (Bluey, Disney, KPop Demon Hunters, Pokemon) and sticker books.
6. Write findings into the strategy doc and confirm the subject list with him before generating art.

## Step 2: Plan the book

- List 50 subjects. For 4-7 books, write one true fun fact per subject and check each fact with a web search.
- Write title, subtitle, 7 keywords, 3 categories, and the description (mention single-sided pages and blank backs).
- Make ONE test page first and show him before the other 49.

## Step 3: Generate the pictures

- Hugging Face Space Qwen-Image (FLUX.1 Krea as backup), driven in his Chrome with Claude in Chrome. He has HF PRO.
- Reload the Space before every run (a second run on the same page errors). Settings: 1:1 ratio, negative prompt set.
- Prompt pattern: "kids coloring book page, [subject], kawaii, bold thick black outlines, big simple shapes, pure white background, no shading, no gray, no text" plus small stars, hearts and moons for 4-7 books only. Negative: "border, frame, text, letters, shading, gray fill, black background, screentone, extra limbs, extra eyes".
- Downloads land in ~/Downloads. Copy each with `cat f > newname` before staging (hardlinked files fail to stage), then stage to the workspace.
- Reject and redo any picture with a frame, black fill, extra eyes or limbs, a wrong animal, garbled text, or broken outlines.

## Step 4: Build the interior

- Vectorize each picture with potrace (threshold 150, upscale 3x, remove frame components, optional thicken/crop/hollow). Fix small defects on the raster first (copy an eye, erase a stray arc, redraw a leaf), then re-trace.
- Page 612 x 792 pt. Art box inside the margins; footer badge about 0.9 in from the bottom; nothing closer than 0.375 in to any edge.
- Fonts: Fredoka Bold (names, numbers), Andika (facts, small text), Anton (title page).
- Front pages: 1 title page (big stacked type plus 3 sample animals), 2 copyright page, 3 "This Book Belongs To", 4 Introduction (wavy underline, short kid-friendly lines, footer rule).
- Picture pages on odd page numbers, blank page after each. Assemble with pypdf.
- Render 4 to 6 pages to PNG and look at them before delivering.

## Step 5: Build the cover

- Load the kids-coloring-cover-design skill first and follow it.

- Spine width = pages x 0.002252 in (white paper). No spine text under 79 pages.
- Full wrap = 0.125 bleed + back 8.5 + spine + front 8.5 + 0.125 bleed, by 11.25 in tall, 300 dpi.
- Front art: Canva or Qwen. If the art has baked-in old text, inpaint it out and redraw all text in Python (do not stack new Canva text over old text). Keep text at least 0.25 in inside trim.
- Canva exports can only be downloaded through Chrome and are often blocked; prefer building final text locally.
- Back cover line-art effect: SAM masks (rembg) for two animals, mean-shift + DoG edges, potrace, white fill, thick outer outline.
- Run make_cover.py back.png front.png out.pdf preview.png and check the preview.

## Step 6: Save to the cloud

- One folder per book: Interior PDF, Cover PDF, front PNG, preview PNG, listing text (title, subtitle, description, keywords, categories, price). Use the folder he chose.
- Also copy the two PDFs to ~/Downloads.

## Step 7: Post on KDP

- Follow the "How to Publish and Sell Baby Animals on Amazon KDP" doc, swapping in this book's listing text and adding the series name.
- Claude can fill the Details, Content and Pricing tabs in his Chrome once he is signed in.
- Claude never enters tax, bank or password details, never ticks robot checks, and asks before clicking Publish or ordering a proof.
- Answer Yes to AI-generated images (Qwen-Image via Hugging Face, Canva AI).
- After launch: A+ Content with 4 sample pages, Author Central, a small Sponsored Products auto ad, and a 30-day review of sales and reviews.