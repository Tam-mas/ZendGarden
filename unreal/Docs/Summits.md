# Above the treetops

[Compare the views and play the film](../Previews/Summits/index.html) · [Four mountain pans](../Previews/Summits/Summits.mp4)

Four real landscapes surround a fictional garden. The Yosemite walls have warm granite, long fractures and dark water stains. The two higher ranges have cooler ridges, snow in sheltered gullies and bare rock on steep faces. Low wooded hills leave more room for the cliffs. These are three-dimensional surfaces rendered in Unreal. The pictures supplied for this pass guided the shapes, colours and sense of scale. None of the pictures are embedded in the game.

## Elevation sources

Elevation data from the U.S. Geological Survey, [3D Elevation Program, one-third arc-second digital elevation models](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3). The source tiles below are large GeoTIFFs. Terrain authoring uses a window from each tile. The data are reoriented, scaled separately in width, depth and elevation and blended at the shoulders. The viewpoints and distances are artistic choices and the terrain is unsuitable for navigation.

| Film time | Reference terrain | USGS source tile | Centre of relief, degrees |
| --- | --- | --- | --- |
| 0–3 s | El Capitan | [n38w120](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n38w120/USGS_13_n38w120.tif) | 37.733 N, 119.637 W |
| 3–6 s | Mount Whitney | [n37w119](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n37w119/USGS_13_n37w119.tif) | 36.5787 N, 118.2921 W |
| 6–9 s | Grand Teton | [n44w111](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n44w111/USGS_13_n44w111.tif) | 43.74125 N, 110.80236 W |
| 9–12 s | Half Dome | [n38w120](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n38w120/USGS_13_n38w120.tif) | 37.746 N, 119.5349 W |

## Rebuilding

The generated meshes, maps and instance list are checked in. Playing or testing the garden requires no elevation downloads. For a terrain edit, run the following from the Unreal directory. The first command uses libgdal and HTTPS. The second uses the cached windows, NumPy, SciPy, Pillow and the existing ProcThreeTree stands. Save a copy of the windows to reproduce a specific survey revision because USGS updates its current tiles.

```sh
python3 Authoring/Tools/survey_windows.py Saved/Survey
python3 Authoring/Tools/alpine.py Saved/Survey
./garden.sh check
./garden.sh sanctuary-test -RenderOffScreen
./garden.sh tools-test -ZendSummits -RenderOffScreen
python3 Tools/summit_gallery.py PREVIOUS_SANCTUARY CURRENT_SANCTUARY SUMMIT_TOUR
```

The terrain generator samples a continuous ring at 8,192 angles and 512 radial positions. It redistributes samples along the steeper walls and bakes shelter and colour before splitting the ring into sixteen sections. This lets Unreal cull sections outside the camera. The main sun and sky still light the geometry. Long-range occlusion and snow coverage are baked, so they do not fully track the sun or season. Some tree silhouettes and fine rock textures repeat.

The gallery uses four camera pairs from the sanctuary replay, four standing views at 169 cm and a silent 24 fps film from above the tree canopy. Playback speed is independent of screenshot writing time.

## Verification on 30 December 2026

Unreal Engine 5.9 compiled on Linux. The native garden checks, all four imported asset lists, Godot release notice and the terrain checks passed. The latter check all 1,310,720 summit triangles, edge positions, normals and texture coordinates. The final asset import completed without errors. The existing Vulkan bindless configuration warnings, a MaterialEditingLibrary deprecation warning and the two Vulkan buffer warnings on shutdown remain.

The RTX 3060 rendered the film. A separate camera pass on the RTX 5070 Ti moved the Half Dome viewpoint out from under an apple tree. To refresh the four standing views independently, append `-ZendLookoutsOnly` to the summit replay command. Pass its output directory as the optional fourth directory to the gallery exporter.

The earlier build was `3904429`. Timings use the same RTX 5070 Ti, four standing cameras and 180 consecutive frames per camera. Vulkan rendered at 1920 × 1080, 100% render scale, VSync off and uncapped. Other replays were closed during the final timing samples. The gallery uses the matching visual run, which overlapped other captures and is excluded from this table.

| View | Previous mean, ms | Updated mean, ms | Updated p95, ms |
| --- | ---: | ---: | ---: |
| Entrance | 13.201 | 13.628 | 15.886 |
| Willow | 11.686 | 11.763 | 13.222 |
| Orchard Walk | 14.364 | 14.396 | 16.444 |
| Borders | 13.258 | 13.195 | 14.678 |

Mean frame time changed from 13.13 to 13.25 ms across the four views. The test excludes shader warm-up, image writes and traversal.
