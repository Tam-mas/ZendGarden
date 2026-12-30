# Garden workshop · Unreal 5.9

[Full-size gallery](../Previews/Furniture/index.html) · [First 21 pieces](../Previews/Furniture/Catalogue1.jpg) · [Second 21 pieces](../Previews/Furniture/Catalogue2.jpg)

## What changed

The workshop covers 41 original shop designs plus the cedar chair. Each assembly uses a shared local origin for its preview, purchase and later moves. The first sixteen item indices, prices and placement footprints remain unchanged. New furniture sits at the end of the save table. The separate carved trough belongs to the object studies.

The eastern workbenches hold a watering can, trowel, shears, hand rake, hoe and torch. Look for the rolled lip of the pots, the brackets on the pergola, the rain barrel hoops, seed in the bird feeder and individual nesting tubes in the insect hotel. The shop uses pictures of these models taken in the game.

The extra equipment, planted displays and buildings are decorative. The starter does not run production, irrigation or greenhouse protection. The hanging basket does not take a live plant. The swing is stationary, the sign has fixed artwork and the glasshouse is closed. The terracotta pot still carries its living plant when moved. Use a chair or bench to sit.

## What to inspect

| View | Detail |
| --- | --- |
| [Waterline](../Previews/Furniture/Shore.jpg) | The top and bottom of each stone converge to one surface normal. Angular erosion fades toward the poles while the rock keeps its tilt. |
| [Apples](../Previews/Furniture/Apple.jpg) · [Lemons](../Previews/Furniture/Lemon.jpg) · [Pears](../Previews/Furniture/Pear.jpg) | Each skin has a continuous tangent around the fruit. The albedo and normal tiles use irregular stippling. A separate mesh still describes the stalk. |
| [Hydrangea](../Previews/Furniture/Hydrangea.jpg) · [Lilac](../Previews/Furniture/Lilac.jpg) · [Snowball](../Previews/Furniture/Snowball.jpg) · [Spirea](../Previews/Furniture/Spirea.jpg) | Each head varies in tilt, spread and density around its stalk. The individual sprays still use cutout textures. |
| [Hills](../Previews/Furniture/Hills.jpg) | Three layers of ridge geometry carry 9,795 tree instances. Five lightweight forms use four projections of the ProcThreeTree woodland. These distant trees have no dynamic shadows and are intended for views from inside the garden. |

## Where more detail would help

1. **Close flowers.** Model the outer florets of the nearest heads as cupped petals with short branching stems. Keep the inner mass on cutouts. Inspect the transition while walking around a shrub, especially in side light.
2. **Leaves and fruit.** A separate fruit material would let peel keep its own reflection, colour and surface roughness. Fruit currently shares a foliage shader. Vary leaf thickness, backlighting and veins independently of the stem.
3. **Living variation.** A few alternative branch arrangements per variety and individual leaf flutter would help repeated specimens. Keep the original growth timing, branch attachments and root positions stable when introducing variation.
4. **Cost.** Profile the view in isolation at fixed resolution before increasing plant density. Measure close and distant scenes separately. Reduce distant foliage overdraw and switch off fine geometric details at distance before spending more triangles on close subjects. The source triangle count includes every growth form and historical study, so it does not measure the work in a single frame.

## Reproducing the checks

The [README](../README.md#workshop-and-botanical-details) lists the generation and publication steps. The tests use temporary gardens. The photo cameras cannot replace a walk through the garden to judge clipping, changes of detail and wind in motion.

## Desktop check · 30 December 2026

The RTX 5070 Ti ran 297 furniture checks, 58 workshop captures and 10 detail captures. Both cards completed the 720p journal test. [The final shop view](../Previews/Furniture/ShopInterface.jpg) shows the corrected aspect ratio. The RTX 3060 captured all five seasonal views and the nine historical assemblies at 2560 × 1440. These runs overlapped other work. The hillside and interface were refined during the seasonal run. Treat these numbers as observations from a shared workload.

| View | Mean fps over 600 frames | 95th percentile frame time |
| --- | ---: | ---: |
| Spring | 15.88 | 69.14 ms |
| Autumn rain | 12.66 | 89.07 ms |
| Winter bench | 20.12 | 55.71 ms |
| Summer pergola | 59.89 | 17.06 ms |
| Birdbath close | 18.74 | 60.19 ms |

The tests used Vulkan at 100% screen percentage, VSync off and a 60 fps cap. Shutdown logs still reported unfreed Vulkan resources. The standalone model passed AddressSanitizer, LeakSanitizer and UndefinedBehaviorSanitizer. Those checks cover the game model only.
