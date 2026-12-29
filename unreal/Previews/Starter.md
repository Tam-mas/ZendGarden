# The expanded playable starter garden

Verified on 30 December 2026 using Unreal Engine 5.9.0, Vulkan and the RTX 5070 Ti (driver 580.196.11). The playable area is now 40 × 32 metres, with twenty additional species from the original catalogue and three living specimens of each, initially at 40%, 72% and 100% maturity. The total seed library is 45 types.

[Open the collection and interface gallery](Collection/index.html) · [Core gameplay views](Starter/index.html) · [Scope and original-game mapping](../Docs/StarterArea.md)

![Four of the twenty new plant beds](Collection/Specimens.jpg)
![Original-style photo interface](Collection/Interface0.jpg)

## Completed checks

- Unreal 5.9 C++ editor target compiled successfully. Source validation covers 217 meshes, 6,343,856 unique triangles, 135 plant stage forms, nine object assemblies, 58 interface textures and the new scenery. Incremental import was verified to rebuild zero unchanged assets on a subsequent pass.
- Strict standalone model and save-codec tests passed, including all twenty additional species, expanded collision/planting bounds, original tree exclusions, version-one migration, version-two round trips, collection installation exactly once, favourite/recent preferences and intermittent wind. ASan and UBSan passed.
- `Saved/verify-WvwIIqKH` passed **141 actual-engine gameplay/input assertions**, with **100 captures**. Coverage includes the existing movement, sprint, double jump, landing, tools, harvesting, pruning, placement, containers, terrain, undo and protected saves; all twenty new beds, their floor collision and three specimens; companion shrub stems; and interface filtering, favourites and seed selection.
- A fresh Unreal process passed **7 reload assertions** and produced a further resume screenshot. Tests use disposable saves, separate from the player's garden.
- Captures use 1600 × 900, 100% render scale, VSync off and a 60 FPS cap. The collection gallery contains twenty bed views, two broader views, five interface views and a silent wind video assembled from 65 actual engine frames sampled at 8 FPS. These frames illustrate passing wind; they are not a real-time FPS benchmark. JPEGs are resized without retouching.
- After the gameplay run, the only runtime change was distant-tree shadow caching and a 25-metre cutoff for their vertex wind. The final five-scene render/gameplay regression passed with that change in `Saved/verify-dQGg2QpG`; see [the timing report](Scenes.md).
- The original Godot update/dismissal test passed for release 82 in an isolated temporary project without opening the user's Godot garden.
- Blender 5.2.2 rendered the revised scenery and model-based fern portraits with OptiX on both the RTX 5070 Ti and RTX 3060. [The Blender reference](Collection/BlenderBirdbath.jpg) uses separate lighting and is not an Unreal screenshot.

The original interface's supported desktop structure is restored, with wood/parchment artwork, plant photographs, seeds, shop, orders, guide and settings. Advanced Godot filters, touch layouts, atlas and unported shop systems remain outside this starter port. Human mouse feel, moving-camera temporal blending, audio and longer progression sessions still need playtesting. The garden-wide 60 FPS target remains unmet.

## Reproduce

From `unreal/`:

```bash
export MESA_VK_DEVICE_SELECT=10de:2c05
./garden.sh check
./garden.sh starter-test -RenderOffScreen \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 60'
```

The launcher automatically finds the registered UE_5.9 installation; `UE_ROOT` can override it. Build galleries with `python3 Tools/starter_gallery.py Saved/verify-XXXXXXXX` and `python3 Tools/collection_gallery.py Saved/verify-XXXXXXXX` after both test processes pass. Use `env -u MESA_VK_DEVICE_SELECT ./garden.sh play` for your visible garden, then **Tab** for the photo interface. On this dual-GPU desktop the visible window uses the RTX 3060; the RTX 5070 Ti renders offscreen but fails surface presentation when forced for the window. The post-commit build and normal desktop launch succeeded, and the player's existing starter progress was preserved when adding the sixty specimens. Saves live in `Saved/SaveGames/Starter.plot`. Existing Godot saves and the earlier `InSeason.plot` remain separate. Version-one starter saves retain their progress and receive the sixty specimens once, provided sixty plant slots are available.
