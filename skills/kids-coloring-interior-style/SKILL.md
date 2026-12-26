---
name: "kids-coloring-interior-style"
description: "How the inside pages of a Little Artist Coloring Club book should look: line weight, page layout, front pages, fonts and picture style, taken from the top 40 best sellers and Sadik's corrections. Use with kdp-coloring-book-builder when writing picture prompts and building the interior."
---

# Kids coloring book interior style

## Where this comes from

- The top 40 non-licensed kids coloring books on Amazon.com (Nov 2026, ranked by ratings): covers, back covers and listing text in research/top40/ and Google Drive > Coloring Books > Top 40 Best Sellers Research.
- Sadik's page-by-page corrections on our first four books (see coloring-page-checker).
- Inside pages of the top 40 were studied from listing photos in Nov. Amazon blocked both of our browsers on Dec 14, so the page photos were not saved to Drive (the "Sample Pages" folder is empty). Refresh that folder when Amazon can be opened again and update this skill if the pages disagree.

## What the best sellers promise inside (from their 40 listings)

| Promise | Listings that say it |
|---|---|
| big, simple pictures | 30 of 40 |
| 8.5 x 11 in pages | 24 of 40 |
| learning words or names | 23 of 40 |
| thick or bold lines | 20 of 40 |
| one-sided pages | 13 of 40 |
| markers won't bleed through | 10 of 40 |
| tear-out pages | 4 of 40 |
| fun facts | 3 of 40 |

Our books promise all of the top five plus one-sided pages ("blank backs"). Say it in the title or bullets.

## Two page styles

Ages 2-4 (and 2-5)
- One subject per page, centered, nothing else. No ground line, no stars, no scenery.
- Very thick outlines, about 3 times our 4-8 line. Big closed shapes a toddler can fill with a fat crayon.
- The word under the picture in Fredoka Bold, large.

Ages 4-8
- One main subject with a simple scene: a ground line and one or two background items (a tree, a cloud, a sun, a road). Small stars and hearts are fine in empty sky.
- Thick outlines, medium detail. No tiny patterns a 5-year-old can't stay inside.
- The name at the top in Fredoka Bold; a one-line fun fact under the picture in Andika for fact books (Dinosaurs, Ocean). Check every fact against a real source.

## Picture style for every book

- Flat 2D kawaii cartoon: round faces, two matching dot eyes with a shine, a small smile, cheek blush in the lightest gray only.
- The same style as the cover art, so the cover looks like a colored page from the book.
- Faces: big head, huge round eyes with a big pupil and a small white shine, a happy smile (see reference_face_deinonychus.png). Never two-dot eyes.
- Correct limb count, written into each picture's prompt ("standing on four sturdy legs" or "two legs and two small arms, one on each side").
- Whole subject inside the picture with white space on all sides. The subject fills about 70 to 80 percent of the art box.
- All outlines closed. No solid black, no gray fills, no shading, no letters or numbers in the art.
- Correct body parts and counts for the kind of animal, dinosaur or vehicle.

The factory prompt (factory/factory.py STYLE and NEG) carries these rules. When you change this skill, change the prompt too.

## Page layout (8.5 x 11 in, 612 x 792 pt)

- Margins 0.375 in on every side; nothing closer to the edge.
- Art box centered, square, as large as the margins allow above the footer.
- Footer badge with the page number about 0.9 in from the bottom.
- Picture pages on the right (odd numbers) with a blank back in the paperback. The ebook PDF drops the blanks.
- Fonts: Fredoka Bold for names and numbers, Andika for facts and small text, Anton only on the title page.

## Front pages, in this order

1. Title page: big stacked title in Anton plus 3 sample characters from the book.
2. Copyright page: page number above the copyright line.
3. "This Book Belongs To": characters from the book hold the name banner.
4. Introduction: short kid-friendly lines, wavy underline under the heading.
Dinosaurs only: a line saying the dinosaurs are cartoon versions drawn for kids.

## Cover colors that sell (from the 40 covers)

The background color at the cover edge: white 15, teal or cyan 11, blue 5, gray 3, green 2, yellow 2, red 1, orange 1. 29 of 40 use one flat background color. Pick a flat bright color per book and keep each series book on a different one so they read apart in search results. Full cover rules are in kids-coloring-cover-design.
