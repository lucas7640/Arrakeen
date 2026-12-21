# Current status

Snapshot taken 2026-12-20 around 21:30 UTC from a read-only inventory of Lucas's local project folder. Codex was still saving new checkpoints at the time, so check the folder for anything newer before you start.

## Where things live

The Blender files, renders, clips and reference art are on Lucas's PC, not in this repository. The repository holds documentation, review pages, builder scripts and checksummed inventories.

| Local folder (`C:\Users\Lucas\ChatGPT\Arrakis\`) | What it is |
|---|---|
| `FlightPreview\Mesas\` | **Main working folder.** Every versioned checkpoint, its Python builders and check logs, and a still folder per version. About 8.3 GB in total. |
| `FlightPreview\Mesas\START_HERE.md` | Codex's handoff for the basic city and color study (navigation tips, layers, checks). |
| `FlightPreview\Mesas\VERIFICATION.md` | Earlier verification notes, references and court and port anchors. |
| `FlightPreview\Mesas\Arrakeen-115-Review.html` | Latest still review (layout 1.15, 29 stills). |
| `CheckpointReview\` | Clickable rating pages for earlier versions (Procession through Imperial Terrace 1.10). |
| `Refernce Pics\Lucas Hand Drawings\` | Lucas's sketches. These outrank every other reference. See [Reference_Index](Reference_Index/README.md). |
| `Refernce Pics\` and the top-level images | Third-party inspiration images. Kept local only. |
| `Transfer-audit\`, `Arrakeen-*\` | Older transfer copies and git clones of this repository. Not the working scene. |
| `FlightPreview\Arrakis_Flight.blend`, `Review\`, `World\` | The original flight file and early review and world copies. |

## Latest checkpoint

`FlightPreview\Mesas\Arrakis_1_15_0_Watch_Galleries.blend` (122 MB, saved 2026-12-20 21:21 UTC), built by `watch115.py` and `layout115.py` from 1.14.0. Blender 5.3.1.

**Approval status is not recorded anywhere yet.** Ratings from the review pages are saved in the browser or downloaded by Lucas, not in this repository. Until Lucas marks a version approved, treat every checkpoint as development, and never overwrite any of them.

## Version timeline (all saved 2026-12-20, UTC)

| Version | File suffix | Focus |
|---|---|---|
| (pre-versioned) | `Sunset`, `Population_Test`, `Basic_City`, `Basic_Atreides`, `Port_Touchdown`, `Tower_Walkout`, `Procession*`, `Sunward*`, `Inland*`, `Split_Octagon`, `Crown_Fan`, `Windcourt`, `Meridian*`, `West_*` | Sunset foundation, basic city and color study, port landing, early layout studies |
| 1.1, 1.1.1 | `Royal_Port` | Royal landing |
| 1.2, 1.2.1 | `Spice_Gate` | North expansion: spice district, barracks, twin-cannon towers, citadel |
| 1.3 | `Arcade` | Arcade apartments |
| 1.4, 1.4.1 | `High_Watch` | Watch posts |
| 1.5, 1.5.1 | `Swift_Prototype` | First ornithopter rebuild |
| 1.6 to 1.6.6 | `Nightjar` ... `Spearpoint_Atlas` | Ornithopter, cockpit, Atlas map display |
| 1.7.0 to 1.7.2 | `Homecoming` | Return flight route changes |
| 1.8.0 | `Crown_and_Harbour` | |
| 1.9.0 | `Zenith_600m` | Alia's tower at 600 m, palace rescaled |
| 1.10.0 | `Imperial_Terrace` | Irulan's upper deck from Lucas's rear landing pad sketch |
| 1.11.0 | `Grand_Berth` | Large landing berth |
| 1.12.0 | `Four_Spires`, `Four_Spires_Clear` | Palace spires |
| 1.13.0 | `Ovoid` | Ovoid grand carrier |
| 1.14.0 | `Imperial_Colors` | Palace color pass |
| 1.15.0 | `Watch_Galleries` | Palace watch galleries and citywide layout review |

This repository's [Releases](Releases/) folder documents only up to 1.5. Versions 1.6 to 1.15 exist only locally.

## Open questions from the 1.15 layout review

The 1.15 review asks Lucas to judge these areas. They are the working list for Phase 1 (see [PRODUCTION_ROADMAP.md](PRODUCTION_ROADMAP.md)):

1. **Paul's palace:** towers against the gold roof centers, watch gallery windows, both landing levels, Irulan's balcony, the Royal Court.
2. **Alia's precinct:** the 600 m tower against the dome and neighbors, the speaking balcony, the pilgrim court.
3. **North Fort:** barracks layout, the closed North Gate, four escort bays.
4. **Spice factory:** the southeast refinery against the ridge, carryall and harvester.
5. **Mountain posts:** west lookout, north watch, orbital observatory.
6. **South Gate:** gate and wall proportions, sand over the road at the threshold (clear it or not), support beneath the wall cannon.
7. **Neighborhoods:** repeated roof patterns and gaps beside roads, rooftop wind towers, South Arcade shade and walking space.
8. **Ornithopter:** exterior silhouette, pilot sightlines, side framing bars, instrument panel, navigation display.

## Known limitations (from Codex's own reports)

- Materials are simple shared palette materials. No neutral-light shader pass has been done.
- Population is proxies and place markers. One million residents is a planning target, not built.
- Flight clearance checks are conservative geometric checks against static meshes, not simulations.
- Pedestrian connectivity is spot checked only. No interiors.
- A windshield strut crosses the distant entrance view at frame 4210. An earlier camera 30 framing issue for the smaller tower is still open.
- The full five-minute movie has never been rendered. Per the current rule, it should not be until content is locked.
