# Home garden

`./garden.sh play` starts at the birdbath. Try a flower in the opening between the poppies and daisies. The apple tree near the potting bench is mature enough to prune. Follow the path past the pergola to a pond with a movable bench. Walk beyond the plantings to find open ground. The player can use the whole 104 × 124 m garden from day one.

## Optional first flower

The starting gifts and mixed growth stages follow Godot’s `garden.gd`. The first flower follows `garden_tutorial.gd`. Plant any flower, water it, advance a morning with G, gather with 5 and share it with Jun under Tab → Orders. Only the first flower gets the early bloom. You can move it, lift it and choose another, turn off the notes with J or ignore the invitation. Jun pays 12 petals once. Hazel’s orders remain available independently.

After the first gift the notes suggest shaping a bed, adding plants, pruning and choosing furniture. Earlier work counts. Tab → Guide keeps the controls handy. Every tool and seed is available immediately.

## Drawing a bed

Press 9 and drag. R cycles soil, gravel and grass. The bracket keys change brush size. Drag along an existing edge to widen or narrow a border. One Z undoes the whole drag. The brush clips at permanent paths, structures and the perimeter. It can draw around a plant without lifting it. Use 6 to move plants and objects. Soil protects cultivated plants from repeated broad cuts. Grass accepts new plants and gravel keeps the walking surface clear.

Ground is stored only where painted, in 4 m tiles with 12.5 cm cells. Neighboring tiles share edge positions. The walking surface stays level. The collection retains its terrain practice patch.

## Saves and verification

Home writes `Saved/SaveGames/Home.plot` in format 7. Tab → Settings saves the current garden before travelling to the other one. Player positions, baskets, purchases and progress are separate. The collection retains `Starter.plot` in format 6 and reads previous versions. Both keep a previous-file backup. Godot saves are untouched.

Run `./garden.sh check` for the state and catalogue checks. Run `./garden.sh tools-test -ZendHomeTest -RenderOffScreen` for the disposable home replay. It exercises opening aim, Jun’s gift, a curved stroke and undo, planting in a new bed, single and partial cuts, saving and a return visit via the collection.

## Collection garden

`./garden.sh play -ZendCollection` opens the labelled beds, potting bench, free pot, wild gathering patch, ramp, steps and earth practice patch. The current collection has 307 labelled beds. The original layout below describes the first 125. See [terraces](Terraces.md) and the [arboretum](Arboretum.md) for later additions.

The four home plots from Godot have been adapted as connected walks around the existing garden. This is an open playtest layout covering 104 × 88 metres. Each of the 125 labelled collection beds starts with three living specimens at 40%, 72% and 100% growth. Three free practice beds and the original wild patch remain in the centre. See the [register of all 125 varieties](HomePlants.md) for coverage and substitutions.

| Walk | How to find it | Highlights |
| --- | --- | --- |
| Home Garden | Original centre | First twenty exhibition beds, Hazel's cosmos and potting bench |
| Sunrise Terrace | Negative Y | Flowers, grasses, dry border and succulents |
| The Beginning | Positive Y | Flowering hedges, young orchard and native plants |
| Fern Hollow | Negative X | Fungi, ferns and a fountain |
| Willow Water | Positive X | Vegetables, lily pond, compost bays and two tool tables |

The names follow the original four home plots. The larger dimensions and beds are an Unreal adaptation for collection testing. All walks are open, without purchase gates. Terrace and hollow are planting themes on shallow relief. The separate ten habitat maps are outside this area.

Version three reads the 25-slot and 45-slot baskets from versions one and two. It extends the basket, favourites, placement limits and player bounds. Existing collection beds stay as the player left them. A separate flag installs 315 plants and 27 moveable gifts on the outer walks once. A new save has 378 living plants including wild plants, and 28 objects including the original free pot. The upper limits are 1,024 plants and 160 objects. Gifts have no cash refund. Restoring a backup recovers its exact saved state. Older gardens receive the same upgrade on the next launch.

## Ported behaviour

