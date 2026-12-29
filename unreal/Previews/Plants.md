# Growing close up

The prototype now has **25 plantable species**, including twenty new flowers, ferns, grasses and crops. Each has three ProcThreeTree forms. Browse them with **[ / ]**, plant with left mouse, water with **6**, and invite another morning with **G**. Hold left Ctrl to kneel.

[Open all 75 stage close-ups](Plants/index.html) · [Watch growth between stages](Growth/index.html) · [Explore garden objects](Objects/index.html)

![Twenty new plants in Unreal](Plants/NewPlants.jpg)

## Continuous growth

Each morning now animates growth over six seconds. Size eases continuously from the displayed value to the new saved value, with coverage blending between young/developing forms over 40–60% growth and developing/mature forms over 75–95%. The milestone forms remain fully visible at 28%, 64% and 100%. Their topology differs, so the transition uses temporal dithering rather than vertex correspondence. Fine overlapping foliage can show some stippling during a transition; moving-camera review remains part of the desktop playtest.

The model commits the morning once. Animation never increments the calendar, changes watering or edits saved growth. Another morning can smoothly retarget an active transition; undo restores the previous plot, and mature preview pauses and preserves the visual transition. Saving during growth retains the complete morning result. Version 2 saves allow all 25 stable species IDs; original version 1 plots still load.

The game uses an accelerated growth clock, not real botanical growth rates. The original Godot species ages, water reserves, stress, pruning recovery and harvest regrowth remain part of the [starter-area port plan](../Docs/StarterArea.md).

## Captures and provenance

All images are actual Unreal 5.9 renders on the RTX 5070 Ti. The stage photographs refocus for each form and label physical mesh height. The videos keep a fixed camera and use 181 actual 1280 × 720 engine samples at 15 growth frames per second: two six-second watered mornings. Frames are not synthesized or interpolated. MP4s are silent; GIFs are smaller previews. Comparison sheets contain resized frames and labels only.

ProcThreeTree is pinned to `514ea2f9926d839d377fef7f5620336e8c9c1f63`. `Content/Garden/plants.json` defines stable ordered IDs. `growth.json` records each recipe, bounds and triangle count. The original five adult forms are retained. Twenty additional species contribute 60 authored forms; the full collection has 75. The generator rejects unknown species names instead of falling back to oak.

The complete 89-view run is stored locally in `Saved/verify-knzYg06k/`: five garden scenes, 75 stages and nine object assemblies. All capture, model and stage-selection assertions passed. It predates the subsequent timber-grain refinement; the plant geometry and growth materials are unchanged by that refinement. See [the verification report](Verification.md) for the final furniture rerun and all motion recordings.

The five garden views each sampled 600 frames after eight seconds of warm-up. Plant and object detail views sampled 60 frames after 1.5 seconds for functional and art review; those short samples are not performance acceptance. The native 1440p garden still misses the 60 FPS / p95 16.67 ms target. Human input feel, moving-camera temporal artifacts and audio require a desktop play session.

## Reproduce

Use `./garden.sh verify -RenderOffScreen -ZendCatalogue -ZendObjects` with the engine/GPU environment shown in the [Unreal README](../README.md). Build this gallery with `python3 Tools/plant_gallery.py Saved/verify-XXXXXXXX --catalogue --objects`.

For motion, create a new `Saved/verify-XXXXXXXX` directory, run `./garden.sh motion /absolute/path/to/report -RenderOffScreen -ZendMotionPlant=5`, then `python3 Tools/motion_gallery.py Saved/verify-XXXXXXXX`. Plant indices follow the catalogue. The exporter validates all 181 frames, the shared growth weights, exact endpoints and final gameplay assertions before encoding.
