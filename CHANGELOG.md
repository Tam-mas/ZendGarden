### [2026-12-30 22:10] Changed

**Tech** — Equip the Unreal pruners in single-branch mode. Project the actual saved cut interval onto the view, brighten the selected tissue and extend the picking ray to ten metres. Include the landmark maple’s four boughs.

**Dev** — Exercise a whole cut, undo and a partial cut on a mature apple tree. Select broad mode explicitly in the area pruning tests.

**Plain** — Press 4 and aim along a branch. A gold cross marks the cut. Hold Alt to shorten it, R for an area cut or Z to undo.

**Why** — Make it clear which part will disappear before the gardener clicks.

### [2026-12-30 22:09] Added

**Tech** — Start Unreal in an independently saved home garden. Track the first flower by plant ID, remember optional suggestions and store painted 4 m tiles in version 7. Preserve the collection’s existing save and previous versions.

**Dev** — Cover the welcome gift, early exploration, undo, protected roots, invalid data and round trips in native tests. Add a disposable home replay with camera captures and travel between saves.

**Plain** — Plant in the opening beside the birdbath, visit the orchard or wander down to the pond. Grow any flower for Jun. Drag the bed tool to shape soil and gravel or return an area to grass.

**Why** — Give the player a living place to start, room to make it their own and a way to learn at their own pace.

### [2026-12-30 21:05] Changed

**Tech** — Rebuild the trunks on 35 Unreal varieties at three ages. Wrap five existing bark colour and normal map pairs around a continuous surface. Keep the original shoot axes and save IDs, then recalculate planting clearances.

**Dev** — Check trunk seams, wood and foliage boundaries, root depth and saved partial cuts. Add nine matched Unreal cameras and a short film along Palm Walk.

**Plain** — Look for broad roots on the kapok, narrower forks beneath the walking palm and old leaf scars on tree ferns. Follow the grain of the bark up into the branches.

**Why** — Remove the horizontal bands and straight, blunt roots that stood out at eye level on Cedar Walk and Palm Walk.

### [2026-12-30 20:25] Changed

**Tech** — Adapt four USGS 3DEP elevation windows from three tiles to a continuous 360° garden backdrop. Keep the survey downloads optional and ship the generated meshes and textures.

**Dev** — Divide the distant terrain into sixteen sections for view culling. Check the winding, shared edge normals and texture continuity. Add four standing cameras and a 288-frame mountain tour.

**Plain** — Look across the garden to see Yosemite granite, snow on the high peaks and darker woodland below.

**Why** — Give each walk a recognisable skyline and make the mountains feel larger than the trees at their feet.

### [2026-12-30 19:19] Added

**Tech** — Extend the Unreal garden to 104 × 124 m, migrate version 5 saves to version 6, preserve shoot IDs and add a fifth favourites bank. Use a second mesh at distance for dense rows of curved foliage. Add native migration coverage and plant and mountain camera tests.

**Dev** — Build 246 new stage meshes with removable organs, including fruiting boughs derived from ProcThreeTree. Vary crown depth, arch and fruit length in the earlier terrace collection. Replace the alpine height profile with offset divides, cut slopes, scree, fractured beds and patchy snow.

**Plain** — Find 82 more varieties on Cedar Walk and Palm Walk, each at three ages. Use the seed journal to find all 302 plants from the original game.

**Why** — Make the whole collection easy to compare in one growing garden and give the surrounding mountains a stronger sense of scale.

### [2026-12-30 18:39] Added

**Tech:** Expand the Unreal starter to 225 varieties and 675 cultivated specimens. Import shoot coordinates into UV1, pack repeatable cuts in instance data, and migrate starter saves from versions 1–4 to version 5. Index bed queries, batch instance uploads and limit fine detail at distance.

**Dev:** Add fitted bare hands, a jointed gardener with a collision-aware camera, animated koi and planted alpine shelves. Derive 100 additions from 56 shared botanical forms with individual dimensions and pigments. Reuse original Godot portraits and care rules. Add a scripted 696-frame replay, grid benchmark, save fixtures and 100 new bed checks.

**Plain:** Press V to follow the gardener or N to change gloves. Hold Alt while pruning a single branch to place the cut. Visit the two new planting rows on each side of the garden and look for koi under the lilies.

**Why:** Give the player more control over shaping a plant and a closer look at the garden as they walk through it.

### [2026-12-30 17:15] Added

**Tech:** Fit moving gardening gloves and sleeves to every first-person implement. Extend individual pruning to all 125 mature varieties and the wild starter specimens.

**Dev:** Assign connected organs from ProcThreeTree meshes, including six new crown flowers on the barrel cactus. Preserve the earlier shoot order and starter save format. Cache pick segments, reject distant plants before testing stems and update the selected instance directly. Reuse mounted equipment and tune indirect lighting, fog and clouds. Add full-catalogue and 24 fps Unreal replays.

**Plain:** See your gardener’s hands wrap around each tool. Shape ferns, trim the outer leaves of a lettuce or take a single mushroom from a cluster. The golden preview shows what will come away.

**Why:** Make it easier to shape a garden one small cut at a time and see what each tool is doing.

### [2026-12-30 16:02] Added

**Tech:** Added animated first-person tools, selective pruning on 45 varieties, volumetric clouds, moving ground mist and more detailed plants and woodland in Unreal.

**Dev:** Store shoot membership in a second UV channel and pass the cut and hover state through instanced materials. Keep the broad pruning action alongside saved cuts in starter plot version 4. Read versions 1–3. Add a 156-frame tool replay, a save migration test and triangle membership checks. Prevent detached trace servers from keeping the launcher locked.

**Plain:** Press 4 to equip the pruners. Press R to pick one golden shoot and click to remove it, or press R again to return to the pruning square. Watch the watering can tip and shadows travel over the lawn.

**Why:** Give players more control over plant shapes and bring a sense of movement to quiet moments in the garden.

### [2026-12-30 15:11] Added

**Tech:** Remodelled open flowers across 31 varieties in the Unreal garden and rebuilt the landscape, sky and ground materials.

**Dev:** Resample ProcThreeTree flower surfaces in a stable frame and wrap each rim in proportion to its physical width. Add tests for flipped normals, the terrain and the 40-view replay. Place small mounds at bed roots. Use a drifting cloud layer with precomputed directional lighting, three irregular belts of alpine terrain and lighter distant tree silhouettes. Limit shadow animation at distance and reduce reflection tracing resolution.

**Plain:** Look for softer curves on tulips and peonies, the soil gathered around their roots and grass between the paths. Follow the clouds over the woods and watch the last sunlight reach the pond.

**Why:** Let players enjoy the flowers from a few centimetres away and the mountain scenery from across the garden.

### [2026-12-30 14:36] Added

**Tech:** Extended Unreal plant modelling to 25 more varieties, generated alternative crowns for six woody species and reduced the cost of distant planted borders.

**Dev:** Reshape ProcThreeTree petal and leaf grids, bake local canopy shade, vary wax and surface wear and trace short contact shadows. Keep alternate branches with the saved plant ID, check both forms for clearance and share field placement across near and far meshes. Compare 31 specimens and four timed garden views in the petal replay.

**Plain:** Look for the folds in a tulip, the red tips of hens and chicks and the different shapes of two Japanese maples. Watch a dahlia open over two mornings in the new gallery.

**Why:** Give each species a more distinctive shape up close and keep the walk through planted beds responsive.

### [2026-12-30 14:12] Added

**Tech:** Rebuilt close-up flowers, foliage and fruit for the Unreal garden and added a camera-matched performance replay.

**Dev:** Derive near-field petals, fruit skins, distant stands and lawn cover from the checked-in botanical assets. Share a seeded bend across stems, leaves and fruit. Cache unchanged clearance and lawn work, and reduce mesh detail with distance. Keep seasonal materials alive between object studies. Add an optional garbage collection regression run, growth footage and a 20-view comparison gallery.

**Plain:** Watch the outer petals of a rose unfold. Find individual lilac flowers, small freckles on pears and clover growing between grass blades.

**Why:** Give players details worth examining up close while keeping the full garden responsive as they walk between beds.

### [2026-12-30 13:34] Added

**Tech:** Rebuilt the Unreal garden workshop and shop photography, refined orchard fruit and flowering shrubs, rounded the pond rocks and planted the distant hills.

**Dev:** Assemble 42 placeable designs from material-specific meshes. Preserve the original 16 save IDs and prices. Add 26 display items, six bench tools, light sources and open passages through five structures. Refine seven ProcThreeTree species through all three stages. Bake far woodland from ProcThreeTree stands and distribute 9,795 instances. UE 5.9 compiled. Standalone checks, sanitizers, release 86 notice, 297 workshop checks, 68 close-ups, six journal pages, camera sweeps, five seasonal scenes and nine historical assemblies passed. The concurrent RTX 3060 spring and rain runs at 1440p averaged 15.88 and 12.66 fps. Vulkan still warned about unfreed resources at shutdown. Equipment automation and custom sign lettering remain outside this visual pass.

**Plain:** Browse real garden photos in the shop, place a cedar swing, follow the lanterns or walk through a gazebo. Look for a smoother apple skin, looser sprays of blossom and woodland beyond the garden fence.

**Why:** Let players judge the scale and finish of the furnishings in the same light they see in the garden.

### [2026-12-30 12:58] Fixed

**Tech:** Reproportioned the thirteen planted tree species and rebuilt Willow Water in Unreal.

**Dev:** Replace the 3.6 m height cap and 1.35 m horizontal clamp with individual ProcThreeTree recipes. Grow slimmer young trunks into mature trees with species-specific branching. Measure stem and foliage clearance below furniture height. Build an irregular pond basin, water shader, rock bank, lilies, grasses and illuminated stone lantern. Keep the shop ID, price, footprint and saved anchor. UE 5.9 compiled. Strict tests, sanitizers, art validation, the isolated release 85 notice and a read-only 393-plant save round trip passed. Both NVIDIA cards passed 51 focused checks and captured 21 views each. Vulkan reported two buffer warnings on each shutdown. This pass adds geometry and does not establish a new performance baseline.

**Plain:** Follow the orchard path past the flowering cherry and silver birches. The gum trees now rise above the garden. Visit the pond at dusk for a warm reflection among lilies, grasses and wet stones.

**Why:** Give planted trees a believable scale through growth and blend the pond into its surroundings.

### [2026-12-30 12:26] Added

**Tech:** Full Unreal home garden playtest, eighty more ProcThreeTree varieties, redesigned photo journal and a camera filter for isolated dark speckles.

**Dev:** Connect four home walks over 104 × 88 metres. Expand to 125 labelled beds and 375 growth forms covering 120 of the 302 original catalogue entries. Migrate old baskets and favourites, install the outer beds and gifts once, and retain backup recovery. Add ten placeable objects, two tool displays, seed directions and three HUD options. Disable stochastic shadow sampling and short-range Lumen occlusion. Apply a spatial filter before the UI. Matched camera pans recorded 52.92% fewer isolated dark samples at 900p. Some shimmer and harder shadows remain. UE 5.9 compilation, strict tests, ASan/UBSan, 574 source meshes, 804 gameplay checks, seven restart checks, six journal pages, all five seasonal scenes and the release 84 Godot notice passed. Concurrent 1440p RTX 3060 tests missed the garden-wide frame target. Vulkan reported buffer warnings during shutdown.

**Plain:** Explore the new walks, look up a plant in the journal and follow directions to three growing examples. Visit the lily pond, inspect the tools and try a lighter HUD for an unobstructed view. Moving the camera should show fewer dark speckles.

**Why:** Let players try the home garden at a larger scale, find plants by name and see how the controls and visuals feel in a more populated garden.

### [2026-12-30 11:12] Fixed

**Tech:** Sharper Unreal foliage and wildlife, travelling gusts, detailed starter ground and planting clearance.

**Dev:** Use native FXAA and disable motion blur. Remove the persistent temporal stipple between plant forms and animate rooted solid forms during growth. Add a double gust and rebound, curved grass tufts, shallow lawn relief, irregular slate, raised loam and knotted cedar. Measure mature plant envelopes for placement around solids and lift pumpkin leaves clear of fruit. Preserve saved roots by narrowing crowded plants. The UE 5.9 build, strict tests, sanitizers, 231-mesh validation, 148 gameplay checks, seven reload checks, 181 growth frames, all five GPU scenes and the isolated release-83 notice test passed. The 1440p runs overlapped other work and missed the 60 FPS goal in several views. Two Vulkan buffer warnings remain at shutdown.

**Plain:** Flowers hold a clearer shape as they grow. Watch a gust bend the grass twice before it settles. Look for weathered stones, knots in the planter boards and loose soil around the roots. The planting guide leaves more space around signs, furniture and pumpkins.

**Why:** Keep moving garden details readable at close range and reduce clipping as plants fill out.

### [2026-12-30 10:10] Added

**Tech:** Expanded Unreal starter collection, original-style photo interface, woodland scenery and intermittent plant wind.

**Dev:** Expand the playable area to 40 × 32 metres and append twenty original-catalogue species without changing existing IDs. Install sixty living examples in labelled beds at three growth stages; preserve smooth growth and add woody companions for five shrubs. Migrate starter v1 saves to v2 with favourites, recent seeds, wind and one-time exhibition state. Restore supported desktop Godot interface artwork and photographs in Slate, with seeds, search, categories, favourites, shop, orders, guide and settings. Generate ground maps and fuller forest trees with pinned ProcThreeTree, soften four irregular ridges and add rooted spatial gusts. Cache distant-tree shadows and stop their vertex wind beyond 25 metres. Add incremental asset imports, bind the registered UE_5.9 installation and publish collection/interface/wind review media. UE5.9 compilation, strict source/model tests, ASan/UBSan, 141 native gameplay/input checks, 7 fresh-process reload checks, all five broad GPU scenes and the isolated release-82 Godot notice test passed. Source validation covers 217 meshes and 135 botanical forms. Blender OptiX used both NVIDIA GPUs. Final native-1440p scene averages were 37.07–89.01 FPS; the 60 FPS target remains unmet. Record the installed-engine Concert initialization diagnostic and Vulkan shutdown warnings separately from passing project assertions. Preserve the user's existing starter save and its backup.

**Plain:** Explore a larger starter garden with twenty more kinds of plants, each shown at three growing sizes. Browse familiar plant photographs and wooden menus, tend the collection, and watch occasional breezes cross a greener garden beneath fuller trees and softer mountains. Your existing plants and progress carry forward.

**Why:** Make the wider botanical collection and familiar gardening interface available for hands-on Unreal playtesting before expanding the rest of the world.

### [2026-12-30 00:23] Added

**Tech:** Playable Unreal starter area with Godot-derived gardening mechanics, character collision, shop placement and protected persistence.

**Dev:** Make the starter character the default while retaining the earlier scene/capture mode. Add three labelled beds, a free plantable pot, wild picking fixtures, a potting bench, ramp/steps and a bounded terrain patch. Clip four existing lawn meshes around work areas without changing the original scenes. Bridge all 25 stable Unreal species to current Godot maturity, habitat, season and care profiles, with explicit defaults for four new low ferns. Add gathering/regrowth, pruning/recovery, layered planting, basket requests and reserved spare sales, six purchasable objects, five upgrades, live container storage, raking/hoeing, undo, readable menus, torch and seated view. Persist rich state and player pose in a separate validated Starter.plot with atomic replacement, backup recovery and damaged-file protection. Add strict model/parser tests, input/runtime automation, fresh-process reload verification and a nine-view review gallery. Unreal 5.9 compiled; standalone/art/import checks, ASan/UBSan, 83 gameplay/input assertions, 7 restart assertions, all five legacy GPU scenes and the isolated Godot update-notice test passed. Native-1440p scene averages were 39.95–94.61 FPS; the garden-wide 60 FPS target remains unmet. Document starter adaptations and remaining systems rather than claiming full Godot parity. Human feel/audio and moving-camera visual review remain a world-expansion gate.

**Plain:** Tend your first In Season garden: walk, sprint and double jump; plant, water, prune and gather; deliver a basket and buy furniture. Move planted pots, store their plants safely, rake paths and shape a small earth patch. Tab opens the garden book, and your starter progress saves separately from earlier gardens.

**Why:** Establish a playable and verifiable gardening loop in Unreal before building the larger world.

### [2026-12-29 23:25] Added

**Tech:** Continuous Unreal botanical growth, twenty additional species, object studies and a Godot starter-area parity plan.

**Dev:** Add a six-second retargetable growth presentation that eases scale and blends per-instance masked coverage across authored forms without editing model/save state. Preserve mature preview, undo and legacy v1 plots; write v2 plots with 25 stable plant IDs. Generate twenty additional named ProcThreeTree species (60 new forms), derive the runtime catalogue and expose all seeds through bracket-key browsing. Refine the birdbath and add chair, potting bench, clay planter, trough, raised bed and paving studies, alongside the existing bench and lantern. Align and vary timber grain per board, map stone/clay vessels cylindrically with split UV seams, and light the lantern study. Fix commandlet loading of the engine dithering material function. Add catalogue, object and fixed-camera motion capture modes, strict frame/model checks and reproducible galleries. Unreal 5.9 compiled; source/imported checks, all 89 views and two subsequent fourteen-view object/garden reruns passed. Five growth sequences contain 905 verified engine frames. Blender 5.2.2 used both NVIDIA GPUs; Unreal used the RTX 5070 Ti. Final native-1440p broad views averaged 39.92–93.94 FPS, still below the garden-wide 60 FPS/p95 goal. Record the original Godot mechanics and catalogue-mapping constraints for a bounded starter-area port before world expansion; those systems are not yet ported. Human input, moving-camera transitions and audio still need playtesting.

**Plain:** Watch plants gently grow between their young, developing and mature shapes. Browse twenty more flowers, ferns, grasses and crops, and inspect their growth and the garden furniture in new close-up galleries. Existing plants keep their progress.

**Why:** Make growth visible and gradual, build a broader botanical and object collection, and establish the original gardening loop as the gate for a larger Unreal world.

### [2026-12-29 22:35] Added

