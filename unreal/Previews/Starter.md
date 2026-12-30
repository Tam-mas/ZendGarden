# The four home walks

[Compare the HUD layouts and search 125 bed close-ups](Collection/index.html) · [Plant register](../Docs/HomePlants.md) · [Core gameplay](Starter/index.html) · [Scope and save migration](../Docs/StarterArea.md)

![Field journal over the home garden](Collection/Layout0.jpg)

The starter area covers 104 × 88 metres. The four Godot home plots are connected, open walks around the original centre. New gardens have 125 labelled beds with three living specimens apiece, plus three wild plants and three empty practice beds. The initial stages are 40%, 72% and 100%. They change with care and harvesting.

Open **Tab → Seeds → Details → Guide me to this bed** to find a specimen. Under **Tab → Settings → HUD**, Field journal keeps the tray and idle reminder, Compact removes the reminder and Focus reduces the tray to the active tool and morning control. The HUD choice and dark speckle switch last for this session. Seed favourites are saved.

![Mushroom portraits in Fern Hollow](Collection/FungiJournal.jpg)

[See the lily pond](Collection/WillowWater.jpg) · [Inspect the six tool models](Collection/WorkTable.jpg) · [Watch a gust](Collection/PassingWind.mp4) · [Full site](Collection/HomeAerial.jpg)

## Orchard and pond revision

The [comparison gallery](Grove/index.html) includes player-height views, the lantern at dusk and all thirteen tree beds. These pictures and the updated tree, pond and aerial pictures in the collection are from the newer 1080p test. The earlier 900p gameplay and timing results below cover the preceding build.

Unreal 5.9 passed 51 focused checks and 21 screenshot checks per GPU on the RTX 5070 Ti at 1920 × 1080 (`Saved/verify-7pscKGug`) and the RTX 3060 at 1600 × 900 (`Saved/verify-lXAyi3WO`). These runs verify the 39 tree forms, pond component transforms, rotation and cancellation. The two Vulkan shutdown buffer warnings remain. Higher-detail trees and the new pond bring the source collection to 579 meshes and 22,782,763 unique triangles. These overlapping capture runs establish rendering and placement behaviour. Frame-time performance needs a separate test.

## Black speckles during camera movement

The starter camera now checks all eight neighbours of a dark sample before softening it, after tone mapping and before drawing the interface. This spatial pass keeps the HUD and portraits clear and uses no previous frames. The project also disables stochastic soft shadow sampling and short-range Lumen occlusion. Native FXAA remains enabled and motion blur stays off. The settings switch only toggles the camera filter.

Two 12-frame pans at each resolution revisited the same camera positions with the previous settings and then the new settings. The counter checks the native PNGs before resizing, looking for pixels below 95/255 luminance and at least 24/255 darker than all four direct neighbours.

| Native resolution | Previous settings | New settings | Reduction |
| --- | ---: | ---: | ---: |
| 1280 × 720 | 2,363 | 1,048 | 55.65% |
| 1600 × 900 | 3,271 | 1,540 | 52.92% |

[Per-frame counts at 900p](Collection/sweep.json). This metric also counts legitimate small details and misses larger patches of noise. The comparison measures the combined changes. Harder shadow edges and occasional fine foliage shimmer remain. Try panning across a shaded bed on the desktop with the filter both on and off.

## Checks on 30 December 2026

- Unreal 5.9.0 compiled the Linux editor target. The strict standalone tests and address and undefined behaviour sanitizer runs passed. Art checks cover 574 meshes, 13,117,781 unique triangles, 375 botanical forms, 148 interface assets and the equipment atlas.
- The Vulkan starter run on the RTX 5070 Ti in `Saved/verify-SNB08YIt` passed **804 gameplay and input checks** with **306 screenshots** at 1600 × 900. The run checks movement, jumps, gardening tools, all 125 beds, stages, placement, sixteen shop items, undo, the journal and save protection. A fresh process passed seven reload checks and captured the resumed garden. Both processes use a disposable save.
- The 720p journal run in `Saved/verify-KPbmlxLi` captured six pages, a tool table, the pond and the two camera pans. The 900p gallery uses actual game frames resized to 1280 × 720. The 129 wind frames sample the animation at 16 FPS independently of game performance.
- All [five seasonal views](Scenes.md) passed capture and gameplay checks at 1440p on the RTX 3060. Concurrent work affected timings. The 60 FPS goal remains unmet. Unreal reported Vulkan buffer warnings at shutdown.
- Save tests cover previous 25-slot and 45-slot baskets, one-time expansion, recent seeds and favourites. An in-memory upgrade also preserved an existing 78-plant garden and added 315 specimens exactly once. The isolated Godot 4.7.2 notice test passed for release 84.

The tool tables display equipment. The gardening actions use keys 1–9. The new placeable equipment has no automatic production or irrigation. Some plant models use related recipes. Human mouse feel, narrow windows, audio and longer sessions need desktop playtesting.

## Reproduce

From the unreal directory with Pillow, NumPy and ffmpeg installed, run

```bash
export MESA_VK_DEVICE_SELECT=10de:2c05
./garden.sh check
./garden.sh journal-test -RenderOffScreen \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 60'
./garden.sh starter-test -RenderOffScreen \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 60'
```

Run `python3 Tools/starter_gallery.py Saved/verify-XXXXXXXX`, `python3 Tools/collection_gallery.py Saved/verify-XXXXXXXX` and `python3 Tools/sweep_report.py Saved/verify-XXXXXXXX` on the completed starter directory.

For visible play on this dual-GPU desktop, use `env -u MESA_VK_DEVICE_SELECT ./garden.sh play`. The desktop window uses the RTX 3060. Forcing the offscreen RTX 5070 Ti can prevent surface presentation. The Unreal starter uses `Saved/SaveGames/Starter.plot`. The earlier Unreal and Godot gardens remain separate.
