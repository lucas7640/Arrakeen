# 1.6.11g, new models in the city

File: `Arrakis_1_6_11g_Models.blend`, made from `Continuity1611f\Arrakis_1_6_11f2_Continuity.blend` (unchanged).

Added, each in its own collection, old parts kept in the file and hidden:
- decks: palace landing decks 2.0
- cockpit: cockpit 2.4 with Paul's wrapped hands (taken from ship 2.5, with the trimmed floor)
- people: 14 light versions, about 9,000 triangles each (the three children keep their old figures)
- hayt: Hayt, light version until frame 6339, full version with hair from 6340
- clasp: Paul's right arm for the final clasp
- gear: landing legs 2.5 on Paul's and Hayt's ships

To switch one back: open the text `1.6.11g | How to switch back` in Blender, run it, then `switch('gear',False)` (or decks, cockpit, people, hayt, clasp).

Legs: covers open 5564 to 5586, legs unfold 5586 to 5654, covers close by 5676, touchdown after 5713. The fore hips take a 1.5 degree detour round the hull edge near frame 5600. The four long covers press 2 to 6 mm into the hull skin at their hinge line while open.

Checks: camera identical at 1,668 frames; every older visible object unmoved at 24 frames across the film except Alia's hair, which is switched off when unseen; soles 2 mm above the stone; Hayt's boots within 24 mm of the stone through the walk; frame 2701 58.4 s (1.6.11f2: 55.9 s).
Alia's stillsuit in the city is already the same as `Cast162\Alia_stillsuit_162_nose01.blend`.

Rebuild: build1.py on f2, build2.py, build3.py (each `-- OUT.blend`).