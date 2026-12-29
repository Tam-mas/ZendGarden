# Unreal scene checks · 29 December 2026

Built and imported with Unreal Engine 5.9.0 on Linux. Vulkan selected the NVIDIA GeForce RTX 5070 Ti (16 GB, driver 580.196.11). The scene uses the existing ProcThreeTree botanical meshes with per-instance leaf variation and texture-driven roughness.

All five captures passed the image and runtime gameplay checks. Each PNG is 2560 × 1440. The checked-in JPEGs are 1280 × 720 reductions, without colour grading or retouching. Full-resolution captures and engine logs remain locally in `unreal/Saved/verify-GAqrbl9e/`.

## Timing

Each sample contains 600 consecutive frames after eight seconds of warm-up. Render scale was 100%, VSync was off, and the frame rate was uncapped. Rendering ran offscreen, with the project's Lumen configuration. These are whole-frame timings, not isolated GPU timings or path-traced renders.

| Scene | Mean FPS | p95 frame interval |
| --- | ---: | ---: |
| Spring | 47.85 | 21.97 ms |
| AutumnRain | 41.16 | 25.51 ms |
| WinterBench | 61.23 | 17.20 ms |
| SummerPergola | 97.47 | 13.38 ms |
| BirdbathClose | 54.60 | 19.23 ms |

The 60 FPS / p95 16.67 ms performance target is not met across all scenes. Functional verification passing does not imply performance acceptance. Winter's average exceeds 60 FPS, but its p95 still misses the target.

## Gameplay and asset checks

- Plant, water, advance growth and prune a maple fork; check the resulting rendered instances and rain.
- Preview moving a watered plant and its wet patch without changing saved plot state; cancel and check both transforms restore.
- Settle a transplant, undo it and compare the full plot state. Standalone tests also cover occupied soil, invalid indices, non-finite positions, unchanged moves and growth/water preservation.
- Check bare deciduous trees and resting established flower borders in winter; restore foliage and clear weather in summer. Player-grown plants remain visible and editable in winter.
- Validate all five distinct screenshots at matching resolution.
- Pass standalone simulation, engine discovery, source mesh and imported asset checks. The earlier full verification run also completed the Blender GPU study.

The sequence uses a disposable plot and does not load or write the player's saved garden. Automated checks do not replace a human keyboard/mouse and audio playtest.

## Views

![Spring](UnrealSpring.jpg)
![Autumn rain](UnrealAutumnRain.jpg)
![Winter bench](WinterBench.jpg)
![Summer pergola](SummerPergola.jpg)
![Birdbath close-up](BirdbathClose.jpg)
