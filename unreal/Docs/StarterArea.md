# Playable starter garden

`./garden.sh play` now opens the bounded Unreal starter area. It uses the existing ProcThreeTree garden, with three clear labelled beds, a potting bench, a free planting pot, three wild gathering plants, a ramp and steps, and a small earth practice patch. Decorative foliage and baked lawn blades are cleared from work areas. The five earlier visual studies remain available through `-ZendLegacy` and the capture commands.

The playable rectangle is now 40 × 32 metres. Twenty labelled collection beds surround the original fixtures, each with three normal living plants at 40%, 72% and 100% maturity. The new varieties are foxglove, hydrangea, peony, sweet pea, sedge, fountain grass, rosemary, camellia, blueberry, carrot, lettuce, pumpkin, aloe, barrel cactus, prickly pear, jade, dahlia, hibiscus, zinnia and cattleya orchid. These are appended IDs 25–44; earlier IDs keep their meaning.

Existing version-one starter saves are read directly. Version two adds favourites, recent seed choices, wind preference and a flag preventing duplicate collection installation. The collection is added once without replacing existing plants, objects or progression. If fewer than 60 plant spaces remain, installation waits until sufficient space is available on a later launch. Restoring an old backup similarly preserves its contents and adds the collection on the following launch.

## Ported behaviour

| System | Original reference | Starter implementation |
| --- | --- | --- |
| Movement | `scripts/garden.gd` | Unreal Character capsule collision, 3.2 m/s walking, 5.5 m/s sprinting, 6 m/s jump impulse, 18 m/s² gravity, two jumps with landing reset; stairs, ramp, furniture and boundary collision. Ctrl kneeling is retained from the earlier Unreal prototype. |
| Planting | `garden.gd`, `garden_containers.gd` | All 45 Unreal species, semantic catalogue mappings, same-layer spacing, cross-layer planting, 48 capacity units per bed, rejection of structures and paths. One compact plant per terracotta pot. |
| Care | `garden.gd`, `garden_tools.gd`, `equipment.gd` | Original days to maturity, habitat factor, seasonal rest, water reserves, stress and manual watering's 1.2 growth multiplier for one game day. Dry plants grow at 0.4 of the watered rate; stress reduces this further. Closing the game adds no elapsed growth. |
| Growth presentation | Unreal `GrowthMotion` | Six-second eased size and dither coverage blending between the three authored botanical forms, driven by the original maturity model. Reduced-motion option snaps presentation without changing yields or saved state. |
| Gather | `garden_tools.gd`, `garden.gd` | Square footprint, held action every 0.12 seconds, one basket item per mature plant, maturity reduced by 1.5 days with a 0.5 floor. Wild plants gather once per morning. |
| Pruning | `garden.gd`, `garden_care.gd` | Adjustable square, mature harvest collection, stress relief, visible shortening, recovery of 0.25 × habitat/season factor each morning. Three cuts clear outside-bed plants; bed/container plants remain. Wild clearing persists. F also shapes one of the four maple forks. |
| Economy | `economy.gd`, `garden.gd` | Start with 80 petals. Hazel's first request is two cosmos for 24 petals. Six placeable objects, five tool upgrades on days 3 and 18, exact full-price refunds. Spare harvest sales use half the original catalogue value and reserve the active request. |
| Placement | `garden.gd`, `garden_containers.gd` | Real object preview, rotation, footprint validation, player clearance, purchase only on valid placement, cancellation without spending. Move plants or objects; moving a pot carries its plant. Packing puts living plants in a stored-plant menu. |
| Ground tools | `garden_care.gd`, `garden_tools.gd` | Rake validates the whole footprint, makes a grooved path and caps daily earnings at four petals. Hoe edits a 4 × 4 patch in 10 cm steps, 0–50 cm high, with a 20 cm neighbour difference limit. Collision and planting height follow the patch. |
| Persistence | Original save principles | Separate versioned `Starter.plot`, exact growth/care/inventory/object/terrain/settings/player pose round-trip, atomic replacement, previous-file backup, validation and protection against overwriting damaged saves. Restoring a backup retains the replaced file. Godot saves and `InSeason.plot` remain separate. |
| Interface | Original tool modes | 1–9 core tools, context-sensitive brackets, layer targeting, clickable seeds/shop/basket/guide/settings/storage pages, cancel, 32-action undo, torch, sitting, HUD hide, mouse sensitivity and clear action feedback. |

