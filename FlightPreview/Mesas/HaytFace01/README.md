# HaytFace01: a second face for Hayt (Duncan)

Made 2026-12-30 from Lucas's three photos ("Combine these face to make a new duncan face"). Lucas on v01: "The face is great." Newest: `Hayt_face2_v03.blend` (mustache and side view changed as he asked), approved by Lucas on 2026-12-30 ("looks great"). Not in a city file.

- The approved face stays complete in `..\Cast162\Hayt_162_white02.blend`. Everything here only reads it.
- The photos show real people. Only general traits were used (long square face, wide cheekbones, straight heavy brow, medium full beard, wavy hair swept back). The face is an original person: no likeness, no photo as texture, no tattoo and no scar.
- Eyes: the same white flat iris, same place (within 0.1 mm). Hands, body and old uniform are unchanged.

## Files
- `Hayt_face2_v03.blend`: newest. v01 plus the mustache closer to the nose ("a little bit closer to the nose") and a new side view ("Make the side profile look more like this", with a photo; general traits only, not traced). `profile.py` moves points forward and back only, except the underside of the nose, which is up to 2.4 mm higher; lids and neck do not move. Groom style `Hayt mix 3`. Picture: `Hayt_new_face_v03.jpg`.
- `Hayt_face2_v02.blend`: v01 with only the mustache changed (style `Hayt mix 2`), not shown to Lucas.
- `Hayt_face2_v01.blend`: whole figure in the old uniform, full strand hair. No `_mid` and `_far` versions yet (make them after approval: `groom.py ... full mid` and `far`).
- `Hayt_new_face_v01.jpg`: the picture shown to Lucas (current face next to the new one).
- `people.py`: the face as numbers (`Hayt_mix`). `sculpt.py`: cheekbones, jaw, fine lines, skin. `groom.py`, style `Hayt mix`: hair, brows, beard. `beard.py` and `guides2.py` have small additions compared with Cast162.
- `round.ps1 -tag h1`: builds v01 again after a change (about 1 minute). For v03: `profile.py` on the `bare_...` file, then `groom.py` with HAIR_STYLE=`Hayt mix 3`. `look.ps1`: small test pictures. `sheet.ps1`: pictures side by side.

## Fit on the body (checked)
- `fit.py`: rebuilding the old face with the same steps lands exactly on the approved head (0.0 mm), so the new head sits in the right place.
- Same point order as the approved head before `sculpt.py` (70,185 points); `sculpt.py` divides it once more (280,529). The neck starts at 1.574 m. Up to 1.58 m: at most 0.03 mm moved. Up to 1.60 m: at most 0.7 mm. Up to 1.62 m: at most 2.5 mm, inside the collar.
- `collar_check.py`: the collars of the old uniform sit against the new head as they did against the old one.

## Tried on the new uniform (2026-12-30)
- `Hayt_face2_new_uniform_v01.blend`: a still, standing copy: v03's head and hair on the uniform of `..\Uniform1230\Hayt_uniform_sharp_v06.blend` (folded front, zipper, white open collar, 55 cm shoulders). No skeleton in it, only for pictures. Picture `Hayt_new_face_new_uniform_v01.jpg`, waits for Lucas's rating.
- Made with `uniform_out.py` (takes the uniform out of its file, standing) and `dress_face.py` (puts it on the figure and measures). For a newer uniform run both again. Next time use `Hayt_uniform_sharp_v07.blend`: same design, and per the coordinator it fixes the jagged line on the left sleeve and the step on the chest that v06 shows in the picture (not checked here).
- Standing: collar against the neck as on the old uniform (45 of 3992 and 151 of 3027 points inside the skin, hidden). Hair brushes the collar by at most 2.8 mm, beard the tan inner collar by at most 1 mm.
- With the head movement of the film (`nod_out.py`, `nod_check.py`, every 4th frame 6352 to 6672): chin at most 2.1 mm and beard 1 mm into the tan inner collar, never into the white collar; the old head has 1.0 and 1.5 mm. The hair goes up to 9.8 mm into the collar when he nods (old hair 21 mm without its own movement), so it has to be made again for the film. Clothing was held still in this check.

## On the film's skeleton, in the approved uniform (2026-12-31)
- `Hayt_face2_uniform15_film_v01.blend`: a copy of `..\Uniform1230\Hayt_uniform_sharp_v15.blend` (rated Really good) with the new face on `Hayt 1.6.2 rig`, walk and handshake included. The first face stays inside, hidden: `face_apply.face('first')` / `face('new')` swaps them (tested). Picture `Hayt_new_face_uniform15_v01.jpg`, waits for Lucas's rating.
- To put the face on in any other file (newer uniform, new green, new walk, city): run `face_apply.apply()` once, after walk and uniform. It needs `new_face_parts.blend` (made by `face_parts.py` from v03, hair grown once with every strand). Clothes, hands, skeleton and walk are not touched, so later color changes of the uniform do not matter here.
- The long hair now rests on collar and back while the head moves, and swings a little with the steps (`WALK` names the walk's .npz file, default `Walk1617\work\walk_m.npz`; a new walk needs its own).
- `face_check.py -- frames` measures in motion (frames 6360 to 6672): no beard in the white collar (0.1 mm), beard and chin at most 1.3 mm into the tan inner collar, about 1 percent of the hair behind the neck up to 7.9 mm into the closed collar (not visible). When he nods at the handshake (6560, 6572) the neck pushes up to 14 mm into the tan inner collar under beard and white collar; the first face does the same (10 to 11 mm) and no skin shows in close pictures from the front and both sides at 6572.
- `film_look.py`: pictures at film frames.
- Still open for the city: light versions of the new hair for far shots (`Hayt, distant hair` belongs to the first face and is hidden with it).
## Older note: what has to be exchanged
Exchange head, eyes, lashes, teeth, scalp, guides and all hair pieces. The hair is shorter and lies only behind the shoulders, so the stored hair and the hair on the chest in `Walk1617` (`hair_store.py`, `sway_apply.py`) have to be made again.