| System | Original reference | Starter implementation |
| --- | --- | --- |
| Movement | `scripts/garden.gd` | Unreal Character capsule collision, 3.2 m/s walking, 5.5 m/s sprinting, 6 m/s jump impulse, 18 m/s² gravity, two jumps with landing reset; stairs, ramp, furniture and boundary collision. Ctrl kneeling is retained from the earlier Unreal prototype. |
| Planting | `garden.gd`, `garden_containers.gd` | All 125 Unreal varieties, semantic catalogue mappings, same-layer spacing, cross-layer planting, 48 capacity units per bed, rejection of structures and paths. One compact plant per terracotta pot. |
| Care | `garden.gd`, `garden_tools.gd`, `equipment.gd` | Original days to maturity, habitat factor, seasonal rest, water reserves, stress and manual watering's 1.2 growth multiplier for one game day. Dry plants grow at 0.4 of the watered rate; stress reduces this further. Closing the game adds no elapsed growth. |
| Growth presentation | Unreal `GrowthMotion` | Each six-second growth animation expands the next form from the root while withdrawing the old one. Every resting age shows a single solid form. Reduced-motion option snaps presentation without changing yields or saved state. |
| Gather | `garden_tools.gd`, `garden.gd` | Square footprint, held action every 0.12 seconds, one basket item per mature plant, maturity reduced by 1.5 days with a 0.5 floor. Wild plants gather once per morning. |
| Pruning | `garden.gd`, `garden_care.gd` | Adjustable square, mature harvest collection, stress relief, visible shortening, recovery of 0.25 × habitat/season factor each morning. Three cuts clear outside-bed plants; bed/container plants remain. Wild clearing persists. F also shapes one of the four maple forks. |
| Economy | `economy.gd`, `garden.gd` | Start with 80 petals. Hazel's first request is two cosmos for 24 petals. 42 placeable objects, five tool upgrades on days 3 and 18, exact full-price refunds. Spare harvest sales use half the original catalogue value and reserve the active request. |
| Placement | `garden.gd`, `garden_containers.gd` | Real object preview, rotation, footprint validation, player clearance, purchase only on valid placement, cancellation without spending. Move plants or objects; moving a pot carries its plant. Packing puts living plants in a stored-plant menu. |
| Ground tools | `garden_care.gd`, `garden_tools.gd` | Rake validates the whole footprint, makes a grooved path and caps daily earnings at four petals. Hoe edits a 4 × 4 patch in 10 cm steps, 0–50 cm high, with a 20 cm neighbour difference limit. Collision and planting height follow the patch. |
| Persistence | Original save principles | Separate versioned `Starter.plot`, exact growth/care/inventory/object/terrain/settings/player pose round-trip, atomic replacement, previous-file backup, validation and protection against overwriting damaged saves. Restoring a backup retains the replaced file. Godot saves and `InSeason.plot` remain separate. |
| Interface | Original tool modes | 1–9 core tools, context-sensitive brackets, layer targeting, clickable seeds/shop/basket/guide/settings/storage pages, cancel, 32-action undo, torch, sitting, HUD hide, mouse sensitivity and clear action feedback. |

## Catalogue and deliberate starter adaptations

`Tools/starter_catalogue.py` derives care profiles from the current `GROWTH_DAYS` and `SEASONAL` data in `scripts/catalogue.gd`. It never copies raw Godot IDs into the Unreal basket: Godot ID 0 is cosmos; Unreal ID 0 is daisy. The mapping and botanical heights are recorded in `StarterCatalogue.json`. The four newly authored low ferns use an explicit nine-day shade profile. Closely related visual variants share a family profile; they are not claimed to be identical species in the older catalogue.

Seeds are all unlocked and free for this test area. The first order preserves Hazel's original cosmos request; subsequent requests cycle through tomato and strawberry fixtures to exercise the available Unreal produce models. Full Godot neighbour scheduling, seed discovery, difficulty-dependent earnings and progression are not ported. The reviewed chair uses the bench's 45-petal price. Pots accept one compact plant below 95 cm and layer 0 or 1, excluding spreading pumpkins. Existing borders are scenery; only the three designated wild fixtures use gather/clear rules.

The earth patch is deliberately stepped collision geometry, not the full Godot terrain sculptor. Water patches are flat stamps at their centre's elevation. Furniture reserves its full footprint for planting. The arbor, pergola, canopy, gazebo and bridge have open passages. Other furniture has conservative box collision. Sitting is a camera/character interaction without a body animation. Held gardening actions sample the aim point at the tool interval; rapid cursor sweeps still need a human feel test. The larger world, companions, breeding, training, equipment automation, irrigation, Challenge Garden and the full Godot catalogue remain future work.

## Furnishing the garden

[Browse the workshop](../Previews/Furniture/index.html) for photographs of all 42 pieces. Prices and save IDs for the original 16 entries stay the same. The original Godot catalogue supplied 26 more designs. Equipment, including the irrigation controls, is for display. The shop sign has a brass landscape motif. Its lettering cannot be changed. Only the terracotta pot accepts a live plant.

Use **Tab → Shop** to select an item. Rotate it with **Q / E** and click to buy on an open patch of lawn. Choose **6** to move an item. Choose **7** to pack it and reclaim the price you paid. A gifted item has no purchase price. For a seat, walk up to a chair or bench and press **B**.

## Interface and scenery