**Tech:** Authored plant growth forms, kneeling inspection and twenty-view Unreal studies.

**Dev:** Replace scaled adult-only player plants with three stage batches per species while preserving the plot format, seed IDs and saved growth. Generate ten young/developing meshes and matching atlases from pinned ProcThreeTree recipes; refine closed flower buds and retain complete leaf organs in the juvenile lavender crown. Record provenance and validate all 15 stage bounds. Keep transplant previews in the correct stage batch. Add smooth left-Ctrl kneeling, slower close inspection and a care readout with the next-morning growth forecast. Extend GPU captures to the five garden scenes and fifteen plant growth views, checking real watered morning progression, undo, mesh selection and restoration from mature preview. Refocus macro cameras with safe framing and f/16, publish labelled comparison sheets and an interactive gallery. Unreal 5.9 build/import, standalone checks, imported-asset checks and the final twenty-view run passed. Blender used both NVIDIA GPUs; Unreal used the RTX 5070 Ti. Uncapped 1440p averages were 41.17–96.15 FPS; the garden-wide 60 FPS/p95 target remains unmet. Human input and audio playtesting remain outstanding.

**Plain:** Watch buds, fuller clumps and unfurling fronds develop as you tend the garden. Kneel to inspect your plants and see what watering will bring the next morning.

**Why:** Young plants should have their own shapes, and close-up inspection should make growth and care easier to understand.

### [2026-12-29 22:00] Added

**Tech:** In Season transplant tool, material detail and five-scene Unreal verification.

**Dev:** Add tool 9 with an immutable move preview, matching wet-soil preview, cancellation and undo while preserving growth and watering state. Cover invalid moves in standalone tests and rendered preview restoration in the disposable capture sequence. Add stable per-instance ProcThreeTree leaf variation, texture-driven surface roughness, translucent fading birdbath ripples, seasonal sun elevation and winter rest for established flowering borders. Expand capture coverage to spring, autumn rain, winter bench, summer pergola and birdbath close-up. Record 600-frame timings, render scale, VSync and frame cap; retain the separate strict performance gate. Build and import passed on Unreal 5.9.0, and all five 2560 × 1440 captures and gameplay assertions passed on the RTX 5070 Ti. Native uncapped averages ranged from 41.16 to 97.47 FPS; the 60 FPS / p95 16.67 ms target remains unmet across the garden. Add actual Unreal previews and a reproducible scene report. Human input and audio playtesting remain outstanding.

**Plain:** Move a plant without losing its growth or water, preview its new place and undo freely. Stone and foliage show subtler variation, the birdbath ripple fades gently, and winter opens the view beneath bare trees.

**Why:** Make arranging the garden more forgiving and compare its materials and seasonal atmosphere from several real game viewpoints.

### [2026-12-29 21:08] Fixed

**Tech:** Unreal 5.9 build, material importer, Linux engine discovery and In Season wildlife.

**Dev:** Discover registered Linux engine installations, preserve explicit version selection, fix 5.9 JSON key conversion and random-range compilation, enable renderer-backed commandlet material compilation, correct scalar node properties, and configure Enhanced Input. Add offscreen capture arguments and a wren retreat with distance hysteresis and continuous flight when rerouting. Lift dusk skylight. Build and import succeeded with UE 5.9.0; the complete offscreen verification passed on the RTX 5070 Ti at 2560 × 1440. The 180-frame spring and autumn-rain samples averaged 58.54 and 49.95 FPS respectively; these preliminary figures include any caps or compilation and do not meet the 60 FPS target in both views. Standalone and imported-asset checks passed. Interactive controls and audio still need a human playtest.

**Plain:** The wren gives visitors space around the birdbath, and the dusk planting is easier to see.

**Why:** Make the garden build and render on the installed engine, and make quiet observation feel more responsive.

### [2026-12-29 20:11] Fixed

**Tech:** In Season stroke sampling, ProcThreeTree regeneration and Blender 5.2 preview lighting.

**Dev:** Sample cursor movement between frames at bounded intervals, preserve a single undo snapshot across a held gesture, and break interpolation when the cursor leaves reach. Add standalone tests for fast sweeps, watering, undo and invalid coordinates. Existing plot format is unchanged. Fix removed Blender 5 compositor nodes, rebalance the preview lighting and haze, and refresh spring and dusk studies. Regenerate all eight botanical recipes with ProcThreeTree; 19 botanical meshes, 22 texture images by pixels, and the layout matched the existing assets. Blender 5.2.2 OptiX renders used both NVIDIA cards. Unreal 5.7 was not found, so the editor build and Unreal captures remain unverified.

**Plain:** Fast planting and watering sweeps cover the ground more consistently, and the garden studies show clearer colour and surface detail.

**Why:** Gardening gestures should remain predictable even when frames are far apart.

### [2026-12-29 20:01] Added

**Tech:** Linux installation selection and desktop verification for the separate In Season prototype.

**Dev:** Detect compatible Unreal patches, keep Blender and Vulkan diagnostics separate, and exercise two timed garden states in a disposable plot. Add screenshot checks and preserve a local report for each run. Standalone tests and CPU preview checks passed. GPU rendering, the editor build and Unreal captures await a connected desktop.

**Plain:** One command checks the garden on a Linux desktop and saves the results locally.

**Why:** Make it possible to review what the game actually draws from the same viewpoint in two seasons.

### [2026-12-29 19:54] Added

**Tech:** Standalone Unreal development project under `unreal/`, Linux launcher and Blender scene studies.

**Dev:** Wire the In Season authoring assets to a first-person game mode, garden controls, fork selection, weather, a visiting wren and an isolated versioned plot. Add independent C++ and mesh checks. This prototype does not change the released Godot game or its update history. Engine build and gameplay verification remain pending.

**Plain:** The experimental lakeside garden has spring and autumn Blender previews and source for a walk from the planting bed to the bench.

**Why:** Try the same garden from up close and from a seat before committing to the full catalogue.

### [2026-11-04 07:40] Added

**Tech:** `GardenCatalogue.POTATO_IDS`, `art_source/build_potatoes.py`, `PLANTS.md` — three append-only potato varieties and a catalogue listing

**Dev:** Append Kennebec, Red Pontiac and Purple Majesty with tuber growth labels, distinct coloured tubers, authored mature and young models, seed portraits, and produce search and harvest support. Generate a grouped plant list from the live catalogue and link it from the README. Preserve earlier plant IDs and dismissal history; add player release 75 and catalogue, growth, harvest and save checks.

**Plain:** Grow three kinds of potatoes and browse a complete plant list by type.

**Why:** Give kitchen gardeners more choices and make the collection easy to explore on GitHub.

### [2026-10-20 18:38] Fixed

**Tech:** `GardenPlantBatches.rebuild` — preserve vertex-encoded mushroom and fruit attachments

**Dev:** Enable instance colours and initialise every MultiMesh slot to neutral white before drawing so Compatibility rendering cannot zero the vertex-colour bytes carrying attachment depth. Keep existing per-specimen custom shape data, growth materials, transforms and batching. Add real-renderer silhouette comparisons for all 20 mushrooms and 13 fruit trees during forming, ripening, the actual Prune action and hover/deselection, plus neutral-colour assertions and a Mesa/xvfb CI run. Preserve saves, authored assets and the in-game update log as requested.

**Plain:** Mushroom caps and fruit stay attached in busy gardens, including after pruning and when pointing at a plant.

**Why:** Prevent floating caps and sideways fruit without sacrificing dense-garden performance.

### [2026-10-19 19:47] Fixed

**Tech:** `Garden.report_clock_time`, `sessions.game_minutes`, statistics dashboards — actual garden-clock minutes including morning jumps

**Dev:** Track a distinct cumulative virtual-minute counter at the engine's 1,440-minutes-per-600-real-seconds rate, including incremental animated morning transitions across midnight and instant reduced-motion skips. Preserve real wall/simulation counters and their validation. Add a nullable D1 column, monotonic optional reporting compatible with existing clients, daily snapshot aggregation and explicit minute units in both dashboards. Convert older recorded simulation seconds as a lower bound, mark incomplete historical totals with ≥ and never invent missing morning jumps. Verify both transition paths, browser formatting, paused reporting, SQLite deduplication, and the actual exported Godot-to-browser bridge; retain the in-game update log as requested.

**Plain:** Statistics now show minutes progressed on the garden clock, including time skipped to the next morning.

**Why:** Make the figure match the passage of time players see in their gardens instead of showing real simulation minutes.

### [2026-10-19 19:33] Added

**Tech:** `GardenCatalogue.GARLIC_ID`, `art_source/build_garlic.py` — append-only garlic plant and authored growth assets

**Dev:** Append Allium sativum at ID 298 in Produce with a sun-loving cool-season profile, 12 watered growing days, 0.62 m display height, scientific-name search and bulb-forming/swelling labels. Export separate mature and young-stage GLBs, a packed editable Blender source and game-rendered portrait using the established PBR, wind and local growth anchors. Preserve earlier identities, saves and the in-game update log as requested.

**Plain:** Plant garlic with slender green leaves and a pale papery bulb, then gather it into your basket when it is ready.

**Why:** Add a familiar kitchen-garden crop that fits existing planting, growing and harvesting tools.

### [2026-10-19 19:32] Security

**Tech:** `server/public_activity.js`, `functions/api/activity.js`, `functions/api/session.js` — immutable daily publication and bounded server-timed telemetry

**Dev:** Store one atomic aggregate snapshot per UTC day, exclude today's starts and cap recorded time at the day boundary. Serve public reads through a canonical Cache API key with midnight expiry, no live-session fallback, no cleanup writes and uncached errors. Supply a scheduled publisher with only the D1 binding and no HTTP route. Reject nonzero initial duration, rebase delayed browser handshakes and enforce atomic shared budgets of 120 starts/6,000 reports per minute without visitor identifiers. Add two idempotent D1 tables, deployment instructions and cache, SQLite immutability/admission, forged-duration and offline-retry checks.

**Plain:** Shared statistics stay fixed for the day, and new visits cannot claim days of time before they were opened.

**Why:** Reduce activity inference, repeated database work and easy inflation of the public statistics.

### [2026-10-19 17:01] Added

**Tech:** `functions/api/activity.js`, `web/activity.html` — public, cached aggregate garden activity

**Dev:** Add a production-only GET endpoint and linked public page that expose fixed 90-day aggregate visit, duration, session-length and broad device totals without authentication. Exclude response-generation time, current/recent activity, daily cohorts, update-version results and all raw session data; retain the private no-store owner dashboard. Cache the aggregate response at the edge for one day and keep the D1 database server-only.

**Plain:** Anyone can now see a daily refreshed, anonymous summary of time spent in Zend Garden without seeing individual activity.

**Why:** Share the garden’s overall growth while keeping player visits private and the owner’s detailed dashboard protected.

### [2026-10-18 15:34] Added

**Tech:** `GardenNightLights`, `GardenCatalogue`, `night_lighting.blend` — carried torch and dusk-controlled shop lighting, release 74

**Dev:** Add an independent T/button/touch torch with a camera-following spotlight and three appended shop decorations: path lantern (30 petals), lamppost (85) and directional floodlight (70). Group these with the existing stone lantern under Lighting and apply dusk/dawn brightness to their lights and emissive diffusers. Preserve existing decoration identities, save records, rotation, surface targeting, movement and refunds; the included torch starts stowed each session. Limit nearby local lights to eight including the torch and Moon Garden fixtures, with at most two shadowed spotlights. Supply four packed PBR Blender exports, editable source, portraits, inspectable shop scenes, rebuild instructions and asset/game checks for keyboard/touch controls, light budgets, purchases and save restoration. Add player guidance and update 74 while keeping withdrawn notice 73 reserved.

**Plain:** Carry a torch for night walks and place lanterns, lampposts or floodlights around the garden to light up paths and work areas after dusk.

**Why:** Make the garden easier to explore and tend at night while giving players more ways to arrange inviting outdoor spaces.

### [2026-10-16 22:08] Fixed

**Tech:** `GardenUpdates.RELEASES`, `tests/player_updates.gd` — consolidate mushroom announcements into update 72

**Dev:** Remove the separate update-73 announcement and revise the existing mushroom notice to state that 20 mushrooms were added, as requested. Preserve update 72 and earlier identifiers and keep saved dismissal watermarks at 73 intact; reserve that withdrawn identifier so the next new announcement uses 74. Add focused checks for a single mushroom notice, revised wording and dismissed/reopened history compatibility. Retain all twenty mushroom types and their game assets.

**Plain:** The existing mushroom update now announces all 20 types in one notice.

**Why:** Keep the in-game history concise without making players dismiss another announcement for the same collection.

### [2026-10-16 21:51] Added

**Tech:** `mushroom_expansion_geometry.py`, `build_mushrooms.py`, `GardenCatalogue` — second ten-species mushroom library, append-only IDs 288–297, release 73

**Dev:** Add turkey tail, scarlet elf cup, common puffball, collared earthstar, shaggy parasol, saffron milkcap, verdigris agaric, wood blewit, black trumpet and golden coral. Build a separate packed 50-mesh Blender library, twenty mature/growth GLBs and ten game-rendered portraits; author banded shelves, open cups and trumpets, spore bodies, curled rays, cap details and branching coral with rigid PBR tissue and local attachments. Extend the builder with a new-only option and merged audit records, add shape-specific growth descriptions and a continuous forming-to-mature size curve shared with batching, and expand catalogue/source/save/batching regressions to 298 entries and twenty fungi while preserving earlier identities, exports, source art and save compatibility.

**Plain:** Ten more mushrooms bring striped fans, bright cups, spiny puffballs, earthstars and branching golden coral to shady garden corners.

**Why:** Give the woodland collection more varied silhouettes and colour as it grows.

### [2026-10-16 19:32] Added

**Tech:** `mushroom_data.py`, `mushroom_geometry.py`, `build_mushrooms.py`, `GardenCatalogue` — ten Blender-authored mushrooms, append-only IDs 278–287, release 72

**Dev:** Add fly agaric, porcini, golden chanterelle, pearl and pink oysters, shiitake, common morel, lion’s mane, amethyst deceiver and shaggy inkcap as a dedicated shade-loving collection. Build a packed editable 50-mesh Blender library and twenty GLBs with shared botanical PBR maps, rigid tissue, locally attached caps and independent young stages; render ten catalogue portraits and mature/five-stage reviews. Add fungi growth labels and collection wording, preserve all earlier plant identities and model hashes, and extend rebuild, local and GitHub CI regression coverage to 288 entries without changing saved garden or update-dismissal formats. Validate 1,475 Godot growth cases, 35 cultivar reload cases, mushroom search/batching/save restores and packed Blender source dependencies.

**Plain:** Plant ten distinctive mushrooms in shady corners and watch tiny pins grow into colourful caps, fans and shaggy clusters.

**Why:** Give woodland planting its own varied collection using the same detailed art and growth workflow as the rest of the garden.

### [2026-10-16 18:12] Added

**Tech:** `GardenMoon`, `country_sky.gdshader`, `GardenWorldLighting` — saved-time lunar orbit, eight phases and moonlit transitions, release 71

**Dev:** Derive a continuous 28-day cycle from existing day/clock fields in both garden modes. Replace the fixed anti-solar glow with a spherical, sun-facing procedural moon behind cloud layers, allow daytime visibility, and vary soft directional/ambient moonlight with phase, altitude and weather. Follow visible night moons during morning transitions while restoring the player's view and preserving instant Reduced motion. Add responsive phase readouts, a guide button that finds the moon, phase/continuity/save/pause/transition tests and native/WebGL phase/viewport checks without changing save formats or growth rules.

**Plain:** Watch the moon wax, wane and travel through the sky, with pale daytime appearances and gently lit nights.

**Why:** Give each garden evening its own character and make the passage of garden time visible in the sky.

### [2026-10-14 11:33] Added

**Tech:** `scripts/garden_challenge.gd` / `GardenModes` — separate Challenge Garden mode and format-4 saves

**Dev:** Add isolated Free/Challenge slots and mode-aware import backups; deterministic morning water, recoverable neglect, capped weeds, patch mulch, stored-water irrigation, seasonal baskets and reserved harvest. Add care/forecast/equipment UI, touch-safe tools, code-authored models, equipment portraits, onboarding, regression coverage (including the expanded tree catalogue) and documentation while retaining Free growth/equipment rules and format-3 exports.

**Plain:** Keep your relaxed garden and start a separate Challenge Garden with watering, weeds, useful equipment and seasonal goals.

**Why:** Give players an optional structured gardening progression without changing their existing relaxed garden.

### [2026-10-13 19:20] Added

**Tech:** `botanical_2026_*`, `GardenCatalogue`, `GardenPlantGrowth` — 60 append-only botanical additions, pumpkin revision and 42/48 m redwoods, release 69

**Dev:** Add 20 fruit varieties, 20 cacti/succulents and 20 rainforest trees/palms/ferns as IDs 218–277, with editable packed Blender sources, independently authored seedling/juvenile organs, locally attached buds/fruit and compressed model portraits. Use three image-tool tissue sources produced by the requested Luna subagent; preserve prompts and reproducible geometry/export scripts. Group existing fruit trees with the new orchard collection and label fern unfurling correctly. Rebuild Pumpkin with visible peduncles and fruit on the soil; preserve small redwood juveniles while increasing mature heights. Explicitly select the active glTF vertex colour layer on Blender 5 so attachment depth remains in COLOR_0. Keep original plant IDs, saved gardens and update-dismissal data compatible; extend catalogue, asset, stage, rigidity and source checks, with deliberate exceptions for only the three revised placement envelopes. Validate 278 plants through 1,425 Godot growth cases, 35 cultivar reload stages and 41 rigid succulent cases; verify new/legacy save round trips, seven packed Blender libraries and the Cloudflare Pages export.

**Plain:** The garden gains sixty new plants with their own growing stages, pumpkins connected to their vines, and towering fully grown redwoods.

**Why:** Offer more varied orchards, desert planting and rainforest gardens while keeping plants recognisable as they grow.

### [2026-10-13 17:41] Added

