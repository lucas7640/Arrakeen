# Arrakeen | Claude production handoff from Lucas's Visual Tab

## Start here

You are continuing Lucas's existing Blender film. The immediate task when Lucas tells you to proceed is **1.6.11c, Marketplace Animation**. Start from **1.6.11b Tides**. Finish that checkpoint, verify it without rendering, and report back. Treat later sections as a production backlog. If Lucas asks for several passes together, save and verify each separately. His latest instructions take priority.

**Working root** `C:\Users\Lucas\ChatGPT\Arrakis`

**Mesas** `C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas`

**Full city input** [Arrakis_1_6_11b_Tides.blend](FlightPreview/Mesas/Tides1611b/Arrakis_1_6_11b_Tides.blend)

```text
C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\Tides1611b\Arrakis_1_6_11b_Tides.blend
```

Verified at handoff, 677,834,802 bytes. SHA-256 `B5FF244F3B66C1A6C5E6DB4B3C57D904D3B75017BB4858CCE78912B46BAD96B1`. If this differs, inspect for Lucas's intervening edits before selecting a base. Keep both versions. A newer character study in Cast162 is a separate asset. The old header in `FLIGHT_ROADMAP.md` still refers to Sirocco. Follow the checkpoint chain below for the current state.

**Suggested new output** `C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\Bazaar1611c\Arrakis_1_6_11c_Bazaar.blend`. Bazaar is a proposed working name. If occupied, use another revision. No output for 11c has been created in this handoff.

### Operating instructions

- Work locally in a new versioned directory per pass. Leave the existing Blender window, approved files, source assets, other agents' files and old review folders intact. Never save over the input. No pushing, publishing, external generative services, or uploads. No installs needed.
- **No renders for now.** Lucas wants meaningful changes between reviews and is conserving usage. Use background Blender, numerical checks, and saved data. Skip animation renders, viewport captures, and automatic preview generation until requested. When he asks for a still, evaluate the requested frame directly. When he asks for a short test, render only that range. Inspect actual outputs before making visual claims.
- Preserve the active pilot camera, lens animation, route, speed, banking, formation, animation timing, landing and ending. Keep city layout, existing materials and light balance. Tell Lucas first if you think a change to the route or layout is necessary. Never silently replace the POV with a showcase camera.
- Optimize for reading motion from hundreds of metres away. Use inexpensive grouped movement, shared geometry and restrained timing. Avoid individual rigs or high-detail passersby for this flight. Keep hero characters and existing full-detail scenery intact.
- Save real Blender-native motion. A reopened file should play without running an external Python handler, fetching files from the internet, or installing dependencies. Preserve existing relative asset paths with relative remapping on save. Never purge the file, flatten the city, realize all instances or unlink source collections as a shortcut.
- Give Lucas a short result with the update number, exact path, actual changes, checks, limitations and what comes next. Separate numerical checks from visual review. Report any pending design decisions. Record status next to each new checkpoint. Only Lucas signs off on appearance.

## What exists

All short paths below are relative to Mesas unless otherwise stated.

| Checkpoint | Purpose and evidence |
| --- | --- |
| 1.6.7e Sirocco through 1.6.10e Vigil | Earlier corrections to approach, controls, cockpit, environment, characters, deck and clasp. See `Sirocco167c/Review-notes.md`, `Pilot-settings.md` and `index.html`. The older clips have simplified shading and geometry. |
| 1.6.10h Loggia | Lucas approved Alia's balcony. `Loggia1610/Arrakis_1_6_10h_Loggia.blend`, `index.html`, `Alia.mp4` and `trace.py`. The movie is an earlier isolated lens study. |
| 1.6.10i Vesper | `Vesper1610i/Arrakis_1_6_10i_Vesper.blend`. Alia's Cast161 hero head, eyes, brows, lashes, teeth and detailed hair groom adapted to her ceremonial outfit. The complete stillsuit is retained as alternate wardrobe. |
| 1.6.11a Caravan | `Caravan1611a/Arrakis_1_6_11a_Caravan.blend`. 39 moving Drays, 01 boarding with stair deployed. [Technical notes](FlightPreview/Mesas/Caravan1611a/README.md), `verified.json`, `reload.json`, `evaluated.npz`. |
| **1.6.11b Tides** | **Current integrated city**. 1,698 new walkers in 426 groups across 42 routes. The existing 162,150-person gathering has a staggered turn toward the balcony. [Checks](FlightPreview/Mesas/Tides1611b/verified.json), `signature.json`, `tides.py`, `crowd.py`, `routes.py`, `walkers.json`, `walks.npz`. |

