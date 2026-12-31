# Arrakeen change log

This repository tracks project decisions and checkpoints. Scene files, rendered clips and reference art are not yet stored here.

## 1.6.17i · 2026-12-30 · Hayt's new uniform and face, new walk, calm handshake camera, clear sky, harder bank

- **Hayt's uniform v16** (`Uniform1230`): white coat with an overlapping flap over a tan stillsuit, square mesh panels, stitched collar edge, gold dress buttons, every green part in dark pine. Lucas rated it Really good and picked the green.
- **Hayt's second face v03** (`HaytFace01`): approved by Lucas. The first face is kept.
- **Walk and forearm clasp** (`Walk1617`, city 1.6.17f): a walk built from footprints instead of a sliding jog, the robe as cloth, and both arms reaching out of the last step.
- **Clear sky** (1.6.17g): no clouds in any shot, as Lucas asked.
- **Calm handshake camera** (1.6.17i): no zoom into the clasp, as Lucas asked. Do not use 1.6.17h.
- **Shoulders 55 cm** and two uniforms that can be swapped, not in a city file yet.
- **Harder bank and matching controls** (`Bank1617` and `Controls1617`, city 1.6.17d and e): the ship leans about 45 degrees in the refinery turn, and the yoke, hands and horizon dial follow. Lucas rated it Really good. The bank itself was made on December 29.

The uniform and the new face are not in the city file yet. The walk, camera, sky, shoulders and the new face on the uniform still wait for Lucas's rating.

Not included: .blend files and stored motion data (size), video clips, reference photos and videos, ChatGPT's walk and handshake (still being worked on), and the builders of city 1.6.17a to c from December 28 (new harvester and carrier, ground, spice factory).

## 1.6.16b · 2026-12-28 · Approved palace, factory, vehicle, cabin and city detail work

Brings the December 28 city studies from PR 12 to main. That pull request was merged into the branch of PR 11, not into main.

Added the builders for the palace wind blade walls, high windows, roof towers and the falcon drawn from Lucas's own sketch, carrier v06 to v08 with harvester v06 and v07 (cockpit and gold windows), and the passenger cabin with colors and materials. Added 16 approved stills, notes for each folder, and new status, roadmap and preferences.

None of this is in the main city file yet. Not included: .blend files (size), the world ground and the forearm clasp (not rated yet), and rejected versions.

## 2026-12-22 · City 1.6.11c to 1.6.13, approved models and render optimizer

Added the builders, checks and notes for 1.6.11c Bazaar, 1.6.11d Works, 1.6.11e Port, 1.6.11f Continuity, 1.6.11g Models, 1.6.12 Finish and 1.6.13 Focus (render optimizer, about 44 hours for the FINAL flight instead of about 235), plus the cast, palace stone, landing deck and fleet builders. Added PALACE_MATERIALS.md with the 25 approved materials and their swatches, the two handoff files, the review page template, approved stills, and the old 1.15 stills for the progress video. Updated status, roadmap and preferences.

Not included: .blend files (size), the palace falcon (being reworked), and the in-progress thumb and forearm-grip passes.

## 2026-12-20 · Production package

Added the production package so any model can pick up the project cold: MASTER_BRIEF, CURRENT_STATUS, USER_PREFERENCES, CREATIVE_DIRECTION, TECHNICAL_SPECIFICATIONS and PRODUCTION_ROADMAP, plus Blender, Scripts, Materials, Geometry, Reviews, Reference_Index, Flight, Render_Tests and Documentation folders with READMEs. CURRENT_STATUS comes from a read-only inventory of the local project folder; the latest local checkpoint is 1.15.0 Watch Galleries. No approved checkpoint is recorded yet.

New rule from Lucas: content first. Structures, layouts, textures and colors are locked on still reviews before any video is rendered.

## 2026-12-20 — Sunset foundation checkpoint

Codex's local verification report identifies Arrakis_Sunset.blend as the main expanded scene and Arrakis_Population_test.blend as a separate proxy study. Earlier review and backup files are preserved. These assets have not been uploaded to this repository.

The report describes a 1.5 metre per Blender unit scale, a 10.274 metre R2 hull, a 24,140.16 metre transparent hemisphere radius and an 8,046.72 metre city survey radius. The dome is not an interactive travel boundary.

The proposed flight spans frames 1–7,200 at 24 fps (approximately five minutes and 31.85 km). Codex reports frame-by-frame terrain clearance checks and two decoded 48-frame test clips. The complete five-minute movie has not been rendered. The report's checks and saved geometry still need independent review.

The population test uses simple proxies; it is not a finished crowd. The current foundation is deliberately basic, editable and upgradeable, with movie-like realism a later goal.

## In progress

A separate next layout pass is underway: denser connected but distinct mesa-like homes, neighborhoods, markets and other city uses, rather than mostly houses. The user wants clay and sand, Aztec and Inca inspiration interpreted as a futuristic Dune setting, with homes a little nicer and bigger. Preserve the city scale, previous versions and aircraft/formation clearances.

Pending: review the revised plan and pilot views, reception doors and Alia's accessible tower outlook; verify the route and clearances after changes; replace proxy detail gradually. Dot's separate reference brief is design inspiration, not scene geometry.

## 2026-12-20 — Basic city, color and landing pass

A separate basic city and color study added denser connected housing, market streets and other civic uses, with editable gray, green, gold, red and blue materials. Local row and market previews show simple prototypes; citywide pedestrian connectivity is not verified. The color checkpoint opened in Blender after the reset. Earlier versions remain available.

A separate Arrakis_Port_Touchdown.blend stages a very large transport beside the ports. Its 500 m length is a provisional design choice, not a fixed user-specified dimension. The short pilot clip visibly shows the descent and contact. Codex reports a 7,200-frame conservative geometric check with at least 90.5 m to the moving ship and 29.6 m to static terrain after allowances. The full five-minute movie has not been rendered.

The landing is a basic vertical animation with static standards and a pad color cue; dust, sound, retracting legs and moving troops are not implemented. An Alia tower and walk-out-route check is underway in a separate pass. Scene files, clips and reference art remain local and are not included in this repository.
## 2026-12-20 — New layout, pilot and design review

The user's new sketch is the current layout guide. North is at the top: the mountain range should be west and north, the smaller ridge east, the castle central and the gate south. Keep the liked ridges, fit walls between them, and check terrain, route and flight together. Codex plans the main port in the southeast on a new copy.

Dot's reviewed directions include the Split Octagon port, Branching Fan, Alia's Notched Needle, the Courtyard Mesa, Terraced Fingers and Split-Court Arcade apartments, Shaded Procession, Terrace Market and Diagonal Gate palace. A dense, continuous gate-to-temple pilot is planned using Dot's revised road system; check entrances, walkability, overlaps and cockpit views before extending it.

The user confirmed traditional desert wind-ventilation towers as the intended reference and wants some added. Trial a few roof- or wall-integrated barjeels while keeping lanes clear. The proposed dimensions are visual starting points, not validated engineering. The high tower ledge remains a study pending the user's drawing and sightline checks.

Status: Codex has acknowledged these requests and is working on them. The new layout, tower geometry, final checkpoint and checks remain unverified here. Preserve earlier files and the flight. After a substantial batch, provide a visual review with the five clickable ratings.
