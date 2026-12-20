# materials and lighting

Archived Dot design notes. Later decisions take precedence; not evidence of implementation in Blender.

### 2026-12-19 23:32 UTC | design record

**6:30 p.m. ET | Sand, light and dust.** Start with [Ground 096 A](<https://ambientcg.com/view?id=Ground096A&amp;utm_source=chatgpt.com>) in 2K for the low pass. Let geometry and grazing light carry the distant dunes. Fine sand detail across the whole shot will shimmer and make the desert look smaller.

**Sand shortlist, ranked for this shot**
1. **[ambientCG Ground 096 A](<https://ambientcg.com/view?id=Ground096A&amp;utm_source=chatgpt.com>), Near Desert.** Dry, wavy sand for the closest slopes and loose sand at the wall foot. Start with one repeat per 2–4 m of scene width if the scene uses meter scale. That’s an audition scale, not a verified scan dimension. Use it at low contrast: directional waves are the easiest pattern to spot repeating.
2. **[ambientCG Ground 092 A](<https://ambientcg.com/view?id=Ground092A&amp;utm_source=chatgpt.com>), quiet grain.** Use a subdued 1–2 m repeat in the foreground for flatter sand or to replace 096 A if its waves repeat visibly. It’s my pick for a quieter base color under the wall. Both ambientCG pages offer 2K ZIPs; I didn’t inspect the archives, so check their exact map lists before wiring them.
3. **[Poly Haven Aerial Beach 01](<https://polyhaven.com/a/aerial_beach_01?utm_source=chatgpt.com>), broad ripple variation only.** The scan represents 30 m across. The asset lists diffuse, displacement and OpenGL normal; Poly Haven also [requires roughness for textures](<https://docs.polyhaven.com/technical-standards/textures?utm_source=chatgpt.com>). Audition the height at native scale, through weak bump, where the near dunes meet the rock shelf. Skip the coastal color and don’t shrink it into grit. For the Far Desert, I’d use broad procedural color and no ripple bump at all.

The ambientCG assets are [CC0 1.0 Universal](<https://docs.ambientcg.com/license/?utm_source=chatgpt.com>). Aerial Beach 01 is [CC0](https://polyhaven.com/license). Both allow commercial renders, modification and redistribution without required attribution. The film stills, Liwa photos and approved artwork are visual references only, not texture inputs.

**Blender setup on the test copy**
- **Sand:** In Shader Editor, use `Texture Coordinate > Object` with one stationary Empty shared by near dunes and wall-foot sand. Rotate the mapping to match the prevailing wind. Blend two offset samples of the same sand with low-frequency Noise to break repetition, keeping a muted ochre-beige base and roughness around **0.7–0.85** as a starting point. Color maps use sRGB; height and roughness use Non-Color. Feed height to **Bump**, not Displacement. Use an OpenGL normal only with matching tangent-space UVs. For a texture-free version, use stretched Noise to distort a Wave Texture, add weaker fine Noise, then feed the result into low-strength Bump. On the far flats, keep only broad tonal changes. [Blender bump vs. displacement](<https://docs.blender.org/manual/en/4.5/render/cycles/material_settings.html?utm_source=chatgpt.com>)
- **Wall and cockpit:** Use warmer strata ledges and cooler recesses instead of a single orange rock shader. Add a Sun at roughly **12–18° above the horizon**, rotated across the dune crests, with neutral sky fill. For the cabin, put a broad, weak warm Area light low outside the windshield, aimed into the dash, only if bounced light isn’t enough. The film is a reference for motivated sand bounce, not a reason to grade everything orange. [Production lighting reference](<https://www.fxguide.com/fxfeatured/dune-the-answer-is-in-the-plate-photography/?utm_source=chatgpt.com>)
- **Dust and playback:** Put a low-density **Principled Volume** in a wide, shallow box beyond the saddle, with softly faded edges. Keep it out of the cockpit and avoid a global World volume. A/B off and on at f80 and f145; reduce it if the wall crest or escort wings vanish. Check f1 and f240 too, then play a short contiguous preview across the lowest pass at target size. If ripples crawl, lower bump strength and drop the finest scale before spending more on samples. [Principled Volume](https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/volume_principled.html)

**Project not inspected.** These are starting values based on the planned shot. No assets were downloaded or imported, and no files changed.

---

### 2026-12-19 23:57 UTC | design record

**7:00 p.m. ET | Materials integration.** Use one world-aligned sand palette. Near dunes and future wall-foot drifts get a little bump; far dunes use the same broad color with no fine relief. Cliff blocks, backing, talus and far outcrops get rock. The Shield Wall draft doesn’t generate sand drifts yet, and its receiving ground stays untouched. Keep the ornithopter’s alloy, charcoal and dim gyro materials separate.

I checked the delivered dune, wall and ornithopter drafts and their revisions. The patch below assigns materials at mesh creation, so it can’t accidentally recolor pre-existing geometry. It’s a **procedural integration layer**, not standalone code. Use it inside the guarded integration runner on `Arrakis_Integration_Test.blend`; the individual drafts still have their own copy guards.

[Original code block is filed in the source directories.]

For the texture audition, start with [Ground 096 A](https://ambientcg.com/view?id=Ground096A) near, [Ground 092 A](https://ambientcg.com/view?id=Ground092A) if the waves repeat visibly ([ambientCG CC0 1.0](https://docs.ambientcg.com/license/)), or [Aerial Beach 01](https://polyhaven.com/a/aerial_beach_01) only as a 30 m secondary height pattern ([Poly Haven CC0](https://polyhaven.com/license)). Use sRGB albedo, Non-Color height/roughness, and shared projected height into Bump. Only use OpenGL normals with matching tangent UVs. The procedural layer needs none of those files. [Blender Texture Coordinate node](https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/texture_coordinate.html)

Put audition lights and dust in a separate test look collection: grazing Sun from across the dunes, optional low warm cockpit fill, and a shallow haze volume beyond the saddle. Don’t add a second Sun over the existing one without an A/B; switch look layers in the test copy only. Start with glass and dust off. Check f1 for crawl, f80 for rail and strata readability, f145 for saddle contrast, and f240 for far-dune and escort separation. Then compare a short contiguous clip at delivery size, dust off/on. Lower bump before raising samples if the sand shimmers.

Draft only. No Blender execution, asset imports, or file changes.

---

### 2026-12-20 04:47 UTC | design record

**Start with three matte materials and no textures.** Keep the walls lighter and less orange than you want them to look on screen. Sunset will warm them up.

| Material | Base color | Roughness | Use |
|---|---|---:|---|
| Sand plaster | `#C7AA80` | 0.82 | Most walls, roofs and upper terraces |
| Fired clay | `#A76B4E` | 0.74 | Recessed doors, arcade columns and occasional bands |
| Packed sand | `#AD916A` | 0.90 | Courtyards, paths and dust at wall bases |

**1. Block it out.** Use Principled BSDF with Metallic at 0. Make one beveled wall with a deep doorway and a small patch of sand. Judge the profile and the doorway shadow before adding surface detail. [Blender Principled BSDF](<https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html?utm_source=chatgpt.com>)

**2. Add two scales of detail.** In the Shader Editor, feed broad **Noise → ColorRamp → Base Color** for subtle patches from one part of a wall to another. Feed finer Noise into a low-strength **Bump → Normal** for grain. Keep the variation weak enough that the plaster still reads as one material. Put extra dust at wall feet and wear on edges people touch, not on every surface. Skip fine bump on distant buildings. Add scanned height or roughness later only if closeups still look flat; use Non-Color for those inputs and leave displacement off for the first pass.

**3. Test it at sunset.** On a separate test copy, compare the same view under neutral light and the planned low sunset, with exposure held fixed. The clay should still be darker than the plaster, the doorway should retain detail, and the sand shouldn’t glow orange. Check one ground-level still and a few moving frames from the existing camera. If the grain crawls, reduce bump before increasing render samples.

These are editable starting values, not render-tested results. No files were changed and nothing was sent to Codex or anyone else.

---

### 2026-12-20 05:03 UTC | design record

**12:00 a.m. ET | Arrakeen materials: break repetition without making more assets.** Keep the three base materials from the earlier brief. Add **dark bronze** only to shade frames, handles and thresholds. Try `#6B5441`, Metallic **0.9**, Roughness **0.48** on exposed metal; make the dusty recesses matte and non-metallic. The bronze should catch a thin sunset highlight, not turn the whole block shiny. [Blender Principled BSDF](<https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html?utm_source=chatgpt.com>)

**For the repeated village kits:** Make two subtly different shared plaster finishes, one sandy and one slightly cooler. Assign one per village using its existing seed, instead of randomizing every wall. Set darker dust bands on the foot courses and scuff just the clay around entries. Keep grain in the **Bump** input, not geometry. For distant clusters, reuse the same colors but drop fine bump and keep only broad variation. [Blender Bump node](<https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/bump.html?utm_source=chatgpt.com>)

**Sunset acceptance test:** Line up three repeated blocks on a test copy. Up close, the plaster and clay should differ without looking mottled. From the original shot, the repeated blocks should read as related, not identical, and the bronze should not flash as the camera moves. Toggle fine bump off as a comparison. If there’s no benefit at the shot’s distance, leave it off. These are proposed finishes, not tested results; no files changed.
