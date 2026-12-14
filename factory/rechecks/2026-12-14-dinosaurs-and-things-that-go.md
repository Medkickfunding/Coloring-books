# Re-check of Dinosaurs and Things That Go, Dec 14 2026

Checked the finished pages in books/dino/prep and books/veh/prep against skills/coloring-page-checker: the machine pass (`factory.py recheck`, results in each book's qc_final.json) and an eye pass on every page on a red background. Neither book is on KDP yet. Many of his Nov corrections are already fixed (Utahraptor legs, baby dino shell, garbage can recycle signs, tow truck parking spot, tractor wheel, bunny on the scooter, toddler on the bicycle, one driver in the car).

## Dinosaurs: redraw these

| Page | Problem |
|---|---|
| Baryonyx | legs filled solid black; body runs off the right edge |
| Pachyrhinosaurus | trees filled solid black, gray patches |
| Argentinosaurus | legs and tree trunk filled gray, page tinted |
| Triceratops | gray paper edge still around the picture |
| Edmontosaurus, Gallimimus, Psittacosaurus, Coelophysis, Pachycephalosaurus, Saurolophus | drawing stops in a hard straight line before the edge |
| Amargasaurus, Corythosaurus, Dilophosaurus, Parasaurolophus, Styracosaurus, Therizinosaurus | close-up head, body cut off at the bottom |
| Archaeopteryx, Maiasaura | wing or body cut at the side edge |
| Ichthyosaurus | still looks like a dolphin |
| Compsognathus | faint gray marks at the top |
| Lambeosaurus, Stegosaurus | gray patch on belly or leg |

## Things That Go: redraw these

| Page | Problem |
|---|---|
| Fire Truck, Hot Air Balloon, Monster Truck | gray paper edge still around the picture |
| Monster Truck | hill filled dark gray |
| Motorcycle | front tire solid black |
| Hot Air Balloon | stripes filled solid black |
| Trolley | trees as black silhouettes |
| Subway | building windows and tunnel filled black |
| Train | stray "4-7" text in the sky |
| Taxi | cars and buildings cut at left and right, busy |
| Tow Truck | lines faint gray, too light to print |
| Combine, Ambulance | cut at the side edge |
| Canoe | water lines stop in a hard line at both sides |
| Police Car | large black panels (fine for a police car if he agrees) |

Machine flags on Cement Mixer, Crane, Dump Truck, Race Car and Space Shuttle are thick tire rings and a striped crane arm; they pass by eye.

Nothing was deleted or rebuilt. To redraw a page, delete its raw/ and fixed/ picture and let the next factory run make it again.
