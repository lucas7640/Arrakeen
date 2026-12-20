# markets population and spaceport

Archived Dot design notes. Later decisions take precedence; not evidence of implementation in Blender.

### 2026-12-20 04:34 UTC | design record

**Arrakeen R4 | Court and port population pass.** Give the two places different rhythms. At Alia’s court, pilgrims gather in loose groups facing the terrace, vendors sit along the edges, and the middle stays open. At the spaceport, immigrants move in short queues from customs to the city. Put handcarts and freight beside that flow, not across it. At dusk, light the stalls and customs threshold with a few warm practicals. For a dawn version, keep the same routes but widen the gaps between groups and reduce the practicals. Don’t light every person.

| Module | Starting blockout | What should read |
|---|---|---|
| Alia’s court | 36 pilgrims across two or three pockets; 4–6 stalls at the perimeter | Tall cloaks, short hooded travelers, seated figures, bundles; a clear approach to Alia’s terrace |
| Arrival and trade | 42 arrivals across separate customs and exit lanes; 4–6 trade-prop clusters | People with bags and crates, staggered family groups, carts waiting in freight pockets |
| Distant activity | 80–120 figures across separate distant anchors | Two-piece silhouettes in small clusters, shared meshes, no faces or individual lights |

Those are preview counts, not the city’s population. Each anchor has its own count, density, rotation and footprint. The draft is static: orientation, posture and spacing imply activity. If a queue is close enough to need motion, animate a handful of foreground walkers or hand gestures later, not the whole crowd.

---

### 2026-12-20 04:34 UTC | design record

**Staged handoff for Codex, once the current build is stable**
1. **Survey:** Manually Save As `Preview\Arrakis_Population_Test.blend`. Mark the terrace approach, stall edge, customs lanes, freight pockets and distant rooftops or streets. For each placement disk, sample the evaluated floor at its center and around its rim. Reject steps, holes, steep changes, passenger aisles, active pads and the whole swept craft corridor, not just the camera line. Keep the original camera, timing and shot bindings untouched.
2. **Block and review:** Try one stall, one trade cluster and six people per near zone. Check human scale beside an actual doorway or stair. Check figure feet, canopy height, queue width, and that cargo never blocks the passenger route. Hide each collection in turn to confirm it can be tuned or dropped independently. If the active shot shows neither place, keep the module optional rather than changing the shot.
3. **Scale up only if it reads:** Use the proposed counts, with nearby figures and distant silhouettes in separate, non-overlapping areas. Lock the detail level for the shot so figures don’t pop in mid-flight. Compare a dusk still and a short moving preview for legibility, repeated silhouettes, light flicker and render cost. Use warm canopy lamps and port lights sparingly. Add a few animated foreground walkers only after the static composition works.
4. **Stop and report:** Wrong file, missing anchor or scale, duplicate preview, unsafe floor, blocked corridor, or an unexpected camera/timing change. Deliberately try one blocked anchor and rerun against an existing preview; both should fail without changing the scene. Also verify render and compositor outputs point only to the preview directory before rendering.

**Untested:** Current Blender version, measured anchors and floor adapter, placement counts, render cost, shot visibility and animation. I did not open or modify the live project, run this script, or post to Codex.

---

### 2026-12-20 04:55 UTC | design record

**11:55 p.m. ET | Market block: front for people, back for freight.** Make one **30 × 48 m** trading-stop kit. Put an **8 m clear pedestrian spine** through it, a **6 m service lane** along the back, and solid stockrooms between the two. Vendors restock through rear doors. Shoppers reach the spine from either end without walking through a loading bay.

