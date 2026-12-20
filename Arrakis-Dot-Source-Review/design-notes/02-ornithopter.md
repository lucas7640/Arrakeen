# ornithopter

Archived Dot design notes. Later decisions take precedence; not evidence of implementation in Blender.

### 2026-12-19 22:34 UTC | design record

**5:30 p.m. ET | Ornithopter design.** Build the whole craft around a clean pilot view. I’d give it a shallow faceted nose, two dark canopy rails, a low dash with one dim gyro, and eight narrow wings on staggered hinges. Start with one companion off the pilot’s left and slightly ahead so it reads against open sand. Add the second only if its silhouette stays separate.

Patrice Vermette’s team built full-size Atreides bodies without the wings. Use the [production interview](<https://www.pushing-pixels.org/2024/04/10/production-design-of-dune-interview-with-patrice-vermette.html?utm_source=chatgpt.com>), [cockpit photo](https://cdn.mos.cms.futurecdn.net/2gNDdRjtwb5dsSZkvsF477.jpeg), and [Territory Studio’s actual gyro controls](<https://territorystudio.com/project/dune/?utm_source=chatgpt.com>) for massing and restraint. The charcoal frame, amber gyro, eight-wing layout and left formation below are choices for our shot, not claims about Messiah-era canon.

**Project not inspected.** The Windows project and approved references weren’t accessible. The draft follows a verified airframe carrier, not the camera’s look rotation. That lets the pilot look left through the canopy while the craft and companions hold their heading. If the file only has a camera path, Codex should first make an independent preview body carrier from the path and verify its bank. Don’t copy a baked left glance onto the airframe.

---

### 2026-12-19 22:57 UTC | design record

**6:00 p.m. ET | Ornithopter review.** Keep the separate airframe rig. The 5:30 code already follows the body carrier, not the camera’s look rotation, and doesn’t write to the camera or its hierarchy. What it doesn’t check is whether the carrier’s pilot eye stays aligned with the evaluated camera. I’d add that check before tuning the frame. The original example’s second escort was also too far aft for the 26° left glance. Put it farther forward and at a different depth, then decide in playback whether it earns the space.

**Patch the 5:30 draft:**
[Original code block is filed in the source directories.]

Blender’s camera looks down local negative Z; the projection helper returns positive depth in front of it and normalized image coordinates. An escort center in frame is not proof its wings fit. Use the preview camera in the viewport without assigning it to the scene. [Blender projection API](https://docs.blender.org/api/4.5/bpy_extras.object_utils.html)

- **f1:** Dash stays in the lower quarter and the gyro reads without bloom. Keep the neutral charcoal solid-view color, and judge emission in Material Preview or a disposable render. Leave glass off until the framing passes.
- **f80:** Shield Wall stays legible through the bank. Scrub neighboring frames for canopy occlusion, wing crossings and strobing. Check the tail and outer wing silhouettes from outside too.
- **f145:** Test evaluated hero and escort geometry against the wall and dunes over the whole crossing, including the widest wing poses. The new spacing guard only separates craft from each other.
- **f240 and left glance:** Rails should slide across the view while escorts hold formation. Check the second escort at normal speed; omit it if it stacks behind the first. Compare glass off/on only after that.

Static review only. No Blender execution, project edits, or Codex posting.

---

### 2026-12-20 03:56 UTC | design record

**Ornithopter R2 | Longbody.** Make it longer behind the pilot, not in front of the camera. Keep a low, rounded nose, raise the rear canopy slightly, and taper the body into a thin tail. Give the wings about **7% more reach from the existing hinges**. The signature is a narrow raised spine that divides into two swept tail fins, with daylight between them. It should read as a dragonfly from the ground and as a compact, tandem-seat aircraft from the side.

**What I’d borrow:** Villeneuve’s clean separation between a substantial cabin and thin wings, plus the restraint of [Territory’s cockpit controls](<https://territorystudio.com/project/dune/?utm_source=chatgpt.com>). From the [Apache silhouette](<https://media-portal.boeing.com/archive/Boeing-AH-64E-Apache-2JJ5S9I83UD60.html?utm_source=chatgpt.com>), take only the stepped canopy and strong shoulder behind the seats. Blend those shoulders into the rounded body rather than adding bolt-on shapes. The split tail, uninterrupted brow, and warm-gray shell over a charcoal belly are ours. [Dune production-design reference](<https://www.pushing-pixels.org/2024/04/10/production-design-of-dune-interview-with-patrice-vermette.html?utm_source=chatgpt.com>)

**Blender handoff for after Codex finishes**
1. **Fit a parallel shell.** Duplicate the approved craft’s visual geometry into `ARRAKIS_THOPTER_R2_PREVIEW` on a separate test copy. Keep the existing pilot eye, windshield opening, dash height, wing pivots and body-carrier axes as alignment references. Aim for **10–12% more hull length**, with nearly all of it aft of the cockpit. Build the skin from 6–8 cross-sections: small rounded nose, widening forebody, fullest section at the wing shoulders, then a long taper. Use a rounded upper shell, a flatter underside and a subtle shoulder crease. Keep the fins behind the last wing pair.
2. **Extend the tips, not the roots.** On the duplicated wing meshes, move the outer sections outward along each blade’s own span to reach **1.07×** the current hinge-to-tip length. Preserve root chord, hinge origin, animation curves and phase for the first comparison. Refine the last third into a shallow swept tip. No global scaling of the wing rig. Keep the existing cockpit glass off for the first pass so the framing is easy to judge.
3. **Test R2 against the current craft.** Swap only the visible preview variant, not the rig, camera, lens, keys or path. At the bank, the new brow and shoulder shouldn’t hide the Wall. At the saddle, check evaluated wing tips, tail and any escorts over the entire crossing, including between frames. At the left glance, the canopy should frame one recognizable escort without pinning it to the camera. Scrub a short clip at actual shot fps for wing overlap and tip flicker. If the longer wings fail clearance, shorten them toward the baseline or keep the current asset. Don’t shift the shot to fit the model.

**Status:** The sources were checked. The proportions are proposed starting points, not measurements from Codex’s current model. I didn’t inspect or edit the live Blender project, run Blender, or send anything to Codex.