Caravan and Tides were checked numerically and reopened. Neither received a rendered visual review. The 39 vehicles follow timed native Bézier actions, without live collision avoidance. They use the wide roads and terminal links, right-hand travel and gentle hover. Dray starts were redistributed. `Transit placements` is historical. Use the saved actions or the Blender text `Caravan | dispatch.json` for current positions. All 6,672 vehicle frames were checked against padded road and obstacle bounds. The smallest padded moving pair gap was about 5.27 m.

Tides uses existing Pilgrim 00–09 silhouettes. The four movement categories are 1,042 residents, 303 walking pilgrims, 175 shoppers and 178 patrol figures. Patrols use color and spacing. The shoppers already pause, so do not add a second overlapping set. Motion is appropriate for distance, with no individual foot rigs. About 74,000 standing figures have a meaningful turn near the tower cue. The saved animation agreed with sampled route positions within 5 mm. The pedestrian margin to traffic was estimated at 2 Hz, with a minimum about 2.87 m. Neither figure guarantees perfect cloth, limb or prop clearance. Existing older gathering density still warrants a future visual check.

## Camera and timeline to protect

The entire piece is Paul's first-person view. Active camera object `167 | Paul • Home at dusk`, camera data `Loggia | Paul 740 mm`. Preserve `Passage | Airframe`, `Kestrel | Camera follower`, `Return | Duncan`, `Return | Escort 1` through `4`, all their existing actions, targets, parenting and constraints. The saved scene is 24 fps, frames **1–6672**. Four flight minutes occupy frames 1–5760, followed by 38 seconds on deck. Frame time in seconds is (frame − 1) / 24. The source of truth for markers is [the Tides signature](FlightPreview/Mesas/Tides1611b/signature.json).

| Frame | Beat |
| ---: | --- |
| 1 | Break out of the southwestern spice storm in a six-craft triangle, point forward, Paul in the base. |
| 673 / 865 | See the returning harvester delivered **to the factory**. Accelerate away. |
| 1177 / 1633 | Fly above South Gate, then pass the civilian spaceport. |
| 2353 / 2665 | Four escorts peel away and approach their North Fort landing area. |
| 2857 / 2953 | Pick up speed, ease into the northern turn and stay close to the city. |
| 3865 / 4129 | Pass the front of Paul's palace and look down at the pilgrims. |
| 4229–4372 | Existing zoom toward Alia and back out. Alia marker 4273. Closest view 4318, about 725 m away, peak lens 740 mm. Preserve optical shifts and look direction. |
| 4633 / 5401 / 5713 | Counterclockwise circuit, royal approach and touchdown on the upper rear balcony with a brief settling motion. |
| 5809 / 5905 / 5977 / 6049 | Look at Duncan in his own craft, swivel, ramp lowers, walk down the aisle. |
| 6289 / 6361 / 6601 / 6672 | Sunset pause while Duncan approaches, rendezvous, reciprocal forearm clasp and end. Duncan and Hayt are the same person in this Messiah setting. |

The head glances are intentional. No spectator cutaways or long pans lingering over individual buildings. The aircraft banks into turns. Preserve the fast wing exposure and existing plume/boost treatment. The orange route on the moving cockpit map communicates the escorts' course to North Fort. Paul and Duncan depart it manually. No autopilot. Use fictional glyphs and numbers on cockpit displays, no English or modern speed labels. The yoke responds to actual aircraft motion with a small lead. Its native drivers use `168 | Pilot settings` and five NLA strips. Keep the grips, gloves, corrected thumb orientation, motion and hand contact. Replacing the airframe action would break those links unless deliberately reassigned.

## 1.6.11c | Marketplace animation, the next working brief

**Goal:** From the pilot seat, the market should read as a sheltered, inhabited strip of color against heavy stone. A passing gust, a few distinct roof motions and pockets of activity will read better than hundreds of simultaneous gestures.

