# Continuous growth and expanded garden verification

Completed on 29 December 2026 on `codex/unreal-birdbath-garden`.

## Installations and build

- Unreal Engine **5.9.0**: `/media/biggie/500/ZendGarden/Engines/UE_5.9`. Editor C++ compilation succeeded, including the final object-study lighting change.
- Blender **5.2.2**: `/home/biggie/Downloads/blender-5.2.2-linux-x64/blender`. Authoring used separate background processes; the interactive Blender scene and preferences were preserved.
- NVIDIA **RTX 5070 Ti, 16 GB** and **RTX 3060, 12 GB**, driver **580.196.11**. Blender OptiX used both cards. Unreal Vulkan captures used the RTX 5070 Ti.
- Source and imported-asset checks passed: **126 source meshes**, **2,747,114 unique triangles**, **4,338 established placements**, four maple forks, **25 species / 75 growth forms**, and nine valid object assemblies.
- Standalone C++ tests and four engine-selection tests passed. Growth tests cover monotonic animation, retargeting, exact endpoints, unchanged model/save data during animation, undo, all species round-trips, legacy plot loading and the distinction between the sixth seed and the watering tool.

## Rendered scene runs

| Local report under `unreal/Saved/` | Coverage | Result |
| --- | --- | --- |
| `verify-knzYg06k` | Five garden scenes, 75 plant stages, nine object assemblies | All **89 views** passed |
| `verify-vDUieuva` | Five garden scenes and nine objects after longitudinal timber mapping | All **14 views** passed |
| `verify-lo5qTgiK` | Final five garden scenes and nine objects after cylindrical stone/clay mapping and lantern study lighting | All **14 views** passed |

The final gallery and five garden previews use the last report. The plant portraits and growth clips predate the final vessel texture change; their plant meshes and growth materials are unchanged. The corrected vessel meshes were refreshed against the already imported materials after verifying that only `Bath.zmesh` and `TerracottaPot.zmesh` differed in the full import-input manifest. Subsequent source, imported-asset and rendered checks passed. The normal full importer reproduces the same assets.

Each scene checker verifies PNG integrity, common resolution, distinct images and engine gameplay assertions. The catalogue run also checks actual planted/watered mornings, the expected growth mesh, morning undo and restoration from mature preview without plot changes. Object studies check each assembly's ID and number of parts. Engine logs contain no gameplay, Python or material-compilation errors in these final capture runs.

The five broad views use **600 measured frames after eight seconds of warm-up**, at native **2560 × 1440**, 100% render scale, VSync off and no cap. Detail views use **60 frames after 1.5 seconds** for functional/art review. Final broad averages range from **39.92 to 93.94 FPS**. The garden-wide **60 FPS / p95 16.67 ms target remains unmet**. See [all final scene timings](Scenes.md).

## Actual growth recordings

| Plant | Local report | Verified samples |
| --- | --- | ---: |
| Painted fern | `verify-mZ9c6udS` | 181 |
| Purple coneflower | `verify-HiIm6JyR` | 181 |
| Oxeye daisy | `verify-CFxWeQP8` | 181 |
| Strawberry | `verify-goAElh6T` | 181 |
| Tomato | `verify-Cdh4pYJs` | 181 |

All **905 engine frames** passed integrity, 1280 × 720 resolution and within-sequence distinctness checks. Each recording follows the shared runtime growth transition from 28% to 64% to 100%, with two six-second mornings, a fixed camera, continuous normalized weights and 70 samples containing blended forms. Videos contain only silent H.264 video at 15 fps; no frames were generated or interpolated between captures. GIFs are smaller 10 fps previews. Comparison sheets label six actual intermediate moments.

[Watch the five sequences](Growth/index.html) · [Browse all 75 stage portraits](Plants/index.html) · [Inspect the nine objects](Objects/index.html)

## Remaining acceptance work

Human keyboard/mouse feel, moving-camera dithering/ghosting, audio and longer play sessions remain unverified. The growth implementation eases scale and blends different mesh forms; it is not a biological or vertex-correspondence simulation. Some blossoms remain visibly procedural and need further shape refinement for a fully photorealistic finish.

The original Godot movement, harvesting, pruning recovery, economy, shop placement, terrain tools and complete save state are not yet ported. The new object studies are visual assets, not a working shop. The [starter-area plan](../Docs/StarterArea.md) maps those source behaviours and acceptance checks. Validate that small playable loop before expanding the world.
