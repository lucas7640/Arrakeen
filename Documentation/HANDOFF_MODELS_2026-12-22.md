# Handoff: Arrakis models (2026-12-22, about 9:50 AM local)

For new threads that continue the ships, cockpit, palace materials, characters and Alia. Written so you can start from this file alone.

- Project folder: `C:\Users\Lucas\ChatGPT\Arrakis`. Paths below are under `FlightPreview\Mesas\` (called `M\`) unless they start with another folder.
- How to put each model into the city (files, collections, roots, units): `M\Cast163\PLACEMENT_FOR_CITY.md`. Not repeated here. Out of date in it: the 14 people and ornithopter 2.6 are rated now (see 1).
- Background notes: `C:\Users\Lucas\.claude\projects\C--Users-Lucas-ChatGPT-Arrakis\memory\` (start at `MEMORY.md`).
- No Blender job is running. Nothing of this is in Git. The city file was not changed by this work.

## 1. State of each model

"Rated" means Lucas's own words. A view not listed was not rated.

| Model | Latest file | Review page | Rated |
|---|---|---|---|
| Ornithopter 2.6 (cockpit fixes, rear ramp opens) | `M\Fleet116\Ornithopter26\Ornithopter_v26.blend` | https://claude.ai/artifact/XTdZbJ9Es82rx8pBG3QU2R | Pilot's view, instruments, looking left and down: Really good. Hands on the controls: Good. Legs and pedals: Really bad. Rear ramp: not rated. Three new comments, see 4 |
| Ornithopter 2.5 (landing gear), the approved ship | `M\Fleet116\Ornithopter25\Ornithopter_v25.blend` | https://claude.ai/artifact/1UXxSHE8Ncjj7yERqPDbQ2 | Before and after, landed on the deck, foot: Really good. Folding away: Good |
| Cockpit 2.4 (now inside 2.5 and 2.6) | `M\Fleet116\Ornithopter24\Ornithopter_v24_cockpit_a.blend` | same page as 2.6 | Pilot's view Good, hands on controls Neutral, legs and pedals Really good, instruments Really bad, looking left Neutral. Replaced by the 2.6 ratings above |
| Palace materials v02 | `M\PalaceStone\Palace_stone_set_v02.blend` | https://claude.ai/artifact/Tikj7Z3Xxco2Eb3iPpnBFf | Not rated yet |
| Landing decks 2.0 | `M\RoyalPads\Palace_landing_decks_v01.blend` | https://claude.ai/artifact/AV3wrSPwEThPFmM73Fc5LP | The ornithopter, landed: Really good. Coming in to land: Good. Other pictures not rated. Comments: "This looks emaculant", "Incredible beauty. Very nice touch" |
| Hayt | `M\Cast162\Hayt_162_white02.blend` | https://claude.ai/artifact/HjXmwAPRGRfPPpWTVxLFkP | Face, eyes, hands: Really good |
| Paul standing | `M\Cast162\Paul_162_v03.blend` | https://claude.ai/artifact/3NZHZLihEp7GVQabdXwDDp | Through Paul's eyes, hands, front and back, in the seat: Really good. Face was Neutral ("He looks boyish"); the older face, about 35, is not rated yet |
| Alia, stillsuit | `M\Cast162\Alia_stillsuit_162_nose01.blend` | https://claude.ai/artifact/E73jADXTcmrttwBZKBcvk1 | Before and after: Really good |
| Alia, white dress and cap | `M\Cast160\Alia_ceremony_160_body8.blend` | not on a current page | Not rated. Older quality than the stillsuit version |
| 14 other people | `M\Cast163\`, highest version of each name | https://claude.ai/artifact/PtYjBUtT3unKzgHQQWYBQS | Before and after, desert people, city people, pilgrims, water keeper: Really good. Faces up close: Good. From behind, evening light: Neutral |
| Alia's Palace 2.0 | `M\Fleet116\AliaPalace\AliaPalace_v20.blend` | https://claude.ai/artifact/V1iCAAeSJYazmqfy6f32C3 | Thumbs up to switch it into the city |
| Guild carrier v04 | `M\Fleet116\Guild\Guild_v04.blend` | https://claude.ai/artifact/4cokkMKp1S3GuH9VbZrS1v | "The guild carrier looks good" |
| Supply freighter v03 (no crane) | `M\Fleet116\Freighter\Freighter_v03.blend` | https://claude.ai/artifact/AHAAhzHCVWuN6UvWNDyyfJ | v01 "is good"; v03 not rated |
| Luxury ornithopter v04 | `M\Fleet116\Luxury\Lux_v04.blend` | https://claude.ai/artifact/P6YGjbeiGf1PmbzSyF2KAt | Seats with the cabin hidden: Really good |
| Spice harvester carrier v01 | `M\Fleet116\HarvesterCarrier\Carrier_v01.blend` | https://claude.ai/artifact/TubimDTX8JoETA6xzCDqKJ | "The spice harvester looks great" |
| City transport "Dray" v07 | `M\Fleet116\Transport\Dray_v07_color.blend` | https://claude.ai/artifact/GdLJBRLws4VN65huEkxGDh | v06 "Looks great add colors"; v07 not rated |
| Market trailers v02 | `M\Fleet116\Market\Market_v02.blend` | https://claude.ai/artifact/HY4PtfLcsrnprAV1XyqQau | v01 "too medieval"; v02 not rated |

Details of the fleet models: memory note `arrakis-fleet116-state.md`.

## 2. What builds what

Blender 5.3.1: `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup FILE.blend --python-exit-code 1 --python SCRIPT.py -- ARGS`. Set `$env:PYTHONDONTWRITEBYTECODE="1"`. The first lines of each script say what it does and its arguments.

- **Ornithopter 2.6** (`M\Fleet116\Ornithopter26\`): `1_fit.py` on the 2.5 file, then `2_style.py` on that result. Base scripts: `Ornithopter24\cockpit24.py` and `pilot24.py` (seats Paul, belts), `Ornithopter25\gear25.py`. Pictures: `Ornithopter24\eye.py` (views ahead, left, right, down, dials, hands, lefthand, outside, aft, behind, pedals; option `pov` hides Paul's head), `Ornithopter25\look25.py`.
- **Paul at the yoke**: `M\Cast162\Paul_yoke_162_v01.blend`, pose `Paul35_yoke` in `Cast162\people.py`; hands in `hands.py` and `handwork.py`; `tuck.py` and `seat_tidy.py` repair cloth in the seat.
- **Hayt, Paul** (`M\Cast162\`): `body.py`, `cut.py`, `hayt.py` or `paul.py`, `drape.py`, `finish.py`, `groom.py`, `shots.py`. Repairs: `mend.py`, `trim_under.py`, `headswap.py`, `nosetube.py` (Alia).
- **The 14 people** (`M\Cast163\`): one person is changed in `folk.py` (body, face, stance) and `outfits.py` (clothes and props), then body, dress, finish and last are run through `run.py`. Cloaks, hoods and cowls: `loose.py` and `wear.py`. Group pictures: `lineup.py`.
- **Landing decks** (`M\RoyalPads\`): `build.py`, `export.py`, `strip.py` (old parts to hide), `stage.py` (places ships and people, measures the fit), `look.py`.
- **Palace materials** (`M\PalaceStone\`): `stone4.py`, `share_out.py`, `lab.py`, `swatch.py`, `save_set.py`. Names, scale and placing: `README.md` there.
- **Review page**: `CheckpointReview\make_review_page.ps1 -Spec X.json`. Newest page folders: `Palace_materials_v02`, `Cockpit_v26`, `Cast_v03`.

## 3. Key settings and protected parts

**Units.** City and cast files: 1 unit = 1.5 m. Ship files: metres. Palace frame: place (-110.77, 6073.02, 0), turned 10 degrees, scale 1/1.5.

**Render.** Cycles on the RTX 4070 (OptiX), AgX, look "Medium High Contrast", denoiser on. Tests: 32 samples at about 900x506. Review pictures: 64 samples at 1600x900. No 4K before final approval.

**Cockpit frame.** Origin = the film camera's eye, +X = pilot's left, +Y = backwards, +Z = up. Keep at least 16 degrees of clear view straight ahead.

**Landed height.** Ground is 1.72 m under the pilot's eye, equal to the film's landing. The old landed 2.3 stands 0.71 m too high, do not use it.

**Hinges.** Every hinge empty stores its rotation as custom properties: `flight` and `parked`, covers also `moving`. The rear ramp hangs on `Gear 2.5 | rear ramp hinge`. The 2.6 file is saved landed with the ramp open: set `flight` for shots in the air.

**Hair (stays as it is, Lucas dropped further hair fixes).** Real strands. Settings are the `STYLE` block per character: `Cast161\groom.py` (Alia, about 133,000 hairs) and `Cast162\groom.py` (Hayt, long, wavy). `_mid` and `_far` files are lighter versions. Leave the hidden `HAIR_OLD` collections out.

**Stillsuit.** Approved: "looks really good though". Alia: `Cast160\suit.py`. The desert people share one master, `Cast163\master.py`, fitted to each body by `dress.py`. The nose tube goes under the nose, never through it.

**Eyes.** Fremen, Paul, Alia: whites are white tinted blue, the iris a bit darker, not dark blue. Hayt: white eyes, flat iris.

**Protected.**
- The flying "Spearpoint" ornithopter ("perfect"), and versions 2.0 to 2.5. Never overwrite; make a new file.
- The yoke: "its shape, grips, gloves and motion stay exactly as they are." Lucas later chose Paul's wrapped hands, so the gloves collection stays hidden. 2.6 changed only the yoke's materials and made the column rounder.
- Dials, map, orange route, made-up glyphs, film camera, route, speed, landing and ending.
- Paul's body and seat, and the look of his legs and boots. His fingers on the yoke and his feet on the pedals must change, see 4.
- Cast159 to Cast162 files, Heroes files, everything made by Codex or ChatGPT, and the city file.

## 4. Open issues

**How to read page comments.** The label on a comment names the picture BEFORE the one it is about. The path is right: `#s1` is picture 2, `#s4` is picture 5. The table uses the corrected picture. Lucas's exact click is never shown, so "probably" marks my guess about the person.