**Tech:** `project.godot`, `garden.gd::jump/can_jump/move_player`, `GardenUpdates.RELEASES` — keyboard jump and double jump, release 68

**Dev:** Bind the jump action to physical Space. Preserve the takeoff impulse, allow one fresh airborne boost, reject key-repeat and further jumps, and reset on real floor contact. Retain horizontal control, capsule collisions and map access checks; restrict automatic step-up to grounded walking. Block jump initiation in menus, text fields, rest, photo mode, clear view and day transitions. Add keyboard guidance and player release 68 titled “A special update”; keep jump state transient and garden save/dismissal formats unchanged. Add real-key, height, landing, ceiling, tool and input-guard regressions to local and browser CI checks. Correct the update-history preview mock's missing desktop control query. Godot import, headless and rendered Compatibility jump regressions, rendered bridge/step/gateway walking, update history/dismissal and save-file checks pass.

**Plain:** A special update adds Space to jump and a second press in the air to double jump, with keyboard controls only.

**Why:** Give garden walks a playful lift while keeping the familiar gardening controls and saved progress.

### [2026-10-11 21:40] Fixed

**Tech:** `GardenMenuScroll`, `GardenSeedCollection.details`, `GardenTouch.open_menu` — touch scrolling and image-based seed selection

**Dev:** Recognise menu swipes before cards consume them, cancel pending button presses after the drag threshold, and add bounded momentum with tap-to-stop and reduced-motion support. Use the same gesture handling in the sidebar, tool tray, atlas, workshop and update history; leave sliders, text fields and dropdowns to their own controls. Make the plant detail portrait share the existing planting/discovery action and affordability gate, and preserve the seed browsing position after planting. Retain wooden styling, left-side layout, desktop controls and save compatibility; add release 67 and native/browser input regressions.

**Plain:** Swipe anywhere over menu content to browse, then tap a plant's large image to start planting and return to the same place in Seeds afterward.

**Why:** Make common gardening actions comfortable on tablets and unfolded phones without needing precise scrollbar dragging.

### [2026-10-11 14:02] Changed

**Tech:** `GardenSeedCollection`, `GardenMenus`, `GardenLeisure.sign_target` — quick plant types, illustrated tools and aimed sign editing

**Dev:** Put plant types and collection views in the main seed dropdown; remove the duplicate type filter. Order Shop as Decor, Equipment, Tools and Bed care, render tool portraits from the held models, and retain upgrade prices/day gates in compact cards. Remove Owned, move fish stocking to Equipment and arrangement guidance to Guide. Pick nearby custom signs using their authored surfaces and range checks; share the Edit sign action between E and touch, preserve lettering/colour/rotation, and return to the garden after saving. Keep the title/icon row to one line during initial touch layout, with full plant names in their details. Keep scenery signs and existing garden saves intact. Add player release 66 and regressions for quick categories, tool purchases and desktop/touch sign targeting.

**Plain:** Plant types and illustrated tools are quicker to browse, and you can change a garden sign by walking up and pointing at it.

**Why:** Remove an unnecessary shop section and put common actions where players expect to find them.

### [2026-10-11 13:03] Changed

**Tech:** `GardenMenus`, `GardenSeedCollection`, `GardenInterface`, `GardenTouch` — compact left-side menu navigation and expandable settings

**Dev:** Keep the existing wooden theme with a 380-pixel desktop sidebar and a left-aligned touch sidebar capped at 420 pixels. Replace the fixed help/navigation footer with gear and close icons above the tabs and one content scroller. Size catalogue cards from their contents, retain desktop quick planting, provide explicit detail buttons, trim transparent preview margins at display time without modifying the source images, and add texture icons for light, growth, mature height and capacity. Consolidate seed filters with removable active choices; divide Shop into Decor, Tools, Bed care, Equipment and Owned; lead Orders with requests and separate reserved/spare harvest. Settings use a vertical single-open accordion; Guide combines searchable topics with the atlas and expandable garden actions, companions and progression. Keep game purchase, planting, delivery, save-file and confirmation handlers unchanged. Add release 65 and regression coverage for menu navigation, accordion behaviour, direct planting, reserved harvest and desktop/tablet bounds.

**Plain:** The familiar wooden menu is easier to browse, with clearer plant cards, organised pages, compact gear and close icons, and settings that expand only when needed.

**Why:** Give the garden more breathing room while making common actions and information easier to find on PC and larger touch screens.

### [2026-10-10 22:33] Changed

**Tech:** `GardenTouch`, `GardenSeedCollection`, `GardenExperience` — adaptive tablet menus and two-thumb gardening

**Dev:** Reuse the desktop Seeds, Shop, Orders and Guide tabs in a wide side panel or larger portrait/square overlay. Move Seeds and the selected-tool shortcut above the movement control, add a look-control guide, and replace the tall tool drawer with a compact nine-tool tray. Show plant details with an explicit selection action, preserve collection scroll on return, and adapt seed/ornament grid columns without rebuilding an open menu on resize. Keep desktop direct seed selection. Let a held Water/Gather/Rake/Hoe action drag the camera using that finger’s own displacement; discrete actions stay single-shot, and cancellation, menus and viewport changes clear ownership. Save separately clamped control inset and height preferences with backward-compatible defaults, retaining handedness and control size independently of text. Use small texture icons for dropdowns and favourites so browser font coverage does not hide them. Keep touch settings selectors and toggles within their panel under different system-font metrics, with a larger fallback-font regression. Add release 64, rendered/headless layout and input regressions, browser touch checks, and a CI touch regression.

**Plain:** Tablets and unfolded phones keep the familiar garden menus, with controls near your thumbs and roomier collections to browse.

**Why:** Make the PC gardening workflow comfortable on larger touch screens while keeping existing gardens and desktop controls familiar.

### [2026-10-10 11:58] Added

**Tech:** `web/telemetry.js`, `scripts/garden.gd`, `functions/api/session.js`, `functions/api/stats.js`, `analytics/schema.sql`, `web/stats.*` — anonymous session totals and private dashboard

**Dev:** Record cumulative game-open wall time including background throttling and sleep, with separate batched frame time while the garden clock advances. Use direct JavaScript object calls under the existing CSP. Send every two minutes and best-effort at closing; keep a random session ID only in memory. Store one monotonic D1 summary per session with signed reporting tokens and idempotent starts. Protect aggregate statistics with a separate encrypted owner password; expose counts, average/median/longest sessions, duration thresholds, device categories and game versions. Use UTC start-day cohorts, document unfinished-session and missing-tail limits, and expire summaries after 90 days. Disable production collection on previews and other hosts. Collect no focus/visibility/input events, visitor identity, IP addresses, save data or persistent IDs. Exclude local secrets from Git and exports. Timing, privacy/authentication, real SQLite median/deduplication/retention, isolated browser save/lock/dashboard, Pages function compilation and full web build/security checks pass. Keep the in-game update history at version 63 as requested.

**Plain:** A password-protected dashboard shows how long anonymous garden visits last, including time left open in the background and time the garden actually advances.

**Why:** Understand how the game is used without tracking players' attention or personal gardens.

### [2026-10-10 11:58] Removed

**Tech:** `web/migration*`, `web/moving.html`, `functions/api/garden-transfer`, `functions/_middleware.js`, `wrangler.jsonc` — retired old-domain transfer service

**Dev:** Remove the transfer screens, encrypted relay, R2 binding, activation flag, obsolete documentation and transfer-only tests. Extract ordinary IndexedDB reads, complete-session browser locks and mounted-save fingerprints into `web/save-storage.js`; preserve v1/v2/v3 validation and downloaded-save support. Leave existing garden saves, browser recovery archives and the old R2 bucket untouched. Restrict Pages Function routing to the two new statistics endpoints so static game pages use their existing security headers directly. No in-game release entry is added.

**Plain:** The completed move to zend.garden no longer runs a transfer service, and saved gardens keep their normal protection.

**Why:** Remove obsolete infrastructure while keeping current gardens and recovery copies intact.

### [2026-10-10 08:57] Fixed

**Tech:** `garden_paving.py`, `build_distinct_areas.py`, `build_connecting_trail.py`, `area_furnishings.gd`, `garden_area_transitions.gd`, `web/shell.html` — alpine hillside, rear trail corner and welcome copy

**Dev:** Rebuild only the Alpine Lookout GLB and packed Blender library: remove its steep inner paving and place the lookout railing on the crest. Retire the untouched free hillside bench from legacy and current saves while preserving moved, rotated and purchased furniture; omit it from new and restored starter stock. Join the shared trail directly into the northern return with a gradual width transition, removing the square corner spur. Remove only the Alpine Lookout/Moon Garden direction board, retaining both activity signs and all other direction boards. Combine the welcome sentences into one paragraph and remove the daily-growth line. Preserve terrain grids, collection slots, fixtures, other habitat assets, save formats and update dismissal state; add player release 63. All ten exported paving checks, habitat/texture audits, read-only Blender source checks, real-capsule trail traversal, chair migration, save-file and update-history checks pass. Inspect five Compatibility game captures and desktop/phone welcome layouts. Starter-furniture/progression checks also pass in Compatibility and exit cleanly; the headless variant passes its assertions but reports shutdown resource warnings. Verify that the other nine habitat GLBs remain byte-for-byte identical to the downloaded version.

**Plain:** Alpine Lookout has a clear grassy hillside and a hilltop fence, the rear path corner is smooth, the extra direction sign is gone, and the welcome screen has simpler wording.

**Why:** Remove misleading uphill access and tidy this garden corner while keeping players' gardens and furniture arrangements intact.

### [2026-10-09] Changed

**Tech:** Indexed planter targeting, preserved habitat mesh LODs and distance-aware scenery detail

**Dev:** Cache pocket occupants in the existing garden-owned plant index, invalidate on attachment/movement/new planting, and reject unreachable or off-ray pockets before occupancy lookup. Preserve targeting order, elevated/rotated pocket positions and exclusion semantics. Keep complete imported habitat organ meshes, their LOD index buffers, compressed vertex formats, tissue materials and shadow geometry instead of rebuilding bare surfaces. Cache transformed batch bounds and let Auto simplify habitat planting earlier and omit distant small-plant shadows; Standard restores full habitat shadows. Correct distant forest LOD bias from 2 to 0.5. Preserve source assets, garden save format and dismissal state; add player release 62. Add a repeatable regression to local and browser CI, covering 1,248 targeting rays, occupancy invalidation, exact imported mesh preservation and graphics changes. Save-file, update-history, atlas and breeding checks pass, as do rendered Compatibility workshop checks and dense-garden checks in Compatibility and Forward+. The workshop's mouse-capture assertions require a real display and fail under headless rendering. Isolated native targeting with 1,739 plants and 120 distant pockets falls from about 90 ms to 0.09 ms. Matched Compatibility kitchen views with reconstructed legacy detail settings reduce the rendered primitive counter from 83.40M to 6.63M nearby and 60.92M to 5.34M farther away in Auto; these include render passes and are not unique mesh triangle counts or browser FPS measurements. Review matched near/far images in Auto and Standard. Browser FPS and deployment are not measured or changed by this pass.

**Plain:** Walking through full gardens is lighter, especially around many planters. Distant plants and woodland use less detail, and Auto graphics reduces distant small-plant shadows while keeping nearby planting detailed.

**Why:** Remove repeated whole-garden targeting scans and unnecessary distant geometry without changing players' plants, progress or close-up models.

### [2026-10-08] Changed

**Tech:** Ten-habitat composition pass, stream refinement, planted-ground profiles and activity navigation

**Dev:** Rebuild all ten area GLBs and packed Blender libraries through an isolated Blender 5.2 MCP scene. Replace loose decorative scatter with 1,102 botanical anchors in deliberate drifts, using the existing catalogue and texture palette. Add grounded soil profiles from exported planting guides, muted wet-bank mineral tones, terrace scree and graduated alpine outcrops. Fit the Moon Garden pergola beside its reflection pool. Recompose the dividing stream with bedded granite, shingle fans, graded riverbank flora, four cascade shelves and finished bridge piers with buried rock footings on steep banks; use calmer flow, downhill surface normals and downstream foam. Stream geometry falls from 192,098 to 89,446 triangles. Preserve terrain grids, routes, pocket/fixture identities, progression and save formats. Group atlas destinations by physical trail pairs, label directions, retain activity scroll/focus, expose basket and collection readiness, handle occupied glasshouse pots and travel before Moon Garden photography. Add release 61, refreshed atlas previews and composition/rebuild documentation. Extend exported-asset and lightweight atlas coverage; all area, paving, trail and ravine audits, Blender source/image checks, headless habitat/bridge traversal, atlas, save and player-update checks pass. Some headless Dummy-audio runs report cleanup warnings at exit despite passing all gameplay assertions; the verbose land diagnostic identifies only WAV playback and ambient/music resources. Rendered reviews exit cleanly. Visual review uses isolated saves in Compatibility (software rendering) and Forward+ on an NVIDIA RTX 5070 Ti; mobile performance is not measured.

**Plain:** All ten trails have fuller, more coherent planting, softer edges and clearer directions. The mountain stream has natural rock shelves, gentler pools and finished crossings. Garden activities keep your place and explain what is ready to tend or gather.

**Why:** Make the new gardens and their stream feel like a connected extension of the original valley, while keeping growing spaces useful and existing gardens intact.

### [2026-10-08 21:24] Changed

**Tech:** Full botanical art pass, attachment metadata, editable Blender libraries and collection regression coverage

**Dev:** Extend the approved ten-plant direction to the other 208 catalogue plants, preserving the ten study assets byte-for-byte. Rebuild species-specific foliage, branches, petals, fruit and three supplementary growth organs across flowers, trees, natives, produce, grasses and succulents. Use 18 isolated Blender MCP source libraries with packed images and deterministic family generators; reuse generated WebP tissue sources in portable PBR exports. Preserve measured mature heights and planting envelopes, the 218 IDs, sorting profiles, saves and cultivar definitions. Enable the existing local bloom/bud attachment path throughout the catalogue. Keep rendering quality, batching code, LOD settings, wind shaders, lighting and resolution unchanged. Mature geometry falls from 9,279,946 to 7,775,744 triangles; supplementary growth totals 761,444. Add release 60, refresh the 208 selection portraits, document final rebuild order with export failure handling, and add whole-library provenance, attachment, growth and cultivar regression coverage. Blender checks open all 18 new libraries and find 1,033 meshes with no missing images. Physical mobile FPS has not been measured.

**Plain:** The whole plant collection has more natural leaves, flowers, branches and young growth, from orchid lips and layered blossoms to varied tree crowns, kitchen crops, curved grasses and fleshy succulents.

**Why:** Carry the approved botanical style through every plant while preserving players' gardens and the existing rendering settings.

### [2026-10-08 20:40] Changed

**Tech:** Ten-plant botanical art sample, editable Blender source and existing attached-bloom integration

**Dev:** Reauthor IDs 20, 30, 109, 124, 148, 149, 158, 174, 198 and 212 with species-specific branching, leaves, flowers, seedlings, juveniles and buds. Retain a separate packed Blender library and repeatable generators, botanical references and two ImageGen tissue maps stored as 512px WebP sources. Export twenty self-contained GLBs through Blender MCP and refresh the ten selection portraits. Mature geometry falls from 492,734 to 342,878 triangles; early-stage geometry totals 54,848 triangles. Preserve existing placement envelopes, catalogue identities, sorting heights, save formats and the other 208 species. Use the existing attachment metadata for the four older sample plants; preserve cultivar roles on orchid lips and secondary petals and rigid succulent materials. Keep rendering quality, batching, LOD, wind shaders, lighting and resolution settings unchanged. Add release 59, rebuild documentation and focused sample coverage in local and browser CI checks. Validate all 218 plant/growth assets, flower attachment and shrub contrasts, plus plant loading, previews, collection, breeding, save and update regressions. The focused sample test covers 50 growth stages and 20 cultivar reload stages. Compare matched Compatibility renders at two distances and across all five stages. Physical mobile FPS has not been measured.

**Plain:** Ten familiar plants have more natural shapes, clearer flowers and carefully shaped young growth, from orchid lips and rose petals to hanging fuchsias and fleshy succulent rosettes.

**Why:** A varied sample establishes a consistent botanical direction before extending the art pass to the rest of the collection.

### [2026-10-08 14:22] Changed

**Tech:** `GardenUpdates`, `README`, integration with the current main branch

**Dev:** Integrate the flower collection and varied bushes with the upstream landscape releases. Preserve main's shipped release numbers 54–56 and publish the complete flower work as release 57. Keep both source-library checks, including the flower collection and alpine ravine. Update the README and player guide to describe the 218-plant collection, growth, mature-height ordering, distinct bushes and three stream crossings. The merged assets pass the complete plant, growth, bush, habitat, audio, paving and trail audits. Headless import, flower collection and growth, player history, plant improvement/model/preview and save-file checks pass.

**Plain:** Seventy new flowering plants and varied bushes join the latest garden landscape, with an up-to-date guide to the collection and bridge paths.

**Why:** Publish the additions without losing the recent landscape improvements or changing existing save and update history.

### [2026-10-08 14:10] Changed

**Tech:** `flower_bush_geometry`, `build_flower_additions`, `GardenUpdates` — distinct flowering-bush habits and foliage

**Dev:** Replace the shared upright shrub framework for IDs 198–217 with species-specific woody habits: dense low crowns, layered evergreens, broad lobed-leaf crowns, arching canes, cascading spirea, thorned quince and fine native twigs. Model simple, opposite, crossing-paired, ternate and pinnate leaves with different dimensions, densities and pigments; give pieris coppery young tips and keep forsythia/quince sparsely leafed during blossom. Place branch-bound bouquets, hanging urn chains, complete hebe racemes, sterile viburnum heads, fuchsia pendants, rusty abelia calyces and flowers along older wood. Keep compound bud silhouettes and local bloom-opening anchors. Extend leafy growth along arching canes; use simpler tiny organs and petioles to retain existing geometry limits. Re-export twenty mature and twenty growth GLBs through Blender MCP, retain the complete seventy-plant packed source library, and refresh twenty WebP selection portraits. Add a shrub-only source rebuild that preserves the fifty other families, source notes, player release 55 and exported botanical-contrast checks in local/browser workflows. All 218 mature/growth assets pass height, PBR, attachment and geometry-budget checks; verify the other 594 model/portrait files and all non-bush records and authored heights are unchanged. The complete source retains 350 editable meshes and 638 packed images. Focused collection, growth, save, player-update and plant-model regressions pass. Review all twenty shrubs and all five stages in Compatibility. Ten representative shrubs and all their stages also pass native Forward+ rendering with no shader or script errors.

