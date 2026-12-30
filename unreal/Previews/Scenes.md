# Five garden scenes

## 30 December · Four-walk build

All five scenes passed again on the RTX 3060 in `Saved/verify-HXm9cDwo`. Vulkan rendered at 2560 × 1440, native scale with VSync off, uncapped, 600 frames per view after eight seconds of warm-up. These legacy seasonal cameras share the new shadow settings. The starter camera's dark-pixel pass is measured separately in the [starter report](Starter.md).

| View | Mean FPS | p95 interval |
| --- | ---: | ---: |
| Spring | 16.44 | 67.82 ms |
| Autumn rain | 12.91 | 88.85 ms |
| Winter bench | 20.66 | 78.85 ms |
| Summer pergola | 75.98 | 18.18 ms |
| Birdbath close-up | 18.22 | 86.55 ms |

The RTX 5070 Ti was running starter captures concurrently. These results include shared CPU and memory load. No scene achieved both 60 FPS and a p95 frame time of 16.67 ms or better. Unreal reported two Vulkan buffer warnings during shutdown.

## Earlier RTX 5070 Ti reference images

Unreal 5.9 rendered these views on the RTX 5070 Ti with driver 580.196.11 in `Saved/verify-dXBnTInN/`. This run uses native-resolution FXAA, solid plant forms and stronger gusts.

All five captures passed PNG integrity, distinctness and resolution checks. The engine verified planting, watering, growth, pruning, transplant preview, cancellation and undo, seasonal visibility and weather restoration. The engine exited normally with two Vulkan warnings about unfreed buffers at shutdown.

[Expanded plant and interface gallery](Collection/index.html) · [Starter tests](Starter.md) · [Earlier nine-object studies](Objects/index.html) · [Growth videos](Growth/index.html)

![Spring](UnrealSpring.jpg)
![Autumn rain](UnrealAutumnRain.jpg)
![Winter bench](WinterBench.jpg)
![Summer pergola](SummerPergola.jpg)
![Birdbath close-up](BirdbathClose.jpg)

### RTX 5070 Ti timing conditions

Native 2560 × 1440, 100% render scale, VSync off, uncapped Vulkan. Each view measures 600 whole-game frames after eight seconds of warm-up. The first part of the run overlapped other captures. Use these timings as a functional check only. They include CPU work and do not measure walking performance.

| View | Samples | Mean FPS | p95 interval |
| --- | ---: | ---: | ---: |
| Spring | 600 | 40.44 | 39.68 ms |
| AutumnRain | 600 | 41.63 | 26.85 ms |
| WinterBench | 600 | 64.23 | 17.31 ms |
| SummerPergola | 600 | 99.71 | 13.35 ms |
| BirdbathClose | 600 | 57.35 | 19.42 ms |

The garden-wide target of 60 FPS with p95 at or below 16.67 ms remains unmet. Only SummerPergola met both thresholds in this run.

The earlier nine-object gallery remains the `Saved/verify-lo5qTgiK` furniture review. The [starter report](Starter.md) covers all sixteen purchasable objects, 804 gameplay checks, seven reload checks and the new collection.

## Reproduce from the unreal directory

```bash
export MESA_VK_DEVICE_SELECT=10de:2c05
mkdir -p Saved
report=$(mktemp -d "$PWD/Saved/verify-XXXXXXXX")
./garden.sh capture "$report" -RenderOffScreen -ZendScenes \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0'
python3 Tests/check_captures.py "$report" --scenes
```

Adding `--performance` to the checker enforces the stricter frame-time goal.
