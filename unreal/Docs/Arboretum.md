# Cedar Walk and Palm Walk

[Films and comparison gallery](../Previews/Arboretum/index.html) · [Plant register](HomePlants.md) · [Earlier terraces](Terraces.md)

Open **Tab → Seeds**, search for a plant, then choose **Details → Guide me to this bed**. The new rows run beyond the two old end fences. The 104 × 124 m garden keeps the locations and numbers of beds 1–225. Cedar Walk and Palm Walk add beds 226–307. Take either cross path and follow the aisle between the rows. On a fresh save each variety has three living examples at 40%, 72% and full maturity. There are 921 cultivated specimens and three wild plants.

The 307 playable varieties cover the original 302 entries. Two sunflowers use the same original care profile and four extra low ferns have their own profiles. The final 82 entries add 16 flowers, nine grasses, one shrub, 36 trees, three natives, five produce plants, eight cacti or succulents and four mushrooms. They reuse the original portraits and care rules. The Unreal journal includes all five groups of saved favourites. Older gardens retain their basket and cuts when the new beds are added.

## Plant construction

Each new variety has three separate growth meshes. The broadleaf tree generator reads the bough directions of existing ProcThreeTree models and builds a fresh trunk, forks, foliage and attached fruit. Separate surface generators form canes with nodes, segmented fronds, fan leaves, ruffled flowers, succulent stems, trumpet caps and coral branches. The foliage uses vertex pigments, vein detail and thinner leaf transmission. See the [trunk studies](../Previews/Trunks/index.html) for the later bark and root update. The original journal photographs remain the reference for identification. The meshes are garden interpretations, and closely related varieties can still resemble one another.

On the earlier 100 terraces the depth of the crown and the rise of the branches vary within a parent model. Fruit length varies down from the attachment. The shoot picker applies the same still-air arch when projecting a cut. The same parent topology and saved shoot indices are retained. Leaves crossing the clipping plane can still be sliced.

## At the roots

The 35 broadleaf, conifer, palm, banana, pawpaw and tree fern varieties in the new rows use a continuous trunk at each age. Kapok, Moreton Bay fig and red lauan have flared root ridges built into the trunk. The walking palm keeps separate arching prop roots. Look for the leaf scars on palm stems and the rougher bases of old fronds on tree ferns.

The generator in `Authoring/Tools/tree_bark.py` wraps five existing ProcThreeTree colour and normal pairs around the wood. The first UV channel distinguishes bark from fruit and leaf tissue. The second still records shoot identity and distance for pruning. Each tree remains one instanced mesh per stage. Branches overlap the trunk so that they can be removed individually. The tree bark maps are shared interpretations and the joins are visible up close. Earlier planted trees, bamboo and distant woodland keep their existing models.

After regenerating the plants as described below, run the following from the Unreal directory. Omit `-ZendBarkFilm` for just the nine stills. The gallery uses the same views from a previous run and the current film run.

```sh
./garden.sh tools-test -ZendTrunks -ZendBarkFilm -RenderOffScreen
./garden.sh tools-test -ZendGroveBeds -RenderOffScreen
python3 Tools/trunk_gallery.py BEFORE_RUN FILM_RUN GROVE_BEDS_RUN
```

### Verification of the trunk update

The 105 rebuilt stage meshes contain 3,968,116 source triangles, up from 3,384,996. Across the entire project the increase is 1.38%. Reducing the ring density of the palms and ferns saved 133,464 triangles compared with the first pass. These are source counts before culling and distant detail reduction.

The native checks include a partial cut, save, reload and undo for every shoot of each new tree variety on two specimens. Address, leak and undefined behaviour checks passed. Both shoot headers are byte-identical to the previous release. The catalogue retains all 307 IDs and care profiles. Only the measured heights and clearances changed. The art checks cover the bottom ring, wrap positions, normals, continuous bark coordinates, triangle membership and separation of bark and leaf UVs.

The Unreal tool replay passed 1,374 checks with 744 captures, including a cut on each of the 307 varieties. It used the first trunk pass, before the final changes to the walking palm and ring density. The final build passed all three ages in each of the last 82 beds. Its [nine comparisons](../Previews/Trunks/index.html) and [216 film frames](../Previews/Trunks/Roots.mp4) show the planted rows. The gallery and video were tested at 390 and 1280 pixels wide. The existing Vulkan bindless warnings and two buffer warnings at exit remain.

The RTX 5070 Ti rendered 180 timed frames per camera in Vulkan at 1920 × 1080, 100% scale, uncapped with VSync off. The previous run used the [Summits build](Summits.md). The four poses and fields of view match. Run `./garden.sh botany-test -RenderOffScreen` to repeat the current measurements.

| View | Previous mean, ms | Updated mean, ms | Updated p95, ms |
| --- | ---: | ---: | ---: |
| Entrance | 13.628 | 13.689 | 16.018 |
| Willow | 11.763 | 12.239 | 14.145 |
| Orchard Walk | 14.396 | 14.773 | 17.144 |
| Borders | 13.195 | 13.293 | 15.305 |

Mean frame time rose from 13.25 to 13.50 ms across the four views. Orchard Walk exceeded 16.67 ms at the 95th percentile. Each build had one timing run. The test excludes shader warm-up and screenshot writes and does not measure a walk through the new rows.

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
