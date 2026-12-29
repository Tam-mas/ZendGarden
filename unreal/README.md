# Zend Garden · In Season

A first-person prototype in a 20 × 20 metre lakeside garden, built and tested with Unreal Engine 5.9. Try planting a strip of lavender, then sit down and see how much of the maple you would like to keep.

![Spring in Unreal Engine](Previews/UnrealSpring.jpg)
![Autumn rain in Unreal Engine](Previews/UnrealAutumnRain.jpg)

These are actual Unreal 5.9 game-camera captures on the RTX 5070 Ti, reduced from 2560 × 1440 for this page. The five-scene run also covers the [winter bench](Previews/WinterBench.jpg), [summer pergola](Previews/SummerPergola.jpg) and [birdbath close-up](Previews/BirdbathClose.jpg). See the [scene test report](Previews/Scenes.md) for settings, gameplay checks and measured performance. Interactive controls, audio and longer play sessions still need a desktop playtest.

The [plant growth gallery](Previews/Plants/index.html) and [growth study notes](Previews/Plants.md) compare all twenty-five plantable species over three watered mornings. See the [continuous-growth videos](Previews/Growth/index.html), [nine object studies](Previews/Objects/index.html), and the [starter-area mechanics plan](Docs/StarterArea.md).

The earlier [spring](Previews/Spring.jpg) and [autumn](Previews/Autumn.jpg) source studies are Blender Cycles renders with separate lighting and a depth haze pass. Blender 5.2.2 rendered those studies using OptiX on the RTX 5070 Ti and RTX 3060.

## First launch on Linux

Use a checkout of this branch including the root assets directory. Close any editor session on this project before importing. You need a working Unreal Engine Linux C++ build environment, Vulkan, Python 3 and a C++20 compiler. The project is associated with 5.7 and has also been built and tested with 5.9 using an explicit override. The launcher checks Unreal’s Linux installation registry, common home, /opt and /usr/local locations, and UnrealEditor on PATH. It selects the highest installed patch matching the project's major and minor version. To select another installation, set UE_ROOT to its absolute folder containing Engine. Set BLENDER to the Blender executable if needed. Unreal 5.9 can be selected explicitly with `UE_ROOT=/path/to/UE_5.9`; this does not change the project association.

```bash
cd unreal
./garden.sh check
./garden.sh play
```

The play command builds ZendGardenEditor, imports the checked-in meshes, textures and existing garden ambience on the first run, and starts a windowed game. Allow time for shaders to compile. Use `./garden.sh editor` to open the project and press Play. The Entry map starts empty because the pawn builds the garden at runtime. Generated assets in Content/InSeason are replaceable. Put manual edits elsewhere. Use `./garden.sh import` to force a rebuild or `./garden.sh smoke` for a short desktop launch check with saving disabled. Inspect Saved/Logs for compiler or import problems and Saved/garden-smoke.log for startup.

## Verify on a GPU desktop

From the unreal directory, run `./garden.sh verify` in a graphical session. The command runs the standalone tests and requests a 1920 × 1080 Blender render with GPU processing required. The Unreal build still runs if Cycles fails. The launcher asks Unreal for a 2560 × 1440 Vulkan window, starts a temporary garden without reading or writing your saved plot, then closes automatically. Pass `-RenderOffScreen` to `verify` for a GPU that cannot present to the desktop; select a Vulkan device using your system’s normal adapter settings.

Each run gets its own local `Saved/verify-*` directory. Check the Blender device list in blender.log and the Vulkan adapter in engine.log. Birdbath.png is the Blender render. Spring.png and AutumnRain.png come from the game camera, with the HUD hidden. The second view follows a planting, watering, morning advance, maple cut and a switch to autumn rain at dusk. The checker reports the actual image dimensions, which can be smaller than requested on a small display.

The five-scene and original twenty-view timing lines measure 600 consecutive game frames after an eight-second warm-up at each fixed viewpoint. Render scale, VSync and frame cap are logged alongside the timings. They report average frames per second and the 95th percentile frame interval. They include any frame cap, CPU stalls and shader compilation. Use them for an initial comparison only. These are local logs and images, with no automatic upload.

Add `-ZendScenes` to `verify` or `capture` to include three more views: a winter view from the bench with bare trees and resting flower borders, a summer view beneath the pergola, and a close birdbath study. The expanded sequence also checks transplant undo, preview cancellation without changing the plot, seasonal border visibility and the return to clear weather. All scenes use a disposable plot.

