# Walk1617: Hayt's walk and the forearm clasp as one sequence

Made 2026-12-30. Film frames 6150 to 6672 (Hayt is seen from about 6352 on). Status: waits for Lucas's rating.

## What was wrong (measured in 1.6.17d)
- 148 steps a minute with both feet off the ground between steps (44 of the 333 frames from 6340 to 6672). It was a jog, not a walk.
- The body went up and down about 105 mm per step, the soles went up to 16 to 25 mm into the stone, and feet slid while they stood.
- At the end the left foot slid about 700 mm to a stop.
- The brown patch on the robe (frame 6560) was his trousers coming through the skirt.
- The arms reached for the clasp from a dead stop.

## What is new
- `gait.py`: footprints first, then feet that roll from heel to toe over them, then the body on top. 109 steps a minute, 1.45 m/s, about 41 mm of bob, two shorter steps to a stop, a small bow, breathing.
- `skirt_sim.py`: the skirt of the robe is calculated as cloth, 6296 to 6672. `mend.py` then opens the few pleats that still cut through themselves, and `robe_apply.py` puts the result on the detailed skirt and its gold hem (the hem is followed along its own edges, because in front two layers lie on each other).
- `clasp_walk.py`: both right arms leave the last step into the reach (6551 and 6556), palms land about 6588, fingers close 6583 to 6600, one firm shake (20 mm down, 8 mm up, gone by about 6625), then a quiet hold that breathes. The grip itself is the one from 1.6.16b, unchanged.
- `relax.py`: hanging hands with relaxed fingers.
- `sway_apply.py`: the ends of the long hair lie on the chest and swing a little. `hair_store.py` grew the long hair once in the rest pose, so it is not grown again for every frame.

## What did not change
Camera, Paul's path and body, the flight, the landing, Hayt's face, eyes and hands, Paul's hands, the place where Hayt ends up and the way he faces there. Camera and Paul's place were compared before and after: difference 0.

One thing follows from the slower walk: Hayt starts nearer. At frame 6361 he still has 11.96 m to walk instead of 15.54 m.

## Checks (scripts)
- `feet.py` every frame 6340 to 6672: soles never below the stone, never both feet off the ground, a standing foot moves 3 to 8 mm in total (it was up to 500 mm). The last left foot moves 11 mm in its landing frame.
- `touch.py arms ...`: 15 frames from 6572 to 6672, Hayt's hand at most 2.3 mm into Paul's sleeve, Paul's hand at most 1.4 mm into Hayt's cuff.
- `touch.py robe ...`: 27 frames from 6352 to 6660, no leg through the robe, no hand in the robe. The same check on the old walk (`OLD=1`) finds the legs up to 37 mm through it.
- `selfcross.py` and `mend.py`: pleats cutting through each other, both faces of the cloth, every frame: none from 6348 on. The few left are in 6344 to 6347, before Hayt is in view.
- `smooth.py`: during shake and hold the hands move at most about 3 mm on the other man's forearm.

## Put it into a city file
`blender -b --factory-startup CITY.blend --python-exit-code 1 -P walk_apply.py -- NEW.blend` (never overwrites). It needs `work\walk.npz`, `work\arms.npz`, `work\robe_mended.npz`, `work\hair_store.blend`. `save_city.ps1` does the same and gives up by itself when the PC gets short of memory (it needs more than 11 GB free).
On the fly for a render: `import walk_apply;walk_apply.apply()`.

To go back inside a file: the old actions are still there (names without `| new walk`, `| new walk and clasp`, `| new clasp`). Set them again on `167 | Hayt`, `Hayt 1.6.2 rig`, `Paul 1.6.2 rig` and the shape keys of Paul's coat and sleeve hem, switch the armature modifiers of `Hayt | coat skirt` and `Hayt | coat hem edge.001` on again, remove the modifier `Rests on the chest` and switch `Groom` on again.

## Quick clip
`clip.py` renders from `work\base.blend`, which holds only the decks, Hayt, Paul and the near lights. The city behind the deck is missing there on purpose, to save memory. About 5 s a frame at 960 x 540. `make_mp4.py` joins the pictures.
Do not run two of these next to another big render: on 2026-12-30 that filled the memory.

## Order to rebuild
`extract.py`, `light_copy.py`, `gait_read.py`, `skirt_grid.py`, `hair_store.py`, `gait.py`, `skirt_sim.py 10` with AP=1, MONO=0, UN=3 set (about 2 minutes), `mend.py work\robe.npz work\robe_mended.npz`, `clasp_walk.py`, then `walk_apply.py`. `robe_v1.npz` and `robe_v2.npz` are older runs.

## Result
`Arrakis_1_6_17f_Walk.blend` = 1.6.17e plus this walk (compared with `verify2.py`: camera and Paul 0.0 mm apart, no object, mesh or action missing or altered apart from the ones listed above). Clip: `Hayt_walk_and_clasp_v01.mp4` from `clip_c`, stills in `Hayt_walk_and_clasp_v01_stills.jpg`.

## No clouds (Lucas, 2026-12-30)
`sky_clear.py` takes the clouds out of the one sky the whole film shares and makes the sun disk even; the light does not change. City with it: `Arrakis_1_6_17g_ClearSky.blend` (1.6.17f plus the clear sky). `sky_flight.py` renders small pictures of any shot from the fast render copy with the clear sky; with WALK=1 it also puts the new walk in. That shows the real city behind the deck, about 9 s a frame at 960 x 540, but needs nearly all memory of the PC. Set CLOUDS=1 to keep the clouds in `clip.py`.

