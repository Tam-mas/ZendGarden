# Cedar Walk and Palm Walk

[Films and comparison gallery](../Previews/Arboretum/index.html) · [Plant register](HomePlants.md) · [Earlier terraces](Terraces.md)

Open **Tab → Seeds**, search for a plant, then choose **Details → Guide me to this bed**. The new rows run beyond the two old end fences. The 104 × 124 m garden keeps the locations and numbers of beds 1–225. Cedar Walk and Palm Walk add beds 226–307. Take either cross path and follow the aisle between the rows. On a fresh save each variety has three living examples at 40%, 72% and full maturity. There are 921 cultivated specimens and three wild plants.

The 307 playable varieties cover the original 302 entries. Two sunflowers use the same original care profile and four extra low ferns have their own profiles. The final 82 entries add 16 flowers, nine grasses, one shrub, 36 trees, three natives, five produce plants, eight cacti or succulents and four mushrooms. They reuse the original portraits and care rules. The Unreal journal includes all five groups of saved favourites. Older gardens retain their basket and cuts when the new beds are added.

## Plant construction

Each new variety has three separate growth meshes. The broadleaf tree generator reads the bough directions of existing ProcThreeTree models and builds a fresh trunk, forks, foliage and attached fruit. Separate surface generators form canes with nodes, segmented fronds, fan leaves, ruffled flowers, succulent stems, trumpet caps and coral branches. A single material uses vertex pigments, vein detail and thinner leaf transmission. The original journal photographs remain the reference for identification. The meshes are garden interpretations, and closely related varieties can still resemble one another.

On the earlier 100 terraces the depth of the crown and the rise of the branches vary within a parent model. Fruit length varies down from the attachment. The shoot picker applies the same still-air arch when projecting a cut. The same parent topology and saved shoot indices are retained. Leaves crossing the clipping plane can still be sliced.

## The cliffs

The earlier mountains repeated small pointed peaks with large trees near the summits. The new terrain follows long, offset divides. A short scarp rises above a smoother debris apron and falls away along a longer slope. Displaced channels and two sets of faults break up the rock. Exposed faces have tilted beds, dark seams and a normal map that follows the height of the wall. Sheltered pockets retain snow above the treeline. The forest breaks up with elevation and steepness. This is a procedural landscape. Close inspection can still reveal repeated tree silhouettes and texture tiling.

## Reproduce the replay

From the Unreal directory, use the installed engine and a Vulkan device. Each replay creates a disposable garden in the printed output folder.

```sh
./garden.sh check
./garden.sh verify -RenderOffScreen -ZendScenes '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0'
./garden.sh starter-test -RenderOffScreen
./garden.sh tools-test -ZendArboretum -RenderOffScreen
./garden.sh tools-test -ZendGroveBeds -RenderOffScreen
./garden.sh hands-test -RenderOffScreen
./garden.sh journal-test -RenderOffScreen
./garden.sh sanctuary-test -RenderOffScreen
python3 Tools/arboretum_gallery.py FILM_RUN STARTER_RUN PREVIOUS_SANCTUARY_RUN CURRENT_SANCTUARY_RUN GROVE_BEDS_RUN
```

The four silent clips use scripted poses rendered by Unreal at 1600 × 900. Each lasts eight seconds at 24 fps. Twelve portraits use an isolated mature specimen in the same garden for a clear camera path. The two mountain pans show the populated garden. Screenshot writing time is excluded from playback. The bed photos show the actual planted rows. The register links to the corresponding photos.

To regenerate the new plant files, run `python3 Authoring/Tools/arboretum.py` followed by `python3 Tools/starter_catalogue.py`, `python3 Tools/interface_assets.py` and `python3 Tools/home_index.py`. Keep the bed order stable for saved gardens. The [current mountain generator](Summits.md) is `python3 Authoring/Tools/alpine.py Saved/Survey`. Run it after `highlands.py` and `ground_layers.py` to reuse the tree stands. Generated Unreal packages are local build products.

## Verification on 30 December 2026

Unreal Engine 5.9 built for Linux. The starter replay on the RTX 3060 passed 1,880 checks with 488 screenshots and seven more checks after restarting. The six journal pages, tool table, pond and two camera sweeps passed at 1280 × 720. The RTX 5070 Ti replay passed 1,374 tool and pruning checks, including selection and cutting on every variety. Its 744 frames include six portrait cuts. A separate replay verified three stages in each of the final 82 beds.

The native suite covered care, placement, undo, v5 migration, favourite slots through 306 and save round trips. Address and undefined behaviour sanitizers passed. The source checks covered 1,104 meshes and 41,689,726 triangles. Blender 5.2.2 rendered the birdbath with both NVIDIA cards using OptiX. Unreal rendered all five original views at 2560 × 1440. The five views and first starter replay preceded the final cliff detail and leaf shading adjustments. The 82 bed portraits and films include those adjustments. These are automated runs. Long play sessions and manual input still need playtesting. Vulkan reported two unfreed buffers at shutdown. The importer also reported near-zero tangents on some earlier meshes.

### Costs in the expanded garden

The importer found 73 dense meshes where distant leaves could use the four corners of a curved patch. Their combined triangle count falls from 9,339,675 to 4,782,351 if all 73 use the distant mesh. Close views keep the curved surface. Actual savings depend on the camera.

A separate CPU test queried 80,600 positions against the same 310 beds, including three practice beds. Median times across eleven passes were 127.46 ms for scanning all beds, 3.24 ms for the earlier clearance grid and 0.70 ms for the tighter lookup with cached bounds. All three produced the same sum of indices. Run `c++ -O3 -std=c++20 Tests/TerraceCost.cpp -o /tmp/zend-cost && /tmp/zend-cost` to repeat locally.

### Frame times

The RTX 5070 Ti ran Unreal 5.9 on Vulkan at 1920 × 1080, 100% render scale, uncapped with VSync off. Each view contributed 180 consecutive frames per build after warm-up. The earlier build was `14cf01e` with 225 varieties. The current build has 307. Lower values are faster.

| Standing view | Earlier mean, ms | Current mean, ms | Earlier p95, ms | Current p95, ms |
| --- | ---: | ---: | ---: | ---: |
| Entrance | 12.888 | 13.201 | 14.624 | 14.997 |
| Willow | 11.758 | 11.686 | 13.397 | 12.837 |
| Orchard Walk | 13.722 | 14.364 | 15.872 | 16.404 |
| Borders | 13.169 | 13.258 | 14.864 | 15.385 |

Mean frame time rose from 12.88 to 13.13 ms, about 1.9%. All four current views remained below 16.67 ms at the 95th percentile. This measures the combined effect of the new content and optimisations. It excludes startup shader hitches, travel through the rows and screenshot writing. The 24 fps film playback rate is independent of this test.
