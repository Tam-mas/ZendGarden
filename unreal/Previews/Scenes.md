# Five garden scenes and nine object studies

These are actual Unreal 5.9 game-camera captures on the RTX 5070 Ti, after the final timber grain, vessel texture and lantern lighting refinements. The latest combined object-study run is `Saved/verify-lo5qTgiK/`. A subsequent five-scene regression for the playable starter passed in `Saved/verify-i778cax8/`; see the [starter report](Starter.md) for its updated timings.

All fourteen captures passed PNG integrity, distinctness, resolution and runtime assertions. The five garden views exercise planting, watering, morning growth, maple pruning, transplant preview/cancellation/undo, seasonal border visibility, rain and weather restoration. Nine additional views load and assemble the reviewed furniture and garden objects. The separate 89-view run also validates all 75 plant stages; see [the growth studies](Plants.md).

[Open the nine-object gallery](Objects/index.html) · [Plant collection](Plants/index.html) · [Growth videos](Growth/index.html)

![Spring](UnrealSpring.jpg)
![Autumn rain](UnrealAutumnRain.jpg)
![Winter bench](WinterBench.jpg)
![Summer pergola](SummerPergola.jpg)
![Birdbath close-up](BirdbathClose.jpg)

## Timing conditions

Native 2560 × 1440, 100% render scale, VSync off, uncapped, Vulkan, NVIDIA driver 580.196.11. The five garden views use 600 consecutive frames after eight seconds of warm-up. The nine object studies use 60 frames after 1.5 seconds for functional/art review; those shorter timings are not performance acceptance. These are whole-frame measurements, including CPU work.

| View | Samples | Mean FPS | p95 interval |
| --- | ---: | ---: | ---: |
| Spring | 600 | 46.92 | 22.71 ms |
| AutumnRain | 600 | 39.92 | 26.35 ms |
| WinterBench | 600 | 59.32 | 18.03 ms |
| SummerPergola | 600 | 93.94 | 13.87 ms |
| BirdbathClose | 600 | 52.49 | 20.40 ms |
| BirdbathDetail | 60 | 86.50 | 13.70 ms |
| ChairDetail | 60 | 83.72 | 13.07 ms |
| BenchDetail | 60 | 83.85 | 13.54 ms |
| PottingDetail | 60 | 81.03 | 14.29 ms |
| PlanterDetail | 60 | 97.61 | 11.88 ms |
| TroughDetail | 60 | 82.67 | 13.56 ms |
| RaisedBedDetail | 60 | 89.32 | 13.73 ms |
| PaversDetail | 60 | 78.95 | 13.64 ms |
| LanternDetail | 60 | 94.27 | 12.34 ms |

The garden-wide 60 FPS / p95 16.67 ms goal remains unmet. Winter also misses its average and p95 goals. Human keyboard/mouse feel, moving-camera foliage transitions, audio and longer sessions remain desktop playtest items.

The same verification run rebuilt/imported the source assets and rendered the garden in Blender 5.2.2 with OptiX on both the RTX 5070 Ti (16 GB) and RTX 3060 (12 GB). That Blender render is `Saved/verify-lo5qTgiK/Birdbath.png`; it uses separate lighting and is not an Unreal screenshot.

Reproduce with the engine/GPU environment in the [README](../README.md), then `./garden.sh verify -RenderOffScreen -ZendObjects '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0'`. Use `python3 Tools/object_gallery.py Saved/verify-XXXXXXXX --objects-only` to rebuild the object gallery.