**Plain:** The twenty flowering bushes now have their own shapes, foliage and flower displays, from cascading spirea and bare yellow canes to coppery pieris tips, dense hebe leaves and grey-green correa.

**Why:** Distinct botanical habits give players more ways to build varied, layered gardens.

### [2026-10-08 12:42] Added

**Tech:** `GardenCatalogue`, `GardenSeedCollection`, `GardenPlantGrowth` — seventy flowering plants, collection navigation and mature-height ordering

**Dev:** Append IDs 148–217: ten orchids, fifteen wildflowers, twenty-five cottage flowers and twenty flowering bushes. Record botanical identities, source photographs and stage traits; generate 140 self-contained GLBs through Blender MCP and retain 350 editable organ meshes in a compressed, packed Blender library. Author independent seedlings, juvenile foliage and buds, with flowers opening around their own attachments. Correct Blender 4.0 custom-data handle invalidation when adding anchor UV and colour layers; keep original exports and all 148 legacy records and heights unchanged. Generate three imagegen tissue maps with recorded prompts, store the source maps and seventy model portraits as WebP, and keep imported textures embedded without extracted duplicates. Add nine collection sections and both height-sort directions across all 218 selectable plants, including stable ties, recent choices and legacy Height preferences. Keep navigation outside the detailed filters and collapse phone categories for more card space. Refresh dense-garden batches when attached buds or flowers change size. Add player release 54, guide notes, rebuild preservation and focused asset/runtime coverage to the local and browser workflows. All 218 mature/growth exports pass geometry and PBR checks; the new collection passes identity, height, anchor precision, stage, batch, sorting and save restoration checks. Existing plant-model, preview, improvement, player-update and save-file checks pass. Review all seventy plants and five stages in Compatibility, plus eight representative plants and stages in Forward+. The new source library passes read-only Blender validation with all images packed. Full interactive gameplay regression could not complete within practical time under software rendering; headless gameplay input checks require captured mouse support and are not treated as passes.

**Plain:** Choose seventy more flowering plants, browse orchids, wildflowers, cottage flowers and bushes, and sort the whole seed collection by height to plan layered planting.

**Why:** More recognisable botanical forms and clearer browsing make it easier to build varied flower gardens.

### [2026-10-08 11:30] Fixed

**Tech:** `GardenBoundary`, `GardenAreaTransitions`, `build_ravine.py` — complete garden perimeters, supported terrain sides and fitted bridge landings

**Dev:** Replace the original rear wall, including its obstruction at x=27/z=-24.5, with continuous capped fieldstone boundaries around both gardens and the river banks. Keep all three bridge mouths open and move the legacy perimeter and its rock foundations as original plots expand. Preserve masonry vertex colours during terrain chunking. Rebuild the Blender escarpment around the whole extension, close both ends and the underside below the lake, add embedded rock shelves, remove the shallow habitat side sheets and prevent intersections with the original hillside. Fit the outlet waterfall to the cliff profile and use closer rock texture detail. Widen the southern landing and eastern aprons, match their heights to the decks, bed the bridge ends and paving edges into continuous stone foundations, move the birch clear and exclude meadow grass from the apron. Retain saved terrain records while tapering their influence at fixed outer rims and the southern bridge threshold. Add release 56 and refresh all ten Atlas previews. Validation passes the complete 108-metre bank walk both ways, all three crossings and approach routes, 443 bridge/approach floor samples, 2,988 wall checks across starting, sculpted and expanded gardens, cliff/outlet rays, save compatibility, all ten garden activities, planting clearance, 16,911 disjoint shared-paving triangles, all ten paving networks and 34 packed Blender libraries. Review eighteen ravine/edge views in both renderers and all ten gardens in four lighting/weather conditions; validate the local browser export and security checks.

**Plain:** The gardens now have continuous low stone walls, solid rocky sides and clear, smoothly joined bridge paths.

**Why:** Walking stays unobstructed and the garden boundaries look finished from the paths, the lake and the neighbouring gardens.

### [2026-10-08 10:42] Added

**Tech:** `GardenRavine`, `build_ravine.py`, `ravine_profile.py` — alpine stream divide with three stone arch crossings

**Dev:** Replace the joining lawn with a quarter-metre terrain lattice, a meandering stream, four shallow cascades and a southern outlet fall. Author and pack three complete stone arch bridges, fitted spandrel courses, parapets, recessed arch barrels, granite banks and botanical anchors in Blender; reuse the ImageGen stone textures with lossless embedded imports. Keep 172,628 model triangles batched into 31 meshes and reuse instanced garden flora. Fit bridge decks and physics to one shared arch profile, cut their footprints out of the path mesh, add a continuous west-bank path, and connect all crossings to the shared ten-area trail. Grade the Alpine Lookout approach and reserve its and the orchard's border planting. Keep old plot coordinates, milestones, save records and reduced-motion behaviour; protect the ravine from new planting, structures and terrain edits, restore players above decks and route companions across the bridges. Recover former slope plants into Stored plants with their care records and move furnishings with their IDs, work state and contents intact. Add release 55 and refresh all ten Atlas previews. Validation covers 443 bridge/approach floor samples, physical walks both ways, parapets, companion navigation, save recovery, water, all ten garden activities and path joins, 16,704 disjoint trail triangles, all ten exported paving networks, release/save-file tests and 34 packed Blender libraries. Review eleven ravine views/conditions in Compatibility and Forward+, plus all ten gardens in four lighting/weather conditions; validate the local 23-piece browser export and its security checks.

**Plain:** A planted mountain-stream ravine now separates the two gardens, with three stone bridges and clear paths connecting both sides.

**Why:** The gardens feel distinct while remaining easy to explore, with a flowing, rocky landscape to enjoy between them.

### [2026-10-08 09:02] Changed

**Tech:** `garden_paving.py`, `area_realism.py`, `GardenAreaMaterials`, `GardenAreaTransitions` — realistic paving and scenery across all ten habitats

**Dev:** Rebuild the ten GLBs and packed Blender libraries with ImageGen sandstone and reclaimed-brick pigments, derived normal maps, varied flag lengths and 8mm filled joints. Cut area paths against the actual shared-trail footprint; retain fitted deck, stair and courtyard thresholds and metre-lattice sculpting. Replace the meadow and alpine spur junctions with continuous tangent bends, give the alpine return a two-metre radius and move its sign clear. Reserve planting clearance along all three inner bank paths. Add irregular rocks and stream-bank groups, boardwalk bearers and fixings, glasshouse brick foundations, sills and rainwater goods, segmented moon-pool coping and painted pergola timber. Preserve per-board UVs through the exporter, balance gravel and timber tones, and use matching renderer-aware stone colours with mipmaps. Keep terrain grids, collection slots, fixture IDs and saved progress compatible; add player release 54 and refresh all ten Atlas previews. Extend exported overlap/coverage checks to the shared trail and revised bends, and allow completed terrain-test resources to release before shutdown. Exported geometry, area gameplay, route traversal, planting clearance, terrain restoration, release history, save files and all 33 Blender source-library checks pass. Review all ten areas under four lighting/weather conditions in Compatibility and Forward+ and capture walking-height joins. The local browser export verifies 400 models and 10,045 texture references, packages 447.6 MiB into 23 pieces and passes browser-file and security checks.

**Plain:** All ten gardens have more natural stone paths with clean joins, richer garden materials and more believable rocks, bridges, masonry and pool edges.

**Why:** Connected, well-finished paths and consistent material detail make each garden more convincing and pleasant to explore.

### [2026-10-07 20:47] Changed

**Tech:** `GardenAreaTransitions`, `GardenWater`, `GardenWorldLighting`, `Landscape.meadow` — clear garden entrances, continuous grass and responsive water

**Dev:** Join the original connector, eastern bend and main bluestone trail into one disjoint, terrain-editable footprint; remove the northern cliff spur and anti-alias its grout. Move the full activity-sign boards clear of all ten approaches. Fit a wider level Limestone landing to the first stair, open the meadow fence across its walking path and move Fern Gully trunks off the creek. Rebuild the three packed Blender sources and GLBs, retain terrain coordinates and refresh all ten Atlas previews. Scatter matching mixed-height grass across the joining slope in eight-metre culling cells; preserve raking and saved hoe offsets. Blend shadow cascades, use smoother desktop filtering and preserve disabled shadow casting on thin paving and ground litter when sculpting partitions their meshes. Compare stationary-camera sequences before selecting the final filter. Add browser-compatible analytic wind waves, channel currents, shoreline foam and bounded expanding ripples to nine water surfaces. Refine the background lake without changing its authored shore anchors or footprint; apply near-water rain, watering and gate disturbances, exclude dry bridge footsteps and freeze motion under Reduced motion. Keep existing water levels, growth bonuses, gates and save data authoritative; this is a surface model rather than a volume-fluid solver. Add player release 53 and integrate the footprint/water regression into local and browser-build checks. All ten exported paving audits and 9,265 connecting-trail triangles pass overlap and coverage checks. Native Compatibility passes the ten-area planting/activity/furniture regression, 112 routes, continuous-land checks, the focused grass/water suite and complete gameplay regression. Milestone, release-dismissal and save-file checks pass; all 33 Blender source libraries pass read-only validation. Native Forward+ and an isolated Chrome/WebGL2 run pass the focused grass and water checks with no shader or script errors. Skip res:// screenshot writes in browser review tests while rendering every camera. The local browser export verifies 400 models and 10,167 texture references, packages 440.7 MiB into 23 pieces and passes deployable-file, security and loader checks.

**Plain:** Garden signs and fences leave the paths clear, taller grass continues across the slope, shadows are steadier and the lakes and streams have gentle movement and ripples.

**Why:** Clear routes and a more consistent landscape make the connected gardens easier and more pleasant to explore.

### [2026-10-06 22:29] Changed

**Tech:** `GardenConnectedLand`, `GardenTerrain`, `GardenSculpt` — continuous land between the original garden and ten habitats

**Dev:** Fill the 18.5-metre gap along the full western habitat boundary with a half-metre terrain grid graded between the existing meadow and habitat heights. Blend established grass textures, normals and roughness in world space and add short lawn tufts that follow saved terrain edits. Cut the original hillside at exact footprint boundaries, remove inward-facing habitat cliff faces and omit internal expansion-row earth banks. Register matching walking collision and saved hoe offsets across the lawn; subdivide the bluestone connector for terrain edits and keep planting clear of its stones. Preserve plot centres, plant/furniture coordinates, milestone rewards and save compatibility; add player release 52. Add continuous-land checks to the local runner and browser workflow. Headless and native checks pass 84 floor samples and 26 real walks, bank clearance and terrain-save restoration. The ten-area routes/activities, milestone/furniture regression, player updates, save-file checks and complete native Compatibility gameplay regression pass. Fresh-garden walking and overhead captures show the join. The local browser export verifies 400 models and 10,167 texture references, packages 440.6 MiB into 23 pieces and passes deployable-file/security checks.

**Plain:** The original garden and all ten new gardens now share continuous grassy land, with a gently sloping lawn beside the bluestone path.

**Why:** Players can explore one connected landscape without an exposed gap between the garden sections.

### [2026-10-06 21:13] Changed

**Tech:** `GardenAreaProgression.RULES/restore` — later-game planting reward thresholds

**Dev:** Raise Pollinator Meadow to 250 cumulative new plantings, Walled Kitchen Garden to 500, Orchard Clearing to 1,000 and Old Glasshouse to 2,000. Atlas, Guide and local HUD read the shared targets; update the player guide and add release 51. Save a planting-milestone revision and recheck old planting unlocks once against the higher totals, preserving collections, growth, furniture, activities and other milestones. Rewards earned under this revision remain permanent on subsequent reloads. Extend regression coverage for earlier unlocked saves below and above the new targets, permanent revised rewards after reload and malformed revision validation. The native milestone/furniture regression, phone layout review, player update history and save-file compatibility checks pass. The local browser export verifies 400 models and 10,167 texture references, packages 440.6 MiB into 23 pieces and passes deployable-file and security checks.

**Plain:** The meadow, kitchen garden, orchard and glasshouse now open after 250, 500, 1,000 and 2,000 new plantings, giving established gardeners bigger rewards to work towards.

**Why:** Higher planting targets place these garden rewards later in the player's progress.

### [2026-10-06 21:00] Added

**Tech:** `GardenAreaProgression`, `GardenAreaFurnishings` — milestone rewards and owned habitat furniture

**Dev:** Keep all ten habitats and their starter planting visible and walkable from day one; independently reward permanent gardening access at 10/25/50/100 cumulative new plantings, game days 7/14/60/100 and 5/8 completed neighbour requests. Show every target and live progress in Guide, Atlas and the local HUD. Apply gates to existing saves, including visited gardens, while preserving plants, arrangements, finishes, collections and passive growth. Guard planting, care, terrain work, equipment, activities, rest and furniture changes; exclude automatic starters, moves and nursery replanting from new planting counts. Convert 22 formerly embedded loose props into selectable, movable and removable objects with stable IDs, elevated pot positions and saved removals. Correct starter bench headings and courtyard-facing vertical pockets, rebuild level slatted glasshouse shelves with upright supports, carry pots and planting with moved shelves, and preserve ordinary and specialist planting when displays are packed or restored. Match Moon pergola climbing shoots to its actual posts and remove inherited plant rotation/scale from support stems. Add replacement harvest tables, nursery shelves and chimes with shop models and cards. Preserve saved What’s new dismissal state and add player release 50. Extend native and browser test workflows for exact milestone thresholds, legacy gating, real tool selection/removal, shelf movement, touch Undo, phone layouts, seed counts and complete save reconstruction; update the older touch fixture to water an original-garden plant rather than a newly present locked orchard tree. Both native renderers pass the milestone/furniture regression. Terrain and activity assertions pass 112 real routes; the headless route runner also reports an audio-playback cleanup warning at shutdown. All ten paving audits, 31 area/furniture models and 33 read-only Blender source libraries pass. The complete Compatibility gameplay regression passes, including simultaneous touch controls, planting tools, orders and save reconstruction. The local browser export verifies 400 models and 10,167 texture references and packages 440.6 MiB into 23 pieces.

**Plain:** Explore every garden from the start, earn its planting and arranging milestone, and move or pack away starter furniture to make the space your own.

**Why:** Visible rewards give players reasons to return while editable, correctly oriented displays make each garden easier to personalise.

### [2026-10-06 19:41] Fixed

**Tech:** `garden_routes.py`, `garden_paving.py` — continuous Fern Gully bend and oval Moon Garden threshold

**Dev:** Widen the two tight approach turns. Join Fern Gully's arrival and bank path as one ribbon with a shared cross-section and gradual width change, eliminating its triangular spur and pinched join. Clip Moon Garden's final stones to the gravel court's actual oval boundary and retain a 15mm reveal above the underlying terrain to prevent coincident faces. Rebuild the two GLBs and packed Blender sources, update their shared clearance routes and Atlas arrivals/previews, and add player release 49 without changing terrain grids, collection IDs or saved progress. Extend exported paving checks for bend coverage, turning radius and oval fit; add focused original-angle/overhead review views and curved threshold probes. Both native renderers pass eighteen real player crossings and produce six reviewed photographs each. The complete headless garden regression and player-update checks pass. All ten paving networks, 28 area models with 505,264 triangles and all 33 Blender source libraries pass. A local Web export verifies 397 models and 10,015 texture references, packages 440.4 MiB into 23 pieces and passes deployable-file/security checks.

**Plain:** Fern Gully's slate path follows a smooth bend, and the Moon Garden entrance meets its curved gravel courtyard cleanly.

**Why:** These entrances now look deliberately built and remain reliable to walk through.

### [2026-10-06 17:12] Fixed

**Tech:** `garden_paving.py`, `garden_routes.py`, `GardenAreas.prepare_meshes`, `GardenSculpt.chunks` — fitted paving networks and level destination thresholds

**Dev:** Replace independently overlaid entrance and inner-path tiles with one clipped ribbon union and a shared running-bond flag pattern. Cut each stone to curved boundaries and remove duplicate coverage without additional authoring dependencies. Match approach widths to narrow paths, steps and bridge decks; use straight final courses and full-width thresholds that stop at the actual courtyard, first tread or plank edge. Grade the whole threshold width to its destination, retain slate on the woodland path, keep editable paving out of the ground-texture override, and preserve prepared stone finishes when partitioning fitted path meshes. Cut invisible subfaces at metre-grid controls so saved terrain edits raise paving and collision by the exact same amount. Flow Fern Gully into its bank path without an extra stub and swing the stream approach clear of its bench. Preserve terrain grids, plant/collection IDs and saved progress. Add player release 48, an independent exported-triangle overlap/overshoot audit, threshold corner rays, reverse crossings, stone-material checks and close walking-height review views. The audit reproduces 120 overlapping triangle pairs in the previous meadow export and finds no stacked paving across the rebuilt gardens. Final Compatibility and Forward+ runs pass 112 real walks per renderer, arrivals, threshold corner rays, stone finishes, planting tools, restored terrain edits, activities and save restoration. Player update/dismissal and gameplay regression checks pass. All 28 area assets pass with 503,031 triangles and packed textures; all 33 Blender source libraries pass read-only checks. Review fourteen final close-up photographs in each renderer. The local Web build verifies 397 models and 10,015 texture references, packages 440.3 MiB into 23 pieces and passes deployable-file/security checks. Run the exported paving audit in the regular test runner and browser workflow.

**Plain:** Path splits share one tidy stone pattern, and garden entrances finish neatly at level thresholds.

**Why:** Clean junctions and fitted ends make the garden paths look intentionally built and easier to follow.