1. Audit the actual saved scene before editing. Inventory visible objects, collections, shared meshes, shape keys, named attributes and modifier order. Look for `446 | Palace souk • cross streets`, `Palace shops`, `442 | Bazaar traders`, `Habitation | Spice counters`, `Resident | Souk`, and `171 | Tides • aerial pedestrians`. Inspect rather than relying on exact string matches or assuming each stall has separate objects. The historic market pass had 99 rows and 594 selling spaces. Use `Surveyor1314/market.json` and its Readme to understand the axes, gaps, footprints and three roof sizes.
2. Identify market sections visible on the existing approach around 3500–4100 and return toward the palace. Frame 3562 has opposing traffic. Check roughly 3757, 3865, 3917–3974 and 4129. Use the camera matrices and projection at those frames. Small props far below pixel scale should stay simple. The canopy and cockpit may obstruct projected elements. Use the palace souk as the primary location and extend the same low-cost treatment to visible neighborhood markets where compatible.
3. Distinguish flexible fabric from poles, bases, hard canisters, counter tops, stock, roofs made of stone, and trailer bodies. The market trailer source is `Fleet116/Market/Market_v02.blend`. It is already represented in the city. Inspect the placed versions first. Preserve the larger tents and the open central road with two lateral connections.
4. Add one reusable fabric motion system. For example, use a native Geometry Nodes group on the existing row meshes, a per-vertex weight for flexible fabric, zero weight at anchors, a low-frequency gust traveling across world space and a smaller asynchronous free-edge flutter. Use sparse local subdivisions only where an otherwise rigid face cannot bend. Protect shared source meshes before adding object-specific weights. Never move rigid merged geometry with a whole-object wobble. Avoid cloth simulations for this aerial pass.
5. Suggested starting values, subject to measured scale: 4–12 cm of departure on loose edges and much less near supports. Vary phase by row position. Include quiet intervals, different tension on the larger shades and consistent wind direction with dust, palms and hair. Keep hanging fabric clear of faces, poles and the aisle at both extremes. Prevent clipping into the next roof. If the present model lacks hanging cloth, add just a few appropriately attached pieces where readable.
6. Let existing shoppers do most of the work. Add subtle vendor responses or small trade gestures only in readable clusters. Keep feet at contact, stalls fixed, and trailers parked. Avoid giving every person the same motion, blocking customer lanes or duplicating the existing Tides pause logic. No new hero models for this pass.
7. Verify visually later when Lucas requests it. For now, evaluate rest, peak and intermediate frames. Report how many rows, canopies or components actually animate, peak displacement, fixed-anchor error, support and lane clearance, and any outliers. Check the largest awning, a smaller one, a row next to a crossing, and a representative outer market. Ensure at least one changed area lies inside the real camera frustum at the intended time. Graph evaluation is not proof of visibility through glazing.
8. Save as a separate 11c file and reopen it. Confirm the animation survives without the generating script. Record the source path, output, checks and remaining weaknesses in a short adjacent README or JSON report. Preserve older scripts and reports. Stop after 11c if that is the only pass authorized.

## Remaining work in order

### 1.6.11d | Industrial activity

- First inspect existing `Harvester carrier v01` load and cable actions, the factory, crawler, dust and timing around 500–900. Retain the deliberate drop-off and motion already present. Add believable supporting motion around the existing handoff, such as a short pause under load, settling dust, receiving mechanisms, covered conveyor movement and a few ground crews standing clear.
- The spice factory is at the southern ridge. The old northern industrial parcel is now North Fort. The arriving harvester returns from the desert for processing. Keep the large industrial masses, wind shielding, smokestacks and eight receiving lanes. Avoid more smoke and dust than the pilot can see through.
- Check continuity of cable ends, wheels or feet at contact, deck clearances, conveyor intersections and drifting dust. Preserve the speed change into South Gate. Report any physical mismatch before disturbing the approved layout.

### 1.6.11e | Spaceport and military activity

