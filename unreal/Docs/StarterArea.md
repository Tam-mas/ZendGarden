# A small garden before a larger world

The next playable milestone is one bounded starter garden, adapted from the Godot game. Keep the existing 20 × 20 m lakeside setting, with a safe spawn, a clear planting bed, a short paved route, birdbath, seat, prunable tree, potting bench and shop interaction. One flower, one fern and one harvest crop are enough to validate the complete loop; retain the 25-species visual collection for comparison. Expand the world only after the checks below pass in a human play session and automation.

This is a port plan, not a claim that those systems already exist in Unreal. The current prototype has flat-ground walking, planting/watering, accelerated mornings, continuous visual growth, lifting, transplant preview/undo, four maple cuts, a bench, weather and a separate plot save. The new furniture studies are review assets; buying and placing them is not implemented yet.

## Behaviour to preserve and how to verify it

| System | Godot source of truth | Starter-area acceptance |
| --- | --- | --- |
| Movement | `scripts/garden.gd` movement: 3.2 m/s walk, 5.5 m/s sprint, gravity, two jumps with landing reset | Character movement and collision on paths, one shallow slope and steps; no passage through birdbath/chair/tree; mouse and arrow/WASD control, sprint, jump and double jump; tools usable while moving. Preserve kneeling as an Unreal inspection addition. |
| Planting | `garden.gd`: `can_plant`, `plant_at`, `capacity_used`; `garden_containers.gd` | Preview and reject water, structures and occupied same-layer space; allow underplanting in distinct layers; explain capacity limits; preserve plant identity through moving and saving. Container pockets are a separate fixture. |
| Water and growth | `garden_tools.gd`: `water_ground`, `growth_multiplier`; `garden.gd`: `advance_growth` | Watered soil lasts one game day and grants the original 1.2 multiplier. Restore species days-to-maturity, water reserves, stress and site conditions before tuning the new world. Growth animation displays model changes without changing yields, undo or save data. Dry plants grow more slowly and do not die. Closing the game adds no elapsed growth. |
| Gather | `garden_tools.gd`: `gather`; `garden.gd`: `collect_plant` | Gather only mature plants; add one basket item, reduce age by 1.5 with a 0.5 floor, and show regrowth. Held gather sweeps cover overlapping plants and obey the 0.12 s interval. A repeated action must not duplicate a harvest. Wild plants can be gathered once per day. |
| Pruning | `garden.gd` water/prune action; `garden_care.gd`: `prune_wild` | Pruning collects ripe produce, reduces stress and creates visible regrowth. Outside beds, three cuts clear a plant; bed plants remain. Preserve square tool footprint, adjustable width and upgrade limits. Keep the Unreal branch-selecting maple cut as an additional tree-shaping interaction. |
| Recovery | `garden.gd`: `advance_growth` | Each morning reduces pruning amount by 0.25 × growth conditions and cut count by one. Test pruning before and after harvest, saving mid-recovery, undo and the next morning. |
| Shop and placement | `garden.gd` object removal/move; `garden_economy.gd`; `garden_containers.gd` | Earn a small test basket, fulfil one request, buy a chair, rotate/place it, move it, pack it away and receive the original full cost. No spend on cancelled/invalid placement. Prevent overlaps and player traps. Pack contained plants safely. |
| Ground tools | `garden_care.gd`: `rake`; `garden_tools.gd`: `toggle_hoe`; terrain implementation | Rake checks its entire footprint against beds, plants and structures. Hoe raises/lowers within safe limits; contacts, paths and watering patches follow terrain. Limit this to a small test patch before world terrain work. |
| Persistence | Godot save/load and current Unreal `PlotFile.h` | Keep Godot saves untouched. Version the richer Unreal schema with backups and validation. Round-trip inventory, planted state, objects/rotation, tool upgrades, recovery and calendar. Invalid saves cannot be silently overwritten. |
| Presentation and input | Godot settings/menu/tool modes | Clear tool selection, target and action feedback, cancel/undo, sensitivity, reduced motion, HUD hide and readable plant information. The prototype's `[`/`]` seed cycling must become context-specific when original prune-width controls arrive. |

## Catalogue bridge

Use semantic species mappings when porting the starter fixtures: Unreal ID 0 is Daisy, while Godot ID 0 is Cosmos. Do not copy raw IDs into baskets or neighbour orders. Resolve names against `scripts/catalogue.gd`, preserve the stable Unreal catalogue order, and validate each mapping. Read maturity from `GROWTH_DAYS` through `GardenCatalogue.plants()`; the older `ROWS` duration column is retained for save migration and is not the current maturity value. The Unreal prototype's two watered mornings are a visual test clock, not the original economy's growth rate.

## Implementation order

1. Establish a collision-aware character and walkable starter blockout. Human test movement, camera, kneeling, jumps and sitting before adding progression.
2. Port the plant state model, species growth rates and care actions. Add gather, pruning/recovery and basket transactions with deterministic tests. Drive the existing continuous visual growth from that model.
3. Add one neighbour request and a minimal shop. Make the reviewed chair, birdbath and paving placeable, with cancellation, refunds, storage and persistence.
4. Add the bounded rake/hoe patch and one plantable container. Test interfaces between placement, terrain, care and saves.
5. Run the complete starter loop after a restart and an undo sequence. Measure a normal walk through dense planting at 1440p, check temporal foliage blending while moving, and conduct a keyboard/mouse and audio playtest. Current fixed-view runs do not meet the garden-wide 60 FPS / p95 16.67 ms goal.

Only after this gate should more terrain, regions, progression, breeding, equipment, automation, Challenge Garden and the rest of the Godot catalogue be brought across. Their existing rules remain the reference; visual improvements must not silently replace the original gardening loop.