### [2026-10-06 16:03] Changed

**Tech:** `GardenAreaTransitions`, `garden_routes.py`, `area_cohesion.py`, `bluestone.gdshader` — continuous bluestone main trail and complete habitat entrance routes

**Dev:** Replace the shared and eastern main trails with metre-scaled, textured blue-grey stone slabs and narrow running-bond joints. Add the missing northern Reedwater link from the original eastern approach to the shared trail. Author shared route samples for both Blender paving and runtime planting clearance, rebuild all ten editable landscapes, extend approaches to their actual inner paths, terrace steps, courtyards, doors and crossing ends, and grade Reedwater/Stream joins to their decks. Trim entrance starts to the shared trail edges, use its exact lattice heights and recess the small overlap to remove coplanar pale/blue paving artifacts. Route Fern Gully around its creek head and reserve scenery clearance along every revised path. Keep existing plant IDs, collection pockets, terrain grids and saved progress compatible. Explain ordinary gardening, specialist pockets and fixed decorative planting in the Atlas; add player release 47. Expand player traversal checks through every inner join and the eastern link, floor-ray coverage and Plant/Move/Remove checks in all ten habitats. Final Compatibility and Forward+ runs pass all ten arrivals, 102 real player walks per renderer, Plant/Move/Remove throughout the habitats, floor rays, terrain edit/collision restoration, activities, bed finishes and save restoration. The full gameplay regression and player update/dismissal checks pass. Asset checks pass 28 models and 486,318 triangles; read-only checks pass all 33 Blender source libraries with the interactive scene preserved. Review sixteen fresh game photographs of every connection. Use lossless, mipmapped browser texture copies and verify their colour/normal resources plus route JSON inside the exported game pack; the final local Web build checks 397 models and 10,027 texture references and packages into 23 pieces.

**Plain:** The main trail is now bluestone, smaller paths reach into each garden, and the atlas explains how to personalise the planting.

**Why:** Properly joined paths make the ten gardens easier to explore, while clear planting controls help players make them their own.

### [2026-10-06 13:48] Changed

**Tech:** `area_cohesion.py`, `GardenAreaMaterials`, `GardenAreaTransitions`, `GardenWorldLighting` — shared surface standards and connected habitat scenery

**Dev:** Add a reproducible third Blender pass across all ten landscapes with physical texture scale, directional timber grain, mixed detailed low-plant clusters and batched leaf litter, twigs and pebbles. Preserve imported pigment/normal/roughness maps in shared material profiles and retain editable bed finishes. Join habitats with a continuous sculptable gravel trail, paired signs and fitted approaches around orchard fencing and through the kitchen/glasshouse entrances; reserve planting and rock clearance. Fit a rounded kitchen approach with radial tile joints, use correctly facing trail geometry and subdivide its centre for terrain edits. Blend ground colours at boundaries and apply one neutral daylight/exposure baseline, warmer low sun, restrained contact shadows and smooth woodland/waterside atmosphere. Keep terrain grids, collection slots, catalogue IDs, player plants and saved progress compatible. Add player release 46, a forty-view isolated lighting review and actual player traversal/collision/sculpt checks for the new connections. All project test stages pass after the route corrections, including Compatibility and Forward+ area checks, all ten arrivals, 490 floor rays, forty real walks, sculpting, bed finishes, activities, save restoration and the full gameplay regression. Asset checks verify 28 area/collection models and 486,244 triangles; read-only Blender checks pass all 33 source libraries. Review morning, midday, dusk and rain in both renderers. The final local Web export verifies 397 models and 10,027 texture references and packages successfully. The review gallery includes 56 real photographs and works at 320 and 736 px.

**Plain:** All ten gardens now share more natural materials, planted edges, connected entrances and gentler lighting.

**Why:** Consistent finishes and thoughtful connections make the different gardens feel like parts of one place.

### [2026-10-06 09:53] Changed

**Tech:** `GardenAreas`, `GardenAreaFlora`, `GardenBedSurfaces`, `area_refinement.py`, `area_botanicals.py` — refined habitats, detailed collection plants and grounded placement

**Dev:** Refine all ten habitats through Blender MCP and reuse the established botanical geometry/detail/PBR workflow for all eighteen regional species and their four growth stages. Replace decorative placeholder plants with shared detailed meshes batched by habitat and canopy/dusk controls; refresh their transforms after terrain edits. Fit continuous flowing water, softened textured banks and curved paving to native creek/path geometry. Add UV-mapped weathered bark from built-in ImageGen, log end grain, repaired bridge rails, woven glasshouse shade, aligned potted collections, slatted bench and harvest table. Reserve rock/log/step/container clearance during authoring and reject planting through scenery and furniture across garden beds. Move only the four unchanged free terrace starter containers to safe locations, preserving IDs and contents; retain user-moved containers. Make orchard and kitchen soil use existing changeable bed finishes with compatible save restoration and sculpted-ground metadata. Preserve catalogue IDs, existing plants, activity progress, dismissal state and saves; add player release 45. Review actual whole-garden and walking-height captures across multiple passes. The complete project suite passes, including Compatibility and Forward+ area/gameplay checks, all atlas arrivals, 490 ground rays, twelve walks, sculpting, migration, finishes and container restoration; asset checks verify all 28 area models with 465,842 triangles, and read-only Blender checks pass all 33 source libraries with packed images. A fresh local Web export verifies every model and texture reference and packages successfully; the review gallery works at 320 px with all twenty photographs.

**Plain:** All ten new gardens have more natural plants, water, paths and furnishings, with clear planting spaces and soil finishes players can change.

**Why:** Richer, coherent scenery and correctly placed objects make the gardens more enjoyable to explore and personalise.

### [2026-10-05 22:47] Fixed

**Tech:** `GardenAreas.prepare_meshes`, `tests/areas.gd`, `tests/walking.gd` — imported habitat ground collision

**Dev:** Read Blender terrain and solid custom properties from Godot's glTF `extras` metadata, retaining direct metadata and name compatibility. Numbered ground pivots now register every area's editable terrain with matching collision; alpine moss-rock ground is no longer misclassified as an obstacle. Reproduce missing floor rays and actual viewer falling in eight atlas arrivals before the fix. Add checks for all ten arrivals through the real viewer update, 490 terrain rays across collision partitions, twelve area/approach walks, matching collision after a restored terrain edit, and floor landing before/after walking with rejection of falling below terrain. Route the Moon Garden walking fixture around its lantern and allow a brief landing after descending paths. Preserve assets and garden saves; add player release 44 and import workflow notes. Area gameplay checks pass headless and in Compatibility and Forward+, and original garden walking, area asset and update-dismissal checks pass.

**Plain:** All ten new garden areas now have solid ground so visitors can walk through them safely.

**Why:** Players should be able to explore the new gardens without falling through the scenery and off the map.

### [2026-10-05 22:09] Added

**Tech:** `GardenAreas`, `GardenAreaCatalogue`, `GardenAreaAtlas`, `build_distinct_areas.py` — ten connected, functional garden habitats

**Dev:** Author ten distinct 24 m landscapes and eighteen collection plants through Blender MCP, with independent terrain, UV-mapped timber/stone/brick/glass, generated mossy granite and aged brick textures, packed editable source libraries and 28 self-contained GLBs. Add a free atlas, eastern walking approach, regional starter planting, usable benches/containers, water and shade controls, fern discoveries, succulent offsets/rain covers, pollinator journal/season coverage, orchard training/compatible grafts/fruit baskets, companion planting/rotation/kitchen recipes, three restorable year-round glasshouse bays with mist/vents/shade, stream irrigation gates, alpine windbreaks/snowmelt/chime and dusk-opening flowers/lanterns/photo memories. Preserve ordinary care, reserved request harvest, petal difficulty and one-time/daily rewards. Extend collision, sculpting, wildlife and sound transitions; orient native walking surfaces and authored masonry correctly and use continuous collision beneath narrow steps/planks. Keep legacy expansion coordinates and shift their indices, automation, nursery, surface and wild-collection keys only on the first migration. Persist activities and tree metadata, validate uploaded controls/species, retain update dismissal and add player releases 42–43. Provide actual mature in-game atlas previews and an isolated `--areas-showcase` garden. The complete project suite passes, including both renderer area runs, movement, all activities, save migration/reload, 320/390 px and landscape atlas layouts, existing tools/tutorial/touch/dense gardens and audio. Asset checks verify all 28 meshes and 987,333 triangles; read-only Blender checks verify every packed source library. A complete local Web build passes 397 exported models and 9,031 texture references, including the packed area layout; the packaged site is 448.2 MiB with 23 data pieces.

**Plain:** Explore ten new gardens, each with its own scenery, plants and useful activities, while keeping your established garden's progress.

**Why:** Different landscapes and gardening routines give players more places to discover, tend and make their own.

### [2026-10-05 19:45] Added

**Tech:** `GardenEquipment`, `GardenWorkshop`, `GardenContainers` — functional equipment, elevated planting pockets and stored plants

**Dev:** Give ten working equipment kinds distinct benefits: compost, castings, mulch and starter-mix recipes, rain storage and finite morning irrigation, toggled shade and seasonal shelter, fed songbirds, hive growth and insect-hotel stress relief. Reserve active neighbour-order harvest, cap combined growth bonuses at 30%, upgrade batch slots or rain capacity, retain paid upgrade refunds and finish resting batches once. Add eight container specifications with size/layer limits, ray-targeted elevated pockets and modal controls for planting, care, gathering and nursery storage. Stable structure IDs preserve each pocket through moving, rotation, terrain edits and save restoration; pack contents before refunding containers and restore complete displays with touch Undo. Keep plant growth, variation and care when storing/replanting, preserve compatible v1/v2 garden saves and validate new uploaded state. Add eleven textured GLBs, shop cards and inspectable scenes with a separate packed Blender source library and deterministic builder. Add player releases 40–41, guide/reference notes and focused real-game, save, tool, recipe, wildlife and responsive-layout checks in both renderers. Match existing embedded texture imports and remove redundant generated JPEG copies. The full project suite passes, including legacy saves, update dismissal, tools, orders, touch, dense rendering and Compatibility/Forward+ checks; final focused tests verify the embedded models, workshop feedback and Wander/touch entry controls. Read-only Blender source checks and all 32 structure asset checks pass.

**Plain:** Make useful garden supplies and plant real displays in pots, raised beds, hanging baskets and vertical or tiered planters.

**Why:** Equipment and containers create more ways to tend, arrange and expand a garden with benefits players can choose for themselves.

### [2026-10-05 17:34] Fixed

**Tech:** `GardenPlantGrowth`, `fruit_tree_geometry.py`, `fruit_growth.gdshaderinc` — branch-attached fruit growth and varied fruit-tree models

**Dev:** Replace origin scaling for all 13 fruit trees with local shader growth around encoded twig attachments, including young fruit. Preserve the existing foliage and saved shape variation; use grouped meshes and shared size materials with batch invalidation at size changes. Carry growth through placement previews and selection outlines. Rebuild only the affected mature and bud GLBs and three editable libraries with verified recovery copies; vary occupied twigs, fruit size, tilt, stalk length, profiles and pigment using an independent deterministic random stream. Correct inward-facing fruit normals and refresh all 13 seed-menu portraits. Keep catalogue IDs, save compatibility and harvest behaviour stable. Add focused imported-attachment, growth, preview, outline and batching regression checks, workflow notes and player release 38. The full gameplay smoke suite passes, followed by final asset/placement checks and imported fruit checks plus 65 stage renders per renderer in Compatibility and Forward+. Read-only Blender checks verify all source libraries and packed images.

**Plain:** Fruit stays on its branches as it ripens, and fruit trees have more natural sizes, colours and spacing.

**Why:** Fruiting trees should look alive and grounded instead of floating fruit around their trunks or repeating identical decorations.

### [2026-10-05 17:17] Added

**Tech:** `GardenEconomy`, `GardenExperience.settings_page`, petal awards and save validation — selectable petal earnings

**Dev:** Add Easy (100% of original earnings), Medium (60%) and Hard (30%) in Settings, applying the selected rate to spare-harvest sales, neighbour deliveries and raked finds. Carry integer hundredths across rewards, rate changes and saves so split sales do not lose value through rounding; preview actual order payouts. Preserve current balances, prices, refunds, growth and free plot progression. Default new and legacy gardens to Easy, persist the choice and remainder in compatible v1/v2 save handling, and validate uploaded fields. Add player release 39 and guide notes. Focused arithmetic, upload/recovery and update-dismissal tests pass; real Compatibility-renderer checks cover each income source, reserved items, duplicate deliveries, full refunds, reloads and desktop/touch Settings layouts.

**Plain:** Choose Easy, Medium or Hard petal earnings in Settings and change the pace whenever you like.

**Why:** Slower optional earnings make purchases more deliberate as a mature garden produces more harvest.

### [2026-10-04 19:09] Performance

**Tech:** `prepare_export.gd`, `build_web.py`, `export_environment.py`, Web preset and audio imports — smaller browser download with unchanged model detail

**Dev:** Share byte-identical Basis textures and native image payloads across all 358 imported models, retaining mipmaps, dimensions and transparency. Modify disposable SceneState resources rather than repacking nodes, preserving meshes, LODs, rigs and authored animation; leave self-contained GLBs and Blender masters intact. Generate 489 shared textures outside Git, exclude obsolete extracted maps and redundant model JPGs, and load every model from the actual PCK before packaging. Strip UV/colour channels ignored by world-space landscape shaders and join only exact position/normal duplicates; verify every ordered triangle and normal against main, retaining the shoreline, playable garden and all 28,869 trees. Compress four music loops and rain with QOA, retaining quiet ambience as PCM after codec comparisons; verify 40.5–50 dB decoded SNR, original phrase lengths and smooth seams. Fix the private browser benchmark to use the CSP-compatible JavaScript interface. Clean-cache build passes all 358 models/8,417 texture references, pack/WASM integrity and browser security checks; day-77 garden renders in Chrome. Full gameplay and renderer checks pass, with an isolated smoke rerun clearing a transient Metal fence timeout. Live compressed game data falls from 674,899,309 to 420,964,892 bytes (34 to 21 pieces); complete local site is 432,087,751 bytes, approximately 37% smaller overall. Add player release 37; save format and dismissal preferences remain compatible. Keep private fixtures and generated resources out of source control and the final site.

**Plain:** The garden's first download is about 254 MB smaller while keeping its detailed plants, animals, structures and familiar sounds.

**Why:** Players reach the garden sooner and use less bandwidth without sacrificing the artwork they chose.

### [2026-10-04 16:58] Performance

**Tech:** `GardenPlantBatches`, `GardenPlantIndex`, `GardenPlantGrowth`, `GardenTouch` — dense-garden rendering and care

**Dev:** Profile a disposable copy of the supplied day-77 save containing 1,739 plants and 55 structures. Batch visible organs and border planting in 6 m cells, send saved shape variation through MultiMesh custom data, and retain individually outlined selections without duplicate renders. Update only affected transforms for trims within a growth stage; rebuild on stage or placement changes. Index nearby targeting, layered overlap and canopy shade; calculate growth conditions once per morning, reuse seed-marker meshes only when needed, and restore saved scales without startup tweens. Auto graphics uses 85% resolution when no explicit resolution is selected, lighter antialiasing (FXAA where supported), earlier distant LOD and shorter small-plant shadow ranges; Standard restores full detail, while Mobile keeps its existing settings. Direct Chrome comparison against main shows median frame times of 56.6 → 35.6 ms near the pergola and 158.6 → 49.0 ms across the dense terrace, with draw calls reduced by approximately 70–83%. Add reusable isolated benchmarks, real-renderer interaction/settings checks and player release 36; preserve save schema and dismissal state.

**Plain:** Fuller gardens are smoother to explore and tend, with automatic graphics keeping detail closest to the player.

**Why:** Repeated plants should not make a large, well-loved garden unnecessarily slow to enjoy.

### [2026-10-04 16:57] Fixed

**Tech:** `GardenClimbingSupport`, `build_climbing_details.py` — realistic support growth in place of oversized climber ovals

**Dev:** Identify the screenshot's lilac rows as generic climbing-support spheres, including Clematis around the saved pergola. Replace them with small curved Sweet pea/Clematis blossoms, appropriate pea/cucumber/jasmine flowers, compound leaves and a continuous thin stem following the authored post coordinates for rotated arbors, pergolas, trellises and gazebos. Keep support growth in world coordinates so specimen rotation and height variation cannot skew it; update on care, rearrangement and terrain events, respecting growth/bloom stages. Group support organs and share existing botanical surface maps rather than embed duplicated textures. Preserve the open Blender project by building six small organ GLBs in an approved background process. Add player release 35 and botanical/profile documentation.

**Plain:** Climbing flowers now follow their supports naturally instead of growing oversized rows of pink ovals.

**Why:** Recognisable flowers and grounded stems make the planting easier to enjoy up close.

### [2026-10-04 14:52] Added

**Tech:** `art_source/animal_studies/wombat`, `build_animals.py`, `preview/preview.gd` — supplied wombat sculpt coat, rig and motion study

**Dev:** Import the supplied roughly two-million-triangle STL through Blender MCP, preserving the original and a dense hidden source reference. Close thin printed-fur folds with a continuous voxel surface, retain paws/claws during relaxation, fit small eyes and export a 62,356-triangle study with packed WebP maps and a 21-bone rig. Generate coarse fur colour detail and convert all new maps to WebP, saving 47.1% versus their PNG equivalents with lossless normal/alpha checks. Bake idle, slow four-beat walk, forage, look and standing rest; correct uneven sole contacts and keep ear weights off the tall back. Extend the isolated comparison with a frozen main wombat baseline, per-animal capture reports and actual rendered GIFs. Verify all clip loops, weights, anatomical ear bounds and supporting paws approximately 1 mm above the floor; render all actions in Godot Compatibility and Forward+. Refresh the MCP review scene while preserving the existing interactive project and selection. Keep the production wombat, model selections, saves and player release history unchanged.

**Plain:** The supplied wombat now has a detailed coat and gentle movement, with a viewer to compare it beside the garden's current wombat.

