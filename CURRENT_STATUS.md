# Current status

Updated 2026-12-22 (US Eastern) from Lucas's ratings and the local project folder. The previous snapshot (2026-12-20, layout 1.15) is out of date. Its stills are kept only for the progress video in [Reviews/Old_1.15_for_progress_video](Reviews/Old_1.15_for_progress_video).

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

## Approved models, not yet merged into one city file

- **Cast (14 people):** approved and final, ready for the city.
- **Ornithopter interior 3.1:** complete for now.
- **Landing gear 2.5:** approved for the city.
- **Palace materials:** all 25 approved. See [Materials/PALACE_MATERIALS.md](Materials/PALACE_MATERIALS.md).
- **Green palace walls:** design B, wind blades.
- **New roof towers and higher pyramid windows:** rated Really good.

Plan: put the palace materials, wall panels, ornithopter interior and cast fixes into the city in one pass.

## In progress

- Palace falcon emblem: being reworked. It is not in this repository.
- Paul's right thumb (`Hands1612c`).
- Paul and Hayt's handshake, changing to a forearm grip (`Clasp1614`).

## Where things live

| Local folder | What |
|---|---|
| `FlightPreview\Mesas\<Name><version>\` | one folder per checkpoint or model pass: the .blend, builders, checks, README |
| `CheckpointReview\` | review pages and their stills |
| `Evolution_for_Video\` | material for the progress video |
| `ARRAKEEN_CLAUDE_HANDOFF_1_6_11b.md`, `HANDOFF_MODELS_2026-12-22.md` | handoffs, also in [Documentation](Documentation) |
| `REVIEW_PAGE_TEMPLATE.html` | template for every new review page, also in [Reviews](Reviews) |
