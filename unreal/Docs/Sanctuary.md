# In Season · From petal to peak

[Explore the comparison gallery](../Previews/Sanctuary/index.html) · [Watch two mornings of tulip growth](../Previews/Sanctuary/Tulip.mp4) · [Camera positions, detail rectangles and timings](../Previews/Sanctuary/measurements.json)

Open the gallery locally. Pick an image in **Garden walks** or **Flowers** and drag the divider. **Side by side** shows the entire frame. **1:1 detail** opens a pair of matching 720 × 405 crops where available. Both sides come from Unreal Engine 5.9. The comparison holds the camera, time-of-day setting and garden layout fixed. Plant wind is paused. The new lighting changes the appearance of the flowers as well as the landscape.

## A closer look

| Subject | What changed |
| --- | --- |
| [Dahlia](../Previews/Sanctuary/DahliaDetail.jpg) and [peony](../Previews/Sanctuary/PeonyDetail.jpg) | Rounded shoulders and a continuous rim soften the stacks of petals. The peony has a broader, more deeply cupped profile. |
| [Tulip](../Previews/Sanctuary/TulipDetail.jpg) and [crocus](../Previews/Sanctuary/CrocusDetail.jpg) | A stable direction across the widest part of the petal keeps the narrowing tip from folding back. |
| [Foxglove](../Previews/Sanctuary/FoxglovePair.jpg), lily of the valley and columbine | Periodic interpolation follows the curved tubes. Matching positions and normals close each ring. |
| [Bluebell](../Previews/Sanctuary/BluebellPair.jpg), lupine, campion, flannel flower and yarrow | The number of ribs and rows follows the flower size. A slight notch divides the end of a campion petal. |
| [Willow Water](../Previews/Sanctuary/AfterglowPair.jpg) | The sun sits higher at dusk, leaving detail in the paths. The lanterns stay warm against cool mist in the trees. |
| [Above the fence](../Previews/Sanctuary/CloudsPair.jpg) | Three mountain belts, exposed rock, summer snow, clumps of woodland and a slowly drifting sky. |

The catalogue still contains 125 varieties. The new pass covers 31 of them, including 15 additional species beyond the last flower pass. In total it reshapes 12,422 petal and tube sections across 65 flowering forms. Early forms without these surfaces keep their closed buds. The film uses the existing growth blend, with 181 distinct frames and 118 frames where two forms contribute.

Light transmission follows pigment, vein density and wax. The soil mounds use the loam material and sit within bed boundaries. Existing container, terrain and save data stay unchanged. Short turf, gravel and loam each have colour, normal and surface property maps. The taller grass fans use curved blades over the short turf. Some fine edges still show facets or aliasing at high magnification.

## Atmosphere and rendering cost

The lower slopes use 22,546 instances derived from Scots pine, Norway spruce and silver birch grown in ProcThreeTree. Each slope tree uses 24 triangles instead of 96. The terrain generator interpolates tree roots onto the actual ground triangles. A height limit, rock exposure and clustered density leave clearings and a broken tree line. Distant stands use cutout silhouettes. Individual trees can still repeat.

Unreal's Sky Atmosphere supplies the clear sky. The cloud generator integrates 32 layers into a 2048 × 2048 texture. The channels hold opacity, daylight response, sunset response and a thinner veil. The material projects this field from the view direction onto a sky shell. It moves with the garden clock and changes with rain and dusk. This keeps the expensive light integration outside the game. It also means the clouds lack volumetric parallax and do not cast moving shadows on the ground.

| Fixed view | Earlier mean, ms | New mean, ms | Earlier 95th, ms | New 95th, ms |
| --- | ---: | ---: | ---: | ---: |
| Entrance | 12.292 | 11.917 | 14.322 | 13.419 |
| Willow Water | 10.143 | 9.321 | 11.087 | 10.220 |
| Orchard walk | 12.515 | 11.967 | 13.544 | 12.712 |
| Borders | 11.087 | 10.869 | 12.502 | 12.316 |

