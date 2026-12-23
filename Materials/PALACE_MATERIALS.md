# Palace materials: names, files and scale (2026-12-22)

For the thread that puts the materials into a new city copy. Lucas's answer to the sample card is under "Open" below. Card: https://claude.ai/artifact/Tikj7Z3Xxco2Eb3iPpnBFf. Nothing in the city file was changed.

Paths are under `FlightPreview\Mesas\`.

- SET = `PalaceStone\Palace_stone_set_v02.blend` (new set, placing rules in `PalaceStone\README.md`)
- DECK = `RoyalPads\Palace_landing_decks_v01.blend`
- PALACE = `RoyalPads\Palace_rear_base.blend` (names as in the city; check them there)
- ALIA = `Fleet116\AliaPalace\AliaPalace_v20.blend`

## Card names and names in the files

Nothing was renamed. "Card name" is only what Lucas sees and will use.

| Card name | Material in the file | File | Where it goes |
|---|---|---|---|
| Palace Brick | `Palace stone 2 \| brick` | SET | palace wall pillars and towers, lower floors of Alia's tower |
| Palace Plasteel | `Palace stone 2 \| plasteel` | SET | pyramid slopes, upper palace walls, shafts of Alia's tower, deck edges |
| Palace Plascrete | `Palace stone 2 \| plascrete` | SET | foot of the palace walls, flat roofs, legs under the decks |
| Deck Sandstone | `Pads \| pale sandstone` | DECK | block walls of the landing decks (the brickwork Lucas wants to keep) |
| Gray Stone | `Pads \| weathered gray stone` | DECK | around the deck doors, gallery wall |
| Deck Paving | `Pads \| deck paving` | DECK | deck floors |
| Landing Stone | `Pads \| landing stone` | DECK | landing circles |
| Path Sandstone | `Pads \| path sandstone` | DECK | paths, rings around the landing circles |
| Green Granite | `Pads \| Atreides green granite` | DECK | bands on deck walls, towers, doors |
| Court Stone | `163 \| Close court` | PALACE | base around the old keep |
| Tower Limestone | `Alia20 \| Warm limestone` | ALIA | shade canopy |
| Pewter | `Basin \| Citadel • Pewter` | PALACE | old keep |
| Tungsten | `Basin \| Citadel • Tungsten` | PALACE | old keep |
| Graphite | `Basin \| Citadel • Milled graphite` | PALACE | palace wings, old keep |
| Landing Steel | `Pads \| worn landing steel` | DECK | landing rings, drains |
| Aged Bronze | `Pads \| aged bronze` | DECK | deck doors, lamps, wall trim |
| Dull Gold | `Pads \| dull gold` | DECK | thin bands on deck columns and doors |
| House Bronze | `Basin \| House • Aged bronze` | PALACE | trim on the pyramid and wings |
| Tower Bronze | `Alia20 \| Aged bronze` | ALIA | trim on Alia's tower |
| Sand Bronze | `Basin \| Citadel • Sand bronze` | PALACE | trim on the wings |
| House Green (old) | `Basin \| House • Atreides green` | PALACE | big wall panels on palace and pyramid; `Alia20 \| Atreides green` on the tower has the same base color |
| Racing Green Silk | `Palette \| 03 Atreides racing green` | PALACE | silk hangings |
| Emerald Silk | `Palette \| 04 Emerald` | PALACE | silk hangings |
| Cistern Turquoise | `Basin \| Cistern • deep turquoise` | PALACE | cistern on the roof |
| Maroon Lacquer | `Basin \| House • Maroon lacquer` | PALACE | small accents; `Alia20 \| Maroon lacquer` on the tower has the same base color |

The upper deck uses its own copies, named `Pads upper | ...`, with the same recipe.

Left off the card, because they are small, hidden or not wall material: basalt, slate, burnt umber lattices, flax screens, house sandstone, cast apron, lamps, windows, deep openings, blown sand, joints, hose, deck banners. The old `Pearl grey` is fully replaced by the new set. `Warm limestone` is replaced everywhere except the canopy of Alia's tower.

## Scale and placing

- City units are 1.5 m. The three new materials need no UVs. They read the empty `Palace stone | anchor`, which must sit exactly where `Palace landing decks | frame` sits and be a child of `1.6.12 | World slide`. Details in `PalaceStone\README.md`.
- Sizes: brick about 2.35 x 1.08 m, plasteel plates 9.6 x 4.8 m with a faint 2.4 x 1.2 m pattern, plascrete panels 6 x 3 m with tie holes every 1.5 m.
- The block joints of the deck stones are **modeled**, not painted. On a flat face these materials show no joints. They also read the mesh attributes `tone` and `edge`, which `RoyalPads\kit.py` writes.
- The deck stones gather sand below a set height (lower deck 22.91 m, upper deck 197 m in the palace frame). Used lower than that, green granite turns brown and gray stone turns tan. That is the sand layer, not a wrong color. Seen on the first test swatches; at 49 m, with blocks and attributes, the colors are right.
- `share_out.py` in `PalaceStone` gives the faces their new material.

## Sample card files

- Swatch file: `PalaceStone\Palace_sample_card_v01.blend`. Script: `PalaceStone\sample_card.py` (usage in its first lines).
- Pictures: `PalaceStone\sample_card_v01\`, `neutral_*.png` and `evening_*.png`, 800 px, each a 4 x 4 m piece of upright wall with the same camera and light.
- Floor stones and landing steel are shown upright and clean, without the painted wear and sand of the real decks. Metals are shown as larger plates than they are on the building.
- `PalaceStone\card.py` is the earlier test by another thread, with the wrong deck stone colors. Do not use it.
- Page: `CheckpointReview\Palace_materials_v03\`, built from `REVIEW_PAGE_TEMPLATE.html` in the project root.

## Open

- Lucas's review, 2026-12-22, 10:24 AM: no ratings, one note under picture 5 (Plascrete and brick up close): "Everything is good". This covers picture 5 for sure. Whether he means the whole set is asked in the thread. **Do not apply the set to a city copy until he has answered.**
- House Green is still the old, plain material and looks like plastic next to the stone. Lucas decides whether to change it. Not reworked.
- **Flicker in motion is not checked.** Only stills were looked at. The city thread should watch for it on the first moving test. No video was rendered for this.
- Tried and rejected, do not bring back: thin cast layers in plascrete (looked like wood), pebble patches (lichen), strong scouring on plasteel (white blotches in low sun).
