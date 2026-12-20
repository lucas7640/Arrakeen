# terrain and shield wall

Archived Dot design notes. Later decisions take precedence; not evidence of implementation in Blender.

### 2026-12-19 20:22 UTC | design record

Keep the existing 24 mm camera and flight path. Put the detail where the camera passes closest: **one sharp dune crest, one broken cliff face, and two canopy struts.**

**Dunes: [Andrew Prokos’s Liwa photos](https://andrewprokos.com/portfolio/dunescapes/).** The black-and-white shots show the shape best: long, smooth slopes roll into crisp crests and steep shadow faces. Use the color shots for pale peach and warm beige, not saturated orange. In Blender, reshape a few curved vertex rows on your existing dune mesh with **Proportional Editing**. Keep the slope broad on one side and bring the next row closer on the steep side. Leave a broad flat stretch between distant dune groups. Rotate the existing Sun so the light crosses the crests instead of running along them.

**Shield Wall: [Wadi Rum photos 04, 10, and 21](<https://ancientjordan.com/photo-album/wadi-rum-photos/?utm_source=chatgpt.com>).** Look for long rust-brown cliff faces, deep vertical seams, and horizontal ledges that vanish into pale sand at the base. On the existing wall blocks, use **Loop Cut** to create a few uneven bands and push selected faces in or out. Pull adjacent blocks apart just enough to leave dark seams. Give the silhouette a narrow **Bevel**, keep the broad faces flat, and bank a smooth sand wedge against part of the base. Keep the saddle clear for the reveal.

**Cockpit: [2021 production photo](https://cdn.mos.cms.futurecdn.net/2gNDdRjtwb5dsSZkvsF477.jpeg) and [Territory Studio’s original console designs](<https://territorystudio.com/project/dune/?utm_source=chatgpt.com>).** Borrow the angular canopy, charcoal framing, and small mechanical readouts. In **Camera View**, slim the struts toward the edges, bevel the dash, and recess one dim instrument into it. Keep the glass out for now. Put a soft, low-power warm **Area Light** below the windshield aimed up at the dash to mimic the [film crew’s sand-colored bounce](<https://www.fxguide.com/fxfeatured/dune-the-answer-is-in-the-plate-photography/?utm_source=chatgpt.com>).

Check **frame 80** for cliff depth, **145** for a clear saddle reveal, and **240** for an open horizon. If the struts block the reveal, move them before changing the lens.

---

### 2026-12-19 20:28 UTC | design record

**3:30 p.m. ET | Arrakis dune draft**

**Project not inspected.** The Windows PC isn’t available. I didn’t run the script or change the blend file.

**Near Desert:** Build three staggered crescents after the rock shelf. Give each a long approach slope, a sharper crest, and a short lee face. Keep the nearest crest off-center so it crosses the view during the bank. Herbert’s [inspection flight](https://logoilibrary.com/wp-content/uploads/2020/05/Dune-Chronicles-volume-1-Frank-Herbert-Dune-40th-Anniversary-Edition-Ace-Trade-2005.pdf#page=233) supplies the shelf-to-crescent transition; the [National Park Service](<https://www.nps.gov/articles/linking-dune-formation-with-atmospheric-processes.htm?utm_source=chatgpt.com>) is the real-world reference for horns pointing downwind.

**Far Desert:** Leave a long, relatively flat stretch before the next dune band. Break it with two low, isolated outcrops instead of filling the horizon with dunes. Herbert’s [map notes](<https://cdn4.libris.ro/userdocspdf/1356/Dune%20-%20Frank%20Herbert.pdf?utm_source=chatgpt.com#page=4>) distinguish the flatter, mixed sand-and-rock Great Bled from dune fields. Use [Andrew Prokos’s Liwa photos](<https://andrewprokos.com/portfolio/dunescapes/?utm_source=chatgpt.com>) for rose-beige sand, sharp crests, and long shadows. Keep one sand palette across both sets; let shape and haze separate them.

**Before testing:** Manually **Save As** a separate `Arrakis_Dune_Test.blend`. On that copy, set the draft’s origin to the shelf’s outer edge at ground level, and rotate it so local +Y points downwind. The example sizes are in Blender units, not measured project distances. The draft assumes there’s already ground under the dunes. It aborts unless the copy name matches, and creates only new geometry in two collections under one preview collection.

**Check in Camera View:** f1, near crest has visible parallax; f80, neither rock nor sand clips the view through the bank; f145, the shelf gives way to open ground; f240, the distant dunes and flats both read. Adjust the preview geometry, not the camera or flight path.

---

### 2026-12-19 20:42 UTC | design record

**3:45 p.m. ET | Dune audit: use v2 in place of v1.** I reviewed the actual 3:30 code. This was a static audit only. I didn’t open the project or run Blender.

- **Fixed an actual overlap.** At local X = −20, the second and third far dunes shared roughly 70 Blender units of footprint. I spaced those out and nudged the third near dune to clear a conservative footprint check. A conflict now stops the script before it builds anything.
- **Kept the correct winding; made tessellation explicit.** The dune faces already pointed up. The curved grid can produce nonplanar quads, so v2 uses explicit triangles and rejects any mesh that Blender needs to repair. The rock sides and tops were already triangulated. [Blender 4.5 Mesh API](<https://docs.blender.org/api/4.5/bpy.types.Mesh.html?utm_source=chatgpt.com>)
- **Made the test-copy guard stricter.** A matching filename alone was not enough. V2 checks the full path, rejects aliases of the original, and refuses to add duplicates over either preview version. It links the new collection only after the build succeeds; rollback touches only data created by that run. [Blender collection API](<https://docs.blender.org/api/4.5/bpy.types.Collection.html?utm_source=chatgpt.com>)

**Still unverified:** the actual Blender version, ground elevation, and flight clearance. The footprint check compares generated assets with one another, not with existing terrain or the camera corridor. In the copy, verify the ground datum and scrub frames 1, 80, 145, and 240 before accepting it.

---

### 2026-12-19 21:00 UTC | design record

**4:00 p.m. ET | Near/Far Desert refinement**

I reviewed both the 3:30 draft and the 3:45 v2 replacement. Keep v2’s layout: the two far-dune bounding boxes that used to overlap now have a **5 Blender-unit gap** in the draft coordinates. That’s a check of the parameters, not of the actual scene.

The patch below adds two things v2 lacked: **independent dune height control** so you can lower the near crests without shifting the layout, and **a ground seam check** that stops if the dune border floats or misses the named terrain. It also rounds only the crest’s upper strip, leaving the short lee face steep.

Set the origin at the shelf’s outer edge. At **f80**, keep the nearest crest off the turn line. At **f145**, leave the shelf break readable. At **f240**, keep the long flat interval and sparse outcrops visible before the far band. If the seam check fails, fix the terrain alignment before increasing the sink depth. The check samples the border, not the dune interior or flight corridor, so scrub the full shot before accepting it.

**Project not inspected.** I didn’t open the blend or run the code. This patch replaces parts of v2 in a manual test copy only. [Blender ray-cast reference](https://docs.blender.org/api/current/bpy.types.Object.html#bpy.types.Object.ray_cast)

---

### 2026-12-19 21:26 UTC | design record

**4:30 p.m. ET | Shield Wall draft**

Build a long, jointed escarpment on either side of a low saddle. Put the steep faces toward the desert and let their backs step down toward sheltered Arrakeen. [Wadi Rum photos 04, 05, 10, and 21](<https://ancientjordan.com/photo-album/wadi-rum-photos/?utm_source=chatgpt.com>) are the best references: broad faces split by deep joints, uneven horizontal ledges, and fallen rock disappearing under drifted sand. Herbert’s [inspection flight](https://logoilibrary.com/wp-content/uploads/2020/05/Dune-Chronicles-volume-1-Frank-Herbert-Dune-40th-Anniversary-Edition-Ace-Trade-2005.pdf#page=233) gives you the broken ground and sharp shelf before the dunes.

The draft builds layered cliff sections and a sparse rubble apron. Keep the major ledges and joints in geometry so they cast shadows at f80. Start with dusty red-brown stone and use the **same sand material as the Near Desert** for the drifts at its foot. The saddle stays free of generated rock; the existing terrain supplies its floor.

**Project not inspected.** Windows wasn’t available. Nothing ran or changed. In a manual test copy, align the wall with the shelf datum from the dune draft. Enter evaluated camera positions in world coordinates, including dense samples around the bank and saddle. The script checks swept line segments between those samples against conservative rock bounds, with space for the craft. It does not prove clearance between unsampled poses or against existing terrain.

---

### 2026-12-19 22:01 UTC | design record

**5:00 p.m. ET | Shield Wall review.** The 4:30 draft leaves a nominal 9-unit gap between the first two cliff blocks on each side at their widest X extents. The taper can make the gap wider higher up. I’d add a recessed rock rib on each side, not widen the saddle shoulders. That keeps the broken cliff silhouette without introducing a false second pass.

I checked the actual 4:30 script and the 4:00 dune patch. Keep the wall and dunes on the same measured ground plane and heading. The wall origin is the saddle; the dune origin can differ, but measure that offset in the shared coordinate system. The dune patch checks buried sheet edges, not whether a dune crosses the flight corridor. Check evaluated terrain and dune crests separately before calling the saddle clear.

**Targeted patch for Shield Wall v1** (not a standalone script):

[Original code block is filed in the source directories.]

**Checks for Codex on the test copy:**
- Base contact: check each rock’s bottom-ring vertices, edge midpoints, and center against the named evaluated receiving ground. The draft’s `base=-2` and talus `base=-.45` are not measured burial depths. Re-seat floating pieces and repeat preflight. Keep dune sheets out of the low crossing.
- Read the first-person pass at the bank, saddle crest, and left glance. Make strata broad and offset, with talus clustered beneath cliff breaks and smaller pieces thinning toward the sand. Keep exposed backing seams and any talus out of the saddle. Verify that outer wing poses and any left companion clear the wall, not just the camera. Derive `CLEARANCE` from the widest hero pose relative to the camera, plus margin; check companion sweeps separately. If the curve allowance is unknown, mark clearance unverified.
- V1’s triangle winding is consistent on static review. Keep `mesh.validate()`, but use a separate check for near-zero triangles, self-intersections, and visible near-coplanar overlaps. Blender’s validation can repair invalid mesh data; it does not certify those visual or flight checks. [Blender 4.5 Mesh API](<https://docs.blender.org/api/4.5/bpy.types.Mesh.html?utm_source=chatgpt.com>)

No Blender code ran, and no project or camera files changed.
