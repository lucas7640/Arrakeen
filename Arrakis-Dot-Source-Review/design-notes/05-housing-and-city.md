# housing and city

Archived Dot design notes. Later decisions take precedence; not evidence of implementation in Blender.

### 2026-12-20 04:20 UTC | design record

**Arrakeen R3 | Organic city, plateau wall, sunset.** I’m treating **5 miles as the city radius** and **15 miles as the map radius**. That makes the city about 10 miles across and the map 30 miles across. A million residents inside the city boundary works out to roughly **4,900 people/km² gross**. Use that as a district-capacity budget, not a reason to model a million people. Set the new dimensions directly; don’t scale the existing shot, camera or flight path by ten.

- **City:** Grow irregular neighborhoods around several hubs instead of laying down a grid or concentric rings. Link the hubs with a few thick, curving corridors; add thinner branches and enough loops that the city doesn’t read as a tree. Leave dry basins and rock as holes in the fabric. Keep the emperor’s palace broad and stepped, give Alia her own terrace district, and concentrate immigrant arrivals where the port connects to the city. The real-world analogy is [Tero et al.’s slime-mold comparison with the Tokyo rail network](<https://pubmed.ncbi.nlm.nih.gov/20093467/?utm_source=chatgpt.com>), not a literal copy of the rail map.
- **Spaceport:** Reserve a broad sector near the sheltered city edge, not downtown. Put large landing aprons and cargo yards on the outer side, customs and arrivals on the inner side, and give freight its own connection to the city. Show large Guild shuttles or freighters at the pads. Let the really huge ships be distant silhouettes if they overpower the city.
- **Shield Wall and dunes:** Make the wall a long mesa shelf with a broad, nearly level cap, stepped strata and occasional rounded buttresses. Preserve the existing saddle and flight corridor. Start with sparse sand immediately at the cliff foot, peak dune density a couple of kilometers beyond the wall, then thin it toward the map edge. Add angular variation so it doesn’t read as a perfect ring. Keep a consistent prevailing wind even as dune heights and spacing vary.
- **Sky:** One warm sun **3° above the horizon** and two moons on the far side of the sky at about **60° elevation**. Use different apparent sizes and keep both out of the active camera’s way where possible. If the existing lens can’t show the sun and moons together, let the sunset light tell that story rather than widening the shot.

---

### 2026-12-20 04:45 UTC | design record

**Arrakeen neighborhood kit | Mesa blocks, market streets.** Build the district around a shaded market and a public terrace, not rows of houses. Make the homes read as connected mesa apartments: shared walls and stairs, but each home gets a recessed door, a small terrace, and its own roofline. Give the biggest silhouettes to public buildings, not residences.

**References, and what to borrow**
- **Mexica (Aztec) Tenochtitlan:** A planned city with busy markets and distinct civic and religious spaces. Borrow the market’s role as a destination and gathering point, not Tenochtitlan’s grid. Arrakeen’s streets should still branch organically. [Met Museum essay and visuals](<https://www.metmuseum.org/essays/tenochtitlan?utm_source=chatgpt.com>)
- **Inca Machu Picchu:** Walls, terraces and ramps follow the terrain. Borrow the way stairs and retaining walls make different levels feel like one piece of ground. The rounded clay finish and bigger openings are our Dune interpretation, not Inca construction. [UNESCO site and gallery](<https://whc.unesco.org/en/list/274?utm_source=chatgpt.com>)
- **Taos Pueblo:** A distinct, living Pueblo community, not Aztec or Inca. Its multistory adobe buildings are a useful visual reference specifically for connected, stepped massing. Borrow the silhouette, not ceremonial details. [UNESCO site and gallery](https://whc.unesco.org/en/list/492/)

**Blender v1: five pieces on a 3 m grid.** Make a **6 × 9 m room block**, **3 m stair/landing**, **6 m shaded arcade bay**, **retaining wall/parapet**, and **stall insert**. Use beveled cubes and linked duplicates. Stack homes two to four stories around shared courts; pull upper floors back one grid bay. Keep the market spine about **6–9 m clear** and let narrow residential passages branch off. Build one pilot block with two housing clusters, a covered market, a workshop and cargo court, and a water depot or public hall. Keep freight access separate from the pedestrian plaza.

**Look and upgrade.** Start with pale sand plaster, warm clay at entrances and retaining walls, dark bronze shade frames, and muted ochre cloth. Deep openings and a few floating shade canopies make it feel more futuristic than surface greebles. First check the block in clay gray from the existing camera at sunset. If the market, homes and public hall read as different places, add three doorway variants, selective dust at wall bases, and the existing vendor props. Repeat the kit along the district’s branching streets, varying courtyard shape and roof height before adding detail.

Reference-informed design only. No Blender files, camera or flight corridor changed.

---

### 2026-12-20 04:53 UTC | design record

**11:50 p.m. ET | Mesa apartments: build one walkable section.** This run reached the chat even though its Scheduled link didn’t open for you.

Build two housing bars around a **9 m open court**, one **two stories** and one **four**. The difference in height gives the court more sky and breaks up the roofline. Put a shared stair at each end of the taller bar and connect them with a **2.4 m clear gallery**. Doors face the gallery; private terraces face outward so nobody has to cross a neighbor’s terrace to get home. Recess each door and vary the entry alcove, not the main structural bay.

**Block it out in Blender:** Reuse the previous **6 × 9 m bay**, set floor-to-floor height to **3.3 m**, and step the top two floors back **3 m**. Stack plain cubes, duplicate the repeated bays as linked copies, and keep stairs, gallery and parapets separate. Connect the court to the market through a shaded passage rather than making the housing court another market. Add one roof bridge at most, only if it makes a real connection.

The historical cues are [Taos Pueblo’s terraced multistory adobe dwellings](<https://whc.unesco.org/en/list/492/?utm_source=chatgpt.com>) and [Machu Picchu’s terrain-following steps and terraces](<https://whc.unesco.org/en/list/274?utm_source=chatgpt.com>). The galleries, dimensions and private terraces are fictional design choices.

**Section check:** Hide one end wall. Trace a continuous route from the market passage to every front door without crossing a private terrace or stepping through a roof. Then look from the unchanged flight camera: the first read should be two stepped masses and a court, not a flat wall of windows. Draft only; nothing was modeled or tested in Blender.

---

### 2026-12-20 04:54 UTC | design record

**Build three village kits, not dozens of villages.** Use a courtyard hamlet, a roadside trading stop, and a terrace-edge cluster. Each kit gets a fixed road entrance, a public space, and marked slots for homes, awnings and props. Scatter linked instances around the map. Save unique modeling for the palace, spaceport, and anything the camera passes close to.

Randomize **what fills the slots**, not where the road or doors connect. Use a stable seed per site so revising one village doesn’t reshuffle the map. Here’s the starter logic for Codex:

[Original code block is filed in the source directories.]

First place the kits at approved road nodes and check the whole footprint for slope, overlap, and flight clearance. Then apply only variants that fit each marked slot. Near the flight path, use the full kit; far out, use the same roofline as a low-poly cluster with no individual stalls or people. Judge repetition from the existing camera before making more assets. This is draft logic only; no live files changed.

---

### 2026-12-20 05:55 UTC | design record

**Replace the housing kit, not just the blue materials.** I checked the [Arrakis Notion reference]([private reference omitted]). In Puggioni’s image, the low roofs sit close together, the walls read as pale sand and warm clay, and the openings are small and deep. The big open space reads as a civic square because the buildings behind it are packed so tightly. That’s the contrast I’d build toward.

**New housing blockout:** Make one cluster of 6–10 attached homes that share walls and step up from one to three stories. Start with **0.6–0.9 m thick-looking walls**, deep door recesses, small slit windows, and **2.5–3.5 m pedestrian lanes**. Use overhead shade at turns and on exposed runs: roof bridges, covered arcades, or stretched tan cloth. From the village entrance to the first courtyard, a traveler should be able to stay mostly in shade. Keep the broad open spaces for markets and civic courts, with shaded edges people can actually use.

**Palette:** Pale sand `#D2B890` for roofs and sun-facing plaster, tan `#B39169` for walls, and warm brown `#70513A` for doors and shaded recesses. Remove blue from residential walls, roofs, doors and awnings. Let sunset and shadow create the color variation rather than painting it in.

**For Codex:** Build one replacement cluster in the separate test copy before scattering it across the map. Check it once at high sun from street level for usable shade, then at sunset from the existing ornithopter camera for a tight, stepped roofline. Reuse that cluster with different courtyard shapes and roof heights once it reads right. Leave markets, landmarks and the flight path alone. This is a revised handoff, not a scene edit.

---

### 2026-12-20 05:58 UTC | design record

**Make Arrakeen a branching network rooted at the temple and castle.** Replace the silos with open junctions: a shaded square, a market court, or simply a fork in the road. The only major vertical landmarks at the center should be the temple and castle complex. Widen the street network toward the previously planned **5-mile city radius**, measured from that center. Don’t scale the flight path or spread every block evenly to the edge.

- **One clear arrival road:** Lay out **Shield Wall gate → gate market → main bazaar → temple forecourt** by hand before generating anything else. Let it bend, but keep it visibly wider than the branches. Put stalls in recessed bays and shaded arcades so a traveler can follow the road without cutting through queues. Give the castle a separate approach off the civic center.
- **Fractal side streets:** Split a few main roads into smaller district streets, then split those into shaded lanes between the attached homes. Each split gets shorter and narrower. Add a few cross-links between neighboring branches so the city doesn’t become a collection of dead ends. Keep the branches uneven, not a symmetrical snowflake.
- **Octagonal spaceport:** Build eight sides around a ring of inward-facing pads. Break the ring at a **city-side passenger gate** with mini-markets just outside customs, and a separate **freight gate** on the outer side. Give the provisional 500 m transport a dedicated berth off the outer ring so it doesn’t consume the smaller pads or cross the passenger route.

**Starter logic for Codex:** Draw the protected arrival road first. This draft generates smaller branches from hand-placed junctions; it doesn’t create Blender geometry or touch the existing scene.

[Original code block is filed in the source directories.]

**First review:** From overhead, trace the wall gate to the temple without guessing at a fork. Then use a pedestrian-height view to check that the market edges are shaded and the through-route stays open. From the existing flight, the port should read as an octagon with a ring of pads, and the skyline should be free of the unwanted silos in the test copy. The layout and code are untested; I haven’t edited Codex’s files or the flight corridor.

---

### 2026-12-20 05:59 UTC | design record

Yes. **Make an apartment complex the smallest housing unit we repeat, not a single house.** Don’t just enlarge the existing cubes. Replace each patch of tiny houses with a few connected blocks that read as one neighborhood from the air.

I’d start with **30–45 m wide complexes, 3–5 stories tall**. Give each one a shaded interior court, stepped roofs, thick tan walls, and several recessed entrances. From the ornithopter you see a broad roofline and a deep courtyard shadow. At pilgrim eye level you see individual doors, stairs and shaded walkways. Keep the large market streets and temple approach legible between the blocks.

**First test for Codex:** Swap one district on the separate copy and compare before and after from the same zoomed-out view. If it still looks like scattered little boxes, merge more of the roofline. If it reads as one blank slab, deepen the courtyard or step the upper floors back. Keep the camera and flight path unchanged. This is the revised direction, not a live scene edit.

---

### 2026-12-20 13:40 UTC | design record

I drew the **first district to build**: one stretch of the gate-to-temple road with all three apartment types, shaded market bays, and a separate loading lane. This is the test before spreading the Branching Fan across the city.

**Codex’s first task:** On the separate copy, replace one patch of tiny houses with this block. Keep the old patch togglable. Capture the same aerial and street-level views before and after so we can judge the change and use it in the making-of. Pass it only if the apartments read as connected from the air and a traveler can follow the shaded route without crossing freight.

After that, test Split Octagon and the Notched Needle separately. The 100 m ledge and temple orbit are still trials, not changes to the current flight. The attached sheet is ready to hand to Codex; I didn’t edit Blender or send it there.

---

### 2026-12-20 13:46 UTC | design record

I replaced the sparse pilot plan and **wrote and ran the first road generator**. Both main roads now lead straight through dense, attached frontage to the castle and temple: one from the Shield Wall gate, the other from shipyard customs.

The sample fills **about 98% of the buildable street edge**. Markets take more than half the frontage, with inns, workshops, guild halls, and small barracks courts between them. Apartments sit above the shops. Covered arcades keep the walking route clear, and rear service lanes branch into the neighborhoods. The [Prague Royal Route](<https://www.visitczechia.com/en-us/things-to-do/places/landmarks/urban-architecture/c-prague-royal-route?utm_source=chatgpt.com>) inspired the sequence of streets and civic spaces, not the facade style.

The attachments include the preview map, Python generator, and JSON output for Codex. I tested the sample for footprint overlap and repeatability. Next is fitting the two roads to the measured gate, customs exit, and temple forecourt on the separate Blender copy. No Blender files or flight path changed.

---

### 2026-12-20 14:58 UTC | design record

This replaces the ring-wall layout: Arrakeen sits between a broad mountain range on the left and a narrower natural ridge on the right. Built walls close the two gaps, with the main gate in the lower wall. The palace and temple stay central, and the spaceport sits inside the walls near the lower-right ridge.

I’d keep the gate-to-temple road as the main market spine and run a second dense market route from the port to the civic center. Let the neighborhoods branch off behind both. For Codex, the first pass is terrain and wall placement, then fitting those two roads around the existing flight path. I’m treating the sketch as placement, not scale or compass direction. No scene changes made.