**Why:** A stronger sculpt and restrained, grounded movements make the next animal model easier to judge before adding it to the garden.

### [2026-10-04 13:56] Changed

**Tech:** `GardenArt`, `GardenAnimalMotion`, `GardenCompanion`, `GardenVisitors`, `animal_studies/promote.py` — approved supplied-sculpt production animals

**Dev:** Replace cat, dog, fox, echidna and rabbit production GLBs with the approved STL-based models. Preserve rig facing wrappers, per-instance animation resources and navigation roots; map visitor alert/forage states, match walk speed to stance timing and integrate rabbit travel during flight. Add grounded companion pet/settle actions and a cat stretch without changing approved anatomy or coats. Embed all five models' maps as WebP, preserving lossless normals and alpha; retain packed editable game sources, canonical exports and frozen main review baselines. Record the new selections and protect them during older library rebuilds. Add production rig/clip/contact checks and extend source verification. Add player release 34; existing saves and dismissal state stay compatible.

**Plain:** The approved detailed cat, dog, fox, echidna and rabbit now appear in the garden with their coats, natural movement and familiar interactions.

**Why:** Better animal shapes and species-specific detail make companions and quiet visitors more enjoyable to watch.

### [2026-10-04 12:31] Added

**Tech:** `art_source/animal_studies` — supplied fox, dog, echidna and rabbit sculpt texture/animation prototypes

**Dev:** Import each roughly two-million-triangle STL through Blender MCP without changing the active authoring scene, preserve dense references in packed sources, and export 56–67k-triangle weighted prototypes. Fit asymmetric eye sockets, add species coats, short laid fur and distinct baked walk/hop/forage/look actions. Use a padded echidna spine atlas to avoid UV/ray-bake seams. Convert every new map and embedded GLB image to WebP, saving 63.2% versus the corresponding PNGs with lossless normal/alpha checks. Extend the isolated cat comparison to five species, measure posed heights and retain fixed baseline joint tracks so runtime GLTF loading does not distort the old fox. Verify packed maps, weights, finite/looped motions, sampled floor contact and actual Godot rendered motion. Keep production models, saved selections, player history and live exports unchanged; further retopology, download optimisation and interaction/navigation integration remain production work.

**Plain:** Four supplied animal models now have distinct coats and movement, with a separate viewer to compare them with the garden animals.

**Why:** Better anatomical starting shapes and species-specific detail make the next animal design choices easier to review.

### [2026-10-04 11:26] Added

**Tech:** `art_source/cat_study` — isolated supplied-STL cat texture, skinning and motion experiment

**Dev:** Preserve the supplied two-million-triangle sculpt as a hidden Blender reference and create a 57k-triangle GLB with baked anatomical tabby pigment/normal maps, inset eyes and blinking lids, weighted short fur and fine whiskers. Bake a 24-bone rig's planted-contact IK into idle/look/walk clips; classify asymmetrical paw weights using measured centres. Add a standalone Godot comparison with the retained production cat and its existing rigid motions, plus packed-map, weight, loop and contact validation. Keep production assets, model choices, saves and player release history unchanged; the prototype still needs sculpt/retopology cleanup and companion interaction clips before integration.

**Plain:** A separate animated, textured cat prototype lets us compare the supplied model with the cat currently in the garden.

**Why:** A better anatomical starting point can produce more convincing animals while keeping the existing garden safe to review against.

### [2026-10-04 10:12] Added

**Tech:** `GardenSaveFiles`, `GardenSaveFormat`, `GardenExperience.settings_page`, `web/save-files.js` — portable garden JSON download and upload

**Dev:** Add Settings controls for current-save export, confirmed import and recovery-copy export on desktop and web. Validate v1/v2 file shapes, catalogue references and size before touching the active save; preserve raw bytes and unknown fields. Save current progress, atomically write a previous-garden backup, then atomically install the selected copy and rebuild the scene. Check writes and report failures. The browser uses an external file-picker bridge under the existing CSP; verify the IndexedDB mount once per engine session so legitimate scene reloads retain imported progress. Avoid briefly requesting pointer capture while Escape opens Settings, which can lock the cursor over the menu in the browser. Return to Settings after importing; only request browser pointer capture during an active player gesture. Add save/recovery, responsive confirmation and browser file-flow checks.

**Plain:** Keep a downloadable garden copy and upload it to continue on another device, with a backup of the garden you replace.

**Why:** Players can protect their progress and move their garden between devices or browsers.

### [2026-10-03 21:46] Performance

**Tech:** `export_presets.cfg`, `GardenArt.save_card`, `tools/prepare_bed_textures.py` — compact runtime image encodings and source-map export exclusions

**Dev:** Convert 169 plant/ornament portraits and six landscape textures to WebP where smaller, verifying exact pixels and transparency for lossless conversions. Keep rebuild pigments in source folders while excluding separately imported copies of GLB-embedded maps. New opaque grass pigments use JPEG inside glTF, preserving normal/roughness maps; ground textures have mipmaps and the welcome photograph uses high-quality lossy compression. Browser export and source-library checks cover the resulting resources. The packaged site decreased from 667,383,235 to 663,674,270 bytes (3.54 MiB) despite the new plants and finishes; native/Compatibility, save and loader checks pass.

**Plain:** Garden images take less space while retaining their detail and transparent edges.

**Why:** Smaller downloads make entering the garden easier as its plant collection grows.

### [2026-10-03 21:45] Added

**Tech:** `GardenBedSurfaces`, `ground_detail.gdshader` — reusable whole-bed surface finishes

**Dev:** Add soil, desert sand, Japanese gravel, pine bark mulch, slate chips, warm pebbles and dark compost to the Shop with previews and an unlocked-bed selector. A paid finish is owned permanently and can be reused or replaced freely. Copy actual sculpted soil triangles rather than changing collision, plants, capacity or care rules. Persist purchases and bed choices in compatible schema-2 saves, default missing fields to soil, and reject unknown/locked-bed records. Store the four generated material originals and exact built-in ImageGen prompts for rebuilds.

**Plain:** Choose sand, stone, bark or earth for an entire bed without disturbing its plants.

**Why:** Desert, woodland and Japanese-style gardens can each have an appropriate ground finish.

### [2026-10-03 21:44] Added

**Tech:** `build_low_grasses.py`, `GardenCatalogue` — twelve low-growing plants, IDs 136–147

**Dev:** Build distinct creeping and clumping models with early growth stages through Blender MCP in an isolated library, preserving the active Blender scene. Add dwarf/black mondo, velvet zoysia, buffalo grass, creeping bentgrass/red fescue, sheep's/bearskin fescue, blue moor grass, Evergold/Snowline sedges and dwarf golden sweet flag. Preserve earlier IDs and saves; add searchable botanical names, model-rendered portraits and independent geometry/stature budgets.

**Plain:** Twelve short and creeping plants bring softer edges and low carpets to the garden.

**Why:** More choices at ground level make small gardens and layered plantings easier to design.

### [2026-10-03 21:43] Fixed

**Tech:** `GardenWildlifeMotion`, `refresh_wildlife` — visitor-pair spacing and independent animation phases

**Dev:** Normal gameplay intentionally spawns native-bird and lorikeet pairs. Lorikeets previously shared arrival timing and almost identical routes. Assign species-specific pair slots, separate perches (including bird-bath rim positions), offset approaches and arrivals, and start animation clips at distinct phases. Verify a full 56-second visitor cycle for overlap and asynchronous wingbeats through the normal dispatcher.

**Plain:** Visiting birds have room to fly and rest beside each other with more natural timing.

**Why:** Bird pairs no longer look like synchronised copies.

### [2026-10-03 21:42] Changed

**Tech:** `web/shell.html`, `GardenExperience.welcome` — supplied garden photograph behind start screens

**Dev:** Replace the browser's woodland backdrop with the supplied Bk.jpg composition, using full-resolution WebP in the browser shell/migration page and in-game welcome. Preserve existing timber framing and controls. Update exported-site checks to require the new image.

**Plain:** A richly planted garden view welcomes players at the start screen.

**Why:** The introduction now reflects the user's chosen garden image.

# Changelog

### [2026-10-03 20:26] Changed

**Tech:** `art_source/overhaul/model_choices.json`, `selection_policy.py`, `tools/model_comparison/apply.py` — apply the completed model review

**Dev:** Install the exact main ca52914 cat, dog, bee, frog and rabbit GLBs, retain the other 50 frozen candidates, and archive the five selected originals with their hashes. Individual Blender exports preserve these runtime choices while keeping new source anatomy editable. Restore procedural bee wingbeats, grounded frog hops and travelling/resting rabbit motion alongside the existing companion fallback. Keep strict byte checks for selected originals and skin/clip checks for upgraded animals; add movement regression coverage and player update 28. While its garden process loop is paused, the UI check explicitly repeats the live game's HUD updates to settle deferred text wrapping before checking geometry.

**Plain:** Keep the familiar cat, dog, bee, frog and rabbit while using the selected new versions of the other animals, structures and tools.

**Why:** Make the garden reflect the completed comparison and preserve those preferences through future model rebuilds.

### [2026-10-03 20:08] Added

**Tech:** `tools/model_comparison/`, `Compare Models.command` — temporary native model review viewer

**Dev:** Freeze 55 current GLBs and 33 counterparts from verified GitHub main ca52914, including extracted shed/cottage geometry and the original procedural footbridge. Show one pair with synchronized metre-scale cameras, lighting, authored clip playback and rest-pose restoration. Default to new, disable unavailable old variants, atomically save portable decisions and resume the review; snapshots remain ignored and outside web exports. Validate all variants/clips, rest transforms, navigation and persisted choices without replacing game assets or real review decisions.

**Plain:** Compare the previous and upgraded models side by side, choose which ones to keep and return to your saved review later.

**Why:** Let the final garden use the models you prefer before the overhaul is integrated.

### [2026-10-03 19:38] Fixed

**Tech:** `tests/soundscape.gd`, `tests/check_mountains.py` — verification cleanup and landscape resource-name checks

**Dev:** Explicitly released each test playback stream and cleared the player table before freeing the soundscape, allowing the mixer to retire its resources before shutdown. Checked both node and mesh-resource names for forest chunks after repeated Blender library appends; the export canonicalizer restores both without changing vertices.

**Plain:** Automatic checks now close their audio cleanly and catch renamed landscape resources earlier.

**Why:** Keep verification reliable while rebuilding and reviewing the garden's model libraries.

### [2026-10-03 18:29] Changed

**Tech:** `art_source/overhaul/skin_rig.py`, `realism.py`, `common_hq.py`, `tools.py` — connected weighted skins and library-wide material rollout

**Dev:** Added continuous remeshed skins and real armatures for eight mammals and six birds, baking existing NLA controls into bone clips without changing navigation ownership. Smoothed anatomical weights and attached fur cards to the same rig; used tapered sparse cutouts and underlying-surface normals to avoid flake-like tufts; retained rigid wings/wrists, gripping feet, facial details and existing clip names. Revised species proportions, coat lengths, short-haired feet, fine tabby scale and staggered wombat walking. Added bee/moth thorax fuzz and replaced wooden insect cuticle. Rolled generated cedar/limestone/plumage/coats across the library with physical-scale timber/mineral UVs, smaller micro-normal/roughness maps and an isolated five-tool material library preserving hand geometry. Preserved the glTF exporter’s matched bone rest/inverse-bind matrices, explicitly reset neutral poses and kept canonical landscape names on repeated exports. Tests require neutral bind agreement, skins, normalized weights, bone/control agreement, embedded alpha and existing budgets. Isolated each asset export from the gallery to avoid evaluating unrelated rigs. Editable galleries and actual exported/game-rendered previews document the resulting detailed stylised assets.

**Plain:** Animals bend more smoothly and have more distinct coats and plumage, while garden structures and tools gain finer wood, stone and metal detail.

**Why:** Improve close-up believability and movement throughout the non-plant model library.

### [2026-10-03 17:24] Changed

**Tech:** `art_source/overhaul/realism.py`, `GardenArt.soften_fur` — generated material assets and three realism prototypes

**Dev:** Preserved six built-in image-generation albedo/opacity sources and exact prompts; added Blender tinting, coat UVs, curved outward-facing short-fur cards and separate contour/flight-feather materials. Exported revised cat, kookaburra and bench prototypes through MCP, retaining animation clips and dimensions. Refined jaw, hind limbs, tail, bird skull/neck/bill and feather UVs. Godot shares alpha-hashed fur materials, uses softer diffuse lighting and avoids tiny fur self-shadows. Reduced micro-normal/roughness map sizes while preserving 1K colour detail. Added checks for PNG hair alpha, runtime fur shading and existing grounded animation. Documented the remaining species anatomy, skin deformation, grooming, texture and performance work explicitly; this is not a finished realism pass for all models.

**Plain:** The cat, kookaburra and bench have a first pass of finer coat, feather and wood details.

**Why:** Establish and verify a material workflow for more believable close-up garden models.

### [2026-10-03 16:29] Changed

**Tech:** `art_source/overhaul`, `GardenArt.detailed_model`, `GardenAnimalMotion`, `GardenWildlifeMotion` — MCP-authored model libraries and articulated wildlife playback

**Dev:** Rebuilt 21 placeable structures, 26 animals and three scenery assets in isolated Blender MCP scenes, retaining the landscape and saved furnishing identifiers. Added packed PBR maps, 103 animal clips, inverse-kinematics steps with ankle compensation, private animation-path normalization and manual playback without root-motion ownership. Appended ten shop furnishings, added twelve species with distinct visiting routines, integrated rest and insect-hotel interactions, and refreshed shop cards and inspection scenes. Source textures are excluded from game exports, and the environment shed is consolidated from 462 meshes to eight material batches. Expanded model, source, movement, direction and structure-removal validation; kept per-model triangle budgets below 65,000.

**Plain:** The garden has richer structures, more detailed animals and new visitors that move and behave in different ways.

**Why:** Make close-up gardening and quiet wildlife watching more visually pleasing while preserving existing gardens.

### [2026-10-03 14:37] Added

**Tech:** `art_source/concepts/wildlife-and-existing-structures-2026-10` — additional wildlife and faithful structure concept references.

**Dev:** Add twelve animal proposals with distinct movement, visit timing and player reactions, including three mammals, four named bird species and five insects. Generate seven labeled reference sheets with the built-in image tool; use current model renders and source geometry to retain the shapes of all eleven shop furnishings and five permanent scenery groups. Refine hoverfly antennae, preserve selected PNGs and current shape references, and record exact prompts and primary wildlife sources. Keep runtime assets, gameplay, saves and player update numbers unchanged in this concept-only pass.

**Plain:** Illustrated ideas add twelve possible animal visitors and show more detailed versions of the garden's existing structures.

**Why:** Provides a complete visual and behavior brief to review before the next model-building pass.

### [2026-10-03 14:13] Fixed

**Tech:** `tools/build_web.py/package_site`, `web/loader.js/loadChunk` — coherent browser downloads after updates.

**Dev:** Include each decoded pack piece's SHA-256 in its filename so different deployments never reuse a URL for different bytes. Revalidate the manifest and retry failed transfers or integrity checks once with a cache-reloading checksum-qualified request; continue checking both size and digest before starting Godot. Reproduce the exact previous error using a four-hour HTTP-cached old piece and a new manifest in isolated browsers; cover same-size stale bytes, truncated gzip and persistent corruption, and validate exported filenames. Preserve saves and migration and record player Update 22. Live headers showed a four-hour asset cache while the manifest revalidated, and a fresh isolated Chrome profile loaded the preceding production build.

**Plain:** The browser game keeps update files together and can recover automatically from an incomplete download.

**Why:** Lets returning players open the garden reliably after an update without clearing their saved garden.

### [2026-10-03 13:58] Added

**Tech:** `art_source/concepts/garden-expansion-2026-10` — structure and animal design references.

**Dev:** Create a new branch from published main and add six labeled concept sheets generated with the built-in image tool: a ten-structure overview, two detailed structure sheets, and three animal sheets covering all twelve wildlife models and both companions. Preserve text prompts and document proposed structure uses, current animal behaviour and the mother-with-joey variant. Explore new naturalistic designs from text briefs without replacing runtime assets. No player update number is added because this concept pass does not change gameplay.

**Plain:** New illustrated ideas show ten possible garden structures and fresh designs for all existing animals.

**Why:** Gives the next art pass a complete visual direction to review before building game models.

### [2026-10-03 13:33] Changed

**Tech:** `LICENSE`, `LICENSING.md`, `README.md` — custom free-play and source-sharing licence.

**Dev:** Replace the current first-party MIT offer with the Zend Garden Free Play and Share-Alike Licence 1.0 for future releases. Require no paid game access or gameplay unlocks, complete corresponding source for distributed/publicly hosted derivatives and the same terms for derivative code and assets. Permit voluntary donations without privileges, separate services and gameplay media; retain third-party licences, contributor copyrights and permissions granted with earlier MIT copies. Describe the project as source available, explicitly disclose that the custom wording has not had legal review, and document that historical MIT forks cannot be retroactively restricted. Publish a licence-only GitHub change without including pending gameplay or asset changes. No player update number is added because this does not change play.

**Plain:** Future versions and shared derivatives must stay free to play and share their editable source under the same rules.

**Why:** Expresses the creator's wish to keep the garden freely playable and its derivatives available for others to modify.

### [2026-10-03 13:04] Added

**Tech:** `GardenClearView, GardenInterface, GardenTouch` — HUD-free garden viewing.

**Dev:** Add Enjoy the view buttons to the desktop HUD, Guide and touch Garden drawer, with H shortcut. Hide UI layers, held tools, selection outlines, cursors and placement previews while time, weather and wildlife continue. Freeze walking, preserve the tool/menu/pointer state, and consume the first return key/click/tap, including synthetic touch mouse presses and the complete return finger gesture. Measure plain instruction text using its actual wrapped height so it stays above the toolbar on compact windows. Keep save schema and dismissal settings unchanged. Native/Compatibility control and responsive-layout checks, the gardening smoke test, read-only Blender source checks and browser package/security checks pass. In the exported Chrome game, H hides the overlays and G restores the held can and HUD without advancing the saved day.

