# The playable starter garden

Verified on 30 December 2026 with Unreal Engine 5.9.0 and the NVIDIA GeForce RTX 5070 Ti, driver 580.196.11. The starter uses the existing ProcThreeTree botanical library and the original Godot care rules, with the deliberate scope adaptations described in [StarterArea.md](../Docs/StarterArea.md).

[Open the nine-view gameplay gallery](Starter/index.html)

![Mature cosmos in the sunny starter bed](Starter/Mature.jpg)
![Shop and tool upgrades](Starter/Shop.jpg)

## Completed checks

- Unreal C++ editor target built successfully. All 130 source meshes and imported assets passed validation, including 75 plant forms, nine object assemblies and four lawns clipped around the playable work areas.
- Strict standalone C++ tests passed for the old garden and the new starter: growth, water, stress, seasons/habitats, layered planting, harvesting/regrowth, pruning/recovery, wild gathering, orders, reserved basket sales, upgrades, purchases/refunds, cancellation, containers, terrain, held-stroke undo, save round-trips and malformed input. AddressSanitizer and UndefinedBehaviorSanitizer also passed, including save-parser mutation checks.
- 83 actual-engine gameplay/input assertions passed in `Saved/verify-E6y2XMzp`. These exercise capsule movement, sprint, double jump, landing, ramp/steps, bath/chair collision, tools, all six shop objects, planted-pot movement/packing/replanting, terrain collision, backup protection/recovery, seated eye height, reduced motion, keyboard controls, held mouse gardening, world traces and HUD seed selection.
- A second Unreal process passed 7 restart assertions: economy, order progress, all plants, chair, terrain/path, saved player position and reconstructed collision. It produced `StarterResume.png` and `starter-resume.json` in the same run directory.
- Eight starter screenshots and one restart screenshot passed PNG checks at 1600 × 900, 100% render scale, VSync off, with a 60 FPS cap. Gallery JPEGs are resized to 1280 × 720 without retouching. The first three views share a camera. The middle frame shows the first morning's visual transition; the mature view follows several days of care.
- The original five-scene GPU regression passed in `Saved/verify-i778cax8`: spring, autumn rain, winter bench, summer pergola and birdbath close-up. Runtime checks cover planting, growth, maple pruning, transplantation, cancellation, undo and seasonal/weather restoration.
- The existing Godot player-update/dismissal test passed in an isolated temporary project containing the unchanged test and its UI dependencies. It verified release 81 without opening a player garden.

The shell wrapper received signal 15 during the final restart's startup; the Unreal process continued, completed all seven checks and exited normally. Both final result files and all nine screenshots were subsequently checked explicitly. Earlier iterations caught and corrected the ramp entrance, a test placement too close to the player, grass inside work areas and seated camera height.

## Native 1440p regression timing

Vulkan, native 2560 × 1440, 100% render scale, VSync off, uncapped. Each scene measures 600 consecutive whole-game frames after eight seconds of warm-up. These are fixed-view timings, not a moving-player benchmark.

| View | Samples | Mean FPS | p95 interval |
| --- | ---: | ---: | ---: |
| Spring | 600 | 47.03 | 22.76 ms |
| AutumnRain | 600 | 39.95 | 26.36 ms |
| WinterBench | 600 | 59.37 | 18.01 ms |
| SummerPergola | 600 | 94.61 | 13.91 ms |
| BirdbathClose | 600 | 52.58 | 20.28 ms |

The garden-wide 60 FPS / p95 16.67 ms target remains unmet. Human mouse feel, audio, moving-camera temporal blending and longer progression sessions still need playtesting before expanding the world. Furniture collision is deliberately conservative; terrain is a bounded stepped practice patch; four new low ferns use explicit care defaults. This is a playable foundation, not a complete port of every Godot system.

## Reproduce

From `unreal/`, select the installed engine and render GPU, then run:

```bash
export UE_ROOT=/media/biggie/500/ZendGarden/Engines/UE_5.9
export MESA_VK_DEVICE_SELECT=10de:2c05
./garden.sh check
./garden.sh starter-test -RenderOffScreen \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 60'
```

The launcher creates a fresh disposable report directory. Run `python3 Tools/starter_gallery.py Saved/verify-XXXXXXXX` after both sessions pass. To play your own garden, use `./garden.sh play`; Tab opens the seeds, shop, basket and guide. Your garden saves to `Saved/SaveGames/Starter.plot`. Existing Godot saves and the earlier `InSeason.plot` are kept separate.
