# A gardener’s hands

[Open the film viewer](../Previews/CloseWork/index.html) · [Eight tools in 16 seconds](../Previews/CloseWork/Gear.mp4) · [Six individual cuts in 15 seconds](../Previews/CloseWork/Snip.mp4)

Both films use frames captured directly in the Unreal 5.9 starter garden. The camera and input sequence are scripted. Each frame advances the hand animation by 1/24 second, independent of how long Unreal takes to save the screenshot. The films are silent. Their playback speed does not measure game performance.

## Try it in the garden

Start from the `unreal` folder with `./garden.sh play`. Close an older running version before playing against the same save.

| Key | What to try |
| --- | --- |
| 1 | Put the tools away. |
| 2 and 3 | Plant with the trowel, then water with the can. Watch the hand tilt the handle as the water falls. |
| 4 | Equip the secateurs. Use **[** and **]** to resize the broad cut. |
| 4 then R | Aim at a mature plant. Click once to cut the gold selection. Press **R** again for area pruning. |
| 5 | Gather into the woven basket. |
| 6 and 7 | Move a plant with the fork or lift it into storage with the trowel. |
| 8 and 9 | Rake a path or shape the earth practice patch with both hands. |
| Ctrl and L | Kneel for a closer look or cycle the target layer. |
| Z | Undo one garden action. |
| H | Hide the tools and interface. |

**Reduced Motion** keeps the tools steady and makes swaps instant. The gloved hands and canvas sleeves are first-person models. The camera drives the elbows and the grips follow the handles. The gardener has no visible full-body avatar.

![A supporting hand on the rake shaft](../Previews/CloseWork/Rake.jpg)

## What a cut removes

Every one of the 125 mature varieties has at least two independently selectable groups. The 1,590 groups include 112 on six alternate tree crowns. The original 766 groups retain their original order and vertex assignments. A cut follows plant structure. Each click removes one complete group. You cannot choose an arbitrary point along a stem.

- A fern loses a frond and its leaflets. A daisy loses its flower stalk. A branch carries its attached leaves and blossoms.
- A lettuce loses a leaf or a small group of neighbouring leaves. A grass loses a tuft. Dense rosettes and grasses can have more leaves than the 28 groups stored per plant.
- The barrel cactus has six small flowers around the crown. You can deadhead it while preserving the ribbed skin. A prickly pear has terminal pads.
- A mushroom clump can lose a single fruiting body. The larger bracket fungi use groups of fans.

The selected plant keeps at least one group. A fine cut does not add produce to the basket. Some cuts remove visible fruit along with its stem, while leaving the yield available to gather. Wild starter specimens can be shaped too. Broad pruning still counts towards clearing them. The game stores fine cuts in the existing version 4 save. It reads versions 1 through 3. If a plant regrows after harvest, the cuts appear again on the mature form.

The cursor checks the line between a group’s base and tip and stops at solid scenery. A moving leaf tip can be offset from that line. In dense growth, use the gold preview to confirm the target before clicking.

[Compare a fern](../Previews/CloseWork/Fern.jpg) · [Lettuce](../Previews/CloseWork/Lettuce.jpg) · [Pepper](../Previews/CloseWork/Pepper.jpg) · [Cactus](../Previews/CloseWork/Cactus.jpg) · [Fly agaric](../Previews/CloseWork/Mushroom.jpg) · [Lupine](../Previews/CloseWork/Lupine.jpg)

## Implementation and verification

Run `python3 Authoring/Tools/shoots.py` after regenerating the ProcThreeTree stages and flower refinements. It writes the vertex assignments and pick segments together. The rules in `nursery_cuts.py` rely on the pinned topology. Changing the source or order of the groups may require a save migration. Run `python3 Authoring/Tools/hand_tools.py` to regenerate the equipment, clothing and deformation weights.

The first movement in precision mode builds a cache of world-space segments. A bounding sphere rejects plants outside the cursor ray before testing individual shoots. Cuts update two mask values and the highlight on one specimen across its material layers. Growth, relocation and undo invalidate the cache. Tool swaps reuse registered components. Furniture lights and collision bodies survive unrelated watering, harvesting and growth updates.

```sh
./garden.sh check
./garden.sh tools-test -RenderOffScreen
./garden.sh hands-test -RenderOffScreen
./garden.sh starter-test -RenderOffScreen
./garden.sh sanctuary-test -RenderOffScreen
python3 Tools/close_work.py "$hands_run" "$previous_sanctuary_run" "$current_sanctuary_run"
```

The native tests cut, save, reload and undo each group across the catalogue. The hands replay aims at each variety, cuts one group, checks the instance values across its attached meshes and tries to target the removed group. It then drives the tool animations, checks wrist attachment and records six actual pruning actions. The tool showcase demonstrates use poses without running a complete harvest or shop transaction for each slot. The separate starter replay covers the gardening actions and a real restart.

## Test results

Unreal Engine 5.9 built the Linux Development Editor target and ran the following checks on the RTX 5070 Ti using Vulkan.

| Replay | Result |
| --- | --- |
| All varieties and hands | 587 checks and 744 frames with no failures |
| Tools and undo | 42 checks, 150 distinct animation frames and six branch stills |
| Starter plot | 883 checks and 306 screenshots |
| Restart | Seven checks in a fresh process |
| Desktop | Blender 5.2.2 OptiX render and five Unreal views at 2560 × 1440 |

The native tests passed with address, leak and undefined behaviour sanitizers. The art checks cover 846 meshes and 375 growth stages. The two films played in Chrome at 360 and 1320 pixels wide, including all 14 chapter buttons. The desktop check ran alongside the starter restart, so its frame rates are excluded from the comparison below.

### Rendering cost

The settings keep the render scale at 100%. The fog uses a 14-pixel grid with 80 depth slices. The diffuse lighting pass samples a coarser screen probe grid, while the volumetric cloud layer uses fewer samples per ray. These changes trade some fine detail in indirect lighting and fog for less work per frame. Distant foliage cards no longer contribute to off-screen indirect lighting.

The matched replay compares commit `30fbd66` with this update on the RTX 5070 Ti. It uses the same 40 cameras, with 180 consecutive frames per timed view at 1920 × 1080. These four measurements cover the garden with the HUD and tools hidden. The full tool replay is a separate functional test. [Frame times in milliseconds](../Previews/CloseWork/timings.json) list mean, median and 95th percentile.

| View | Mean before | Mean after | 95th percentile before | 95th percentile after |
| --- | ---: | ---: | ---: | ---: |
| Entrance | 13.30 | 12.60 | 15.08 | 14.21 |
| Willow | 11.43 | 10.37 | 13.84 | 12.79 |
| Orchard walk | 13.68 | 13.27 | 15.55 | 15.14 |
| Borders | 12.63 | 11.97 | 14.69 | 13.63 |

The mean over the 720 frames fell from 12.76 to 12.05 ms, a 5.6% reduction. These figures describe a single matched run on this machine. Both builds logged Vulkan buffer warnings at shutdown.
