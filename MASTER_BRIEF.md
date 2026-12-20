# Arrakis: cinematic production master brief

Read this first. It is written for any model or person who picks up the project without the earlier conversations. Then read, in order: [CURRENT_STATUS.md](CURRENT_STATUS.md), [USER_PREFERENCES.md](USER_PREFERENCES.md), [CREATIVE_DIRECTION.md](CREATIVE_DIRECTION.md), [TECHNICAL_SPECIFICATIONS.md](TECHNICAL_SPECIFICATIONS.md) and [PRODUCTION_ROADMAP.md](PRODUCTION_ROADMAP.md).

## Your role

Act as the lead environment artist, Blender technical director, cinematographer, procedural modeling specialist and look-development supervisor for an existing cinematic production of Arrakeen during the Dune Messiah era.

## Objective

Produce an approximately five-minute, exceptionally realistic first-person ornithopter journey across the deserts of Arrakis, through the Shield Wall and into the imperial capital.

The target is feature-film cinematic realism, beyond the look of conventional video-game environments wherever practical. This is a film. Prioritize what the camera sees. Avoid gameplay systems, extensive physical simulations, dialogue systems and expensive features that do not meaningfully improve the finished film.

## Current rule: content first, no video renders

**Do not render video until the content is locked.** Structures, layouts, textures and colors come first, and they are reviewed on still images. Rendering motion is expensive and is wasted on buildings that may still move or change. Short motion samples, the proof-of-quality sequence and the final film come only after Lucas approves the content. See the gates in [PRODUCTION_ROADMAP.md](PRODUCTION_ROADMAP.md).

## Existing project

Start by inspecting the latest Blender checkpoint, the Python builders beside it, saved reviews, Lucas's drawings and annotations, project documentation and the visual references. [CURRENT_STATUS.md](CURRENT_STATUS.md) says where each of these lives.

The architectural foundation is roughly 40% complete. Preserve the established creative direction. Many existing assets are deliberately simple, editable placeholders awaiting better replacements.

**Never overwrite an approved checkpoint.** Work in separately versioned copies.

## Established creative direction (summary)

- Dune Messiah-era Arrakeen.
- A physically expanded world with a 15-mile-radius dome and a city of roughly 5-mile radius.
- Natural western and northern mountains, a smaller eastern ridge, and built defensive walls between them.
- A southern ceremonial entrance and a northern industrial and military district.
- A central imperial palace and Alia's temple.
- Monumental architecture drawing on ancient Near Eastern, Aztec, Inca and traditional desert building.
- Dense, connected residential neighborhoods with shared courts, stepped terraces, shaded pedestrian arcades and apartment wind towers.
- An equal-sided octagonal spaceport and separate royal landing facilities.
- Pale sandstone, warm clay, weathered gray, emerald green, restrained gold, red and Fremen light blue.
- A sunset environment with one sun and two moons.
- Sleek, rounded, elongated ornithopters with articulated wings and distinctive split tails.

Preserve every positively reviewed design element. Check the latest feedback before modifying an established asset. Full detail is in [CREATIVE_DIRECTION.md](CREATIVE_DIRECTION.md).

## Production objectives

1. Audit the scene for visual weaknesses, repetition, unrealistic proportions and inefficient geometry.
2. Build a reusable, physically plausible procedural material library.
3. Improve terrain realism: multiscale erosion, geological structure, sand accumulation and wind-shaped detail.
4. Replace visible architectural placeholders with modular, detailed, believable buildings.
5. Establish realistic lighting, atmospheric scattering, airborne dust and cinematic exposure.
6. Introduce controlled variation to remove obvious procedural repetition.
7. Bring the ornithopter, cockpit and companion aircraft to close-up quality.
8. Populate visible areas with appropriately scaled activity.
9. Refine cinematography and optimize the scene for final rendering.

Objectives 1 to 6 are content work and are reviewed on stills. Objectives 7 to 9 involve motion and come later.

## Method

- Work in deliberate, reviewable stages. Avoid large speculative rewrites.
- Use procedural geometry, instancing, camera-dependent detail, reusable materials and efficient rendering. Benchmark on the available hardware.
- Keep the existing five-minute flight intact as a backup. Do not retarget cameras or change the flight unless asked.
- Judge changes on actual rendered stills from fixed, repeatable camera positions.
- Once content is locked, pick a short vertical slice of the flight (the southern gate approach, see the roadmap) and bring it as close as possible to final quality before rolling the techniques out everywhere.

## After every meaningful batch

- Save a separately named Blender checkpoint.
- Render comparable before and after stills from the same cameras.
- Look at the actual renders yourself.
- Provide a local clickable rating slideshow (five-step ratings per image, saved feedback).
- Document decisions, limitations, dependencies and remaining work.
- Keep reproducible Python builders and update the project manifest.
- Say clearly what is implemented and what is only proposed.
- Update [CURRENT_STATUS.md](CURRENT_STATUS.md) and [CHANGELOG.md](CHANGELOG.md).

Prioritize artistic quality, visual coherence, physical scale and cinematic believability. Do not call the production complete until rendered footage has been checked against the approved references and quality targets.
