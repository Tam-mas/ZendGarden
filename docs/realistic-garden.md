# Zend Garden · After Rain

**A proposal for a realistic desktop edition** · 14 December 2026 · Based on [the reviewed game](https://github.com/Tam-mas/ZendGarden/tree/60d8a88145389cdbfeee7c17ddb86eef3dddb7cd)

![Morning light on pink cosmos, poppies and lavender beside the cottage, with the lake visible over the wall](images/lakeside-concept.png)

*Morning at The Beginning, based on [the current game view](images/garden.png). Both illustrations are AI-generated concept art. No Unreal build is pictured.*

**Build one garden worth sitting in.** Start with the view from the cottage door. A path curves around a bed you planted, a little bare earth waits beside the watering can, and the gap you left between two trees frames the lake. The most important thing in the picture is that gap. You made it.

I would keep the existing Godot game available on the web and make a small, separately downloadable Unreal Engine 5.9 experiment for desktop. The decision to expand it should come after people have planted, moved, watered and revisited this one bed. A beautiful fly-through would answer only half the question.

## One visit

The shower has just passed. A gutter still drips onto the rim of a terracotta pot. You hear the drop twice, then a longer pause. The far side of the valley is in sunlight.

You have five minutes. From the bench you notice that the lavender hides the pink cosmos when you sit down. You pin the view, walk over and lift one clump. A small inset shows the same view from the bench as you move it. You put the lavender a little farther up the slope. The lake appears between the stems. You can put everything back with one undo.

You run a finger of creeping thyme along the path. The can tips. A loose fan of drops darkens the dusty strip at the edge first, then disappears into the soil. The pitch changes as the spray crosses a stone. A bent flower sheds one heavy drop and rises slowly. The whole sweep takes one gesture.

You sit down. The inset disappears. A bee works its way up a lavender spike and leaves through the gap. You can close the game here. When you return, the garden is exactly where you left it.

## The birdbath walk

Turn right at the cottage bed. The path dips under a timber arbour and disappears behind a Japanese maple. A stone birdbath sits just left of centre, its rim crossing the line of the lake. Behind it a bench tucks under the crooked arm of a flowering tree. Willow strands hang into the gap between the two canopies. **This is the first view to build twice, in the same garden.**

In spring a blue fairywren lands on the rim. Its feet break the reflection of a pink branch. By late autumn that same branch is nearly bare. A maple leaf turns on the water. The small sound that makes you look up this time is a raindrop hitting the bowl.

The two references pair spring with morning and autumn with dusk. Separate those decisions. The change in daylight reveals the path. The change in plants reveals the year.

| What stays in place | Spring morning | Late autumn at blue hour |
| --- | --- | --- |
| Branch fork above the bench | Blossoms along short spurs, small green leaves, petals caught between the slats | Fine dark twigs against the sky, a few curled leaves and droplets held at their tips |
| Stone basin, moss and chipped lip | A bird steps into the shallows. Concentric ripples nudge floating petals. | A single red leaf catches against the lip. A drip breaks the reflection of the ridge. |
| Willow, maple and the bend in the path | Long pale willow shoots frame a dense burgundy maple. White flowers climb the lattice. | The willow thins to ochre threads. Scarlet gaps reveal the structure of the maple and the bare vine. |
| Irregular flagstones and planting pockets | Daisies spill onto the edges. A few stones hold sky reflections from an earlier shower. | Seed heads bow over wet joints. One low lamp grazes the grass and a hanging lamp marks the turn. Ferns hold their green. |

**Let the player make the difference.** Place two native plants such as lomandra and correa near the bench. Leave a sight line to the bath. The [existing wildlife rules](../scripts/garden.gd) already make a fairy wren eligible with two native plants. The [bath routine](../scripts/bath_life.gd) currently cycles a songbird and a native bird. Connect the two so a visiting wren can choose an empty rim, bathe and slip back into cover. Let it leave without a popup. A player who misses the visit has lost nothing.

In autumn, try hanging a lamp from the beam, then kneel beside the lower light and turn it until the edge of the path reads clearly. Save that composition. If the player removes the lamp, it should stay gone next autumn. Seasons can reveal a design choice without making it on the player's behalf.

### Build one place that remembers

- **In Blender**, model the tree bare first. Keep a distinctive fork above the bench, exposed roots around the stones and one crooked maple limb over the arbour. Attach buds, flowers and leaves to repeatable points along those branches. Give the birdbath a real shallow bowl, a waterline and several valid footholds. Model the beam hook and vine separately so a player can move the lamp.
- **In Unreal**, keep the same trunks, branch structure, stone joints, soil edits and furniture transforms all year. Map the existing [12-day seasons](../scripts/climate.gd) to species-specific curves for blossom, leaf cover, colour and seed heads. Stagger nearby plants using the saved shape seed. Summer closes the canopy. Winter exposes the branches and the low evergreen planting. Pruning remains visible when leaves fall.
- **Let weather and light vary independently.** Use recent rainfall for wetness, wind direction for the side of a step that catches fallen leaves and sun angle for the [dusk lights](../scripts/night_lights.gd). Keep a dry autumn afternoon possible. A spring evening should light the same lamps. Trigger the ripple and soft impact from the same contact point, whether a foot or a drop touched the water.
- **Test the illusion.** Pin the path camera and capture spring and autumn at both morning and dusk, with identical weather and a fixed lens. In a rapid switch the rim, bench slats, branch forks and individual stones must stay registered. Then move the bath, prune a limb and remove a lamp. Preview all four seasons, cancel, save and reload. Confirm the edits persist, the bird targets the new rim and the preview spent no time or inventory.

## What the current game gets right

The [catalogue](../scripts/catalogue.gd) and game assets contain **299 species**, including garlic at ID 298. The README still counts 298. There are also [ten eastern habitats and 18 local collection plants](../assets/areas/layout.json), [28 breeding profiles](../scripts/plant_breeding.gd), a separate Challenge Garden and a [mountain forest with 28,869 trees](../art_source/landscape_validation.json). The opportunity is to make the differences between these things easier to see, hear and influence.

| What I saw in the game and its captures | What I would change |
| --- | --- |
| The pale ribbon of lake between wooded slopes is recognisable even in a small image. Repeated tree silhouettes and evenly lit ridges flatten the distance. | Keep the valley profile. Group trees by shelter, slope and aspect. Let mist settle in the saddles. Keep the quietest part of the sky and water above the bed. |
| Four planting layers can share a spot. In a crowded bed the bare soil, trunk bases and flower stems can look disconnected. | Give the ground a history. Show root flares, old leaf litter, fine stems leaning towards a clearing and a soft edge where thyme meets gravel. Leave some soil clear for the next action. |
| While watering, the can, aiming circle, plot summary, plant details and instructions can all compete for attention. The existing [Enjoy the view](../scripts/clear_view.gd) mode clears the frame beautifully. | Take the quiet view as the starting point. Bring up one small target label on focus, keep the full guide a button away and let players pin the existing readouts. Make the spray land exactly where care is applied. |
| The [Moon Garden](../scripts/garden_areas.gd) already has opening flowers, controllable lamps and a pool. The [soundscape](../scripts/soundscape.gd) already changes by place and weather. | Let the player shape a small performance. Dim the lamps to bring out the sky in the water. Hear a moth against the shade, then give the scene a few seconds of silence. |

In one Godot 4.7.2 Forward+ smoke run on the RTX 3060, the game reported 43 fps in the walking view and 25 fps in the 142-plant view. These are momentary readings from different scenes. Use them to pick stress cases. A repeatable walk will give a better basis for comparing engines.

Keep Free Garden forgiving. Time stops on exit. Missing a visit costs nothing. Watering offers its familiar growth bonus. Keep requests optional, preserve safe moves and make every new care gesture skippable. Keep the extra demands of irrigation, weeds and seasonal deliveries in the separate Challenge save.

## A garden made of views

**An anchor for each design.** Let players remember a view from any seat or standing spot, including the camera height and lens. When arranging plants, toggle between today, mature height and a chosen season. Run this on a copy of the scene. Previewing autumn never ages a plant, spends petals, rolls a new cultivar or advances an order. Closing the preview restores the exact light and clock. A returning player can dissolve between two saved photographs of the same view.

**Plant in drifts.** One tap still plants one thing. Draw a curved ribbon to preview a group with irregular spacing, a count and a cost. Keep the existing 40 cm grid and four layers for the underlying rules. Vary the foliage inside each footprint, keep stems rooted and reserve paths. Show skipped positions before committing. One undo restores the plants, seeds and petals for the entire gesture. A pair of taps can define a sweep for players who find dragging difficult.

**Notice, then intervene.** A canopy preview shows where shade travels. In Fern Gully, open a gap, watch a sliver of sun cross the moss, then choose whether to keep it. At the potting bench, compare four siblings in the same light, turn a leaf over and preserve an unusual edge under a name of your own. A dated cutting or a photograph can mark progress without a streak or score.

**Let people be still.** Keep the existing clock and morning skip. Offer a longer golden hour and a pause for sitting. Wind, wildlife and water can continue while growth and requests are paused. Keep a motion-reduced option with instant transitions, no camera sway, adjustable field of view, static focus, readable high-contrast targeting and independent nature, tool and music levels. No dramatic camera takeover when a flower opens.

![White trumpet flowers on a willow hoop beside a round reflecting pool, two low lamps and layered blue mountains](images/moon-garden-concept.png)

*Blue hour at the Moon Garden. The second lighting target tests whether the path, petals and water are still legible with the torch off.*

### Give each walk its own reason

| Place | What to look or listen for | One new choice |
| --- | --- | --- |
| Reedwater Garden | The reflected sky breaks into strips between reeds. | Thin a stand to leave a landing place for a dragonfly. |
| Fern Gully | Drips move from the tall fronds to the low ones. | Frame one patch of morning light with a canopy opening. |
| Limestone Terraces | Pale stone dries first on the ridges. | Tuck an offset in a crevice and let the rosette fill its shape. |
| Pollinator Meadow | A low hum moves along the flowering edge. | Preview gaps in bloom across the year and fill one with a drift. |
| Orchard Clearing | Blossom shadows give way to the weight of fruit. | Train a branch along a wire to keep the path open. |
| Walled Kitchen Garden | Evening sun lingers on the warm brickwork. | Plan a succession of crops with a transparent next-season view. |
| Old Glasshouse | Heavy drops run down the panes during rain. | Crack the roof vent and hear the rain change as the glass clears. |
| Stream Garden | A little rush of water arrives after the gate opens. | Divert a runnel past a stone and tune the sound from a seat. |
| Alpine Lookout | Low grasses show where the wind spills over the ridge. | Place a shelter stone and watch the movement soften behind it. |
| Moon Garden | A white trumpet uncurls at dusk beside its reflection. | Aim two small pools of light so the path is clear and the water stays dark. |

## Making the picture playable

### Blender is the botanical workshop

1. **Start with a real scale test.** Match the 1.62 m standing camera in [garden.gd](../scripts/garden.gd). Block out the cottage edge, wall, lake horizon, seat, path and bed before sculpting anything. Compare an overcast view with the reference from the same lens. If the composition needs a sunset to work, adjust the planting and sight lines.
2. **Build a family of plants.** Use the [botanical manifest](../art_source/botanical_manifest.json), [young stages](../art_source/plant_growth_manifest.json) and editable Blender masters as references. Author one convincing stem, bud, flower head, seed head and several leaves per species. Geometry Nodes can distribute them along a branching structure with stable seeds, an exposed side and a sheltered side. Keep several ages on one plant. Save the graph, source photographs with permissions, scale and seeds.
3. **Make the close view hold up.** Model folds, thickness at petal bases, torn tips and the join between leaf and stem. Bake fine veins and surface roughness. Use a transmission mask for backlit foliage and restrained variation within a species. Wet soil darkens, granite catches a grazing highlight and a fuzzy leaf beads water differently. Avoid a uniform glossy layer over the scene.
4. **Make exports repeatable.** Apply transforms, place the root at soil level, record attachment pivots and wind weights separately and export with a species/stage manifest. Check one metre, forward direction, normals and material slots in Unreal. Rebuild the materials there. Keep a Cycles reference beside the real-time close-up, particularly in grey light. Test all stages under wind, selection and pruning. The [recent cap and fruit fix](../tests/plant_attachments.gd) shows why a material or batch change can break a convincing plant.

### Where the two suggested tools fit

| Tool | Decision | First trial |
| --- | --- | --- |
| [ProcThreeTree / TreeGen Studio](https://github.com/SamG-Coder/ProcThreeTree) | **Use for the woodland trial.** It offers seeded tree generation, detail levels, wind data and Blender and Unreal import paths. Keep the player-grown orchard and trees beside the bench under direct art control. | Make four tree forms with three seeds each. Compare the same 100 placements using conventional instanced levels of detail and the Unreal Nanite export. Check crown repetition, backlighting, wind, shadow cost and shimmer while walking. Retain the recipes and licence notices. |
| [Sculta](https://github.com/wrong-nebula/sculta) | **Optional for hard surfaces.** Its author reports token savings on modelling tasks. Those results do not establish savings for flowering, rigging or textured foliage. Keep Blender as the editable source of the living garden. | Try a pot with a rolled lip and drainage hole. Compare time, corrections, tokens and usable UVs through the final export. Use it offline only if that whole task becomes cheaper. Keep the original recipe. |

These are proposed trials. Neither tool is a runtime dependency. Compare TreeGen with [Epic’s procedural vegetation tools](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-in-unreal-engine) on the same slope before committing to an importer.

### Unreal Engine owns the experience

| System | First implementation | What to protect |
| --- | --- | --- |
| Garden state | A C++ subsystem stores stable specimen IDs, species, plot, position, orientation, shape seed, age, water, cuts, height and cultivar references. Data Assets map species and stages to art. Blueprints choreograph the can, bench and garden responses. | A draw instance can disappear or change detail without changing the plant. Update growth on garden time and care events, independently of frame rate. |
| Ground and woodland | Landscape for distant slopes, editable height patches for tended beds, splines for paths. Use [PCG](https://dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-framework-in-unreal-engine) for scenery with exclusion masks for paths, player plots and protected views. | Rebuilding a hill must never move a planted tree or fill a clearing the player made. Local edits update only the affected patch. |
| Plants | Within reach, keep full stems, petals and local bending. Group the next band by mesh and material in spatial cells, passing variation as per-instance data. Use distant canopy clusters with simplified wind. Promote the focused specimen without drawing it twice. | Keep the [existing spatial targeting and batching lessons](dense-garden-performance.md). Avoid one ticking actor per plant. Compare masked leaves with geometry in motion before choosing. |
| Light and weather | Dynamic sun and sky, height fog and a restrained [Lumen](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine) quality setting. Test Nanite first on the stone wall and trunks. Offer cheaper indirect light, shadows and reflections. | Lock a comfortable exposure range between sky and soil. Keep the ground legible at night. Reserve shallow focus for the optional camera. |
| Water and sound | Use the same swept footprint for watering logic, a fading soil moisture mask, Niagara droplets and the sound of impact. Mix close, directional sounds over the existing ambient layers. | A dry patch, a leaf and stone should sound different. Limit active droplets and voices. A player who turns effects off still gets identical watering and clear feedback. |

### Protect the gardens people already have

Treat this as a port of behaviour. Keep the [Godot save reader](../scripts/save_format.gd) and [plot migration](../scripts/area_catalogue.gd) as the reference. Start with small synthetic JSON examples from versions 1–4. Read a **copy**, validate it, show a summary and write a separate desktop save. Keep Free and Challenge distinct. Never overwrite browser storage. Refuse an incomplete import with a list of unsupported items before creating a playable save.

For the coordinate test, map Godot right, up and forward to Unreal right, up and forward. With a common origin, Godot metres `(x, y, z)` become Unreal centimetres `(-100z, 100x, 100y)`. Recover ground height from the saved terrain for horizontal pairs. Check the facing of a bench and a sign, a plant inside a raised container, a graft and an old expansion. Compare plant counts, locations, heights, parentage, inventory and the next morning’s growth after two reloads. Keep the original file and unknown fields intact. No promise of import support until these pass.

Keep Unreal, generated caches and build products outside the Godot project. Follow [Epic’s Linux guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/linux-development-quickstart-for-unreal-engine) and put the editor, project, staging area and [derived data](https://dev.epicgames.com/documentation/unreal-engine/using-derived-data-cache-in-unreal-engine?lang=en-US) on the development SSD. Verify cache destinations in the startup log and check free space after the first shader build.

Before sharing a build, check [Zend Garden’s licence, especially section 4](../LICENSE) alongside [Epic’s 5.9 terms](https://github.com/UnrealEngine/UnrealEngine/blob/5.9.0-release/LICENSE.txt). Keep the game free to play, publish covered editable sources and preserve independent notices. Keep engine code separate. Check rights to redistribute editable scans, sounds and textures before adopting them. Resolve any conflict with the rights holders before release.

## What to build first

Use one **12 × 12 metre** playable patch and a borrowed view of the valley. The cottage bed and the birdbath walk are two camera angles within that patch. Start with eight playable species. Cosmos, lavender and daisy carry the colour. Creeping thyme tests the path edge, lomandra and correa invite native visitors, cherry blossom tests seasonal structure and cornflower tests breeding. Stage the willow, maple, climbing vine and ferns as scenery for the first trial. Use one apple and one pink oyster as separate attachment tests before scaling up.

| Milestone | Deliverable | Decision to continue |
| --- | --- | --- |
| 1 · The view | One walk from door to bench past the bath, matched Godot and Unreal cameras, then a finished square metre of petals, soil, stone and water. | The four seasonal comparison shots hold their composition. The path remains legible in rain and the bath reflects the correct branch. |
| 2 · The gesture | Plant, water, move, undo, sit, skip to morning, save and reopen. Add the pinned seat view. | A new player can tell what was watered with the panels hidden. Moving a plant changes the view immediately. Undo and reload preserve its identity. |
| 3 · The full bed | Eight species, a repeatable rain shower, a fairywren at the bath, a visiting bee, light wind and the tree comparison. | Test a sparse bed, 142 layered plants and a synthetic 1,739-plant garden on the same walking route. Measure frame times, memory, shader hitches and selection latency. |
| 4 · The return | A second lighting study at the Moon Garden pool, one named cornflower family and before/after photographs. | Give players ten minutes without objectives. Ask what they changed, what they noticed and where they would return. Watch whether they choose to sit or replant without a prompt. |

**Performance targets, still to be measured in Unreal.** Aim for 60 fps at 1440p on the RTX 5070 Ti and a stable 30 fps at 1080p on the RTX 3060, allowing upscaling and reduced lighting on the latter. Record internal resolution and 95th-percentile frame times against 16.7 and 33.3 ms budgets in packaged builds. Measure cold and warm walks with tools active. Verify the actual display GPU first. On this workstation the Godot session used the 3060 and the 5070 Ti could not present to that window.

If a crowded garden stutters, simplify distant shadows, woodland movement and reflections first. Preserve the flower in the player's hand. If people enjoy the seat preview and planting tools but the desktop costs outweigh the visual gain, take those interactions back to Godot. Expand to all ten habitats only once the small garden earns the extra work.
