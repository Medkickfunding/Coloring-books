---
name: "coloring-page-checker"
description: "Sadik's rules for checking every coloring page and cover before a book goes to him for approval. Built from his corrections on Baby Animals, Color & Say, Dinosaurs and Things That Go. Use on every picture, every cover and every finished PDF."
---

# Coloring page checker

Every rule here comes from something Sadik caught by eye on the first four books (Nov to Dec 2026). The machine catches some of them; a person or Claude catches the rest by looking at each page at full size. A book goes to him only when both passes are clean.

## How to run it

1. Machine pass on raw pictures: `python3 factory/factory.py qc KEY`. Flagged pictures get redrawn on the next run.
2. Build the book, then the machine pass on finished pages: `python3 factory/factory.py recheck KEY`. Results land in books/KEY/qc_final.json.
3. Eye pass: open every page in books/KEY/prep/ at full size, one at a time, plus Front_Cover.png, Back_Cover.png and Cover_Preview.png. Contact sheets are fine for a first look, but cut-off edges and odd eyes only show at full size. Put each picture on a colored background so its edges show.
4. Write down every page that fails and why. Redraw it, or fix it on the raster in fixed/KEY.png and re-trace. Then run steps 2 and 3 again on the pages you changed.

## What the machine flags

| Flag | What it means | His example |
|---|---|---|
| frame or border | a box drawn around the picture | Qwen's habit on early pages |
| gray paper edge left around the picture | the picture still sits on a gray "sheet of paper" | Fire Truck, Triceratops, Hot Air Balloon pages |
| large solid black area | a wheel, leg, tree, window or puddle filled in black | Utahraptor legs, tractor wheel, mud puddle |
| gray patch inside the drawing | flat gray fill a child can't color over cleanly | Argentinosaurus legs |
| gray shading / too much black | screentone, black background, heavy shading | early Baby Animals pages |
| cut off in a straight line | the drawing stops in a hard line before the page edge | Edmontosaurus, Gallimimus |
| almost empty | the model returned a near-blank page | |

A flag on thick tire outlines can be a false alarm. Look at the page and decide; a tire ring with a white hub is fine, a fully black tire is not.

## The eye pass, page by page

Nothing cut off
- The whole subject sits inside the picture with white space around it. No ear, roof, wheel, wing, tail or tree top crosses the edge.
- He flagged: giraffe ear, tractor roof, palm tree top, school bus, excavator, bulldozer, crane, tow truck and ice cream truck bottoms, taxi left and right.
- Close-ups where the body runs off the bottom (a head and neck only) count as cut off.

Shapes complete and correct
- Every outline closes. No open circles (cup rim, giraffe leg spot), no broken lines.
- Eyes match in size and sit level. No circle around just one eye (seal, airplane).
- The right number of legs, arms, wings, eyes. Check the back legs (fox had one).
- No stray lines, extra circles, bumps or marks (turtle shell line, lion tail bump, black line under the giraffe ear).
- Parts join where they should (camper windshield meets the roof; seaplane wings even; helicopter skid complete).

Looks like what it is
- A chicken has legs and looks grown, not like a chick or an egg. A bunny has a nose and inner ears.
- Animals and dinosaurs are right for the kind: Mosasaurus has flippers, not clawed legs; Ichthyosaurus should not look like a dolphin; check Gallimimus and Microraptor anatomy against a source before drawing.
- A hatching baby sits in broken shell pieces, not a whole round egg.
- Vehicles carry the details that make them that vehicle: a cruise ship has 3 decks; garbage cans have recycle signs; a tow truck has a parking spot; a pickup has white tires and a street.
- One driver in a car, nobody in the back window.

Friendly faces
- Riders are a cute toddler or an animal (bunny on the scooter). Nothing eerie or adult-looking.

Colorable
- No solid black fills: wheels, limbs, trees, windows and puddles stay white.
- No gray, screentone or black background.
- No letters, numbers or badges inside the art (a stray "4-7" on the Train page is a fail).

## Faces and drawing quality (his Dec 25 review of Dinosaurs)

He rejected a whole book as "primitive". Every page must pass all of these, by eye, at full size:
- Eyes: big round eyes with a large pupil and a small white shine in each eye, like the Deinonychus page
  (skills/kids-coloring-interior-style/reference_face_deinonychus.png). Two plain dots for eyes is a fail.
- A clear happy mouth. A face with only dots and a line is a fail.
- Count every limb. A four-legged dinosaur or animal shows four legs and four feet; a two-legged one shows two legs
  and two arms, one arm on each side. Three legs, a fifth foot, or two hands on one side is a fail.
- Feathers, scales, frills and plates are a few clean rounded shapes, never scribbles or hairy strokes.
- Smooth, even, thick outlines. Wobbly, sketchy, blobby or lumpy shapes, or a body that reads as a blob, is a fail.
- It looks like a page from a book a parent would pay $9.99 for. If it looks like a quick doodle, it fails.
- The whole book is held to the same face style as its best page; one page drawn in a different style is a fail.

- People (drivers, riders, kids) are drawn like the driver on the Things That Go Car page: a cute, friendly cartoon
  person with big shiny eyes and a happy smile. A stiff, faceless or mannequin-like figure is a fail. A smiling kid
  shows two small front teeth, never one.
- Wheels are full round circles with a white hub, sitting on the ground. Oval, flat-bottomed or dented wheels fail.
- Every vehicle stands on something: a road, rails, a floor, a path, water or a field drawn as a ground line. A vehicle
  floating on white is a fail (his Dec 25 notes: Forklift, Mail Truck and every page without ground).

## Book pages and covers

- Page number sits above the copyright line.
- Every picture page has a blank back in the paperback PDF; the ebook PDF has no blanks.
- The age range is the same on the cover, title page and listing (Color & Say is 2-5).
- No personal gift line, except in Dinosaurs. Keep any family name out of this repo.
- Belongs-to page: characters from the book hold the name banner (2 kids; dinosaur heads for Dinosaurs).
- Dinosaurs carries a line that the pictures are cartoon versions made for kids.
- Covers: no box behind the title; the subject word is the biggest; text is readable on its background (white text on a dark box on the back, never dark text on a pale picture); the back is as bright as the front and continues the front scene; copyright and small print are crisp, never hazy; bubble letters have their centers (O, A, D) drawn.
- Series books on the back show as fanned cards with a white glow.
- Follow kids-coloring-cover-design for the rest of the cover and kids-coloring-interior-style for page layout.

## When it fails

Delete books/KEY/raw/<picture>.webp and fixed/<picture>.png for each failed picture, then
`python3 factory/factory.py set KEY rejected --by checker --note "redo: <pictures and why>"`. The next run redraws only those. Never send a book to Sadik with a known failure on it.
