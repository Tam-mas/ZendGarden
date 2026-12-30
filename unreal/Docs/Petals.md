# In Season · Petals and branches

[Compare the Unreal renders](../Previews/Petals/index.html) · [Watch the dahlia grow](../Previews/Petals/Dahlia.mp4) · [Read the raw measurements](../Previews/Petals/measurements.json)

## Looking closer

Start with the [tulips](../Previews/Petals/TulipPair.jpg). Trace the upper edge of a cup, where the surface curls towards the light. In the [peony](../Previews/Petals/PeonyPair.jpg) the outer petals wave more strongly. The [dahlia](../Previews/Petals/DahliaPair.jpg) has deeper channels and tighter folds. Use the slider to see the change in outline, or choose **Side by side** to compare two complete flowers. Eight studies include a **1:1 detail** link. Each detail pairs the same 720 × 405 region from both source frames.

| Group | Species | Changes |
| --- | --- | --- |
| Garden flowers | Dahlia, peony, zinnia, coneflower, black-eyed Susan, cornflower, cosmos, daisy, poppy, tulip, iris, cattleya, sunflower, sweet violet, daffodil, crocus | Curvature, twist, tip shape and pigment follow the kind of petal. Iris and orchid throats carry warm colour. |
| Soft foliage | Basil, lettuce, strawberry, bell pepper, autumn fern | Raised veins, uneven edges, small nicks and changes in posture. Lettuce leaves ripple more strongly than basil. |
| Succulents | Aloe, jade, Mexican snowball, hens and chicks | Closed leaf surfaces with continuous normals. Wax, mottling and warm tips vary with species. |
| Shrubs and trees | Boxwood, gardenia, Japanese maple, silver birch, magnolia, flowering cherry | Two sets of ProcThreeTree branches for each species, at each of three ages. Look for different forks and openings between leaves. |

These are refinements to the existing 125 varieties. Across 75 growth forms the sculpting pass reshaped 19,691 individual grids. Young and developing poppies and violets have no open petals to reshape. All 75 receive shade baked from nearby plant surfaces. The sun also traces the last four centimetres of contact shade in screen space, so that contribution can change near the edge of the screen. Fine pigment and vein patterns fade with distance.

The starter garden uses the saved plant ID to choose between the two woody forms. The same choice follows a plant through growth and changes of position. Both forms contribute to placement clearance. The second branch pattern appears on the even-numbered specimen in the gallery. The seasonal study garden retains the base woody forms. The growth film uses the game's existing overlapping growth stages.

## Cost in the starter garden

Unreal 5.9, Linux Vulkan, RTX 5070 Ti, 1920 × 1080 at 100% resolution, offscreen game mode with VSync and the frame cap off. Each fixed view ran for 180 consecutive frames after at least three seconds of warm-up. Lower times are faster. The 95th percentile describes slower frames.

| View | Before mean, ms | After mean, ms | Change | Before 95th, ms | After 95th, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Entrance | 17.294 | 13.188 | −23.7% | 20.006 | 15.123 |
| Willow Water | 10.601 | 10.522 | −0.7% | 12.234 | 12.510 |
| Orchard walk | 14.021 | 13.537 | −3.5% | 16.101 | 15.761 |
| Borders | 13.403 | 11.959 | −10.8% | 14.889 | 13.978 |

Across all four views mean time between game ticks fell from 13.83 to 12.30 ms, an 11.1% reduction. Willow Water was effectively flat, with a slightly higher 95th percentile. One run per build gives a useful comparison for these cameras only. Walking, animated wind, loading, growth and 1440p play on the second GPU can have different costs.

The largest measured reductions were at the entrance and the borders. Full decorative grass switches to a lighter mesh at 3 m. Fern, lavender, daisy and cosmos switch at 4.5 m. Both draw ranges share placement and seasonal visibility. The distant copies use cached shadows and stop vertex wind after 11 m. A switch can be visible along a low grazing angle. Player plants retain their detailed geometry. The environment also skips unused foliage components.

## Regeneration

Use the [base authoring procedure](../README.md#blender-and-procthreetree) and the pinned ProcThreeTree checkout. A full rebuild requires the original five mature meshes from the base garden pass before running `grow_stages.mjs`. It deliberately reuses those adult meshes. Work in a copy when changing recipes. After generating stages, run the following from `unreal/`.

```sh
python3 Authoring/Tools/organ_detail.py
python3 Authoring/Tools/botanical_detail.py
node Authoring/Tools/crown_variants.mjs /path/to/ProcThreeTree
python3 Authoring/Tools/petal_edges.py
python3 Tools/starter_catalogue.py
./garden.sh check
```

The sculpture marker in `growth.json` prevents folding the same petals twice. Restore a stage's original mesh and metadata together before changing its sculpting recipe. A clean replay of the last two authoring tools against the preceding commit produced byte-identical meshes and matching manifests.

## Replay

```sh
./garden.sh petal-test -RenderOffScreen
python3 Tests/check_botany.py --petals "$before" "$after"
python3 Tools/botany_gallery.py --petals "$before" "$after"
```

Use two report directories printed by the launcher. The reference is commit `293a080` with the portrait harness added, before the geometry, lighting, rendering and material changes. The test takes the first four pictures in the populated starter garden. It then places one mature specimen at the same nursery bed for each portrait. Fixed targets prevent changes in mesh bounds from moving the camera. The validator compares the positions, targets and fields of view for all 35 pairs. The gallery uses JPEG copies of the game captures. The original PNG files remain under ignored `Saved/` directories.

To refresh the film, capture a separate run and encode its frames.

```sh
movie=$(mktemp -d "$PWD/Saved/verify-XXXXXXXX")
./garden.sh motion "$movie" -RenderOffScreen -ZendMotionPlant=41
ffmpeg -y -framerate 15 -i "$movie/Motion%04d.png" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart -an Previews/Petals/Dahlia.mp4
```

## Verification on 30 December 2026

* Built ZendGardenEditor in Linux Development mode with Unreal 5.9. The source checks covered 827 meshes, 375 growth forms, the 18 alternate branch networks and five reduced border models. AddressSanitizer and UndefinedBehaviorSanitizer passed on the starter model.
* The starter completed 882 checks and 306 screenshots, then seven more checks on a fresh launch. The orchard and pond run passed 51 checks in 21 views. The previous 20-view botany replay and all 297 furniture checks passed. The separate lighting run covered ten detail views. The journal run verified six pages, tools, the pond and two 12-frame camera pans.
* On the RTX 3060, the seasonal garden passed five scenes, 15 growth studies and nine object studies at 2560 × 1440 with the material collection test enabled. Those checks ran alongside other work and are excluded from the timings above.
* Unreal recorded 181 distinct dahlia frames at 1280 × 720. Of those, 118 show overlapping stages. The gallery passed navigation, image loading and layout checks at desktop and narrow window sizes.
* The Blender 5.2.2 source preview rendered with OptiX on the 5070 Ti. The player notice passed its separate Godot test.
