# Arrakeen road system v1
Replaces the sparse pilot district brief; it does not replace any Blender scene. Two continuous ceremonial approaches radiate from the castle and temple: Wall Gate and Landing/Customs. Use the two roads as the main aerial attraction, not empty streets between scattered houses. Keep one uninterrupted walking strip. Behind the arcade, attach apartments in long blocks and route loading to the rear, with small branches into neighborhoods.

## Preview
Open demo/Arrakeen-Corridors.svg. This is a design diagram, not a Blender render. Run the standalone generator in a fresh directory:
    python generate.py --config demo-config.json --out preview02
It creates the SVG and JSON in meters. The sample uses illustrative Bezier control points and a 12 m clear public strip. Change the axes and reserves only after surveying the active city on the designated separate integration copy.

## Precedent vs design
Prague's Royal Route is a linked sequence through an old city, from the Powder Tower past Old Town Square and across the Charles Bridge toward the castle. Source: https://www.visitczechia.com/en-us/things-to-do/places/landmarks/urban-architecture/c-prague-royal-route
Borrow the sequence, compression and civic destination, not Prague's map or European facades. Two radial bazaars, dark narrow arcades, earth-colored blocks and castellated civic center are Arrakeen choices, not a historic claim. The 'watch' ground use is a compact security/barracks courtyard at intervals on both approaches; keep it secondary to trade. Use inns, workshops and guild halls between market stretches. Long upper-floor apartment blocks can reuse the Courtyard Mesa, Terraced Fingers and Split-Court Arcade modules. No residential blue.

## Codex: first integration on a separate scene copy
1. Measure gate, customs exit and civic forecourt, plus surveyed ground and prohibited areas. Replace demo route control points only. Preserve the ship apron and existing flight; the landing road starts on the public side of customs. Pin both links to a real forecourt path, not imaginary access through buildings.
2. Turn JSON footprints and arcade strips into simple masses in a new ROAD_PREVIEW collection. Use shared party walls, 3–5 stories and separate front/rear entrances. Do not populate long gaps. Keep only occasional lane mouths and reserved endpoint areas. Mark a market, inn, civic/craft use and watch courtyard with different silhouettes, not noisy colors.
3. Join the exported rear service lanes and feeder stubs to the measured street graph. The frontage demo does not establish a citywide service network, driveable turning radii, pedestrian accessibility or clearances. Cross streets must not force deliveries across the main pedestrian stream.
4. Inspect the two routes from street level and from unchanged flight. Verify covered walking strips, doorway and stall queues not blocking the clear width, actual site slopes and arrivals/airside separation. Capture matched before/after evidence. The SVG/JSON tests are plan checks only; no Blender or aircraft tests have run.

Geometry notes: Each lot and frontage arcade is a quadrilateral. The demo verifies convexity and positive-area overlap between these polygons (0.02 m numerical tolerance), plus frontage and market ratios. Centerline widths are advisory; use swept checks against measured terrain, walls and flight envelopes before accepting edits.