### Cockpit (comes first; page of 2.6; all three threads have a "noted" reply and stay open)

| Lucas's words | Picture | What I see | Thread |
|---|---|---|---|
| "fingers needs finsihing up on" | 2, Hands on the controls | Fingers come around the grip as short, loose tips with gaps; thumbs rest beside the red buttons | `d1004354-f863-403f-9d60-188bc912f53a` |
| "Pedals need to be stepped on not phased though" | 2, Hands on the controls; same fault in 3, Legs and pedals, rated Really bad | Boots sink through the pedal bars; the soles should rest on them | `93d0c2b6-339d-4a38-bd57-8bc18670730b` |
| "Wjere did this jutting wall come from? fix that." | 6, The rear ramp (the label says "Looking left and down", but no wall is there) | A large flat slab behind the ship, plus small posts and a block around the ramp | `9dc4b1ec-6f59-4d84-9049-9fa2631868da` |

**The jutting wall, already diagnosed.** Parts of the collection `ChatGPT cockpit` are wider than the tail of the 2.3 hull and come out through its skin. Names start with `C 166 | `: `Inner tail liner` (the slab, x -11.8 to -5.9, y 0.6 to 0.7, z 1.6 to 2.6 m in ship measures: x forward, y left, z up), `Frame lug.003`, `Rear shoulder`, `Rear shoulder.001`, `Door lintel`. The hull is `Ornithopter 2.3 | Body`. Measured in 2.5 and 2.6, both have it, so avoid shots of either ship from behind until it is fixed. Only the left tail side and the ramp frame were measured: check the right side and every other part of that collection against the hull. Ship measures to file: (y - 0.78, -x, z - 1.71).