On the tested dual-GPU Linux desktop, the RTX 5070 Ti can render offscreen while the RTX 3060 presents the desktop window. For the five-scene run:

```bash
UE_ROOT=/media/biggie/500/ZendGarden/Engines/UE_5.9 \
BLENDER=/home/biggie/Downloads/blender-5.2.2-linux-x64/blender \
MESA_VK_DEVICE_SELECT=10de:2c05 \
./garden.sh verify -RenderOffScreen -ZendScenes \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0'
```

Add `-ZendPlants` to run **20 views**: the five garden scenes above, followed by young, developing and mature close-ups of daisy, cosmos, forest grass, painted fern and lavender. Each plant is actually planted, watered and advanced through mornings; the sequence checks stage meshes, morning undo and restoration from mature preview. Macro cameras refocus for each stage, so the gallery labels growth and physical height instead of implying a fixed camera scale. This is the game's accelerated growth clock, not a botanical day-by-day simulation.

```bash
UE_ROOT=/media/biggie/500/ZendGarden/Engines/UE_5.9 \
BLENDER=/home/biggie/Downloads/blender-5.2.2-linux-x64/blender \
MESA_VK_DEVICE_SELECT=10de:2c05 \
./garden.sh verify -RenderOffScreen -ZendPlants \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0'
```

For all **89 views**, pass `-ZendCatalogue -ZendObjects`: five garden scenes, 75 plant stages and nine object assemblies. The five garden views retain the 600-frame/eight-second timing window; the 84 detail views use 60 frames after a 1.5-second warm-up for functional/art review, not performance acceptance. Use `python3 Tools/plant_gallery.py Saved/verify-XXXXXXXX --catalogue --objects` and `python3 Tools/object_gallery.py Saved/verify-XXXXXXXX` to publish the expanded galleries. For a furniture-only rerun, pass `-ZendObjects` to `verify` or `capture` (five garden scenes plus nine objects), then use `python3 Tools/object_gallery.py Saved/verify-XXXXXXXX --objects-only`.

For a fixed-camera growth recording, create an empty `Saved/verify-XXXXXXXX` report directory with `mktemp -d Saved/verify-XXXXXXXX`, then run `./garden.sh motion "$PWD/Saved/verify-XXXXXXXX" -RenderOffScreen -ZendMotionPlant=5` with the same engine/GPU environment. Plant indices follow `Content/Garden/plants.json`. The recorder uses the gameplay animation to write 181 real 1280 × 720 frames at 15 growth samples per second. Run `python3 Tools/motion_gallery.py Saved/verify-XXXXXXXX` to verify and encode the silent MP4, GIF and intermediate-frame sheet (requires Pillow and ffmpeg). No image interpolation is used. This recorder samples a stationary camera; it does not replace interactive temporal-artifact testing.

After a successful twenty-view run, build the labelled JPEG sheets and local interactive gallery with `python3 Tools/plant_gallery.py Saved/verify-XXXXXXXX` (requires Pillow). The full-resolution PNGs remain in that report directory; the gallery does not retouch them.

## A first visit

| Control | Action |
| --- | --- |
| WASD and mouse | Walk and look. The clear bed is just before the bath. |
| Hold left Ctrl | Kneel for a closer look and move slowly between plants. Release to stand. |
| 1–5, hold left mouse | Sweep in daisies, cosmos, forest grass, ferns or lavender. Quick sweeps fill the spaces between frames; one undo removes a stroke. |
| [ / ] | Browse all 25 plants: flowers, ferns, grasses and crops. This selects the planting tool. |
| Hold right mouse with seeds | See your plants grown to full size. Release to return to today. |
| 6, hold left mouse | Water a patch. Aim near your plant to see its growth stage, water state and next-morning growth. Watered plants grow faster. |
| 7, click | Lift one of your own plants. The established border stays in place. |
| 8, aim at a maple marker | Hold right mouse to preview removing the bough. Release, then left click to cut. The wren chooses a surviving perch or the pergola. Approach the birdbath and it retreats to the pergola; step back or sit down to let it return. |
| 9, click | Pick up one of your own plants, preview a new position and click to settle it. Right click or Esc cancels. Growth and water are kept; Z undoes the move. |
| B | Sit at the bench or return to your last position. Try pruning from here. |
| G, C, T, R | Next morning, change season, toggle dusk or toggle rain. Twelve mornings advance a season. |
| Z | Undo up to 32 edits during this visit. |
| H, F1 | Hide the tools and enjoy the view, or toggle the guide. |

