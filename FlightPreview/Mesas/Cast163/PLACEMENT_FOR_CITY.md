# Placing the new models in the city (2026-12-22)

All paths are under `C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\`. All source files are read only: append (do not link and save back), and save into a new city version.

## People
City units already (1 unit = 1.5 m), so append at scale 1. Root empty at the soles, named like the collection. A figure faces -Y; its left hand is +X. Append the named collection only. Each file also has a hidden `HAIR_OLD` collection: leave it out.

| Who | File | Collection and root |
|---|---|---|
| Hayt | `Cast162\Hayt_162_white02.blend` (`_mid`, `_far` are lighter) | `Hayt` |
| Paul standing | `Cast162\Paul_162_v03.blend` (`_mid`, `_far`) | `Paul` |
| Paul in the seat | already inside the cockpit 2.4 file (alone: `Cast162\Paul_yoke_162_v01.blend`) | `Paul at the controls` |
| Alia, stillsuit | `Cast162\Alia_stillsuit_162_nose01.blend` (`_mid`, `_far`) | root `Alia, desert suit`, collection `Heroes | Character studies 1.5.9` |
| Sun walker | `Cast163\Sun_walker_163_v04.blend` | `Sun walker` |
| Fremen elder | `Cast163\Fremen_elder_163_v07.blend` | `Fremen elder` |
| Stilgar | `Cast163\Stilgar_163_v05.blend` | `Stilgar` |
| Fremen scout | `Cast163\Fremen_scout_163_v02.blend` | `Fremen scout` |
| Fremen woman | `Cast163\Fremen_woman_163_v07.blend` | `Fremen woman` |
| Hoop cloak | `Cast163\Hoop_cloak_163_v04.blend` | `Hoop cloak` |
| Salt elder | `Cast163\Salt_elder_163_v05.blend` | `Salt elder` |
| Dusk elder | `Cast163\Dusk_elder_163_v03.blend` | `Dusk elder` |
| Water keeper (with palm and bowl) | `Cast163\Water_keeper_163_v02.blend` | `Water keeper` |
| Sand sweeper | `Cast163\Sand_sweeper_163_v03.blend` | `Sand sweeper` |
| Palace guard | `Cast163\Palace_guard_163_v05.blend` | `Palace guard` |
| Silent pilgrim | `Cast163\Silent_pilgrim_163_v01.blend` | `Silent pilgrim` |
| Water-world pilgrim | `Cast163\Water_world_pilgrim_163_v02.blend` | `Water-world pilgrim` |
| Canopy pilgrim | `Cast163\Canopy_pilgrim_163_v03.blend` | `Canopy pilgrim` |

- The 14 people in Cast163 are heavy close-up models with no light versions. Use a few near the camera, as instances. Not for crowds.
- Poses are fixed. There is no walk cycle for anybody yet, Hayt included.
- The 14 people: Lucas rated the earlier versions on 2026-12-22 (before and after, desert people, city people, pilgrims, water keeper: Really good; faces up close: Good; from behind, evening light: Neutral). His comments are worked in on twelve of them, the sand sweeper's sand pack, the catch tube under the septum and the Fremen woman's slim knife are rated Really good, and the other changes wait for his rating: https://claude.ai/artifact/5QSyrJvmMBS974o7oi4R9X
- New in the ten: collars sit below the chin; no drooping points behind; shoulder pieces have the cloak's color (Stilgar, Salt elder, Dusk elder, Hoop cloak); natural hands (Stilgar right, Fremen woman both; her knife is slim and long and points forward and down); cloaks hang clear of the arms (Stilgar, Fremen elder, Salt elder, Palace guard); the guard's pike has a worm tooth blade; the sand sweeper has a sand pack instead of steel tanks. Same place, height, collection and root names as before, so each replaces its older version one for one.
- Third round, same day, from Lucas's notes: the catch tube runs under the septum (Stilgar and the three elders, before it crossed the nose), and Stilgar is 50 to 55 now, with a longer beard with gray and white in it.
- Not changed: Fremen scout, Water keeper, Silent pilgrim, Water-world pilgrim.
- `Fremen_woman_163_v03` and `_v04`, `Hoop_cloak_163_v03` and `Palace_guard_163_v02` are steps on the way with small faults; `Stilgar_163_v03`, `Fremen_elder_163_v04`, `Salt_elder_163_v02` and `Dusk_elder_163_v02` have the tube across the nose; `Stilgar_163_v04`, `Fremen_elder_163_v05`, `Salt_elder_163_v03` and `Palace_guard_163_v03` have the cloak running through the forearm; `Fremen_woman_163_v05` has the old wide knife; `Fremen_elder_163_v06`, `Salt_elder_163_v04`, `Palace_guard_163_v04`, `Fremen_woman_163_v06`, `Sand_sweeper_163_v02`, `Canopy_pilgrim_163_v02`, `Water_keeper_163_v01` and `Water_world_pilgrim_163_v01` hold their things with spread fingers. Do not use them.
- Fourth round, same day, from Lucas's note on spread fingers: all eight people who hold something now close the hand, fingers side by side with the thumb over them. The Water keeper holds the ladle a little higher and the Sand sweeper's hands are turned, so their poles stand a little differently than before.
- Rebuild one of the twelve: `Cast163\fix02\build.ps1` (its first lines say how). The scripts directly in `Cast163\` still make the older versions.

## Cockpit 2.4 and Paul flying
- `Fleet116\Ornithopter24\Ornithopter_v24_cockpit_a.blend`, in metres. Origin = the film camera's eye, +X = pilot's left, +Y = backwards, +Z = up.
- In the film camera's own frame (x right, y up, z aft) a point goes to (-x, z, y) / 1.5.
- Collections to use: `Ship 2.3`, `ChatGPT cockpit`, `Cockpit 2.4`, `Paul at the controls`. Leave out `Replaced by 2.4 (hidden)`.
- Lucas chose Paul's wrapped hands on 2026-12-22, so `ChatGPT gloves and sleeves (film, unchanged)` stays hidden.
- The yoke's shape, grips and motion are protected. Paul's hands fit the yoke in its rest position; they do not follow its motion yet.

## Landing decks
- `RoyalPads\Palace_landing_decks_v01.blend`, collection `Palace landing decks 2.0`. The root `Palace landing decks | frame` already carries place, turn (10 degrees) and scale (1/1.5). Do not move it.
- Old parts to hide in the city copy: see `RoyalPads\strip.py` (`old("lower")`, `old("upper")`). It works in memory and also trims loose parts out of the 331 objects.
- Deck stone top = 23.357 m in the root's frame (15.571 units).
- Positions in the root's frame, in metres (x, y, z): Paul's ship pad (-24, 51), Hayt's ship pad (24, 51), both ships turned -90 degrees; Hayt's walk runs along y = 67.8 from x = 22.6 to x = -8.7 and is flat; Paul stood at (-24.6, 67.8). Start and end of the walk were an assumption, not Lucas's own numbers. `RoyalPads\stage.py` places all of them.

## Ship for the landing
Use ornithopter 2.5: `Fleet116\Ornithopter25\Ornithopter_v25.blend`. It is 2.4 plus new landing gear, same units and origin as the cockpit 2.4 section above. Lucas rated it "Really good" on 2026-12-22 (folding: "Good"). Do not use the landed 2.3: it stands 0.71 m too high.

- Collections: `Ship 2.3`, `ChatGPT cockpit`, `Cockpit 2.4`, `Paul at the controls`, `Landing gear 2.5`. Leave out `Replaced by 2.4 (hidden)`, `Replaced by 2.5 (hidden)` and the gloves collection.
- Landed height: soles are 1.72 m under the film camera's eye, the same as the film's landing measured earlier. The approved flight path and camera need no change. Belly 0.34 m above the stone.
- Checked on the deck at Paul's pad: soles within -1 to 17 mm of the stone (17 mm is a joint between slabs).
- The file is saved landed. Every hinge empty in `Landing gear 2.5` (names contain "hinge") stores its rotation_quaternion as custom properties `flight` and `parked`; the cover hinges also have `moving`.
- To unfold: covers to `moving`, then hips turn over the whole move while knees and ankles start at 22 percent of it, then covers to `parked`. This order was checked at 25 steps with no contact. Only the covers' end positions were checked, not their own swing. Finish before touchdown: the long covers hang lower than the belly while open.
- There is no animation in the file. The slide-out door ladder of the landed 2.3 is not in 2.5.
- The front edge of the 2.4 cockpit floor stuck out through the nose skin by up to 17 cm; 2.5 trims it back inside.

## Ornithopter 2.6 (2026-12-22, waits for Lucas's rating)
`Fleet116\Ornithopter26\Ornithopter_v26.blend`. It is 2.5 with the cockpit corrected from Lucas's comments and a rear ramp that opens. Same units, origin, collections and landed height as 2.5, so it can replace 2.5 one for one. Until Lucas rates it, 2.5 is the approved ship.

- Changed looks: instrument panel, visor and steering column have new materials; small display and the green and yellow buttons moved a little; the coat is cut away under Paul's cloak. Dials, map, glyphs, yoke grips and arms keep their shape.
- Rear ramp: 35 pieces hang on the empty `Gear 2.5 | rear ramp hinge` (collection `Landing gear 2.5`). Its rotation_quaternion is stored as `flight` (shut) and `parked` (open to the ground). The file is saved landed with the ramp open: set `flight` for every shot in the air.
- Checked at 13 steps from shut to open: it touches nothing. Its foot stands 1.8 m behind the cabin's rear edge.

## Ornithopter 2.7 (2026-12-22, waits for Lucas's rating)
`Fleet116\Ornithopter27\Ornithopter_v27.blend`. It is 2.6 with three fixes from Lucas's comments. Same units, origin, landed height, film camera eye and collections as 2.6, so it can replace 2.6 one for one.

- Boots rest on the pedals (pedals lie flatter, ankles bend 10 degrees more), fingers and thumbs close around the grips. Paul's hands still fit the yoke in its rest position only.
- The wall behind the ship is gone: leftover cabin lining came out through the tail of 2.5 and 2.6. Use 2.7 for every shot from behind or the side.
- Leave out one more collection: `Replaced by 2.7 (hidden)`.
- The rear ramp works as in 2.6 and the file is saved with it open: set `flight` for every shot in the air.
- Rebuild: `Ornithopter27\build27.py`.

## Ornithopter 2.8 (2026-12-22, waits for Lucas's rating)
`Fleet116\Ornithopter28\Ornithopter_v28.blend`. It is 2.7 with Paul's hands rebuilt (proportions, nails, skin) on the same grip. A check against 2.7 showed three changed objects: the hands and the two palm wraps. It replaces 2.7 one for one; all notes for 2.7 above still apply.

- Paul's hands still fit the yoke in its rest position only.
- Rebuild: `Ornithopter28\hands28.py` (runs `contact28.py` and `skin28.py`).
## Ornithopter 2.9 (2026-12-22, waits for Lucas's rating)
`Fleet116\Ornithopter29\Ornithopter_v29.blend`. It is 2.8 with the two hand grips of the yoke redesigned to fit Paul's hands, and the hands closed around them. Hub, arms and all other parts are the same. It replaces 2.8 one for one; the notes for 2.7 above still apply.

- The new grip parts keep the old names (`C 167 | Wrap`, `Thumb rest`, `Thumb button`, `Ignition well`, `Setting lamp`, `Handle ring`). Two names are new and must turn with the yoke too: `C 167 | Grip foot` and `C 167 | Grip stitches` (each also with `.001`).
- Leave out one more collection: `Replaced by 2.9 (hidden)`. It holds the old grips, marked `(2.8)`.
- Paul's hands still fit the yoke in its rest position only.
- Rebuild: `Ornithopter29\grip29.py` (starts from the 2.7 file, runs `cast29.py`, uses `hands28.py` and `skin28.py` from `Ornithopter28`).
## Ornithopter 3.0 (2026-12-22, waits for Lucas's rating)
`Fleet116\Ornithopter30\Ornithopter_v30.blend`. It is 2.9 with shorter thumbs, a lower controller head to match, and round toes on Paul's boots. No objects were added or removed, so it replaces 2.9 one for one; the notes for 2.9 and 2.7 above still apply.

- The hidden collection with the old grips is now called `Replaced by 3.0 (hidden)`. Leave it out.
- Rebuild: `Ornithopter30\grip30.py` (starts from the 2.7 file, runs `cast30.py` and `boots30.py`, uses `hands28.py` and `skin28.py` from `Ornithopter28`).
## Ornithopter 3.1 (2026-12-22, waits for Lucas's rating)
`Fleet116\Ornithopter31\Ornithopter_v31.blend`. It is 3.0 with a new smooth joint under each grip, softer edges on the yoke's arms, round bolt cups and a rounder panel roll. It replaces 3.0 one for one; the notes above still apply, except for these part names:

- `C 167 | Joint trim` and `C 167 | Joint trim.001` are new and turn with the yoke. `C 167 | Grip foot` no longer exists, it is part of `C 167 | Swivel` now.
- Leave out both hidden collections, `Replaced by 3.0 (hidden)` and `Replaced by 3.1 (hidden)`.
- Rebuild: `Ornithopter31\joint31.py` (starts from `Ornithopter_v30.blend`).