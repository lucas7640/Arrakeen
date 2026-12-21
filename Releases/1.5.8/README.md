# Foundry, Homecoming and Harkonnen Blocks

This source update follows the local Phase 1.5 checkpoint names. It starts with the palace market counter adjustment and ends at 1.5.8 Harkonnen Blocks. The intermediate Deep City build lifts 3,422 housing placements onto 286 foundations. The final build removes those placements and keeps the structures as standalone blocks.

## Running the builders

Use a disposable copy of `FlightPreview/Mesas` and run commands there. Each Blender entry point opens its own named scene. Use a fresh background process for each step and keep the generated reports between steps. Existing output scenes must be absent. Reports may be overwritten.

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P Surfaces19/Foundry154/build154.py
```

Blender 5.3.1 and its Python with NumPy were used for the builds. The two standalone survey scripts also require Shapely 2.1.2. The scene files, model libraries, local surveys, review media and generated caches are separate inputs. This checkout alone cannot recreate the city.

| Entry point | Input and result |
| --- | --- |
| `Foundation137/counter.py` | Opens 1.37.0 Foundation and lowers one palace stall worktop to 0.87 m. Reopens Foundation Market and checks the sightline and counter count. |
| `Surfaces19/Plasmetal153/build153_B.py` | Uses the archived Foundation Market scene and local surface libraries. Applies selected finishes and palm court changes, saves the B checkpoint and tests restoration in memory. |
| `build154.py` | Opens the B checkpoint. Replaces industrial stacks, adds enclosed conveyor spans and reshapes the ridge. Writes the Foundry manifest. |
| `survey2.py` | Run with Blender's Python from Mesas. Generates candidate foundation sites in `options.json`. |
| `district.py` | Uses Foundry and the site options. Saves Deep City and records each affected placement in `districts.json`. |
| `footprints.py` | Run with Blender's Python to check the selected plots against road widths and recorded motion. |
| `homecoming.py` | Uses Deep City, the Foundry manifest and four local libraries. Places the returning aircraft, carrier and cast. Preserves the existing instrument assembly and flight keys. |
| `clear158.py` | Uses Homecoming and its matching district record. Removes the raised housing, saves a new scene and verifies the remaining placement data on reopen. |

Short script names in the table are under `Surfaces19/Foundry154`. Other modules there are helpers loaded by the entry points.

## Local dependencies

- The material builder expects the original 1.37.1 Foundation Market checkpoint and the 1.5.2 Surface Studies and 1.5.3 Plasmetal Study libraries in `Surfaces19`. A fresh Blender save may differ in bytes. Use the archived inputs for hash checks.
- The Foundry scripts reuse geometry helpers from `base.py`, `cinder1252.py`, `factory124.py`, `yard124.py`, `smelter1251.py` and `ramp1252.py`. The Cinder helper section matches the earlier local version.
- The placement checks use `Efficiency132Route` inventory, camera and motion arrays, `Surveyor1314` plots, network, profiles and surface data, `Underworks133` candidates and choices, and `Habitation134/placement.json`. Keep them from the same city layout.
- Under `Fleet116`, Homecoming reads `People/Heroes_v01.blend`, `People/Fremen_v01.blend`, `HarvesterCarrier/Carrier_v01.blend` and `Ornithopter23/Ornithopter_v23.blend`.

## Validation limits

The district checks covered 5,760 camera samples and measured a minimum road clearance of about 0.78 m. The final block check retained 24,199 placements in the affected groups. Homecoming checks selected frames for cockpit alignment, cable length and driver errors. The two arrival figures appear at frame 5,730 in a single step. Continuous boarding motion and full wingtip clearance remain unverified.
