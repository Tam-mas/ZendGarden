# Zend Garden · In Season

A playable starter garden with connected garden walks on 104 × 124 metres, built and tested with Unreal Engine 5.9. Grow two cosmos for Hazel, gather your first basket, then buy a chair and find somewhere peaceful to sit. Movement, planting, watering, harvesting and pruning follow the original Godot game, adapted to Unreal character collision and the new botanical models.

[Compare nine trunk close-ups](Previews/Trunks/index.html) · [Watch the roots at ground level](Previews/Trunks/Roots.mp4) · [Tree construction](Docs/Arboretum.md#at-the-roots)

[Compare the new mountain views](Previews/Summits/index.html) · [Watch the four panoramas](Previews/Summits/Summits.mp4) · [Terrain sources and tests](Docs/Summits.md)

[Explore the final 82 beds and earlier mountain films](Previews/Arboretum/index.html) · [All 302 original catalogue plants](Docs/HomePlants.md) · [Arboretum notes and testing](Docs/Arboretum.md)

[Browse the earlier 100 beds](Previews/Terraces/index.html) · [Garden walk](Previews/Terraces/Walk.mp4) · [Bare hands and pruning](Previews/Terraces/Pruning.mp4) · [Willow Water koi](Previews/Terraces/Koi.mp4) · [Planting terraces and hills](Previews/Terraces/Terraces.mp4) · [Field notes](Docs/Terraces.md)

[Watch all eight tool slots and six close cuts](Previews/CloseWork/index.html) · [Controls, films and test notes](Docs/CloseWork.md) · [Earlier lighting comparisons](Previews/Fieldwork/index.html)

[Alpine garden · 40 Unreal comparisons](Previews/Sanctuary/index.html) · [Tulip growth film](Previews/Sanctuary/Tulip.mp4) · [Flower and landscape notes](Docs/Sanctuary.md)

[Compare 31 plants and four garden views in Unreal](Previews/Petals/index.html) · [Watch a dahlia grow](Previews/Petals/Dahlia.mp4) · [Petal, foliage and branch details](Docs/Petals.md)

[Compare 20 Unreal views before and after the plant update](Previews/Botany/index.html) · [Plant construction, testing and performance](Docs/Botany.md)

[Shop at 720p](Previews/Furniture/ShopInterface.jpg) · [Materials and plant detail](Docs/Workshop.md) · [Workshop gallery · 42 shop pieces, tools and details](Previews/Furniture/index.html) · [Catalogue sheet 1](Previews/Furniture/Catalogue1.jpg) · [Catalogue sheet 2](Previews/Furniture/Catalogue2.jpg)

Open **Tab → Shop** for the original 41 designs plus the cedar chair. The first 16 Unreal item IDs and prices stay unchanged. Choose a picture’s button, aim at clear lawn, rotate with **Q / E** and click to place. Use **6** to move or **7** to pack for a full refund. The terracotta pot supports live planting. The other display plantings, equipment, sign and buildings are decorative. The greenhouse is closed. Production, irrigation, custom lettering and animated swings are outside this release.

[Compare the old and new pond and orchard](Previews/Grove/index.html) · [Plant register and original catalogue coverage](Docs/HomePlants.md) · [Walks, save migration and HUD controls](Docs/StarterArea.md)

Choose **Tab → Seeds → Details → Guide me to this bed** for directions to any of the 307 varieties. **Tab → Settings → HUD** cycles three layouts. The original centre connects to The Beginning, Willow Water, Fern Hollow and Sunrise Terrace. Cedar Walk and Palm Walk extend beyond the old end fences. Each variety has three living specimens on a new save.

![Willow Water in the playable garden](Previews/Grove/WillowWater.jpg)

Take the eastern walk to the lily pond. At dusk the little stone lantern lights the bank. The orchard and native beds are in The Beginning. Try searching Seeds for the river red gum, olive or silver birch and choose **Guide me to this bed**.

![The playable starter garden](Previews/Collection/Layout0.jpg)

[Expanded collection and new interface](Previews/Collection/index.html) · [Starter screenshots and test report](Previews/Starter.md) · [Nine-view gameplay gallery](Previews/Starter/index.html)

![Spring in Unreal Engine](Previews/UnrealSpring.jpg)
![Autumn rain in Unreal Engine](Previews/UnrealAutumnRain.jpg)

These are actual Unreal 5.9 game-camera captures on the RTX 5070 Ti, reduced from 2560 × 1440 for this page. The five-scene run also covers the [winter bench](Previews/WinterBench.jpg), [summer pergola](Previews/SummerPergola.jpg) and [birdbath close-up](Previews/BirdbathClose.jpg). See the [scene test report](Previews/Scenes.md) for settings, gameplay checks and measured performance. Interactive controls, audio and longer play sessions still need a desktop playtest.

The [plant growth gallery](Previews/Plants/index.html) and [growth study notes](Previews/Plants.md) compare the earlier twenty-five plantable species over three watered mornings. See the [continuous-growth videos](Previews/Growth/index.html), [nine object studies](Previews/Objects/index.html), and the [starter-area implementation and parity notes](Docs/StarterArea.md).

The earlier [spring](Previews/Spring.jpg) and [autumn](Previews/Autumn.jpg) source studies are Blender Cycles renders with separate lighting and a depth haze pass. Blender 5.2.2 rendered those studies using OptiX on the RTX 5070 Ti and RTX 3060.

## First launch on Linux

Use a checkout of this branch including the root assets directory. Close any editor session on this project before importing. You need a working Unreal Engine Linux C++ build environment, Vulkan, Python 3 and a C++20 compiler. The catalogue checks also need NumPy. The launcher checks Unreal’s Linux installation registry, common home, /opt and /usr/local locations, and UnrealEditor on PATH. It selects the highest installed patch matching the project's major and minor version. To select another installation, set UE_ROOT to its absolute folder containing Engine. Set BLENDER to the Blender executable if needed. The project targets Unreal 5.9 and finds registered installations, including engines on mounted drives. Unreal 5.9 can also be selected explicitly with `UE_ROOT=/path/to/UE_5.9`; this does not change the project association.

```bash
cd unreal
./garden.sh check
./garden.sh play
```

The play command builds ZendGardenEditor, imports the checked-in meshes, textures and existing garden ambience on the first run, and starts a windowed game. Allow time for shaders to compile. Use `./garden.sh editor` to open the project and press Play. The Entry map starts empty because the pawn builds the garden at runtime. Generated assets in Content/InSeason are replaceable. Automatic imports cache individual source assets, so changing a tree does not rebuild every plant; `import` still forces a full rebuild. Put manual edits elsewhere. Use `./garden.sh import` to force a rebuild or `./garden.sh smoke` for a short desktop launch check with saving disabled. Inspect Saved/Logs for compiler or import problems and Saved/garden-smoke.log for startup.

## Verify on a GPU desktop

From the unreal directory, run `./garden.sh verify` in a graphical session. The command runs the standalone tests and requests a 1920 × 1080 Blender render with GPU processing required. The Unreal build still runs if Cycles fails. The launcher asks Unreal for a 2560 × 1440 Vulkan window, starts a temporary garden without reading or writing your saved plot, then closes automatically. Pass `-RenderOffScreen` to `verify` for a GPU that cannot present to the desktop; select a Vulkan device using your system’s normal adapter settings.

Each run gets its own local `Saved/verify-*` directory. Check the Blender device list in blender.log and the Vulkan adapter in engine.log. Birdbath.png is the Blender render. Spring.png and AutumnRain.png come from the game camera, with the HUD hidden. The second view follows a planting, watering, morning advance, maple cut and a switch to autumn rain at dusk. The checker reports the actual image dimensions, which can be smaller than requested on a small display.

The five-scene and original twenty-view timing lines measure 600 consecutive game frames after an eight-second warm-up at each fixed viewpoint. Render scale, VSync and frame cap are logged alongside the timings. They report average frames per second and the 95th percentile frame interval. They include any frame cap, CPU stalls and shader compilation. Use them for an initial comparison only. These are local logs and images, with no automatic upload.

Add `-ZendScenes` to `verify` or `capture` to include three more views: a winter view from the bench with bare trees and resting flower borders, a summer view beneath the pergola, and a close birdbath study. The expanded sequence also checks transplant undo, preview cancellation without changing the plot, seasonal border visibility and the return to clear weather. All scenes use a disposable plot.

On the tested dual-GPU Linux desktop, the RTX 5070 Ti can render offscreen while the RTX 3060 presents the desktop window. For visible play after using the test environment, run `env -u MESA_VK_DEVICE_SELECT ./garden.sh play`; forcing the offscreen adapter can produce a Vulkan surface-presentation dialog. For the five-scene run:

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

For all **389 views**, pass `-ZendCatalogue -ZendObjects`: five garden scenes, 375 plant stages and nine object assemblies. The five garden views retain the 600-frame/eight-second timing window; the 384 detail views use 60 frames after a 1.5-second warm-up for functional/art review, not performance acceptance. Use `python3 Tools/plant_gallery.py Saved/verify-XXXXXXXX --catalogue --objects` and `python3 Tools/object_gallery.py Saved/verify-XXXXXXXX` to publish the expanded galleries. For a furniture-only rerun, pass `-ZendObjects` to `verify` or `capture` (five garden scenes plus nine objects), then use `python3 Tools/object_gallery.py Saved/verify-XXXXXXXX --objects-only`.

For a fixed-camera growth recording, create an empty `Saved/verify-XXXXXXXX` report directory with `mktemp -d Saved/verify-XXXXXXXX`, then run `./garden.sh motion "$PWD/Saved/verify-XXXXXXXX" -RenderOffScreen -ZendMotionPlant=5` with the same engine/GPU environment. Plant indices follow `Content/Garden/plants.json`. The recorder uses the gameplay animation to write 181 real 1280 × 720 frames at 15 growth samples per second. Run `python3 Tools/motion_gallery.py Saved/verify-XXXXXXXX` to verify and encode the silent MP4, GIF and intermediate-frame sheet (requires Pillow and ffmpeg). No image interpolation is used. This recorder samples a stationary camera; it does not replace interactive temporal-artifact testing.

After a successful twenty-view run, build the labelled JPEG sheets and local interactive gallery with `python3 Tools/plant_gallery.py Saved/verify-XXXXXXXX` (requires Pillow). The full-resolution PNGs remain in that report directory; the gallery does not retouch them.

## A first visit

`./garden.sh play` starts the new starter area. Begin with two cosmos in the sunny bed, water them, advance mornings with **G**, then gather with **5** and deliver through **Tab → Orders**. The game waits for your next morning; it does not grow while closed.

| Control | Action |
| --- | --- |
| WASD / arrows, mouse | Walk and look. Shift sprints; Space jumps twice. |
| Hold left Ctrl | Kneel and move slowly for close inspection. |
| 1–9 | Walk, plant, water, prune, gather, move, remove/pack, rake, hoe. |
| Left mouse | Use the selected tool. Hold to plant, water, gather, rake or hoe. |
| Tab / Escape | Garden book: seeds, shop, basket, guide, settings and stored plants. Escape cancels a placement first. |
| [ / ] | Choose among 307 seeds or adjust pruning width. |
| 4 then R | Toggle between broad pruning and a single highlighted shoot. Click to cut. Z undoes one action. |
| V / N | Change camera view / toggle bare hands. Both choices are also in Settings. |
| L | Target all layers/objects, groundcover, flowers or shrubs. |
| 6, click twice | Select a plant or object and choose its new position. A moved pot keeps its living plant. |
| Q / E | Rotate an object preview. E also opens the shop beside the potting bench. |
| Right mouse | Cancel a purchase, transplant or move without spending or changing it. |
| 7, click | Lift a plant or pack an object for its full purchase price; contained plants go into storage. |
| R | Switch the hoe between raising and lowering the marked earth patch. |
| G / Z | Next morning / undo the last action or held stroke, up to 32 actions. |
| B / F | Sit beside a bench or chair / shape an aimed maple bough. |
| T / H | Toggle the torch / hide tools and HUD. |

Water reserves, stress, site and season determine maturity using the Godot care rules. Gather mature plants to fill the basket and leave them to regrow. Broad pruning also gathers ripe produce and relieves stress. Three cuts clear plants outside beds, while plants in beds recover. Smooth growth scales solid forms from the root over six seconds. Resting plants display one form, including at fractional ages. Native spatial antialiasing avoids temporal trails. Settings can make the transitions instant without changing plant state.

Individual cuts work on all 307 mature varieties, including wild specimens. They shape the plant without harvesting it. Hold **Alt** in single-shoot mode to slide the cut along the selected axis. The gold section is removed. A second cut can shorten the remainder. Keep at least one shoot. Cuts persist on the mature form across saves and subsequent harvests.

The starter writes `Saved/SaveGames/Starter.plot` and its `.bak` backup. It stores growth, care, inventory, furniture, terrain, upgrades, settings and player position. Invalid existing files are protected from overwrite; Settings can restore the previous valid save while retaining the replaced file. Godot saves are never opened. The earlier `InSeason.plot` remains available with `./garden.sh play -ZendLegacy`; its visual-study controls and accelerated growth are separate from the starter.

Run the full starter test with the explicit engine/GPU configuration:

```bash
UE_ROOT=/media/biggie/500/ZendGarden/Engines/UE_5.9 \
MESA_VK_DEVICE_SELECT=10de:2c05 \
./garden.sh starter-test -RenderOffScreen \
  '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 60'
```

This exercises a disposable garden and records 488 game screenshots, then starts Unreal again to verify reload and capture a resume view. For a shorter 720p check of six journal pages, the tool table, pond and two matched camera pans, use `./garden.sh journal-test -RenderOffScreen` with the same environment. The pan report requires Pillow and NumPy. See the [starter test report](Previews/Starter.md) and [scope and Godot mapping](Docs/StarterArea.md). The full world, progression, companions, breeding, irrigation and Challenge Garden remain future work.

### Orchard and pond review

`./garden.sh grove-test -RenderOffScreen` uses a temporary garden at 1920 × 1080. It checks the bark and foliage transforms of the 39 planted tree forms plus the pond preview, rotation, cancellation and placed components. It records an aerial, the orchard walk, two trunk studies, thirteen beds and four pond views. Use `python3 Tools/grove_gallery.py Saved/verify-XXXXXXXX` with that report to publish the [comparison gallery](Previews/Grove/index.html) and refresh the corresponding collection pictures. Earlier pictures in `Previews/Grove/Before*.jpg` come from commit `b44f947`.

## Blender and ProcThreeTree

The project contains the generated geometry. No network access, Node installation or Blender session is required for Unreal import. The [ProcThreeTree](https://samg-coder.github.io/ProcThreeTree/) adapter in Authoring/Tools/grow.mjs separates the children of each maple limb. The same four group IDs drive exposed branch meshes and landing targets. Keep the [MIT notice](Authoring/ProcThreeTree-LICENSE.txt) with the assets.

```bash
WIDTH=1920 SAMPLES=128 BLEND=1 ./garden.sh gpu
DUSK=1 WIDTH=1920 SAMPLES=128 ./garden.sh gpu
```

Blender runs as a separate background process. It tries OptiX first, then CUDA and other supported backends, enabling all devices of the first available GPU type. Check the logged device names. The gpu command fails explicitly if no card is found. The preview command allows a CPU fallback. Each pass replaces Authoring/Work/Birdbath.png, so copy it before the next pass. BLEND=1 also writes an editable Birdbath.blend there. Keep the SourceArt folder with the file for linked textures.

To regenerate the botanical library, use a separate ProcThreeTree checkout at commit `514ea2f9926d839d377fef7f5620336e8c9c1f63` with its Three.js dependency installed. From `unreal/`, run `node Authoring/Tools/grow.mjs /path/to/ProcThreeTree`. The output is written to the ignored `Authoring/Work` directory. Then run `Authoring/Tools/garden.py` in a background Blender Python environment with NumPy and Pillow available, followed by `python3 Authoring/Tools/wildlife.py`. These steps replace source meshes, textures and the layout; use a copy for experiments. Then run `node Authoring/Tools/grow_stages.mjs /path/to/ProcThreeTree` to generate all 375 growth forms and matching texture atlases. The original five adult meshes are retained; forty more use names from `Content/Garden/plants.json` and eighty use the explicit mappings and overrides in `Content/Garden/home_species.json`. Unknown generator names are rejected instead of silently falling back to oak. The same catalogue produces `PlantCatalogue.h` for runtime IDs. The script preserves adult meshes and established placements, records the recipes and bounds in `Content/Garden/growth.json`, and derives lavender's juvenile crown from complete low leaves and refines the flower buds' rounded geometry. The generator checkout must match the documented revision. Run `Authoring/Tools/objects.py` in the same background Blender environment afterward to generate furniture studies and the refined birdbath. Existing plant IDs and saved growth values keep their meaning. Run the checks before importing.

For the expanded surroundings, run `node Authoring/Tools/grow_scenery.mjs /path/to/ProcThreeTree`, then `python3 Authoring/Tools/scenery.py`. The first produces three tree species and woodland/soil/gravel maps. The second places grouped stands and builds four irregular ridges. After the botanical, object and scenery steps, run `python3 Authoring/Tools/garden_detail.py` with NumPy, SciPy and Pillow to generate the knotted timber, split stones, raised loam, curved grass fans, relief and fruit clearance. `python3 Tools/starter_catalogue.py` refreshes the original-game care mapping. `python3 Tools/interface_assets.py` prepares the original UI assets and photos; its four fern source portraits can be regenerated with `Authoring/Tools/fern_portraits.py` in isolated background Blender. Source art and portraits are checked in, so these authoring steps are optional for players.

To refresh only the eighty new species after changing a recipe, use `node Authoring/Tools/grow_stages.mjs /path/to/ProcThreeTree --home-only`. Run the [botanical finishing steps](Docs/Petals.md#regeneration) and interface scripts, then `python3 Tools/home_index.py`. The historical home kit and tools were converted from the original game by `python3 Authoring/Tools/home_kit.py /path/to/assets` using NumPy, Pillow and SciPy. Each binary must match the project GLB or its Git LFS hash. The converter packs original colour and normal images into a shared atlas.

Use `node Authoring/Tools/grow_stages.mjs /path/to/ProcThreeTree --trees-only` to rebuild the thirteen planted tree species. Follow it with the [botanical finishing steps](Docs/Petals.md#regeneration) and `python3 Tools/home_index.py`. The original pond GLB remains in the historical furniture atlas. The playable pond now uses the five meshes from `python3 Authoring/Tools/pond.py` and its own water material in `Content/Python/import_pond.py`. The launcher checks their source hashes and imports them after the shared materials.

### Workshop and botanical details

The source meshes and photos are included. The launcher imports the workshop after pond water is available. Use these steps only to change the authored designs.

* Run `python3 Authoring/Tools/furniture.py` to rebuild assemblies, the append-only shop entries and their mesh lookup. Dimensions are in metres. Preserve the order in `sizes` when extending a saved catalogue.
* Run `python3 Authoring/Tools/highlands.py` after the base scenery scripts. This replaces three ridge meshes and populates the slopes with five instanced crown profiles baked from ProcThreeTree stands using NumPy, SciPy and Pillow. Then run `python3 Authoring/Tools/ground_layers.py` to build the lighter tree stands and the near-lawn details.
* After regenerating the ProcThreeTree stage meshes and metadata, run `python3 Authoring/Tools/organ_detail.py`, then `python3 Authoring/Tools/botanical_detail.py`, `node Authoring/Tools/crown_variants.mjs /path/to/ProcThreeTree`, `python3 Authoring/Tools/petal_edges.py`, `python3 Authoring/Tools/corollas.py` and `python3 Tools/starter_catalogue.py`. This pass uses NumPy, SciPy and Pillow. It refines the fruit skins and opens up four kinds of flowering shrub. Each processed stage records its detail count and a local camera target in `growth.json`.
* Follow the [survey instructions](Docs/Summits.md) for the mountain data. Finish the landscape with `python3 Authoring/Tools/alpine.py Saved/Survey`, `python3 Authoring/Tools/meadow.py` and `python3 Authoring/Tools/cloudbank.py`. See [source dependencies and replay instructions](Docs/Sanctuary.md).
* Run `python3 Authoring/Tools/shoots.py` after regenerating plants and crowns. Run `python3 Authoring/Tools/hand_tools.py` to rebuild the first-person kit including the gloves and sleeves.
* Run `./garden.sh tools-test -ZendGardenTour -RenderOffScreen` to capture the 696-frame garden walk in a disposable save.
* Run `./garden.sh hands-test -RenderOffScreen` for the all-variety cut checks, eight tool slots and six pruning portraits at 24 fps. See [A gardener’s hands](Docs/CloseWork.md).
* Run `./garden.sh tools-test -RenderOffScreen` for tool motion, two dahlia cuts, a hydrangea and an alternate maple crown.
* Run `./garden.sh sanctuary-test -RenderOffScreen` to compare 13 garden and weather views and 27 flower portraits.
* Run `./garden.sh petal-test -RenderOffScreen` for 31 species and four timed garden views. [Replay and gallery instructions](Docs/Petals.md#replay).
* Run `./garden.sh botany-test -RenderOffScreen` to time four walking views, check plant attachments and capture 20 views at 1080p. See [the comparison instructions](Docs/Botany.md) for camera matching.
* Run `./garden.sh furniture-test -RenderOffScreen` for the disposable 1080p placement and close-up test. Run `./garden.sh detail-test -RenderOffScreen` for ten closer day and dusk views. Publish both using `python3 Tools/furniture_gallery.py Saved/verify-XXXXXXXX --details Saved/verify-YYYYYYYY --portraits` with the two printed run folders. Pillow writes the JPEGs and the 384 × 216 shop portraits. The launcher imports changed portraits on the next start.

## First desktop playtest

1. Walk, sprint, double jump, kneel and use the ramp and steps. Check the bath and purchased furniture block movement.
2. Grow two cosmos, prune and gather them, deliver Hazel's request, then undo and repeat. Try a different habitat and season.
3. Buy, rotate and move a chair. Cancel a preview, pack it for a refund, and check the basket and petals.
4. Plant a strawberry in the free pot. Move the pot, pack it and replant the stored plant. Check its care and growth survived.
5. Rake a path, shape the earth patch and undo. Quit, reopen and verify your position and garden.
6. Sit near the bath, shape a maple bough and watch the bird. Check rain, dusk, torch, audio and reduced motion.
7. Run `./garden.sh play -ResX=2560 -ResY=1440 -ExecCmds="stat unit,stat gpu"` after shaders settle. Assess moving-camera growth blends and record frame times. The 60 FPS goal is not yet met garden-wide.