- Maintain the raised passenger port, lower supply zone, large Ovoid berth between four upright assist struts, west-facing ramp, gray apron approaches, tan tower and existing pads. Check existing animations and model versions first. Add selective servicing, a ground vehicle or small air traffic in the distance where it improves the frame. Avoid anything crossing the viewer's formation or obscuring the arrival shot.
- Keep the northern entrance closed and segregated. Retain the fort's garage and motor-pool scale, four-escort descent and the existing troop carriers. Use restrained cinematic background activity. Keep landing areas clear, including wing sweep, descent, dust and shadow space. No redesign of the walls, gates or fort.
- Check for double motion from parent actions and overlapping vehicles, especially around 1633, 2353, 2665 and 2953. The civilian Drays are distinct from the heavy troop carriers.

### 1.6.11f | Environmental motion and continuity

- Coordinate the fabric work with royal banners, palm fronds, airborne grit, heat haze and dust. Use one coherent wind direction with local sheltering and gust delay. Keep trunks, foundations and banner brackets fixed. Preserve readability of the city, the factory deposit, the crowd-to-Alia transition and the sunset ending.
- Audit shadows, material repetition, undersized texture patterns, flicker, isolated glow, excessive blue, canopy reflections, the lower-left cockpit glare recorded in the earlier review, visibly looping movement, crowd density and animated geometry intrusions. Check cockpit controls and hand contact, the tower ledge, landing and final clasp. Preserve the approved deck and floor fixes.
- Review the actual quality and completeness of 1.5 surfacing before claiming it finished. The prior scene has extensive look development, but earlier previews used shortcuts. Address outstanding hero surfaces in scoped passes. The older project labels 1.32 Efficiency, 1.33 Masonry, 1.34 Habitation, 1.35 Bedrock, 1.36 Continuity, 1.37 Foundation and 1.5 Materials are a separate production checklist. Do not restart the whole city. Ask Lucas before redefining 1.75 or any older phase whose scope is uncertain.

### 1.6.12 | Cinematic finishing, gated by Lucas

These are proposed substeps. Lucas has not authorized a production render.

- **Finishing and sound.** Check exposure, shadow depth, material separation, glass reflections and motion blur at actual delivery settings. Wings should blend into translucent swept volumes with readable extremes, avoiding slow bird flaps or strobing. Preserve the sunset and amber horizon. Plan original or cleared sounds for canopy vibration, engines, boost, wind, distant industrial activity, landing contact, ramp and footsteps. Keep the inside-to-outside acoustic change. No external music or third-party footage without clearance.
- **15-second production test.** Only after Lucas locks design, textures, lighting and flight path and requests it. Confirm resolution, output format, sampling, color transform and budget. A continuous 15 seconds at 24 fps is 360 frames. Recommend a segment with the market and palace or the transition from the gathering to Alia. Confirm which, and keep the true camera. No silent substitution of a simplified viewport preview for a final-quality test.
- **Cost and full render decision.** Time cold startup, scene preparation, several warm frames, peak VRAM if measurable and write time in the current file. Prefer one Blender process with Cycles Persistent Data per batch. Keep full geometry. Older results in `Sightline160/Readme.md` and `Reuse161/Readme.md` did not justify aggressive proxies. Recheck hardware and actual performance before estimating. Respect off-screen contributors to lighting, shadows, glass, transmission and motion blur. Old camera visibility masks may be stale.
- **Production, only on explicit go-ahead.** Use resumable numbered frames in a fresh output folder, verify color management and available storage, protect existing frames, inspect representative frames and adjacent motion, flag missing or corrupt frames, then encode review and delivery files. Estimate 5,760 flight frames and 912 deck frames separately. Confirm whether the requested master includes the ending. The proposed 1.7 production label is provisional.
- **Longer-term film.** Lucas originally imagined later street-level scenes with pilgrims and ceremonies, an approach to the palace doors, then a making-of story showing original sketches, progress and craft. Treat this as a separately scoped follow-up. The distance walkers will need dedicated close-range cast, animation and surfacing there. Preserve older checkpoints and review assets for that story.

## Art direction and protected design choices

