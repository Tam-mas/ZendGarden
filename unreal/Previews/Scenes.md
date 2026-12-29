# Five garden scenes

Actual Unreal 5.9 captures on the RTX 5070 Ti, driver 580.196.11, following the woodland ground, fuller ProcThreeTree forest, irregular mountain ridges and occasional wind improvements. The final run is `Saved/verify-dQGg2QpG/`.

All five captures passed PNG integrity, distinctness, resolution and gameplay assertions: planting, watering, growth, pruning, transplant preview/cancellation/undo, seasonal visibility and weather restoration. The installed engine also logged a Concert `FConcertSessionChallengeData::CreationTimeInTicks` initialization error at startup and Vulkan unfreed-buffer warnings during normal shutdown. There were no project script, gameplay or shader errors, and the engine completed the five assertions and exited normally. These engine diagnostics remain unresolved; this is not a claim of an entirely clean engine log.

[Expanded plant and interface gallery](Collection/index.html) · [Starter tests](Starter.md) · [Earlier nine-object studies](Objects/index.html) · [Earlier growth videos](Growth/index.html)

![Spring](UnrealSpring.jpg)
![Autumn rain](UnrealAutumnRain.jpg)
![Winter bench](WinterBench.jpg)
![Summer pergola](SummerPergola.jpg)
![Birdbath close-up](BirdbathClose.jpg)

## Timing conditions

Native 2560 × 1440, 100% render scale, VSync off, uncapped Vulkan, with no second garden game running. Each view measures 600 consecutive whole-game frames after eight seconds of warm-up. These fixed-view measurements include CPU work and do not represent a moving-player benchmark.

| View | Samples | Mean FPS | p95 interval |
| --- | ---: | ---: | ---: |
| Spring | 600 | 42.03 | 26.39 ms |
| AutumnRain | 600 | 37.07 | 29.28 ms |
| WinterBench | 600 | 52.87 | 21.15 ms |
| SummerPergola | 600 | 89.01 | 15.51 ms |
| BirdbathClose | 600 | 48.28 | 22.25 ms |

The garden-wide 60 FPS / p95 16.67 ms goal remains unmet. Dense trees added meaningful cost. Caching their shadows without per-frame vertex-wind invalidation and disabling their vertex wind beyond 25 metres improved the unshared autumn-rain view from 23.24 to 37.07 FPS. Nearby gardening plants retain animated wind and dynamic shadows.

The earlier nine-object gallery remains the `Saved/verify-lo5qTgiK` furniture review; it was not regenerated in this five-scene run. The starter run separately exercises all six purchasable objects. See [the starter report](Starter.md) for 141 gameplay checks, seven reload checks and the new collection.

Reproduce from `unreal/`:

```bash
export MESA_VK_DEVICE_SELECT=10de:2c05
./garden.sh capture Saved/my-scene-review -RenderOffScreen -ZendScenes \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0'
python3 Tests/check_captures.py Saved/my-scene-review --scenes
```

Add `--performance` to the checker to enforce the stricter frame-time acceptance gate; that gate is currently expected to fail.
