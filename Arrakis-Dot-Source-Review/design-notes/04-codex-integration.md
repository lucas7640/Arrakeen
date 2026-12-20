# codex integration

Archived Dot design notes. Later decisions take precedence; not evidence of implementation in Blender.

### 2026-12-19 20:30 UTC | design record

Build Dune Messiah-era Arrakeen in the existing `C:\ArrakisProject\Arrakis.blend`. Continue in this Codex project after the reference review. Use the approved images in `C:\ArrakisProject\References`, with the Paolo Puggioni image featuring Alia as the strongest visual reference. Use it for atmosphere, scale, and visual cues, not as a composition to trace. If you can’t identify that image, say so instead of guessing.

**Preflight:** Inspect the existing scene, collections, units, active camera, constraints, keyframes, and flight path. Check for unsaved Blender edits before writing. Back up the existing blend outside the working file, then add geometry in separate, named collections in the same project. Keep one task responsible for writing to the blend. Preserve the camera, its rig, and its flight path.

**Build in this order:**

1. **Shield Wall and terrain.** Build a continuous natural escarpment with broken strata, buttresses, talus, and sand banked against the base. Set Arrakeen on the sheltered side. Fit the Wall around the existing flight corridor; don’t move the shot to fit the terrain.
2. **Imperial palace and Alia’s palace.** Block both from the existing camera before adding detail. Make the emperor’s palace monumental through broad stepped wings, terraces, and deep shadowed entrances. **No super-pyramid.** Give Alia’s palace its own silhouette and forecourt. Pull specific proportions, material, and lighting cues from the approved references and say which image guided each decision.
3. **Arrakeen and its immigrants.** Connect the palaces to dense city blocks, market streets, and an arrival plaza. Show the influx through varied groups of arrivals, families, pilgrims, traders, and baggage. Use low-poly instances for distant crowds and reserve distinct poses and silhouettes for figures nearest the camera.
4. **Cockpit, sand, and atmosphere.** Fit canopy geometry around the existing view without changing the camera rig. Keep sand color continuous across the shot; use side light, dust, and distance haze to separate the city, Wall, and far desert. Use only verified reusable textures and log their source and license.

**Verify before calling it done:** Preview the approach, bank, Wall reveal, and exit in Blender. Check that the palace silhouettes are distinct, the crowd reads at shot scale, and there’s no clipping. Compare the camera transform, lens, keyframes, constraints, and flight path before and after. Report what was built, what remains blocked out, what you couldn’t verify, and where the backup is. If either source path is unavailable, stop short of claiming a build.

---

### 2026-12-20 00:34 UTC | design record

**7:30 p.m. ET | Arrakis build plan.** First prove the flight through the Shield Wall with the hero craft, one optional left escort, plain materials and no dust. If the saddle or cockpit doesn’t read, fix the preview geometry before spending time on textures or crowds.