To answer again in these threads, continue my replies `61320b63-2ebc-4d02-a5f2-745fff92c5e7` (fingers), `9704a490-ce79-46ea-b072-625ce03e4d0d` (pedals) and `64751620-43ca-4a23-8810-da5d132e8f8a` (wall).

- "Needs cleaned" (thread `d7e7287e-5185-4b6f-ab41-3d346cba319f`): cleaned by guess in 2.6. I asked whether the right spot is clean now; no answer yet.
- Known in 2.6: palms press up to 18 mm into the round grips; the coat is still closer than planned to the cloak's edge in places, not visible in the pictures checked.
- Paul's hands do not follow the yoke's motion yet. Legs and ramp are posed, not animated.

### Environment (palace materials, decks, walls)

- Materials v02 wait for Lucas's rating. After that: tell the coordinator; the city thread puts them into a new city copy. File, names and scale are in `M\PalaceStone\README.md`.
- The requests behind them: "We need a plasteel material for the entire palace and alias tower. Pretty much a mix between these sand bricks and the plastic look we see on the palace pyramid right now" and "This brick work looks too good to get rid of. I think we need a mix of bricks and plasteel and Plascement" (read as plascrete). Also "Different material then the entire palace" (the decks).
- Not done: the green wall panels are still the old plain material and look like plastic next to the stone. Not asked for by Lucas yet, worth offering once.
- Not checked: flicker of the materials in motion.
- Decks: the start and end of Hayt's walk are my assumption.

### Characters (page of the 14 people; none of this is started)

Every thread below has a "noted, not fixed yet" reply. Once fixed, follow up there: read the thread with read_comments and pass the id of my reply as continues_reply_id. Two replies ask Lucas something, so check for answers first: `232f9fc8` (fan collar or steel tanks) and `c952f04c` (plain blade or worm tooth, my pick is worm tooth).