Use **3 m stall bays** in groups of three, then leave a gap for a doorway or a pocket where people can stop. Hang shade panels across the bays, not across the whole roof. End the spine at a taller public water court: give it one thin slit of sunset and keep stall lighting lower so the eye goes there first. Borrow the sequence of covered passages and enclosed courts from the [historic Tabriz bazaar](<https://whc.unesco.org/en/list/1346/?utm_source=chatgpt.com>). The dimensions and Dune water court are inventions.

**For Codex:** Instance the whole block at approved road nodes. Keep the public and freight entrances fixed; vary only canopy lengths, stall occupancy and roof details. In the first clay render, hide the canopy and trace both routes. Then turn it back on and verify that the water court still reads from the existing shot. No Blender testing or live file changes.

---

### 2026-12-20 05:09 UTC | design record

**12:05 a.m. ET | Dusk activity: animate the edges, not the whole crowd.** Add three small actions to the R4 placement pass. Leave the distant figures still.

- **Alia’s court:** One trio settles into a gap near the side steps. One person turns toward the terrace while two stay still. Keep the center aisle open.
- **Market:** A vendor lifts one corner of an awning while a customer rests a bundle on the counter. Start from the existing stall anchors so the action repeats with the kit, not across every stall at once.
- **Arrivals:** A short group advances from customs to the city exit while a handcart pauses in a freight bay. Show one person carrying a low case and another with a tall rolled bundle so they read differently in silhouette.

**Blender pass:** Keyframe only the closest 6–10 figures. Use a roughly 3-second idle loop for small gestures, seeded offsets so figures don’t move in sync, and one-way paths for visible walkers so no one snaps back mid-shot. Mid-distance gets shared static poses with a few group movements. Far distance gets instanced silhouettes only. [Blender’s instance system](<https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/instances.html?utm_source=chatgpt.com>) reuses source geometry.

**Acceptance check:** Watch two seconds at the shot’s actual playback speed. You should be able to point to one action in each visible zone without losing the terrace or arrivals route. Check that no feet slide through a prop and that the cart never enters the pedestrian queue. These are staging suggestions, not tested animations. No live files changed.

---

### 2026-12-20 05:17 UTC | design record

**12:15 a.m. ET | Spaceport: make arrivals read as a route.** From the open desert toward Arrakeen, the silhouettes should step down: **ship → low terminal → city gate → neighborhoods**. Start with one visible arrival pad and let a second, simpler pad imply a larger port.

- **Airside:** Block one **220 m apron** around a roughly **120 m Guild shuttle**. Put a low cargo shed and freight exit parallel to the passenger route, with a solid service wall between them. Very large Guild ships can stay distant silhouettes instead of dominating the skyline.
- **Threshold:** Make a **60 m customs hall** with a low, shaded roof. Look through the passenger entrance and you should see the city gate, not the cargo yard. Put the first warm lights at this threshold so the route reads at dusk.
- **City side:** Open into a **45 m arrival court** with shaded benches, luggage clusters, and two exits: the market street and the neighborhood route. Let a few small groups leave the court while the customs queue stays mostly still.

[Spaceport America](<https://brochure.virgingalactic.com/preflight/?utm_source=chatgpt.com>) is a reference for pairing a large hangar with separate human-scale spaces in a desert. The dimensions and Guild layout are Arrakis design choices. Make `Airside`, `Customs`, `ArrivalCourt`, and `Freight` separate preview modules. From the existing camera, test whether you can tell where people go and whether the ship hides the city. Fix the port layout, not the flight path. This was not modeled or tested in Blender.

That’s the sixth and final sprint handoff. The scheduler records are finished, and there’s no recurring run.

---

### 2026-12-20 05:17 UTC | design record

**Spaceport staging draft | One huge transport landing as we fly past.** Treat **500 m as provisional nose-to-tail length**, not width or height. Block it out with three beveled shapes: a broad rounded nose, a low cargo body, and a tapered rear deck. Add a recessed belly and a few chunky landing feet so it reads as a freighter, not a floating slab. Keep the first model untextured.

**Pilot-view beat:** Reveal the ship off the pilot’s left in three-quarter view, already low over an outer berth. As we pass, its descent slows, the feet settle, and a thin layer of dust spreads along the apron. Keep its motion mostly vertical so it feels heavy and never crosses the flight path. If the existing shot only gives us a second or two, show the final descent and touchdown, not the full approach.

**Checks on Codex’s separate copy:**
- **Scale:** Compare against the terminal and apron. The earlier **220 m apron** was sized for a shuttle, not this transport. Give it a separate berth or shorten the hull. Audition **350 m** alongside the 500 m blockout if the larger one swallows the port.
- **Readability:** At playback speed, check that you can see the ship’s outline, the gap beneath it closing, and enough ground to register touchdown. If the canopy rail or another ornithopter covers that beat, move the berth or retime the landing, not the camera.
- **Clearance:** Check the transport’s full swept volume, including extended feet, against the hero and escort wing envelopes throughout the overlap. Keep dust out of the pilot sightline and passenger court.

All dimensions and timing are starting points. Nothing was tested in Blender, no files or flight path changed, and nothing was sent out.
