# Current status

Updated 2026-12-30 (US Eastern) from Lucas's ratings and the local project folder. The previous snapshot (2026-12-20, layout 1.15) is out of date. Its stills are kept only for the progress video in [Reviews/Old_1.15_for_progress_video](Reviews/Old_1.15_for_progress_video).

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

Newer local city copies, each made from the one before:

| Checkpoint | Folder | What it adds | State |
|---|---|---|---|
| 1.6.17a | `Harvester1617` (local only) | new spice harvester and carrier | Really good |
| 1.6.17b | `Ground1617` (local only) | new ground and lighter mountains | Really good |
| 1.6.17c | `Factory1617` (local only) | spice factory v03 with materials | materials rated Very good, city view not rated |
| 1.6.17d Bank | `Bank1617` | about 45 degrees of bank in the refinery turn | Really good, rated together with 1.6.17e |
| 1.6.17e Controls | `Controls1617` | yoke, hands and horizon dial follow the bank | Really good |
| 1.6.17f Walk | `Walk1617` | Hayt's new walk, robe as cloth, forearm clasp | not rated |
| 1.6.17g Clear sky | `Walk1617` | no clouds (Lucas's rule for every shot) | not rated |
| 1.6.17i Calm camera | `Walk1617` | no zoom into the handshake, Paul's sleeve rebuilt | **newest**, not rated |

Do not use 1.6.17h: its sleeve has a rough strip. 1.6.12c has Paul's new hands.

## Approved, not yet in the city file

**The work below is not in the city file, except the spice harvester, the carrier and the spice factory** (1.6.17a and 1.6.17c, see above). Each part is saved in its own file on Lucas's PC. The city pass for the rest needs Lucas's go-ahead.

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

Approved on 2026-12-30, with stills in [Reviews/Approved_2026-12-30](Reviews/Approved_2026-12-30):

| Part | Newest version | Folder in `FlightPreview/Mesas` | Lucas |
|---|---|---|---|
| Hayt's new uniform | v16, dark pine | `Uniform1230` | Really good, then picked the green |
| Hayt's second face | v03 | `HaytFace01` | "looks great" |

The harder bank with matching controls (`Bank1617`, `Controls1617`) was also approved on 2026-12-30, Really good. It is already in the city file from 1.6.17e on.

## Waiting for Lucas's rating

Stills of the unrated December 30 work are in [Reviews/Waiting_2026-12-30](Reviews/Waiting_2026-12-30).

- **Hayt's new face on the new uniform**, with the hair made again for the film (`HaytFace01`).
- **Walk, clear sky and calm handshake camera** (`Walk1617`, city 1.6.17f to 1.6.17i). Lucas is having a new walk made in ChatGPT from Lucas's own video. It is planned to replace this walk.
- **Shoulders at 55 cm** in both uniforms (`Walk1617`).
- **Spaceport v02 with materials** (`Spaceport01`). The v01 clay shapes were called amazing.
- **Forearm grip between Paul and Hayt**, first in city 1.6.16b and still used in 1.6.17i (`Clasp1616`, local only). The first grip in 1.6.14 was rejected: do not use it.

## Open

- **Known flaw in the approved bank** (`Controls1617`): Paul's left hand and sleeve pass into the left knee guard in this turn, outside the picture in the three frames checked.
- Flicker in motion is not checked for any of the new parts.
- Rocks: one smooth patch where the main road meets them, and the soft hillside to the southwest.
- The small houses near the palace are not started.
- Light versions of the new face's hair for far shots.
- Uniform and new face have to be put into the city together with the final walk.

## Where things live

| Local folder | What |
|---|---|
| `FlightPreview\Mesas\<Name><version>\` | one folder per checkpoint or model pass: the .blend, builders, checks, README |
| `CheckpointReview\` | review pages and their stills |
| `Evolution_for_Video\` | material for the progress video |
| `ARRAKEEN_CLAUDE_HANDOFF_1_6_11b.md`, `HANDOFF_MODELS_2026-12-22.md` | handoffs, also in [Documentation](Documentation) |
| `REVIEW_PAGE_TEMPLATE.html` | template for every new review page, also in [Reviews](Reviews) |