| Lucas's words | Picture | Person | Thread |
|---|---|---|---|
| "Bring the front collars down lower so we dont hav these weird intersections of phasing through the beards and chins" | 5, Faces up close | Everyone with a cowl. Already marked resolved, still not done | `9d9ce1d9-0594-4cb9-81d0-8202b796f955` |
| "Phasing into his cheeks" | 5 | Probably Salt elder or Dusk elder | `98da7a6c-999b-4345-9706-2f59fa70109b` |
| "Phasing through chin" | 5 | Probably Stilgar or Canopy pilgrim | `2b0e3dc9-d741-4d4c-9554-253a5e9b7eb2` |
| "Good height" | 5 | Probably Fremen scout or Water-world pilgrim: use as the model height | `56def566-2e5e-413a-aa3a-ceb47a856c39` |
| "Bring the collar down a lot" | 5 | One of the cowls, not known which | `8bbc0ba2-c6e3-48af-a187-f9d4111e3d4b` |
| "Bring the collar down a lot" | 5 | One of the cowls, not known which | `28c155fe-5b58-4389-9065-cab1600a422f` |
| "Bring the collar down" | 5 | One of the cowls, not known which | `46807546-89ad-465c-abfd-9e978d5d683a` |
| "What is this? Doesnt look like dune" | 7, From behind | Probably the Hoop cloak's pleated fan collar, or the Sand sweeper's two steel tanks | `232f9fc8-ffbe-4402-88ae-c6a554ed42be` |
| "Weird droop" | 7 | Probably the pointed back of the cowl: Fremen woman or Hoop cloak | `55a3e31e-9602-4ba7-9298-790a53aca76d` |
| "Werid falling droop" | 7 | The other one of these two | `a40cbd4d-1d87-4f49-919e-13c93778959a` |
| "Hand phasing through the cloak" | 8, Evening light | Probably Fremen woman, her left hand | `28aae5bc-9644-45b2-9e95-492d72a0b5f8` |
| "Hand is weirdly oriented" | 8 | Probably Stilgar's right hand or the Fremen woman's knife hand | `4d6a9a45-6c3b-4852-bf8f-794015570258` |
| "Differnt color cloak then what shoulder garment is" | 8 | Probably Stilgar (sand cowl, green cloak); Salt elder has the same split | `df11f10a-e793-4ab1-8fdb-90a49834d290` |
| "Staff has weird curve. We need blade to be straight or have it made with a worm teeth blade" | 8 (also seen in 7) | Palace guard, object `pike blade` | `c952f04c-714f-40e4-bd46-5bc012fe10f9` |

Simplest safe reading for the collars: lower every cowl in picture 5 (Stilgar, Fremen woman, Salt elder, Dusk elder, Canopy pilgrim, Hoop cloak) until chin, cheeks and beard are clear.

- No light versions of the 14 people for crowds. No walk cycles, Hayt included. A short motion test for Hayt was promised.
- Paul's older face is waiting for a rating.

### Alia

- No open comments. The white dress version is still from Cast160 and has not had the Cast162 quality pass. The white cap belongs only to the dress.

### Hair

- Nothing open. Lucas dropped further hair fixes.

## 5. Lucas's standing rules

- Previews first, as pictures on a page with the four buttons "Really bad / Neutral / Good / Really good". Few slides, no downloads. Nothing goes to Git until Lucas approves.
- Saving usage (Dec 22): one or two threads at a time, low-res tests, only a few images per check, 4K only for final approval, Sonnet for routine work such as file cleanup and batch renders.
- Still images only, no video, unless Lucas asks.
- New versioned files, never overwrite. Do not download or buy anything without asking (name, source, size).
- Designs are original: no film copies, no actor likeness. Not "normal Arabic culture", but "a weird new culture from Dune". No wood. No tires, grav only. Not too worm-like. Big, calm shapes, no neon.
- Flight must look physically possible: lift sits over the weight.
- Save pictures of every ornithopter version in `Evolution_for_Video\Ornithopter\` for Lucas's video. Next number: 12.
- Characters: Paul about 35, never boyish. Hayt without cape or gloves, face and hair approved. Proportions "super human", never clay dolls.
- Write short, plain messages without em dashes. Say only what was really seen or checked. Read the thread and page comments often.

## 6. Tried and rejected

- Hair: clump cards ("looks way worse"), one molded piece hugging the head (looked wet), very fine lines everywhere.
- Hayt: cape, gloves, steel shutter eyes, protruding iris, beard line high on the lips.
- Legs: webbed toes looked like duck feet.
- Vehicles: wooden or wheeled market carts (medieval), guild ship v03 front (Lucas wanted the original navigator front back), freighter crane, luxury ship with the engine at the back.
- Cockpit: ChatGPT's gloves, a blue panel in another style than the rest.
- Materials: thin cast layers in plascrete (looked like wood), pebble patches (lichen), strong scouring on plasteel (white blotches in low sun).
- Cloth: self-collision crumples cloaks and lifts them off the floor. Leave it off.
