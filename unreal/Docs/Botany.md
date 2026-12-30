# In Season · Plant studies

[Open the 20-view Unreal comparison](../Previews/Botany/index.html) · [Rose growth film](../Previews/Botany/Rose.mp4) · [Full measurements](../Previews/Botany/measurements.json)

## What to look for

| Study | Visible change |
| --- | --- |
| [Garden rose](../Previews/Botany/RosePair.jpg) | Seven blooms per model. The outer petals roll back as the central spiral unfolds. Each bloom has 30 individually curved petals. |
| [Lilac](../Previews/Botany/LilacPair.jpg) · [Hydrangea](../Previews/Botany/HydrangeaPair.jpg) | Four-petal flowers on tapered sprays or broad heads. The original stalk tips still anchor the flower stems. |
| [Spirea](../Previews/Botany/SpireaPair.jpg) · [Snowball](../Previews/Botany/index.html#Snowball) | Five-petal flowers on flatter sprays and rounder white clusters respectively. The four shrubs together have 31,024 individual florets across twelve growth forms. |
| [Apple](../Previews/Botany/ApplePair.jpg) · [Pear](../Previews/Botany/PearPair.jpg) · [Lemon](../Previews/Botany/index.html#Lemon) | A glossy apple with a red blush, a softer pear with scattered freckles and a stippled lemon rind. Each skin wraps continuously around the fruit. |
| [Tomato](../Previews/Botany/TomatoPair.jpg) | Glossy red fruit receives less transmitted light than the nearby leaves. |
| [Rose trio](../Previews/Botany/index.html#RoseTrio) | The plants share the same age. Each has a stable growing direction based on its existing identifier. That direction follows the plant through a move or a reload. |
| [Ground cover](../Previews/Botany/index.html#Lawn) · [Valley](../Previews/Botany/index.html#Valley) | Small rosettes, clover and occasional meadow daisies share grass clearance around garden objects. The tree line uses the same ProcThreeTree stands at two levels of detail. |

The home garden still has 125 varieties, with 375 authored growth forms. All use a shared two-sided foliage material with light transmission, normal maps and colour variation. The woody plants also receive fine veins on their broad leaf atlas tiles. The vein relief fades as the camera retreats. The three-dimensional flower work targets the five species above. Other species retain their existing petal geometry or flower pictures.

## Motion and rendering cost

Each home garden instance carries two floats, its stable shape seed and displayed growth scale. The stem, peel, flowers and leaves share a smooth position-dependent bend. A second small ripple affects the foliage. The direction changes with the seed, while the wind itself still travels across the garden. The extra shape offset is limited to 5.5 cm at full size. Mushrooms, succulents, cacti, pumpkins, carrots and lettuce stay rigid. Plants of a given variety still share the underlying branch network.

* Close flower clusters use curved petals, fine stems and pollen centres. The older flower pictures take over at distance. The detailed mesh stops drawing at 9 m.
* The three orchard fruits switch from 1,008 to 84 triangles per skin at 11 m, using the same vertices along the seam. Fruit stops drawing at 48 m.
* At 26 m, three woodland tree profiles drop from 75,348, 42,716 and 82,236 triangles to 7,740, 5,285 and 5,913 respectively. Distant ridge trees retain the projection-based method with finer canopy edges. Detail changes can still be visible while crossing a distance threshold.
* Interpolated growth reuses clearance calculations and skips unchanged transform uploads. Watering and other actions that leave the ground occupied in the same places now reuse the lawn mask. The near flower meshes still take memory even when culled.

## Reproducing the comparison

1. Run `./garden.sh check` and `./garden.sh botany-test -RenderOffScreen` from the Unreal folder on a Vulkan desktop. The launcher builds and imports the necessary data. The review creates a disposable plot under `Saved/verify-XXXXXXXX`.
2. Run `python3 Tests/check_botany.py BEFORE AFTER` with two report folders. This checks the frame dimensions, image uniqueness, camera positions, targets, fields of view and timing sample counts. The baseline used the rendering code and assets from `5156f99` with the capture harness added. Keep the same camera code and screen percentage for future comparisons.
3. Run `python3 Tools/botany_gallery.py BEFORE AFTER` with Pillow and the DejaVu Sans font available. An optional third report retains measurements from an earlier attempt. Open `Previews/Botany/index.html` locally. The JPEGs are full-frame exports of the engine captures, without colour correction. The paired thumbnails are resized and labelled.
4. To repeat the growth study, create a report folder with `report=$(mktemp -d "$PWD/Saved/verify-XXXXXXXX")` and run `./garden.sh motion "$report" -ZendMotionPlant=14 -RenderOffScreen`. The seasonal study waters the plant twice, checks 181 different frames and validates the interpolated growth weights. Encode the silent preview with `ffmpeg -framerate 15 -i "$report/Motion%04d.png" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart -an Previews/Botany/Rose.mp4`.

To exercise the seasonal material cache through object removal, run the following from the Unreal folder. The extra flag requests garbage collection at the end of the frame after each swap. This catches materials that outlive their original components.

```bash
report=$(mktemp -d "$PWD/Saved/verify-XXXXXXXX")
./garden.sh capture "$report" -ZendScenes -ZendPlants -ZendObjects -ZendCheckMaterialGC -RenderOffScreen \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0'
```

See [the Unreal README](../README.md) for the ProcThreeTree regeneration order. Run the detail passes on the exported meshes before regenerating clearance profiles. The layer manifest and compressed source meshes are versioned. Unreal rebuilds its local packages on launch.

## Verification on 30 December 2026

### Starter garden at 1920 × 1080

Unreal 5.9.0, Vulkan, RTX 5070 Ti. Both captures used the same plot, camera positions, fields of view and fixed wind time, at 100% screen percentage with VSync and frame cap disabled. Times are milliseconds between game ticks. Lower is faster. Each view contributed 180 frames after a three-second warm-up. The tests do not measure the cost of travel or startup.

| Camera | Mean before | Mean after | Median before | Median after | 95th percentile before | 95th percentile after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Entrance | 19.91 | 17.23 | 19.72 | 16.64 | 23.84 | 20.91 |
| Willow | 10.85 | 10.81 | 10.48 | 10.60 | 12.33 | 12.85 |
| OrchardWalk | 17.50 | 14.52 | 17.52 | 14.53 | 19.97 | 16.68 |
| Borders | 15.63 | 14.11 | 15.54 | 14.12 | 17.41 | 15.64 |

Across the equally weighted 720 frames, mean frame time changed from 15.98 to 14.17 ms (11.3% lower). A single paired run is sensitive to background activity. Other verification jobs used the second GPU during parts of testing.

An earlier Willow measurement spanned a second three-second warm-up after shader work interrupted the camera test. The original timer counted this interval as a single frame. Its 27.44 ms mean and 10.10 ms median remain in the excluded data in `measurements.json`. The corrected harness resets the timer after shader work and verifies the frame counter at each step. Long frames during uninterrupted measurements are retained.

### Seasonal scenes at 2560 × 1440

Each view ran for 600 frames on the indicated card. The second card also drives the desktop. These runs partly overlapped and used different frame caps. The 5070 Ti was uncapped and the 3060 used a cap of 60 fps. These figures describe the separate seasonal mode. The project’s 60 fps and 16.67 ms 95th percentile target is still unmet across all five views.

| Scene | 5070 Ti fps | 5070 Ti 95th percentile (ms) | 3060 fps | 3060 95th percentile (ms) |
| --- | ---: | ---: | ---: | ---: |
| Spring | 52.92 | 21.53 | 16.83 | 66.13 |
| AutumnRain | 44.18 | 25.74 | 13.54 | 81.23 |
| WinterBench | 67.23 | 16.98 | 22.37 | 51.25 |
| SummerPergola | 97.10 | 12.69 | 59.00 | 17.08 |
| BirdbathClose | 60.40 | 18.48 | 16.30 | 67.25 |

### Checks

* The standalone checks passed for the garden model, 786 source meshes and 375 growth forms. Rebuilding the new detail layers from the previous source meshes reproduced the same bytes. The starter model also passed the address, leak and undefined behaviour sanitizer run.
* The starter completed 882 checks with 306 captures, then seven more checks in a restarted process. The rose study verified 181 unique frames, including 118 intermediate frames with overlapping forms.
* The 5070 Ti completed all 29 seasonal, plant and object views. The 3060 repeated the five scenes and nine objects. Both exercised the seasonal material cache with garbage collection requested between object swaps. Before the fix, the 3060 run crashed at the trough when updating a stale material reference.
* Blender 5.2.2 completed the source preview at 960 × 540 with eight samples using OptiX on the 5070 Ti. The gallery and film were captured in Unreal.

The initial uncapped 3060 run reported Vulkan allocation warnings on its 246 MB host-visible device-local heap. Neither final scene run reported allocation failures. The 3060 still took about 20 seconds to capture the summer screenshot after sampling. The timing table excludes screenshot writes. Long recordings and the heavier rain lighting deserve further profiling.
