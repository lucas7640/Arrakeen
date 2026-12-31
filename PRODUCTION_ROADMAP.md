# Production roadmap

Percentages are Lucas's estimate of overall completion. The project is at roughly 40% (December 2026).

The order is **content first, video last.** Each phase ends at a gate that Lucas approves before the next phase starts.

Update 2026-12-22: rendering is allowed when it is needed, but keep it cheap (few, low-resolution stills; 4K only for final approval). Use the PREVIEW, REVIEW and FINAL presets from `FlightPreview/Mesas/Focus1613`. The full FINAL render of the flight needs Lucas's go-ahead.

## City checkpoint chain (December 2026)

1.6.10i Vesper, 1.6.11a Caravan, 1.6.11b Tides, 1.6.11c Bazaar, 1.6.11d Works, 1.6.11e Port, 1.6.11f Continuity, 1.6.11g Models, 1.6.12 Finish, 1.6.13 Focus and 1.6.17a to 1.6.17i are built. 1.6.17 brings in the harvester and carrier, new ground, spice factory, harder bank, walk, clear sky and calm handshake camera. Next: merge the remaining approved models (cast, ornithopter interior, palace materials, walls and falcon, passenger cabin, the city detail parts of December 28, and Hayt's new uniform and face) into one city copy and check it for flicker, then 1.7 full production and rendering. Each checkpoint needs Lucas's go-ahead. See [CURRENT_STATUS.md](CURRENT_STATUS.md).

## Phase 1: Lock the architecture and world layout (40% to 50%)

- Finish the major placement decisions on the updated hand-drawn layout.
- Resolve the cannon feedback (South Gate wall battery support).
- Finalize Alia's tower following Lucas's drawings.
- Improve Paul's palace.
- Extend the approved apartment and arcade designs.
- Establish the important districts visible from the flight.

Do not spend hours detailing buildings that may still move.

**Gate 1:** Lucas approves a layout still review covering every district visible from the flight. The approved file is recorded as an approved checkpoint.

## Phase 2: Materials, textures and colors (50% to 65%)

Reusable Blender materials, each with believable physical scale, roughness variation, surface detail and weathering:

- Wind-eroded sandstone
- Packed desert sand
- Fine dune ripples
- Sun-bleached plaster
- Fired clay
- Weathered architectural concrete
- Brushed and oxidized metals
- Atreides emerald enamel
- Aged gold and brass
- Fremen textiles
- Ornithopter glass and composite panels

Buildings collect dust differently at their bases, corners, entrances and exposed roofs. Check every material in neutral light and at sunset on close, mid and far stills before applying it citywide. This is where the strongest available reasoning model is most valuable.

**Gate 2:** Lucas approves a material and color still review (swatches plus in-scene stills at three distances).

## Phase 3: Lighting and atmosphere (65% to 75%), judged on stills

- Atmospheric perspective and distant mountain haze
- Suspended desert dust and soft volumetric sunlight
- Realistic indirect illumination
- Long sunset shadows
- Two visible moons in the right shots
- Filmic exposure and color grading
- Subtle heat distortion (motion effect, deferred to Phase 5)

Probably the single biggest chance to make the scene look more expensive.

**Gate 3:** Lucas approves graded stills from fixed pilot views along the route.

## Phase 4: Detail and life (75% to 85%)

Crowds with recognizable silhouettes, market fabrics, spice collectors, transport activity, ground crews, landing ships, Atreides banners, aircraft dust, rooftop detail and city lights at dusk. These only need to convince the camera. Review on stills first. Motion is checked with very short samples only.

## Phase 5: Cinematography and final production (85% to 100%)

Video starts here.

1. **Proof-of-quality sequence (15 to 20 seconds):** the southern gate approach toward the dense apartment district, with the palace and Alia's tower in the distance. It sets the final standard for sand, materials, atmosphere, cockpit, detail, motion blur and grade, and measures real render cost. The goal is for Lucas to say "that's exactly how I want the whole movie to look."
2. Refine aircraft banking and acceleration, improve the cockpit interior, and stage intentional reveals.
3. Motion blur and camera movement.
4. Render short sequences at production quality and optimize render time.
5. Render the full sequence.
6. Sound design, compositing and final color grade.
