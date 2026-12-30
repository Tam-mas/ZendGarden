# Working in the garden

This page documents the earlier 45-variety trial. See [A gardener’s hands](CloseWork.md) for the current tools, all 125 varieties and the new films.

[Open the interactive gallery](../Previews/Fieldwork/index.html) · [Watch the 10-second Unreal replay](../Previews/Fieldwork/Tools.mp4) · [Read the controls](../README.md)

| Key | Action |
| --- | --- |
| 2, 3, 4, 5 | Trowel, watering can, secateurs, basket |
| 6, 7, 8, 9 | Hand fork, lifting trowel, rake, hoe |
| 1 | Walk with nothing equipped |
| 4 then R | Switch between area pruning and a single shoot |
| Left click | Use the selected tool |
| [ and ] | Adjust the area cut while pruning |
| L | Cycle the target layer |
| Z | Undo the last garden action |
| H | Hide the interface and put the tool away |

## Shape a plant

Kneel with Ctrl beside a mature dahlia, press **4** and then **R**. Aim at a stem until it glows gold. The glow includes the attached leaves and flower. Click once and move the pointer to the next stem. Aim near the tip if stems overlap. The final shoot stays on the plant. Press **Z** once for each cut you want to reverse.

An individual cut relieves a little stress and keeps the plant at its current growth stage. It leaves ripe produce in place. The shape is saved on the mature form and returns when the plant reaches that form again after harvest. Press **R** again for the existing area cut. That cut also collects ripe produce and can clear plants outside the beds. The original **F** shortcut for the landscape maple still works.

![A dahlia shoot selected and removed](../Previews/Fieldwork/Dahlia.jpg)

![A maple bough selected and removed](../Previews/Fieldwork/AcerBough.jpg)

![A hydrangea cane selected and removed](../Previews/Fieldwork/HydrangeaCane.jpg)

A shoot is an authored stem or branch group. The cursor estimates distance to the centre line from its base to its tip and stops at solid scenery. The gold preview shows which group will be removed. Wind, overlapping canopies and curved limbs can shift the visible tips away from those lines.

The game stores cuts with the plant in starter save format 4. It reads versions 1 through 3. Keep a copy of an older save if you plan to return to an older build. The included replays use disposable saves.

### Supported plants

The 45 varieties have 766 indexed shoots including alternate crowns. Other varieties retain area pruning.

- Daisy, cosmos, coneflower, black-eyed Susan, bluebell, tulip, rose, peony, dahlia, snowdrop and crocus.
- Hydrangea, rosemary, camellia, blueberry, hibiscus, azalea, lilac, boxwood, gardenia, pieris, snowball, mock orange, forsythia, spirea and abelia.
- Sakura, silver birch, Japanese maple, olive, weeping willow, magnolia, lemon, apple, ginkgo and pear.
- Wattle, bottlebrush, grevillea, banksia, lilly pilly, river gum, snow gum, correa and tea tree.

## Tools

The models are attached to the first-person camera. Walking adds a small swing and vertical movement. Changing tools lowers the old model before raising the next one. A successful action tips the can, closes the pivoting blades, lifts the basket or works the soil. The can has rolled seams, a wooden grip and a drilled brass rose. The basket uses alternating willow strands. There is no animated hand or character arm in this pass.

[Planting](../Previews/Fieldwork/Trowel.jpg) · [Watering](../Previews/Fieldwork/Pour.jpg) · [Pruning](../Previews/Fieldwork/Pruners.jpg) · [Gathering](../Previews/Fieldwork/Trug.jpg) · [Raking](../Previews/Fieldwork/Rake.jpg)

Reduced motion in Settings keeps the tools steady and makes swaps instantaneous. It also stops the moving sky, mist and wind.

## The light and the landscape

The high cloud veil sits above a new Unreal volumetric cloud layer. A 3D density field uses altitude, rain and drifting samples from the garden cloud atlas. Directional cloud shadows track the lower layer. Volumetric fog scatters the sunlight through the trees. Seven moving pockets of mist soften the edge of the woodland.

The lower slopes contain 23,454 distant tree instances. Saplings now differ from the larger tree beside them and density follows the shelter of the slope. The far trees still use textured silhouettes to keep the triangle count down. Closer to the player, denser grass fans mix long and very short blades with pockets of moss, clover and curled leaf litter. The petal material has fine folds, branching veins and varying light transmission.

The comparisons below use the same cameras as the previous release. The earlier image is on the left.

![Clouds](../Previews/Fieldwork/Clouds.jpg)

![Last light](../Previews/Fieldwork/West.jpg)

![Grass and ground](../Previews/Fieldwork/Lawn.jpg)

[Peony](../Previews/Fieldwork/Peony.jpg) · [Crocus](../Previews/Fieldwork/Crocus.jpg) · [Foxglove](../Previews/Fieldwork/Foxglove.jpg) · [Highlands](../Previews/Fieldwork/Highlands.jpg) · [Rain](../Previews/Fieldwork/Rain.jpg) · [Pond](../Previews/Fieldwork/Pond.jpg) · [Afterglow](../Previews/Fieldwork/Afterglow.jpg)

## Rebuild and verification

Run `python3 Authoring/Tools/shoots.py` after the ProcThreeTree growth meshes, corollas and alternate crowns. It identifies connected components, associates their attachment points with stem groups, and writes compressed per-vertex memberships and local pick segments. Regenerate the two together. Save identities rely on stable branch order. Reindex existing cuts if a species topology changes.

The mesh importer keeps texture coordinates and shoot IDs in separate UV channels. Two 14-bit words and one selected ID follow the existing habit and size per instance. Hover updates only the affected indices. All of the components of a specimen share the same instance ordering.

```sh
./garden.sh check
./garden.sh tools-test -RenderOffScreen
./garden.sh sanctuary-test -RenderOffScreen
./garden.sh starter-test -RenderOffScreen
python3 Tools/fieldwork.py "$tool_run" "$earlier_sanctuary_run" "$new_sanctuary_run"
```

The gallery builder checks matching camera positions before writing the stills. The silent film uses 150 captures at 15 fps. The sequence drives the equipped models and simulates the approach at a fixed time step. Separate stills record the selected and cut woody stems.

### Test results on Linux

Unreal 5.9 built the Development Editor target. The Vulkan starter replay passed 882 checks with 306 screenshots. A fresh process passed seven restart checks. The tool replay passed 42 checks including two separate cuts, both undos, an obstructed aim, a save round trip and instant swaps under Reduced Motion. The native tests also exercised a 27th branch and refused to trim the last remaining stem.

Five scene captures passed at 2560 × 1440 before the final cloud material adjustments. The 40-view comparison covers the finished lighting at 1920 × 1080. It includes 13 landscape and weather views and 27 portraits. Both the previous build and this build logged Vulkan buffer warnings during shutdown. No runtime test failed on those warnings.

On the RTX 5070 Ti at 100% screen percentage, four fixed views averaged 11.02 ms per frame on `cb00d03` and 12.76 ms with this update. That is 1.74 ms more per frame across 720 timed frames per build. The captures include the cost of the whole scene. They do not isolate the GPU cost of the cloud shader. [Per-view frame times](../Previews/Fieldwork/timings.json) list the mean, median and 95th percentile in milliseconds.