Young plants use distinct ProcThreeTree forms: fewer shoots and buds, unfurling fern fronds, and a leafy lavender crown before its green spikes and purple bloom. Growth advances with the next morning and unfolds visually over six seconds. Size eases continuously; masked coverage blends the young/developing forms across 40–60% growth and developing/mature across 75–95%. The forms have different topology, so this is temporal-dither blending rather than vertex morphing. Mature preview preserves the running animation; undo restores the previous model state immediately. Saved progress records the final morning result, so closing during the animation never loses a morning.

The clock waits for you. The prototype saves up to 256 player plants, growth, cuts, weather and calendar in Saved/SaveGames/InSeason.plot. Unreadable saves are protected from overwrite. The writer uses plot format v2 for 25 stable species IDs and still accepts v1 saves with the original five IDs. An existing Godot save is never opened. This experiment covers the birdbath corner. The full catalogue, other trails, breeding, terrain tools, vine training and Challenge Garden remain in Godot.

## Blender and TreeGen

The project contains the generated geometry. No network access, Node installation or Blender session is required for Unreal import. The [ProcThreeTree](https://samg-coder.github.io/ProcThreeTree/) adapter in Authoring/Tools/grow.mjs separates the children of each maple limb. The same four group IDs drive exposed branch meshes and landing targets. Keep the [MIT notice](Authoring/ProcThreeTree-LICENSE.txt) with the assets.

```bash
WIDTH=1920 SAMPLES=128 BLEND=1 ./garden.sh gpu
DUSK=1 WIDTH=1920 SAMPLES=128 ./garden.sh gpu
```

Blender runs as a separate background process. It tries OptiX first, then CUDA and other supported backends, enabling all devices of the first available GPU type. Check the logged device names. The gpu command fails explicitly if no card is found. The preview command allows a CPU fallback. Each pass replaces Authoring/Work/Birdbath.png, so copy it before the next pass. BLEND=1 also writes an editable Birdbath.blend there. Keep the SourceArt folder with the file for linked textures.

To regenerate the botanical library, use a separate ProcThreeTree checkout at commit `514ea2f9926d839d377fef7f5620336e8c9c1f63` with its Three.js dependency installed. From `unreal/`, run `node Authoring/Tools/grow.mjs /path/to/ProcThreeTree`. The output is written to the ignored `Authoring/Work` directory. Then run `Authoring/Tools/garden.py` in a background Blender Python environment with NumPy and Pillow available, followed by `python3 Authoring/Tools/wildlife.py`. These steps replace source meshes, textures and the layout; use a copy for experiments. Then run `node Authoring/Tools/grow_stages.mjs /path/to/ProcThreeTree` to generate all 75 growth forms and matching texture atlases. The original five adult meshes are retained; twenty additional species are generated from the explicit names in `Content/Garden/plants.json`. Unknown generator names are rejected instead of silently falling back to oak. The same catalogue produces `PlantCatalogue.h` for runtime IDs. The script preserves adult meshes and established placements, records the recipes and bounds in `Content/Garden/growth.json`, and derives lavender's juvenile crown from complete low leaves and refines the flower buds' rounded geometry. The generator checkout must match the documented revision. Run `Authoring/Tools/objects.py` in the same background Blender environment afterward to generate furniture studies and the refined birdbath. Existing plant IDs and saved growth values keep their meaning. Run the checks before importing.

## First desktop playtest

1. Walk to the bath in daylight. Check thin leaf edges, ground contacts, first-person movement and shader errors.
2. Plant and water a curve. Check the mature preview leaves the day unchanged. Advance one morning, undo, then reload the garden.
3. Remove the marked perch while watching from the bench. Try all four cuts and undo. Check the wren reaches the pergola and returns to the maple.
4. Alternate clear light, rain and dusk. Look for missing material masks, motion trails, harsh exposure and audio clicks.
5. Transplant a watered plant with **9**, cancel a preview, then settle it elsewhere and undo. Check its growth and wet patch.
6. Hold **left Ctrl** to kneel and inspect a plant. Water it, check the next-morning forecast, then press **G**. Compare its new form and undo.
7. Run `./garden.sh play -ResX=2560 -ResY=1440 -ExecCmds="stat unit,stat gpu"` after shaders settle. Record internal resolution, GPU model, driver and frame times. The 60 fps goal is a target, not a benchmark result.
