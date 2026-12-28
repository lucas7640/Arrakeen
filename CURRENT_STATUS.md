# Current status

Updated 2026-12-28 (US Eastern) from Lucas's ratings and the local project folder. The previous snapshot (2026-12-20, layout 1.15) is out of date. Its stills are kept only for the progress video in [Reviews/Old_1.15_for_progress_video](Reviews/Old_1.15_for_progress_video).

Blender files stay on Lucas's PC under `C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\` because of their size. This repository holds the builders, checks, notes and approved stills.

## City file (the film)

| Checkpoint | Folder | What it is | State |
|---|---|---|---|
| 1.6.11b Tides | `Tides1611b` | 1,698 walkers on 42 routes | built (PR #9) |
| 1.6.11c Bazaar | `Bazaar1611c`, `c2`, `c3` | marketplace animation, no wind on ground-level things | built |
| 1.6.11d Works | `Works1611d` | industrial activity | built |
| 1.6.11e Port | `Port1611e` | spaceport and military activity | built |
| 1.6.11f2 Continuity | `Continuity1611f` | environmental motion and continuity | built |
| 1.6.11g Models | `Models1611g` | landing decks 2.0, cockpit 2.4, 14 light cast versions, Hayt, landing legs 2.5 | built |
| 1.6.12b Finish | `Finish1612` | cinematic finishing: glare and light fixes, landing lights, close-up precision fix | built |
| 1.6.13 Focus | `Focus1613` | camera-based render optimizer: about 44 hours for the FINAL flight instead of about 235 | built; Lucas rated all five test pictures Really good |

The full FINAL render needs Lucas's go-ahead.

Newer local city copies exist after 1.6.13 (1.6.12c with Paul's new hands, 1.6.16b with the reworked forearm clasp). They are not rated yet. Lucas set the ornithopter flight aside on 2026-12-24.

## Approved, not yet in the city file

**None of the work below is in the main city file.** Each part is saved in its own file on Lucas's PC. The city pass needs Lucas's go-ahead.

Approved by 2026-12-22:

- **Cast (14 people):** approved and final.
- **Ornithopter interior 3.1** and **landing gear 2.5**.
- **Palace materials:** all 25. See [Materials/PALACE_MATERIALS.md](Materials/PALACE_MATERIALS.md).

Approved from 2026-12-23 to 2026-12-28, with stills in [Reviews/Approved_2026-12-28](Reviews/Approved_2026-12-28):

| Part | Newest version | Folder in `FlightPreview/Mesas` | Lucas |
|---|---|---|---|
| Palace wind blade walls | v02 | `PalacePanels` | picked design B |
| Palace falcon, high windows, roof towers | v10 | `PalacePanels` | Really good |
| Spice factory | v01, clay only | `SpiceFactory01` | Really good |
| Spice harvester | v07, gold windows | `HarvesterCarrier02` | "this looks great" |
| Grav lifter carrier | v08, gold windows | `HarvesterCarrier02` | "this looks great" |
| Passenger cabin | v02, colors and materials | `Fleet116/CabinDetail01` | "these all look great" |
| Ground behind the palace | v02 | `Overnight1228/Ground_v02` | Really good |
| North Fort roofs and yard | v02 | `Overnight1228/Fort_v02` | Really good |
| Workers' houses by the spice factory | v02 | `Overnight1228/Houses_v02` | Really good |
| Roofs of the flat city blocks | v02 | `Overnight1228/Blocks_v02` | Really good |
| Canyon rocks at the start | v01 | `Overnight1228/Rocks_v01` | Really good |
| Temple roof beside the palace | v02 | `Overnight1228/Roof_v02` | "these all look great" |

## Waiting for Lucas's rating

- **Spaceport v02 with materials** (`Spaceport01`). The v01 clay shapes were called amazing.
- **World ground and lighter mountains v02** (`WorldGround01`, local only).
- **Forearm clasp between Paul and Hayt**, city 1.6.16b (`Clasp1616`, local only). The first grip in 1.6.14 was rejected: do not use it.

## Open

- Flicker in motion is not checked for any of the new parts.
- Rocks: one smooth patch where the main road meets them, and the soft hillside to the southwest.
- The small houses near the palace are not started.
- Spice factory: separator towers, receiving hall, unloading sheds, paving and materials.
## Where things live

| Local folder | What |
|---|---|
| `FlightPreview\Mesas\<Name><version>\` | one folder per checkpoint or model pass: the .blend, builders, checks, README |
| `CheckpointReview\` | review pages and their stills |
| `Evolution_for_Video\` | material for the progress video |
| `ARRAKEEN_CLAUDE_HANDOFF_1_6_11b.md`, `HANDOFF_MODELS_2026-12-22.md` | handoffs, also in [Documentation](Documentation) |
| `REVIEW_PAGE_TEMPLATE.html` | template for every new review page, also in [Reviews](Reviews) |