## Catalogue and deliberate starter adaptations

`Tools/starter_catalogue.py` derives care profiles from the current `GROWTH_DAYS` and `SEASONAL` data in `scripts/catalogue.gd`. It never copies raw Godot IDs into the Unreal basket: Godot ID 0 is cosmos; Unreal ID 0 is daisy. The mapping and botanical heights are recorded in `StarterCatalogue.json`. The four newly authored low ferns use an explicit nine-day shade profile. Closely related visual variants share a family profile; they are not claimed to be identical species in the older catalogue.

Seeds are all unlocked and free for this test area. The first order preserves Hazel's original cosmos request; subsequent requests cycle through tomato and strawberry fixtures to exercise the available Unreal produce models. Full Godot neighbour scheduling, seed discovery, difficulty-dependent earnings and progression are not ported. The reviewed chair uses the bench's 45-petal price. Pots accept one compact plant below 95 cm and layer 0 or 1. Existing borders are scenery; only the three designated wild fixtures use gather/clear rules.

The earth patch is deliberately stepped collision geometry, not the full Godot terrain sculptor. Water patches are flat stamps at their centre's elevation. Furniture has conservative box collision; sitting is a camera/character interaction without a body animation. Held gardening actions sample the aim point at the tool interval; rapid cursor sweeps still need a human feel test. The larger world, companions, breeding, training, equipment automation, irrigation, Challenge Garden and the full Godot catalogue remain future work.

## Interface and scenery

The native Slate desktop interface reuses the original wood, parchment, button textures, plant photos, tool pictures and shop illustrations. A 380-pixel sidebar contains Seeds, Shop, Orders and Guide, with Settings and Close above. Seeds offers search, category collections, persistent favourites, recently planted choices, two-column photos and plant details. All 45 entries can be planted from their cards. Orders and shop actions use the same starter transactions and protections. Four new low-fern portraits are transparent Cycles renders of their exact models, because the older catalogue has no matching photos. The chair currently shares the original bench-family illustration.

This restores the desktop interface structure and its supported starter actions; the original game's advanced sorting/filter matrix, touch layouts, atlas, challenge systems and unported shop inventory are not implemented. Gamepad navigation and narrow windows still need dedicated review. Test at 1600 × 900 or larger.

World-space woodland litter, soil and gravel maps come from ProcThreeTree, with packed roughness/AO and macro colour variation. Four irregular ridges replace the cone-like hills. Grouped Scots pine, Norway spruce and silver birch specimens replace repeated cone trees; a continuous woodland floor connects the playable area to the foothills. An eight-second wind front travels across foliage in a 29-second cycle, leaving quiet intervals. Vertex anchoring keeps roots still. Settings can disable wind, and reduced motion also stops it. Distant-tree shadows cache without per-frame vertex-wind invalidation, and their vertex wind stops beyond 25 metres; nearby gardening plants retain animated wind and dynamic shadows.

## Verification

Run `./garden.sh check` for strict standalone gameplay/save tests, engine selection and art integrity. `./garden.sh starter-test -RenderOffScreen` builds/imports, then runs a disposable GPU gameplay session and a second Unreal process that reloads its save. It checks physical movement, all core actions, all six shop objects, refunds, containers, terrain collision, backups, input dispatch and HUD selection. Reports and actual game screenshots are written to a fresh `Saved/verify-XXXXXXXX` directory; user saves are not used. The test checker rejects any failed assertion.

Use the existing five-scene `capture` mode separately to compare spring, autumn rain, winter bench, summer pergola and birdbath views at native 1440p. See `Previews/Starter.md` for the completed run, screenshots and limitations.

Before expanding the world, play the complete loop by hand: move and double-jump over the practice course; grow two cosmos; prune, gather and deliver; buy, rotate, move and refund a chair; pack/replant a living pot; rake/hoe and undo; quit and resume. Judge mouse feel, audio, readability and moving-camera foliage blending. Automated input and fixed-view GPU captures do not replace that playtest or establish the garden-wide 60 FPS goal.