**Plain:** Enjoy the garden with the interface and held tool hidden, then press any key or tap to return.

**Why:** Gives players an uninterrupted view without losing their current gardening task.

### [2026-10-03 13:04] Changed

**Tech:** `Catalogue.ROWS, art_source/plant_specs.json` — six bamboo varieties in Grasses.

**Dev:** Change only the category for IDs 68–72 and 80; preserve their IDs, growth days, capacities, placement layers and meshes. Update catalogue-count coverage to 24 grasses and 21 trees, including two-column tree-card coverage.

**Plain:** All six bamboo varieties now appear in the Grasses seed category.

**Why:** Keeps related plants together so they are easier to find.

### [2026-10-03 13:04] Fixed

**Tech:** `art_source/build_tools.py, assets/tools/can.glb` — rounded, attached can handle.

**Dev:** Replace the angular floating rear handle with a curved enamel loop, two body-mounted collars and a dark grip. Adjust first-person placement to keep the loop in frame. Rebuild the can GLB and complete hand-tools source in an isolated Blender scene; support targeted --only exports. Verify the handle in actual native and browser hand views and confirm all source-library images are present.

**Plain:** The watering can has a rounded handle that joins its body neatly and fits the hand view.

**Why:** Makes the can more believable and comfortable to look at.

### [2026-10-03 13:04] Added

**Tech:** `GardenTools.repeat_mouse` — held desktop watering.

**Dev:** Add watering to held mouse tool repetition, respecting the existing cooldown, aim, can upgrades, menus, photo mode and day-transition guards. Release stops watering; a return-from-view click is canceled until release.

**Plain:** Hold and sweep the watering can across the ground to water an area.

**Why:** Makes watering larger areas easier without repeated clicking.

### [2026-10-03 12:40] Fixed

**Tech:** `botanical_additions_forms.py/climber`, `assets/plants/plant_09.glb`, `assets/plants/plant_10.glb` — revised Sweet pea and Clematis flowers.

**Dev:** Preserve IDs 9 and 10 and their foliage envelopes while rebuilding flowers with explicitly triangulated curved petals. Sweet pea has banner, wing and keel petals; Clematis has outward-facing sepals and fine cream stamens. Export matching buds and refresh catalogue portraits, with packed opaque PBR materials. Read revised sources last during growth rebuilds. Validate both renderers, previous placement envelopes, growth/preview contracts and the full game suite; record player Update 17.

**Plain:** Sweet pea and Clematis now have clearer, naturally shaped flowers that face out into the garden.

**Why:** Makes these climbing flowers easier to recognise and enjoy up close.

### [2026-10-03 12:40] Added

**Tech:** `GardenCatalogue`, `GardenSeedCollection`, `botanical_additions.blend`, `build_plant_growth.py` — ten ornamental grasses and twenty cacti/succulents.

**Dev:** Append IDs 106–135 without changing existing rows, growth days or save schema 2. Add a compact two-line category button, common/botanical-name search, 30 mature GLBs, species-specific early growth meshes and model-rendered portraits. Author ribs, areoles, spines, joined pads, patterned blades, branching seed heads, fleshy rosettes, tubular jade leaves and split living stones from botanical references. Keep succulent surfaces opaque, disable leaf wind and restrain instance deformation. Preserve the 300-pixel ornate menu and plain shortcut text. Add coverage for catalogue counts, packed surfaces, rigid organ rendering and responsive category browsing. Full asset/runtime suite, read-only source-library checks, browser package/security checks and actual Chrome save migration tests pass; new plant IDs survive a browser save. Record player Update 16.

**Plain:** The seed collection now offers ten more grasses and a new category of twenty cacti and succulents.

**Why:** Gives gardeners more recognisable plant shapes and textures to combine in their gardens.

### [2026-10-03 12:22] Fixed

**Tech:** `web/save-format.js/validateSave` — accept saved watered-ground patch records.

**Dev:** Match `GardenTools.water_ground` by validating each patch's finite `x`, `z`, `radius` and `until` fields instead of treating watered ground as scalar terrain offsets. Preserve save bytes and migration archives without conversion, including expired patches. The deployed validator reproduced the reported startup message with a valid watered save; validation fails before Godot starts or autosaves. Cover v1/v2 encrypted copies, migrated-save reloads, later progress, malformed-patch rejection and unchanged databases in Chrome and WebKit. Verify watered saves in the existing exported Godot runtime and retained bytes on mount failure; record player Update 15 and check update dismissal, the browser loader, package and security checks. Publish clean source commit `46225f4` as production deployment `def7b039` and verify live encrypted transfer, exact-byte import, actual Godot startup, watered-save reload, unchanged source storage and retained latest progress; GitHub Actions passes.

**Plain:** Saved gardens with watered ground can open again after a refresh or a move to the new address.

**Why:** Restores access to affected gardens while preserving their progress and recovery copies.

### [2026-10-03 11:07] Added

**Tech:** `GardenLeisure`, `GardenCompanion`, `GardenTouch`, `garden.gd` — furniture viewpoints and companion invitations.

**Dev:** Add nearby facing interactions for benches, pergolas and ponds, respecting structure rotation. Resting exposes clickable companion invitations on desktop, right-drag look and safe exits through movement, tools or removed furniture; saves retain the pre-rest ground position. Add path-following call/settle commands, petting animation, sunny cat stretches and dog sniffing, using existing articulated models. Mirror actions in touch Interact and Garden controls, document controls and record Update 14. Validate real navigation, rotated furniture, pond camera direction, reach, save position, pet animations and touch commands in native and Compatibility renderers. The full project suite passes, and the local browser export passes package and security checks.

**Plain:** Garden furniture now offers places to pause, with companions you can call, pet and invite to share the view.

**Why:** Gives players more ways to enjoy and inhabit the garden they have made.

### [2026-10-03 11:00] Added

**Tech:** `GardenTutorial`, `GardenExperience`, `garden.gd` — interactive welcome walk.

**Dev:** Replace the initial five-page welcome with an optional five-action garden lesson. Persist progress and the planted flower in an optional schema-2 field, handle removed lesson plants, and grant only that flower a first-morning bloom. Add a separate one-flower welcome request without replacing ordinary orders; prevent its replenishment. Add first-use terrain, layer and dormancy hints. Verify real tool actions, delivery accounting, saved progress, skipping, replay, actual touch buttons and desktop/phone card bounds without covering aiming or movement. Confirm in isolated Chrome profiles that both legacy saves load and a saved welcome lesson resumes through keyboard input and persists its next morning. Record Update 13.

**Plain:** New gardeners can learn by growing and sharing their first flower, with the option to skip or resume later.

**Why:** Makes the first garden experience easier to learn without remembering pages of instructions.

### [2026-10-03 09:59] Changed

**Tech:** `GardenTheme`, `GardenInterface`, `GardenSeedCollection`, `garden.gd/make_ui`, `GardenTouch`, `GardenUpdates` — original brown frames and a compact sidebar.

**Dev:** Restore the existing wood/button textures, decorative borders and serif font family across menus, HUD panels, touch readouts and update history. Use a 300-pixel desktop sidebar instead of the previous 350–420-pixel range, with three-column categories, smaller reflowing desktop cards, constrained buttons and shorter shop labels. Retain search, filters, favourites, recent planting, shop previews, care inspection and structure selection. Remove background styles from shortcut instructions and the compact desktop readout, retaining only text shadows. Preserve responsive positioning and save fields; record player Update 12 and verify menu width across Seeds, Shop, Orders, Settings and Guide on desktop/phone layouts, plus browsing, touch gestures and saved update dismissal.

**Plain:** The familiar warm brown frames return with a slimmer sidebar and unobtrusive shortcut text.

**Why:** Restores the garden’s visual character and leaves more of the landscape visible while browsing.

### [2026-10-03 09:40] Added

**Tech:** `GardenStructureTarget`, `garden.gd/update_hover`, `perform_action`, `GardenTouch.act` — surface targeting and removal tint for placed structures.

**Dev:** Cache two-sided mesh-derived picking shapes on a dedicated query-only collision layer, following rotated structures without changing walking collision. The Remove tool selects the closest visible surface within reach and before terrain, tints its materials warm red without changing shared resources, and displays the structure name and full refund. Use the same node target for dispatch and touch Undo, clear selection after removal or tool changes, and retain existing structure save and refund semantics. Cover all eleven structure types, overlapping plants, material restoration, reach, terrain occlusion, saved removal and restoration of custom signs and stocked ponds. Update the old synthetic stone-removal check to supply the selected object; settle viewport changes and pause world updates during injected touch tests. Add player Update 11.

**Plain:** Point the Remove tool at a garden structure to see it turn red before packing it away.

**Why:** Makes it clear which structure will be removed, even when aiming at its roof or a rotated part.

### [2026-10-03 09:21] Changed

**Tech:** `GardenTheme`, `GardenInterface`, `GardenSeedCollection`, `GardenTouch` — readable menu surfaces, typography and display-aware layout.

**Dev:** Use the engine's bundled body font, larger text, opaque green surfaces, light portrait backdrops and persistent gold selected-state borders. Replace the fixed desktop UI scale with logical display pixels and position menus, tools, crosshair and readouts from the available viewport. Reflow card heights around wrapped captions, collapse categories on short screens, constrain dropdown widths, and remove duplicated seed-card detail from the sidebar. Verify desktop/phone menu bounds, caption containment, control-mode switching, desktop targeting and existing touch gestures; add Update 10 and update the player guide.

**Plain:** Clearer text and calmer backgrounds make the garden menus easier to read on computers and phones.

**Why:** Keeps controls legible while giving plant choices and the garden view more room.

### [2026-10-03 09:20] Fixed

**Tech:** `plant_shape.gdshaderinc`, `GardenPlantGrowth.set_shape`, `GardenPlantInspector`, `garden.gd/ghost_material` — bounded plant variation on Compatibility/WebGL.

**Dev:** A full-world Compatibility render exposed exhaustion of the global instance-uniform buffer that isolated plant checks did not exercise. Compile ordinary shape uniforms for that renderer, give planted specimens private material values only when needed, reuse each specimen's owned materials when its shape changes, and retain shared identity values for decorative plants. Keep Forward+ instance uniforms and carry the same deformation into previews and outlines. Verify independent, repeatable plant shape, the full scene and its 142-plant dense bed. Use deferred node disposal in rendered tests, matching the game's lifecycle. Add rendered Compatibility checks to the regular suite and make the actual browser test reject native renderer errors as well as script failures.

**Plain:** Plant variation remains reliable in browser gardens with many plants.

**Why:** Prevents hardware shader limits from interrupting rendering as the garden fills out.

### [2026-10-03 08:51] Added

**Tech:** `GardenPlantInspector`, `garden.gd/aimed_plant`, `GardenTouch` — plant care inspector and consistent action target.

**Dev:** Outline the aimed plant and explain its growth stage, watering, season, greenhouse protection, shade source, stress and temporary watering boost using the same conditions as growth. Restore shared materials when the target changes and cache outline/preview variants through renderer cleanup. Use the displayed target for move/remove and touch undo, and expose layer switching while inspecting on phones. Cover overlapping plants, actual move actions, preview removal and responsive desktop/phone views.

**Plain:** Point at a plant to see how it is growing, what it needs and which plant your tool will reach.

**Why:** Makes crowded gardens easier to tend and explains why a plant may be growing slowly.

### [2026-10-03 08:51] Added

**Tech:** `GardenSeedCollection`, `assets/ui/shop`, `garden.gd/save_game` — searchable seed collection, filters and saved favourites.

**Dev:** Search all 106 species without rebuilding the input field, filter by growing season, light, authored mature height, colour and wildlife, and sort by name, height or growth time. Save favourites and the last twenty actual planting choices as optional version-2 save fields. Add ornament portraits rendered from the existing GLBs, touch-sized card controls, result counts and empty-state guidance. Verify filtering, persistent selection lists and real desktop/phone menus.

**Plain:** Find plants more easily, keep favourite seeds close and preview decorations before placing them.

**Why:** Reduces browsing time as the seed collection grows.

### [2026-10-03 08:51] Added

**Tech:** `build_plant_growth.py`, `GardenPlantGrowth`, `plant_shape.gdshaderinc` — supplementary growth models and persistent plant shape.

**Dev:** Generate separate Seedling, Juvenile and Buds meshes for all 106 species in a new editable Blender library without rewriting the mature source libraries. Export embedded PBR maps with compressed imports; added geometry totals 572,200 triangles under a 650,000 budget. Switch organs through development, flowering or ripening while preserving existing height/pruning behavior. Apply coherent instance bending/twist to foliage, blooms, previews and outlines. Persist shape seed and orientation in version-2 saves, with deterministic defaults for old gardens; add asset, stage, save and read-only Blender source checks. Record player-facing Updates 7–9 without renumbering prior releases.

**Plain:** Plants grow from small seedlings through young leaves and buds, with subtle differences in each planting.

**Why:** Makes growth easier to see and garden arrangements feel more natural.

### [2026-10-01 13:40] Changed

**Tech:** `wrangler.jsonc`, `functions/_middleware.js`, `web/_routes.json` — activate and verify the production garden move.

**Dev:** Create private R2 transfer storage with one-day abandoned-object cleanup, bind production only, and keep previews disabled. Deploy and verify the ordinary game with migration off before enabling it. Handle Pages' extensionless HTML routing without losing the moving page's cross-domain policy, with disabled-reader routes returning to the original game. Add an opt-in live Chrome check using isolated fixture saves; verify real R2 transfers, automatic navigation, exact-byte import, Godot startup, unchanged original storage, recovery access and retained latest progress on repeat visits. Record rollout/rollback deployments and ignore Wrangler's local cache.

**Plain:** Visiting the old address now gently carries your garden to zend.garden while keeping its original copy safe.

**Why:** Makes the move work on the real hosting setup, with a tested way to keep gardening if a transfer fails.

### [2026-10-01 13:30] Fixed

**Tech:** `garden.gd/browser_save_result`, `tests/migration_game.cjs` — browser save verification respects the production security policy.

**Dev:** Replace JavaScript evaluation with direct JavaScriptBridge object calls for save-ready/failure notifications. A deployed Chrome check exposed the blocked callback before production activation; run actual exported runtime tests with CSP applied, covering both save versions and failed IndexedDB mounting without overwriting the saved bytes.

**Plain:** The garden can finish its safety checks and open correctly under the live site's browser protections.

**Why:** Keeps the protective save check compatible with the real deployment without relaxing browser security.

### [2026-10-01 11:43] Added

**Tech:** `web/migration*`, `functions/api/garden-transfer/[action].js`, `garden.gd/browser_save_check` — protected domain migration with player-facing moving and arrival notes.

**Dev:** Add a read-only old-origin save reader, encrypted fifteen-minute transfer relay, separate immutable local recovery copies, staged and verified atomic promotion, explicit conflict choices, repeat-import receipts and game-session locks. Verify Godot’s mounted save before world creation to block blank-save autosave after an import/mount failure. Add an off switch and stay route, preserve save schema versions, increment player history to Update 6, and document private R2 binding/lifecycle, deployment and rollback. Test relay/encryption contracts, Chrome/WebKit failure paths with unchanged source bytes, actual exported Godot startup and failed storage mounting, and packaged site policy. Live activation remains off pending account resource setup and production verification.

**Plain:** Returning players can gently move their garden to its new cozy home, with the original copy kept safe and a choice if another garden already lives there.

**Why:** Makes the new address easy to adopt while keeping failed moves and rollbacks recoverable.

### [2026-10-01 08:11] Added

**Tech:** `GardenUpdates`, `GardenExperience.settings_page`, `settings.updates_seen` — dismissible player history and update counter.

**Dev:** Add a quiet responsive What’s new dialog with curated, non-technical entries for visible changes. Returning players see unseen entries once; dismissal persists in the existing garden settings, and Settings can reopen the full history. New visitors continue onboarding without historical update interruptions. Derive the displayed version from the newest numbered entry, document future increments in AGENTS.md, and cover dismissal/reload, reopening, keyboard input and desktop/phone layouts.

**Plain:** Players can see how the garden is evolving, close the update notes, and find them again in Settings.

**Why:** Makes meaningful improvements easy to discover without repeatedly interrupting play.

### [2026-10-01 08:11] Fixed

**Tech:** `build_shop.py/greenhouse`, `shop_library.blend`, `assets/shop/greenhouse.glb` — roof glazing orientation.

**Dev:** Align each roof pane’s width with the ridge and its long axis with the slope using an explicit orthonormal basis. Rebuild only the greenhouse using its existing suffixed source root and materials, retaining the other gallery assets and avoiding interactive scene changes. Verify all eight exported pane bays and roof-plane alignment, reproduce the failure against the previous GLB, render matched before/after views, and check packed source images.

**Plain:** The greenhouse glass now sits correctly along both sides of the roof.

**Why:** Removes the misplaced glass sheets sticking across the greenhouse roof.

### [2026-10-01 08:11] Fixed

**Tech:** `Soundscape.music_volume`, `default_bus_layout.tres/Music`, `GardenExperience` — exact music mute at zero.

**Dev:** Route all four music loops through a dedicated Music bus, mute that bus immediately at zero, and set each music player’s linear output to exact zero instead of fading toward the former -80 dB floor. Keep loop timelines running and nature outside the music bus. Restore music when the slider rises, and cover immediate mute/unmute, routing, continued playback and saved settings through both focused and actual settings-slider tests.

**Plain:** Moving Music volume all the way down completely silences the music while preserving nature sounds.

**Why:** Lets players choose a fully music-free garden without residual notes or a waiting period.

### [2026-10-01 07:44] Changed

**Tech:** `tools/build_audio.py`, `Soundscape.update_location`, `tests/check_audio.py`, `tests/soundscape.gd` — compatible area themes and calmer ambience.