- Cinematic realism at twilight. Aim for lived-in machinery, small seams, motivated practical lights, dusty edges and legible silhouettes. The target is the craftsmanship of a high-end cinematic trailer. Use the two local NASA Moon Base PNGs for material separation, fabric, edge wear and lighting. Keep the Arrakis palette.
- No wood. Doors and built components use plasmetal, steel, plasstone or sand-derived cement. Main roads share sandy tan, industrial surfaces gray and trails brown gravel. Preserve the three shared road profiles and graph. No duplicate or disconnected strips. Use the project's Crossroads tooling if any future approved road edit is necessary.
- Monumental old Harkonnen concrete is sun-bleached warm sand. Keep the 286 terraces as buildings with their tops cleared of houses. Subdued blue traces on water plants. The strongest color belongs to dyed cloth, the maintained spaceport and the imperial emerald, green and restrained maroon accents. Fluorescent lights on old concrete, warm yellow globes in the neighborhoods.
- Keep Paul's angular palace, emerald granite entrance, paired green banners, sand-planted ritual palms, shaded rooftop water and rear royal deck. The lower pad belongs to Irulan. Keep Alia's established tower proportions, fitted speaking ledge, lighting, gown and head movement. The temporary 200 m height reduction was reversed.
- Claude's newer `Cast162/Alia_stillsuit_162_nose01.blend` and `Cast162/Hayt_162_groom04.blend` were found during handoff. They are separate studies. Verify latest filenames and approvals when returning to hero work. Do not import them into the marketplace pass. Preserve Alia's ceremonial wardrobe, dark hair, circlet, wind and eye controls. If replacing Hayt later, retest his cockpit position, gait, cloak, deck contact and forearm clasp. Check for newer Paul assets independently.
- Reference directory spelling is intentional. From the project root use `Refernce Pics\Lucas Hand Drawings` for Lucas's revised route, tower, doors, rear deck, cockpit and tail sketches. Use `Refernce Pics\NASA Moon Base Render Benchmark` for both PNGs. Later verbal approvals and the delivered geometry supersede early sketches.

## Practical implementation notes

- Windows PowerShell. Blender executable at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Installed version previously used was 5.3.1. Blender's bundled Python is under `5.3\python\bin\python.exe`. Local offline Shapely is in `Roads129/deps`. Check availability before assuming an import.
- Local city coordinates are metres. One Blender unit equals 1.5 m. For world-space coordinates use `city_m = 1.5 * world_BU - (7.5, 8124.72, 0)`. Apply evaluated parent and object matrices before converting. The rotated and resized court differs from the original generator. Actor local forward is +Y for Pilgrim sources, +X for Drays.
- Useful read-only inputs include `Surveyor1314/network.json`, `Surveyor1314/profiles.json`, `Caravan1611a/evaluated.npz` (keys "2" through "40", rows indexed by frame minus one, x/y/z metres, roll/pitch/yaw radians), `Tides1611b/walks.npz`, `walkers.json` and `paths.json`. Dray 01 is parked separately. Tides walks use distance along a polyline, eased rest and a slight lateral drift. Consult the saved dependency graph for actual poses.
- The existing Tides scripts are construction history. Do not run them blindly on the current scene. They check filenames, write sidecars or construct data intended for a specific earlier base. Reuse the signature logic from `Tides1611b/tides.py` and protected-action checks from `Caravan1611a/bake.py` in new scripts. The Tides baseline has 229 actions. Hash existing actions by name with key values and handles. Allow explicitly added actions while checking the originals. Also check object and material assignments, native Geometry Nodes links and viewport/render visibility. Action hashes alone do not cover procedural animation.
- To run your own new background script from PowerShell after creating the new folder and writing the script, use a command like the following. This example does not render.

```powershell
$mesas = 'C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$inputFile = Join-Path $mesas 'Tides1611b\Arrakis_1_6_11b_Tides.blend'
$taskScript = Join-Path $mesas 'Bazaar1611c\build.py'
& $blender -b -Y --factory-startup $inputFile --python-exit-code 1 -P $taskScript
if ($LASTEXITCODE -ne 0) { throw 'Blender pass failed. Inspect the log before continuing.' }
```

- Guard saving inside your script. Check the source, assert the destination does not exist, disable save thumbnails, restore the original frame and camera, and save a copy with relative paths remapped. Open that specific saved file in a second background process for QA. Check the process log for actual success and file size. Never report a planned checkpoint as completed.
- If more than one person or agent is working, use separate folders. For the next handoff, record the parent, exact output path, what was tested, what remains unreviewed, and the next authorized scope. Keep the latest playable city unambiguous.