1. **Protect the original.** In `C:\ArrakisProject\Arrakis.blend`, record the current **File > External Data > Report Missing Files** result. Use **Save As** with **Remap Relative** enabled to create `C:\ArrakisProject\Preview\Arrakis_Integration_Test.blend`. Reopen it, confirm important libraries and images still point to the intended files, and set a separate preview output folder on the copy. The three earlier draft scripts each guard a different exact test filename. Adapt them to this one explicit integration path without weakening the original-file guard. [Blender Save As documentation](https://docs.blender.org/manual/en/4.5/files/blend/open_save.html)
2. **Record the shot before building.** Capture the active and marker cameras, timing and fps, lens and clipping, camera hierarchy, constraints, animation bindings, and evaluated camera and carrier transforms at the shot beats. Verify the terrain datum, world units, downwind direction and actual aircraft body carrier. Use an independent carrier for the cockpit and formation, not the camera’s look rotation. Compare the same baseline after integration.
3. **Build in dependency order.** Stage `Near Desert` and `Far Desert` from dune v2 plus the [4:00 refinement]([private link omitted]). Use the evaluated receiving terrain to check buried edges. Stage `Shield Wall / Cliffs` and `Talus` with the [5:00 wall patch]([private link omitted]); keep the saddle open. Rebuild `Hero Exterior`, `Pilot View`, `Left Formation` and `Test Views` against the destination carrier using the [6:00 cockpit patch]([private link omitted]). Then add the [7:00 Look layer]([private link omitted]). Test swept wing envelopes against both dunes and rock, including each escort’s own track. Don’t reuse the wall draft’s default clearance as the wing radius.
4. **Block the city after the shot clears.** On the sheltered side, start with a broad, monumental emperor’s palace with setbacks, not a super-pyramid. Give Alia’s separate palace a recognizable terrace silhouette, then stage small immigrant arrival groups along visible streets and gates. The likely favorite, [Puggioni’s *Alia Overlooking Arrakeen*](https://paolopuggioni.artstation.com/projects/blK6Oo), is from *Children of Dune*. Confirm it against the local reference and borrow the layering and mood, not the layout. If the current camera never reveals the city, flag that instead of redirecting it.

**Preview gate:** Make low-resolution stills at **f1** (clean horizon, no sand crawl), **f80** (wall readable through the canopy), **f145** (unobstructed saddle, wings clear), and **f240** (open sand and good separation). Use the optional left-glance camera for viewport inspection only. Then play a contiguous 1–2 second preview around the hardest beat at shot fps, with dust off/on. Inspect wing strobing, glass, ripple shimmer and escort occlusion. Reject the pass if any original camera baseline differs, clearance is unknown, or the render points at production output.

**Project not inspected.** The dune, wall, ornithopter and look drafts were delivered as text. Arrakeen and wall-foot drifts are still to be built. No code ran and no files changed.

---

### 2026-12-20 00:41 UTC | design record

**7:45 p.m. ET | Handoff for the existing Arrakis Codex project.** Paste the brief below into that project. I verified the source drafts in this chat. This is not a merged runnable package. I couldn’t inspect the Windows project or post to Codex, and nothing was run or changed.

**Codex brief: Integrate the Arrakis fly-through without changing the shot**

Work from `C:\ArrakisProject\Arrakis.blend` and the approved references in `C:\ArrakisProject\References`. Keep the original untouched. Target Blender **4.5.x** for these drafts; if the installed version differs, review the API before testing.

**Source versions and load order**
1. [Near/Far Dunes v2]([private link omitted]) + [4:00 crest and terrain patch]([private link omitted]). Build `ARRAKIS_DUNE_PREVIEW_v2` with `Near_Desert` and `Far_Desert`. Check receiving-ground contact using evaluated meshes, not Z=0.
2. [Shield Wall v1]([private link omitted]) + [5:00 backing and clearance patch]([private link omitted]). Build `ARRAKIS_WALL_PREVIEW_v1` with `Cliffs` and `Talus`. Keep the backing recessed and the saddle unobstructed.
3. [Full ornithopter v1]([private link omitted]) + [6:00 alignment and left-glance patch]([private link omitted]). Build `ARRAKIS_THOPTER_PREVIEW_v1` with `HeroExterior`, `PilotView`, `LeftFormation` and `TestViews`. Follow the verified body carrier, not the camera’s look rotation. Start with one optional left escort. The preview camera is never assigned to the scene.
4. Use the [7:00 procedural look layer]([private link omitted]) with the [6:30 texture shortlist and licenses]([private link omitted]). Create the `ARRAKIS_LOOK_PREVIEW_v1` material definitions and shared coordinate Empty before the terrain stages, assign roles at mesh creation, and audition light/dust after geometry passes. Keep near sand and future wall drifts consistent, drop bump on the far dunes, and leave the original terrain, World and aircraft materials unchanged. See the [7:30 build plan]([private link omitted]).

**Integration contract.** The individual scripts have mutually exclusive exact-copy guards and some run at module level. Do not paste them end to end. Refactor them into explicit, import-safe build stages that receive the verified scene, datum, and a shared new-ID tracker. Keep the separate drafts intact. The manual checkpoint is `C:\ArrakisProject\Preview\Arrakis_Integration_Test.blend`, made with **Save As > Remap Relative**. Compare **Report Missing Files** before and after and verify critical links resolve to the right files. Require that exact resolved integration path, reject aliases to the original with `samefile`, and stop on conflicting preview names. Stage new collections and roll back only IDs created by this attempt, in dependency-safe order. No automatic saving or global cleanup.

Use one measured configuration for scene and camera names, world units per meter, dune and wall origins and heading, receiving terrain, shot range, carrier axes, pilot eye and escort offsets. Keep the stage scales explicit. Start with the draft’s 6.5 craft-unit swept radius multiplied by measured craft scale, then add geometry and curve-sampling margins in world units before converting to wall-local units. Validate the bound and test each escort on its own sampled track against evaluated dunes and rock. The wall’s default clearance of 4 is not an accepted wing envelope.

**Accept only if all of these pass**
- Original camera and carrier references, marker bindings, lens/clipping, hierarchy, animation, constraints, timing and evaluated transforms match the pre-build baseline. Check the full shot for unexpected camera switches. No changes to the flight path.
- **f1:** low dash, legible horizon, no crawling grain. **f80:** Shield Wall and canopy read through the bank. **f145:** saddle clears the full hero and escort wing sweeps, not just camera position. **f240:** open sand remains readable; test the left glance separately and check full escort silhouettes, not just their projected centers.
- Play 1–2 seconds around the hardest beat at target fps. Check shimmer, wings, glass and dust off/on. Render only into a separate preview folder. **Stop** on wrong copy, incompatible Blender, missing or ambiguous dependencies, name conflicts, unresolved terrain contact or clearance, a changed camera baseline, or output outside the preview folder. Treat these as blockers, not reasons to move the camera.

**Still to build:** the integration runner and full sampled terrain/wing clearance check, wall-foot drifts, and the city. After the flight passes, block out Messiah-era Arrakeen on the sheltered side: broad emperor’s palace with setbacks, not a super-pyramid; a distinct Alia palace; and readable immigrant arrival groups. Confirm the local Puggioni image before using it as composition inspiration. If the existing shot never reveals the city, report that instead of moving the camera.

---

### 2026-12-20 13:57 UTC | design record

Read `Arrakeen-Road-System-v1/README.md` and inspect the sample corridor layout. This replaces the sparse pilot district. Map both dense approaches to the actual Wall Gate, shipyard customs exit, and castle/temple forecourt. Keep the markets and attached apartments on the main roads and loading behind them. Report how the plan fits before making changes. Leave the active Blender scene, camera, and flight path untouched.