## No zoom into the handshake (Lucas, 2026-12-30)
"Dont zoom into the handshake either." Measured first (`cam_read.py`): from frame 6552 the old camera tilted down to 30 degrees onto the hands, came to 0.62 m from Hayt's head, so Hayt's face left the picture from about 6565 to 6640, and then swung back up while the lens went from 19.7 to 14.1.

`cam_steady.py` changes the camera from frame 6520 on only. It stops 5 cm earlier, tilts to 13.5 degrees and stays there, and the lens opens to 14.2 while the two still walk, then stays fixed. Checked with `cam_check.py`: every key up to frame 6519 is the same (difference 0). From 6586 to 6672 the tilt changes by 0.56 degrees (19.15 before), the lens by nothing (5.6 before), the camera moves 0.5 cm (6.8 before), and Hayt's face keeps its size. The old actions stay in the file (names without `| calm handshake`).

`sleeve_new.py` (called by `cam_steady.py`) rebuilds Paul's upper sleeve. It was one long strip from the elbow to an open ring, and from a little further back it showed a gap when the arm bends. Now it has rings every 1.2 cm and a shoulder that rounds off to the back. Cuff, forearm, hand and grip are not touched (nothing below 1.22 m in the rest pose). The old mesh stays in the file.

`cam_grey.py` (grey) and `cam_try.py` (real light) compare several cameras in one run: NAME:back in m:tilt:lens. From about 8 cm back on, Paul's shoulder comes into the picture.

City with it: `Arrakis_1_6_17i_CalmCamera.blend` (1.6.17g plus this camera and sleeve). Do not use `Arrakis_1_6_17h_CalmCamera.blend`: same camera, but its sleeve still has a rough strip in the weave. The clip comes from `clip_g` (`clip_e` and `clip_f` were stopped early).

## Shoulders and two uniforms (Lucas, 2026-12-30)
"His shoulders are still way too broad", then, after seeing 61 and 50 cm: "Let's make it in between those two widths." Now about 55 cm over the shoulder pieces in both uniforms. Not in a city file yet: that waits for the walk from Lucas's own video.

- `shoulders.py`: one smooth sideways change for all layers. Env WIDTH: `mid` (default, 55 cm) or `slim` (the first try, 50 cm). Files of a width end in `_m` or `_n`. Head, boots and sheath are never touched, hands keep their shape.
- `wardrobe.py`: both uniforms on one skeleton. `apply('new')` or `apply('old')` once per file before the walk, then `wear('new')` / `wear('old')` swaps. New uniform: ChatGPT's `Hayt_09o` (read only), copied small into `work\uni_clothes.blend`.
- `greens.py`: collar and skirt of the new uniform in one green, a blend of pine and emerald, a little darker (Lucas). The thin green edges follow. Env GREENS=old leaves the first green.
- `tail_sim.py` and `tails_apply.py`: the green skirt panels as cloth (legs, hands, sheath).
- `walk_apply.py` with env WEAR=new or WEAR=old puts all of it in. Without WEAR it does what it did for 1.6.17f.
- `refit.py`: after a change of walk or width it runs everything that has to follow, in the right order (skeleton, walk, clasp for both uniforms, skirt panels, robe). About 6 minutes. Single steps can be named.
- `ward_pic.py`: pictures in the film's light; DAY=1 gives plain white light for judging colours.

Checked at 55 cm, both uniforms: `touch.py arms` in 7 frames (Hayt's hand at most 2.5 mm into Paul's sleeve, Paul's hand at most 0.5 mm into Hayt's cuff), `leg_through.py` every 6th frame from 6360 (no leg through the green panels), `body_touch.py` (no hand or sleeve in panels, sheath, belt, legs or robe), `touch.py robe` in 14 frames (nothing through the robe). Pleats of the robe crossing themselves after 6364: one single face each in 6633, 6634, 6645, 6646.

Pictures: `Hayt_shoulders_before_after_v01.jpg` (61 and 50 cm), `Hayt_halfway_width_green_collar_v01.jpg` (55 cm and the green collar, waits for a rating).

## The walk now comes from ChatGPT (Lucas, 2026-12-30)
"The new walk is being rendered in ChatGPT because it is better at video recognition." So no other walk is built here. When Lucas says it is done: take only the walk from ChatGPT's file (read only), join it to the clasp, then `refit.py arms pose tails robe`, new city file, clip.
My own walk at 55 cm with clasp, green panels and robe is kept in `work\own_walk_55cm` (copies of the `_m` files): copy it back into `work` to return to it.
What the walk must keep (given to Lucas for ChatGPT): `Hayt 1.6.2 rig`, 55 bones, path on `167 | Hayt`, 24 frames a second, 6150 to 6672, standing still by 6576, right arm at the back of its swing at 6556. End of `167 | Hayt` (location plus delta) X 9.8591, Y 11.1685, Z 0.0033, turned -99 degrees around Z. The end in ChatGPT's 09o and 09r files is X 9.8561, Y 11.1494, same turn (the place of 1.6.16b, before the shoulders were narrowed). Their skeleton differs from the 55 cm one by at most 1 mm.
Uniform front, breathable panels, collar and cuffs are being reworked in the thread "Make Hayt's uniform more masculine", the face in "Make new Duncan face". Leave those parts to them; `greens.py` and `wardrobe.py` may need their new parts later.