Across 720 frames per build, mean frame time went from **11.51 to 11.02 ms**, down **4.3%**. Each view ran for 180 consecutive game ticks after a warm-up of at least three seconds. Shader activity resets the sample window. The comparison uses one run of each build on an RTX 5070 Ti under Linux Vulkan at 1920 × 1080, with 100% screen percentage, VSync off and no frame cap. The earlier run used commit `0d52cc2` with the additional camera harness. The measurements cover still views. They exclude movement, shader compilation, loading, intermediate growth and parallel test sessions.

The first experiment with native volumetric clouds averaged 12.30 ms across the four views. The final pass also shortens distant grass and small plant draw ranges, skips distant grass and fern shadows, limits the extra animated shadow range, changes directional shadow bias from −1.5 to −1 and traces Lumen reflections at half resolution. The main image stays at native resolution. Look for the trade-offs in subtle reflections, very fine shadow edges and plant transitions at a distance.

## Regeneration

The checked-in sources are ready to import. Follow the [base authoring steps](../README.md#blender-and-procthreetree) in a separate copy for a full rebuild. Use the pinned ProcThreeTree revision from the README, plus NumPy, SciPy and Pillow.

1. Run `corollas.py` after `petal_edges.py`. The corolla marker avoids repeated deformation. Restore the input mesh and its matching growth record together before adjusting a profile.
2. Use the [survey cache](Summits.md) for the current mountains. Run `alpine.py` after `highlands.py` and `ground_layers.py` to reuse the tree atlas. Follow it with `meadow.py` and `cloudbank.py`.
3. Rebuild the care profiles and run the checks before launching the editor. The launcher serialises asset writes and builds with Linux `flock`. Use different `GARDEN_TEST_PORT` values for simultaneous replays. Keep timing runs isolated.

To reproduce just this pass from the preceding assets, run the following with the new tools in `unreal/`.

```sh
python3 Authoring/Tools/corollas.py
python3 Authoring/Tools/alpine.py Saved/Survey
python3 Authoring/Tools/meadow.py
python3 Authoring/Tools/cloudbank.py
python3 Tools/starter_catalogue.py
./garden.sh check
./garden.sh sanctuary-test -RenderOffScreen
```

Use the two directories printed by the replay launcher for the comparison. The gallery generator checks the images and camera poses before writing JPEG copies, thumbnails and the local HTML page.

```sh
python3 Tests/check_botany.py --sanctuary "$before" "$after"
python3 Tools/botany_gallery.py --sanctuary "$before" "$after"
movie=$(mktemp -d "$PWD/Saved/verify-XXXXXXXX")
./garden.sh motion "$movie" -RenderOffScreen -ZendMotionPlant=13
ffmpeg -y -framerate 15 -i "$movie/Motion%04d.png" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart -an Previews/Sanctuary/Tulip.mp4
```

## Verification

The Linux Development editor build and asset imports passed on Unreal Engine 5.9. The source checks covered 830 meshes and all 375 growth forms. The standalone starter model also passed with sanitizers enabled.

| Unreal replay | Result |
| --- | --- |
| Starter garden and restart | 882 gameplay checks and 7 restart checks passed, with 307 screenshots |
| Seasons, growth and objects | All 5 scenes, 15 growth studies and 9 object views passed at 2560 × 1440 on the RTX 5070 Ti |
| Workshop and details | 297 checks and 68 images passed |
| Journal and interface | 32 images passed at 1280 × 720 |
| Grove and pond | 51 checks and 21 images passed |
| Flower and landscape comparisons | 27 portraits and 13 garden views matched, with 1,440 timed frames across the two builds |

The local gallery passed selection, divider and side-by-side tests at 1280 and 510 pixels wide. The clip passed the 181-frame motion test.

During concurrent testing, two editor sessions on the RTX 3060 logged Vulkan allocation warnings for memory type 5. One launch also logged an Unreal Concert timestamp initialisation error. Those runs are excluded from performance comparisons. The launcher now locks the build and import steps to avoid a race rotating UnrealBuildTool traces. It still permits concurrent rendering. Run one replay per card for normal use, and let running scripts finish before editing the launcher.

The isolated RTX 3060 orchard and pond replay passed all 51 checks and 21 images without the allocation warnings or Concert error. The RTX 5070 Ti seasonal replay also completed without either issue.
