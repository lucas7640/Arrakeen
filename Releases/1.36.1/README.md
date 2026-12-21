# Efficiency and Continuity West

These Blender scripts cover two separate workflows. Efficiency shares repeated meshes and can reduce detail for a specific 1080p flight. Continuity refines the palace, walls and terrain of the full city and checks them against the recorded flight. The west cliff refinement is permanent geometry.

## Inputs and execution

Use Blender 5.3.1 with its bundled NumPy. The scripts need separately supplied scenes and, for fleet placement, three local mesh libraries. Run them in a disposable copy of `FlightPreview/Mesas` with the repository versions of `base.py` and `walls124.py`. Keep the original file names. Only the source and this guide are included.

Use a fresh Blender process for each step. For example, to generate the flight trace from an existing Fleet checkpoint, run this from the Mesas directory.

```sh
blender --background --factory-startup --disable-autoexec Arrakis_1_32_1_Efficiency_Fleet.blend --python-exit-code 1 -P Efficiency132Route/trace.py
```

The builders refuse existing scene destinations. Intermediate arrays and reports can be overwritten. Keep each run in a separate working copy.

## Efficiency

| Script | Required input and effect |
| --- | --- |
| `Efficiency132/share.py` | Reads the original 1.31.4 Surveyor checkpoint. Shares equivalent evaluated meshes, checks the original geometry and writes 1.32.0 and `sharing.json`. |
| `Efficiency132/fleet_stage.py` | Reads 1.32.0 and its sharing report. Places the local Guild, Freighter and Luxury models in 1.32.1 Fleet. |
| `Efficiency132Route/trace.py` | Reads Fleet. Writes camera, instance and moving-object data for 5,760 frames and 38 cuts. |
| `Efficiency132Route/schedule.py` | Run directly with Blender's Python from Mesas. Computes the visibility and detail schedule from the trace. |
| `Efficiency132Route/build.py` | Reads the original Fleet checkpoint and schedule. Writes the separate 1.32.4 Route checkpoint with a Route detail switch. |
| `Efficiency132Route/validate.py` | Reopens the workflow in a fresh process on Route. Checks stored masks, sampled evaluated instances and restoration of full detail. |

Fleet placement expects `Fleet116/Guild/Guild_v04.blend`, `Fleet116/Freighter/Freighter_v03.blend` and `Fleet116/Luxury/Lux_v04.blend`. For the route workflow, use the archived Fleet input. Its SHA-256 is pinned in the builder because a newly saved copy can have different bytes. The trace and schedule must correspond to that same input.

The schedule uses one detail choice per placement per cut. Disable Route detail for editing and alternate views. Regenerate the trace and schedule after changes to cameras, animation or layout. Adjust the 1920-pixel projection width before generating for another resolution. Do not transfer the old masks to Continuity.

## Continuity

The architecture sequence starts with the separate 1.33.1 Palms and Plinths baseline. Keep it available for the final comparison. The terrain and continuity checks also read the Fleet trace in `Efficiency132Route`. They do not require the Route checkpoint.

Run these scripts from `Arcades1332` using the same Mesas working directory.

1. Run `arcades.py` on the baseline to fit the palace columns, braces and sanctuary details.
2. Run `masonry.py` on 1.33.2 Arcades to build wall and gate stonework.
3. Run `bedrock.py` on 1.33.3 Masonry to adjust the three terrain meshes.
4. Run `verify_full.py` and then `continuity.py` in separate sessions on 1.35.0 Bedrock. Keep the preceding reports in place. The second pass checks potential overlaps in palace coordinates, writes 1.36.0 and compares protected geometry and cameras on reopen.
5. Run `west_refine.py` on 1.36.0 Continuity to refine the west range and reopen 1.36.1 Continuity West. The builder records boundary, clearance and triangle measurements in `west.json`.

The original Continuity check compared all 5,760 integer frames and 109 protected meshes. It recorded zero camera and aircraft bounding-box differences. The west patch added 188,710 triangles without adding open boundary edges. These tests cover the selected geometry at whole frames. They do not establish subframe clearance, pedestrian access or final render speed.
