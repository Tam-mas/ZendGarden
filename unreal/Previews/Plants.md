# Growing close up

Five plantable species have three authored forms: young, developing and mature. The meshes come from the pinned ProcThreeTree generator; the exporter refines closed flower buds and retains whole low leaves for the young lavender crown. The existing adult meshes and garden placements are preserved.

[Open the interactive gallery](Plants/index.html). Select a morning, compare all stages, or use **Play mornings**. Click an individual frame for the larger image.

The sequence plants one specimen of each species in the same garden bed. Watering and inviting two mornings advances its saved growth from **28% → 64% → 100%**. The game's mornings are an accelerated gardening mechanic, not a claim about real botanical growth rates. Dry plants advance more slowly. Plant forms change at 50% and 85%; size continues to follow the saved growth value.

Each macro camera refocuses and frames the current form. The labelled mesh heights make the change in physical size explicit; the images do not share a fixed camera distance. Images are actual Unreal renders, reduced for the gallery and assembled with labels, without retouching. The checked-in sheets use 632-pixel-wide frames; individual gallery frames are 1280 × 720 and the original PNGs are 2560 × 1440.

## Plant sequences

![Oxeye daisy through three mornings](Plants/DaisyStages.jpg)
![Garden cosmos through three mornings](Plants/CosmosStages.jpg)
![Japanese forest grass through three mornings](Plants/GrassStages.jpg)
![Japanese painted fern through three mornings](Plants/FernStages.jpg)
![English lavender through three mornings](Plants/LavenderStages.jpg)

## Reproduce

Run the twenty-view command in the [Unreal README](../README.md), then `python3 Tools/plant_gallery.py Saved/verify-XXXXXXXX` from the Unreal directory. The exporter requires Pillow and verifies the capture sequence before creating the gallery.

Hold **left Ctrl** in the game to kneel and move more slowly. Aim near your own plant to see its stage, growth and next-morning forecast; use **6** to water, **G** for another morning and **Z** to undo.

## Final verification

Unreal **5.9.0**, Linux, Vulkan on the **RTX 5070 Ti**, 2560 × 1440, 100% render scale, VSync off and no frame cap. Each view measures 600 consecutive frames after an eight-second warm-up. Macro cameras use a 42° field of view, focus on the current mesh bounds and use f/16 for more depth of field. The five broad garden cameras retain their existing settings.

Full-resolution PNGs and the engine log are stored locally in `unreal/Saved/verify-oGWtcUpG/`.

All twenty images passed format, distinctness and resolution checks. Runtime assertions passed for planting, watering, morning progression and undo, stage mesh selection, mature-preview restoration without plot changes, transplant preview/cancellation/undo, pruning, rain and seasonal visibility. Standalone simulation and imported-asset checks passed. All 15 authored mesh bounds were verified against their source geometry. The separate Blender GPU render completed on both NVIDIA cards.

The overall garden still misses the 60 FPS / p95 16.67 ms target. These are whole-frame timings from short fixed views, not a guarantee for a long play session. Keyboard/mouse feel, the new kneeling control and audio still need human playtesting.

| View | Mean FPS | p95 frame interval |
| --- | ---: | ---: |
| Spring | 48.31 | 21.99 ms |
| AutumnRain | 41.17 | 25.22 ms |
| WinterBench | 61.19 | 17.08 ms |
| SummerPergola | 96.15 | 13.47 ms |
| BirdbathClose | 54.60 | 19.17 ms |
| DaisyYoung | 93.78 | 11.64 ms |
| DaisyDeveloping | 85.36 | 13.26 ms |
| DaisyMature | 77.59 | 14.65 ms |
| CosmosYoung | 91.49 | 12.03 ms |
| CosmosDeveloping | 78.21 | 14.24 ms |
| CosmosMature | 66.94 | 16.75 ms |
| GrassYoung | 94.36 | 11.48 ms |
| GrassDeveloping | 84.03 | 13.45 ms |
| GrassMature | 75.82 | 14.36 ms |
| FernYoung | 94.06 | 11.55 ms |
| FernDeveloping | 81.37 | 13.68 ms |
| FernMature | 72.02 | 15.05 ms |
| LavenderYoung | 93.07 | 11.80 ms |
| LavenderDeveloping | 84.57 | 13.43 ms |
| LavenderMature | 73.42 | 14.54 ms |