**Dev:** Replace the transposed piano-like motifs and fixed C/G drone with four separately phrased felt-key, soft-pluck, low-flute and sustained-tone themes sharing a concert-tuned D/E/G/A/B palette. Render exact 64-second music phrases with wrapped note/reverb tails and 32-second circular nature loops; soften night insects and bird calls and remove the pitched water layer. Extend music fades, stabilize area boundaries, map later orchards/woodland by setting, and soften music at night/in rain while retaining independent volume settings. Add PCM pitch/level/loop checks and runtime coverage for theme selection, fades, playback pitch and mutes; document the musical direction and listening limits.

**Plain:** Each part of the garden now has its own quieter, more spacious tune, with smoother changes between areas and softer nature sounds.

**Why:** Removes distracting harmonic clashes and repetition so the garden feels more restful.

### [2026-09-28 21:08] Fixed

**Tech:** `GardenTouch._input`, `layout`, `layout_context` — independent touch aiming and responsive mobile HUD.

**Dev:** Derive looking movement from consecutive positions belonging to the same finger ID, avoiding the web backend's cross-finger relative deltas. Preserve concurrent movement/action ownership, consume duplicate synthesized gameplay mouse events, and clear contacts on cancellation, focus loss and resize. Add fixed top status/Seeds/Garden controls, bottom thumb controls, a readable tool card, contextual actions and two-column tool menus; preserve left-handed and size settings. Cover alternating finger IDs, incorrect relative deltas, release/cancel/reuse and HUD bounds/overlaps at seven viewport sizes, three control sizes and both handedness options.

**Plain:** Walking and looking together no longer makes the camera jump, and phones and tablets have clearer, consistently placed controls.

**Why:** Makes the garden easier to navigate and tend with two thumbs.

### [2026-09-27 18:42] Fixed

**Tech:** `garden.gd/update_placement_preview`, `ghost_material`, `leaf_preview.gdshader` — faithful botanical placement previews.

**Dev:** Preserve surface textures, normal maps, sidedness and leaf wind in tinted preview materials without mutating shared plant resources. Reuse preview yaw when planting, mirror current scale/rotation/bloom state when moving, distinguish individual move targets, and apply blocked-placement tint immediately on preview creation. Add a regression check for all 106 models and preview state transitions to the test runner. New planting previews continue to show the mature form while seedlings grow into it.

**Plain:** Plant previews keep their detailed shapes and orientation, and moving a plant shows its current size and flowers.

**Why:** Makes it easier to judge how a plant will look and fit before placing it.

### [2026-09-27 18:25] Changed

**Tech:** `.github/workflows/web-build.yml` — refresh the GitHub Actions build dependencies.

**Dev:** Update checkout to 7.0.1, setup-python to 7.0.0 and upload-artifact to 7.0.1 through the pending Dependabot pull requests. Keep immutable commit pins, read-only repository permissions, disabled credential persistence and the existing build configuration.

**Plain:** The automated tools used to build and package the browser game are up to date.

**Why:** Keeps the release process compatible with supported build tooling and its fixes.

### [2026-09-27 18:20] Removed

**Tech:** `scripts/garden.gd/make_world`, `animate_garden` — randomized ambient sphere meshes.

**Dev:** Removed the 35 randomly placed pale gold spheres and their idle motion so they no longer appear as floating dots in the sky or around the garden.

**Plain:** Removed the stray floating circles from the garden.

**Why:** Keeps the view clear of unexplained objects while looking around the garden.

### [2026-09-27 16:03] Changed

**Tech:** `web/shell.html`, `web/art/garden-woodland.jpg` — current in-game welcome-page background.

**Dev:** Replace the outdated lakeside backdrop with the current garden capture used in the README, showing the detailed planting and expanded mountain woodland. Encode the screenshot as a compact JPEG and use a new asset filename so returning browsers request the updated image.

**Plain:** The website's welcome screen now shows the garden as it looks today.

**Why:** Gives new players an accurate first impression of the updated game.

### [2026-09-27 15:50] Changed

**Tech:** `README.md`, `docs/player-guide.md`, `docs/development.md`, `web/shell.html`, `build_environment.py` — player-facing introduction, welcome-page controls and denser mountain woodland.

**Dev:** Rewrite the README around the 106-plant game, its tools, visitors and creative play, moving detailed controls and development instructions into linked guides. Remove the requested welcome-page phrases and show arrow keys for movement. Add 24,000 deterministic, spaced trees across all four background directions, using the runtime landscape proportions for slope rejection, a varied treeline and clearings. Preserve the original forest, lake, terrain and hamlet placement; omit unused forest UVs to keep the environment within its existing asset budget. Extend forest coverage checks and add a separate matched woodland review mode.

**Plain:** The public page explains the game more clearly, and the mountain slopes have much fuller woodland.

**Why:** Helps new players understand the garden and makes its surroundings feel more alive.

### [2026-09-27 14:01] Added

**Tech:** `botanical_expansion_forms.py`, `build_botanical_expansion.py`, `botanical_expansion.blend`, `GardenCatalogue` — 46 detailed botanical assets and catalogue entries, for 106 total.

**Dev:** Append IDs 60–105 for the approved 40 plants plus broccoli, cauliflower, capsicum, Brussels sprouts, leek and hemp. Model species-specific culms, needles, fans, compound/toothed leaves, petals, stamens and fruit; embed pigment, normal and roughness maps, including striped roses and mottled gum bark. Preserve original IDs/assets and Grasses entries, add growth/season metadata and jasmine climbing support, generate portraits, and extend asset/import/UI checks to the full catalogue. Keep editable expansion sources separate, share geometry primitives without scene side effects, and rebuild the two libraries sequentially. Research and rendering workflows are documented alongside the sources.

**Plain:** Adds 46 new detailed plants with recognisable shapes and colours, including bamboo varieties, redwoods, snow gums, roses, jasmine, fruit trees, vegetables and hemp.

**Why:** Gives the garden a wider, more believable range of planting choices while preserving existing gardens.

### [2026-09-27 13:00] Added

**Tech:** `GardenTools.gather`, `repeat_mouse`, `garden.gd`, `touch_controls.gd` — area gathering, independent reach upgrades and held-input harvesting.

**Dev:** Gather checks every planted layer and nearby border plant in a visible square, using the existing readiness, regrowth, basket and daily border-yield rules. Hold left click or touch Gather to repeat at 0.12-second intervals while changing aim; empty passes remain quiet, and releasing input, opening menus, photo mode or day transitions stops collection. Separate 45/90-petal upgrades unlock on days 3/18 and widen the square from 1.3 to 2.1 to 2.9 metres. Existing saves default to the base Gather level. Added coverage for stacked plants, immature/out-of-range plants, repeat limits, mouse/touch input, purchase gates and save migration.

**Plain:** Hold Gather and sweep over ready plants to collect them together, with shop upgrades for a wider gathering area.

**Why:** Removes repeated clicking and makes dense, layered gardens easier to harvest.

### [2026-09-27 12:48] Added

**Tech:** `scripts/garden_tools.gd`, `garden_sculpt.gd`, `terrain.gd`, `garden.gd`, `art_source/build_wildlife.py` — manual watering boost, adjustable pruning footprint, sculpting hoe and lady beetles.

**Dev:** Manual ground watering grants a non-stacking 1.2× growth multiplier for one game day, with a refreshable saved timer and slope-following wet patches. Each shears upgrade increases the maximum square side by 10%; bracket keys and touch controls resize it within purchased limits. Added a Blender-built hoe with raise/lower modes (9 to equip, R to toggle), smooth local terrain offsets, nearby-tile mesh/collision updates, protected foundations/crossings and saved terrain. Planting, grass, paths, irrigation and decorative planting follow height edits. Added a textured, articulated seven-spot lady beetle that crawls near flowers/produce in daylight. Existing saves default to unchanged terrain. Expanded asset, keyboard/touch, growth, save and physical terrain checks; the full gameplay suite and Blender source validation pass.

**Plain:** Watering gives plants a temporary growth boost, upgraded pruners have an adjustable square, a new hoe reshapes slopes, and lady beetles visit planted gardens.

**Why:** Gives hands-on garden care a useful reward and adds more control over planting, terrain and wildlife.

### [2026-09-27 11:46] Changed

**Tech:** `art_source/botanical_detail.py`, `botanical_forms.py`, `scripts/garden_art.gd`, `shaders/leaf_wind.gdshader` — detailed models and PBR surface maps for all 60 catalogue plants.

**Dev:** Rebuilt all plant GLBs and the packed editable botanical library with curved/veined blades, cupped rose-family petals and lettuce leaves, finer flower centres and bells, irregular tree branching with connected stems and root flares, and smoother fruit with stems/calyces. Added deterministic colour, normal and roughness textures; retained these maps in the wind shader and enabled compressed embedded imports. Removed obsolete extracted texture copies and refreshed all 60 menu portraits. Added whole-catalogue PBR/geometry/dimension checks, runtime material and bloom-group checks, and matched before/after portrait tooling. Catalogue IDs and growth/harvest contracts remain intact. Blender source checks, all 60 native and Compatibility portraits, and the full gameplay smoke suite pass.

**Plain:** Every catalogue plant has a more detailed model and textured surfaces, with comparison images showing its old and new appearance.

**Why:** Makes plants more natural to inspect and photograph while retaining their familiar planting and gardening behaviour.

### [2026-09-27 11:08] Changed

**Tech:** `art_source/mountain_forms.py`, `build_environment.py`, `shaders/mountain.gdshader` — detailed alpine terrain and materials around the whole garden.

**Dev:** Rebuilt the basin with asymmetric massifs, erosion grooves and rock spurs on a 448-cell grid, plus three overlapping outer ridge chains. Added world-aligned rock normal detail, mineral strata, scree, slope/altitude vegetation transitions and high-elevation snow. Woodland now follows gentler slopes and an irregular treeline with better-proportioned tree crowns. Preserved lake level and playable garden geometry; reduced the exported environment from about 98 MiB to 58 MiB. Added terrain/shoreline/budget validation and four-direction rendering previews; verified Blender sources, both Forward+ and Compatibility rendering, and the full gameplay smoke suite.

**Plain:** The mountains surrounding the garden have more varied peaks, rocky faces, snowy summits and natural woodland patterns.

**Why:** Gives every background view greater depth and believable landscape detail while keeping the garden playable and the environment asset smaller.

### [2026-09-27 10:29] Changed

**Tech:** `art_source/build_shop.py`, `build_companions.py`, `build_wildlife.py`, `scripts/garden_art.gd` — detailed Blender models and embedded PBR materials used directly in the game.

**Dev:** Rebuilt all 11 shop structures and 13 animal models/variants with bevelled joinery, formed stone/clay surfaces, glazing, continuous companion body surfaces, articulated wings, feathers, fins and coat markings. Added deterministic colour/normal/roughness textures, packed editable Blender libraries, compressed Godot texture imports and shared model caching. Preserved sign labels, lantern lights, animal pivots, placement dimensions and existing save/behaviour contracts. Inspection exports now preserve Blender GLBs. Extended asset, pivot and greenhouse geometry validation; gameplay smoke tests pass.

**Plain:** Every shop structure and animal has a more detailed model, with textured materials and finer visible features throughout the garden.

**Why:** Makes close-up gardening, wildlife encounters and garden photography feel richer and more natural while preserving the game's interactions.

### [2026-09-26 08:28] Added

**Tech:** `bath_life.gd`, `soundscape.gd`, `mountain.gdshader`, `assets/shop/` — bathing birds, regional ambience and inspectable shop models.

**Dev:** Added daylight landing/bathing cycles, splash droplets and distance-faded calls; crossfaded four music themes with waterside/woodland ambience. Completed greenhouse intermediate posts, raised the distant snow line, varied rock and vegetation shading, reduced excessive mist washout, and exported Godot/GLB shop inspection copies. Audio seam and gameplay tests cover the additions.

**Plain:** Birds play in bird baths, each garden area has a different soundscape, and the greenhouse and distant hills look more natural.

**Why:** Adds life and variety while fixing floating supports and pale scenery and making the shop models accessible for inspection.

### [2026-09-26 08:13] Fixed

**Tech:** `garden.gd/fulfill_order`, `load_game`, `catalogue.gd` — saved order IDs, menu labels, and shop additions.

**Dev:** Canonicalized saved inventory/order lookup IDs, added a real JSON-roundtrip delivery regression, halved next-morning transition speed, replaced unsupported menu glyphs with text, clarified Remove, and added a 3-petal limestone stone. Documented shop functions and added an unlisted testing entry.

**Plain:** Saved basket items work for orders, menu prices are readable, and the shop includes a small stone.

**Why:** Fixes blocked deliveries and clarifies the garden tools and purchases.

### [2026-09-26 07:47] Changed

**Tech:** `garden.gd/collect_plant`, `garden_care.gd/collect_wild`, `garden_visitors.gd` — shared collection and visible order inventory.

**Dev:** Disabled kangaroo visits, shared mature-plant yields between pruning and gathering, persisted daily border collection, surfaced baskets in Shop and Orders, disabled incomplete deliveries, and reserved active-order stock when selling surplus. Added order lifecycle, duplicate reward, collection and save regressions.

**Plain:** Pruning now collects items for orders, your basket is easy to find, and only rabbits visit for now.

**Why:** Makes collecting and fulfilling requests clear and prevents accidental sale of requested items.

### [2026-09-23 18:54] Added

**Tech:** `scripts/garden_care.gd`, `scripts/garden_visitors.gd`, `scripts/garden.gd` — outdoor care, animal visits, shop hives and arrow navigation.

**Dev:** Added persistent three-cut outdoor pruning with safe bed pruning, visible rake furrows and upgrade widening with footprint checks, temporary rabbit/kangaroo groups including a joey, and saved hive ornaments with daytime bees. Clarified seed unlock costs and seasonal growth; tomatoes remain plantable year-round. Added gameplay regressions for these features and arrow input.

**Plain:** Clear overgrown paths, rake visible trails, welcome rabbits and kangaroos, place a beehive, and walk using the arrow keys.

**Why:** Makes garden care understandable and useful while adding more life and flexible controls.

### [2026-09-21 13:37] Fixed

**Tech:** `web/shell.html`, `web/viewport.js` — visible-viewport layout and optional fullscreen.

**Dev:** Removed the canvas from document flow, replaced the centred grid launch overlay with a scrollable flex layout, and size both against VisualViewport with resize/orientation handling and safe-area insets. Added a user-initiated fullscreen button with a non-blocking fallback while retaining the existing CSP.

**Plain:** The welcome screen and game fill the available iPad browser area, with the play button reachable and fullscreen available on supported browsers.

**Why:** Lets tablet players reach and play the game instead of seeing a clipped welcome screen below a blank area.

### [2026-09-21 08:47] Added

**Tech:** `scripts/touch_controls.gd`, `scripts/garden.gd/gameplay_active` — adaptive touch controls and mobile layouts.

**Dev:** Added capability-based detection without JavaScript eval, tracked multi-touch gestures, analogue walking, centre aiming, repeated care actions, placement controls, lift undo, responsive menus, touch onboarding, virtual keyboard support, browser photo downloads and saved control/display preferences. Mobile graphics reduce resolution, shadows and distant detail; focus loss clears gestures and saves progress. Desktop gameplay no longer depends on touch requiring pointer lock.

**Plain:** Phones and tablets can play with a thumbstick, drag-to-look, large tool buttons and menus made for touch.

**Why:** Makes the same garden accessible without a keyboard or mouse while preserving desktop controls and browser security protections.

### [2026-09-21 08:12] Added

**Tech:** `scripts/garden_art.gd/sign_board`, `scripts/garden.gd/sign_editor_page` — correctly oriented garden labels and custom signs.

**Dev:** Replaced labels behind boards with outward-facing, single-sided text on both faces; added a 64-character plain-text editor, opaque colour picker, placement previews, free edits, and backward-compatible saved sign text and colour. Signs use existing rotation, move and remove tools.

**Plain:** Garden signs read correctly, and you can place your own signs with personal messages and text colours.

**Why:** Makes the garden easier to navigate and gives players another way to make it their own.

### [2026-09-21 08:01] Added

**Tech:** `scripts/experience.gd/settings_page`, `scripts/garden.gd/apply_mouse_look` — independent horizontal and vertical mouse inversion.

**Dev:** Grouped inversion switches under Mouse Look, added a saved `invert_x` preference, and retained the existing `invert_y` key so older saves preserve their vertical setting; both axes apply to walking and photo-mode look.

**Plain:** You can now reverse left/right and up/down mouse movement separately in Settings.

**Why:** Makes camera controls easier to find and adapt to your preferred way of looking around.
### [2026-10-08 15:54] Added

**Tech:** `GardenPlantBreeding`, `GardenBreedingUI`, `GardenCultivarAppearance` — selection, propagation and inherited cultivars

**Dev:** Add a bounded journal for 28 species without changing the 218 catalogue IDs. Discover once per specimen, protect the first discovery and long discovery droughts, and reveal flowers at flowering. Propagation preserves foliage sports without consuming the parent; same-species crosses store four deterministic offspring with paired flower-colour, pattern and habit alleles, occasional new colour alleles and recorded ancestry. Add starter-mix costs, morning-based nursery jobs, upgraded bench capacity, safe cancelled placement, naming, registration, favourites and archive controls. Add four potting-bench tabs, rotating plant previews, cached thumbnails rendered one visible card at a time, custom seed-collection entries, height sorting and cultivar-aware container/stored-plant/undo paths. Apply organ-local UV patterns through the existing texture, normal, roughness and growth-attachment shaders; preserve dense-garden batches and selection appearance. Save format 3 carries the journal, jobs and references while reading versions 1 and 2 and rejecting malformed cultivar data. Update player release 58, README and guides. Local checks pass the full bench-to-plant flow, deterministic restoration, tissue maps across all 28 species and five stages, collection/model/growth/preview/save/update regressions, four viewport sizes, Chrome file selection and encrypted v1/v2/v3 transfer. Review model previews and cached thumbnails in both Compatibility and Forward+.

**Plain:** Discover unusual plants, preserve and name your favourites, breed the next generation and keep your own cultivars in the seed collection.

**Why:** Gives players a continuing selection-and-propagation activity and a personal collection that survives moving, storing and saving their garden.