The Slate journal keeps the original plant portraits and shows new in-game photos in the shop. Choose **Tab → Seeds → Details → Guide me to this bed** for the bed number, distance and turn direction. Tap the same button again to stop directions. The journal supports search, categories, recent seeds, saved favourites, orders, upgrades and plant storage. The four extra fern portraits are renders of their actual models. The chair shares the bench illustration.

**Tab → Settings → HUD** cycles between Field journal, Compact and Focus for the current session. Compact hides idle prompts. Focus also collapses the tray to the active tool and hides the basket between interactions. H hides the entire HUD. The new props are placeable and can be moved and packed. Decorative equipment such as the worm farm and rain barrel does not run a production simulation. Six tool meshes on the worktables show the original equipment. The working tool controls remain on the number keys.

This restores the desktop interface structure and its supported starter actions; the original game's advanced sorting/filter matrix, touch layouts, atlas, challenge systems and equipment automation are not implemented. Gamepad navigation and narrow windows still need dedicated review. Test at 1600 × 900 or larger.

ProcThreeTree woodland litter and gravel surround a raised, mottled loam surface. Five stone profiles, bevelled cedar rails and curved turf patches are generated in the surface pass. Four irregular ridges replace the cone-like hills. Grouped Scots pine, Norway spruce and silver birch specimens replace repeated cone trees; a continuous woodland floor connects the playable area to the foothills. An eight-second wind front travels across foliage in a 29-second cycle, leaving quiet intervals. Vertex anchoring keeps roots still. Settings can disable wind, and reduced motion also stops it. Distant-tree shadows cache without per-frame vertex-wind invalidation, and their vertex wind stops beyond 25 metres; nearby gardening plants retain animated wind and dynamic shadows.

## The orchard and Willow Water

[Compare four views and inspect the thirteen planted tree species](../Previews/Grove/index.html). Each species has its own trunk radius in metres, height, first branch height, branching spread and leaf size. Young trees have slimmer trunks and fewer branches. At maturity the apple reaches about 4.2 metres, the olive 5.4, the silver birch 10.3 and the river gum 11.0. These are the measured heights of the garden models. Old roots and plant IDs stay in place.

The fit calculation measures the crown, trunk and lower branches at rail, sign and furniture heights. Branches above 2.05 metres can overhang furniture. Tree crowns can meet as they fill the same bed. Crowded legacy plantings can still narrow for clearance.

The shop pond retains its ID, placement footprint and price. Its bank, bottom, plants, water surface and illuminated lantern share a single transform. The shallow basin sits above the grass so a placed pond can be moved without cutting the terrain. The stone lantern switches on with the existing dusk setting. Waves use animated normals and screen-space reflections. Water depth, bank grasses and lily pads are decorative, with no swimming, water flow or harvesting. Collision follows the original low rectangular footprint.

## Verification

Run `./garden.sh check` for strict standalone gameplay/save tests, engine selection and art integrity. `./garden.sh starter-test -RenderOffScreen` builds/imports, then runs a disposable GPU gameplay session and a second Unreal process that reloads its save. It checks physical movement, all core actions, all 42 shop objects, refunds, containers, terrain collision, backups, input dispatch and HUD selection. Reports and actual game screenshots are written to a fresh `Saved/verify-XXXXXXXX` directory; user saves are not used. The test checker rejects any failed assertion.

Use the existing five-scene `capture` mode separately to compare spring, autumn rain, winter bench, summer pergola and birdbath views at native 1440p. See `Previews/Starter.md` for the completed run, screenshots and limitations.

Before expanding the world, play the complete loop by hand: move and double-jump over the practice course; grow two cosmos; prune, gather and deliver; buy, rotate, move and refund a chair; pack/replant a living pot; rake/hoe and undo; quit and resume. Judge mouse feel, audio, readability and moving-camera foliage blending. Automated input and fixed-view GPU captures do not replace that playtest or establish the garden-wide 60 FPS goal.

The renderer uses native-resolution FXAA and disables motion blur. It avoids history trails on moving fine detail. The starter camera checks eight neighbours before softening isolated dark pixels. This runs before the journal and can be switched off under Settings → Dark speckle filter. Disabling stochastic shadow penumbrae and short-range Lumen occlusion also cuts noise, at the cost of harder shadow edges. Very thin leaves and distant shadows can still shimmer. The eight-second front has two strong surges, a smaller reverse bend and a pause. Full-height flexible stems can move about 17 cm downwind. Pumpkin fruit and stiff succulents stay still.

The placement preview accounts for the mature canopy. The catalogue derives separate spread estimates near the rail, at sign height and above taller objects from the mesh vertices. A wind allowance protects moving plants. Placement and transplant checks reject conflicts with timber, signs, pumpkins and furniture. Existing crowded roots retain their coordinates and grow with a narrower spread if needed. This is a conservative footprint model. Soft leaves between ordinary plants can still overlap, and it does not simulate contact between individual leaves.
