class_name GardenUpdates
extends RefCounted

# Add one entry per meaningful player-visible change; its number is the version.
# Keep technical work in CHANGELOG.md. Never renumber previously shipped entries.
# Notice 73 was folded into 72 by request; reserve 73 for saved dismissal state.
const RELEASES=[
 {"version":97,"date":"30 December 2026","title":"See the cut before you snip","note":"Press 4 in Unreal and look along a mature branch. A gold cross shows where you’ll cut. Click to remove that branch or hold Alt to shorten it. R switches to area pruning and Z brings the last cut back."},
 {"version":96,"date":"30 December 2026","title":"A garden of your own","note":"Start by the birdbath in Unreal. Grow a flower for Jun or take a stroll to the pond. J hides the suggestions. Press 9 and drag to curve a bed around a tree. R switches between soil, gravel and grass. Visit your old collection through Settings whenever you like."},
 {"version":95,"date":"30 December 2026","title":"At the roots","note":"Look closely at the trees along Cedar Walk and Palm Walk in Unreal. Follow the grain of the bark into a fork, see the kapok’s broad roots spread into the soil and peek between the arching roots of a walking palm."},
 {"version":94,"date":"30 December 2026","title":"Snow above the treetops","note":"Look up from the Unreal garden to see the sheer walls of Yosemite and snow in the high gullies of the Tetons. Follow the paths around the orchard to see the mountains change shape as you walk."},
 {"version":93,"date":"30 December 2026","title":"Beneath the cliffs","note":"The Unreal garden now has every plant from the original collection. Follow Cedar Walk and Palm Walk to 82 new beds, from tree ferns to tiny trumpet mushrooms. Look for different fruit shapes in the orchard and broken rock ledges above the forest."},
 {"version":92,"date":"30 December 2026","title":"A stroll through the terraces","note":"In the Unreal garden, press V to see your gardener and N to switch between bare hands and gloves. Try 100 new varieties, spot the koi in Willow Water and look for wooded ridges beyond the fence. Press 4 then R and hold Alt to choose where to shorten a branch."},
 {"version":91,"date":"30 December 2026","title":"A gardener’s hands","note":"Watch your gloves close around the pruners and both arms guide the rake. In the Unreal garden, press 4 then R to trim a single frond, bloom or cluster on any of the 125 mature varieties. Z restores your last cut."},
 {"version":90,"date":"30 December 2026","title":"A closer cut","note":"In the Unreal garden, press 4 for pruners and R to switch between a broad cut and a single golden shoot. Try it on a mature dahlia, hydrangea or maple. Watch your tools move as you walk and sunlight travel across the garden beneath the clouds."},
 {"version":89,"date":"30 December 2026","title":"Under an alpine sky","note":"Walk through the Unreal garden under drifting clouds. Look for softer tulips, peonies and bluebells, fresh earth around the roots and wooded ridges beyond the fence. Visit Willow Water at sunset to see the lanterns and the last light on the peaks."},
 {"version":88,"date":"30 December 2026","title":"Petals and branches","note":"Look for rolled tulip petals, ruffled peonies and red tips on hens and chicks in the Unreal garden. Follow the veins on a basil leaf or look up to see how two Japanese maples spread their branches differently."},
 {"version":87,"date":"30 December 2026","title":"Closer to the flowers","note":"Look inside a rose as it opens in the Unreal garden. Follow the veins of a leaf, find the tiny flowers in a lilac spray and look for freckles on pears in the orchard. Watch for clover and little daisies underfoot."},
 {"version":86,"date":"30 December 2026","title":"A garden workshop","note":"Open the Unreal shop to browse 42 pieces photographed in the garden. Find a spot for a swing, sit beside a carved birdbath or follow a path of warm lanterns. Look for softer clusters of blossom, smoother orchard fruit and wooded hills beyond the fence. The new equipment and planted displays are decorative."},
 {"version":85,"date":"30 December 2026","title":"A walk under the trees","note":"In the Unreal garden, walk beneath taller birches and gums, and look for slimmer young trees among the orchard beds. Visit Willow Water to see ripples over the shallows, water lilies and clumps of grass among the stones. Ponds you already placed get the new look too."},
 {"version":84,"date":"30 December 2026","title":"Four walks from home","note":"Explore all four home gardens in Unreal. Follow the signs to 125 varieties, with three growing examples of each. Browse plant photos in the new journal, try three HUD layouts in Settings, and furnish the garden with a pond, fountain, hive and more."},
 {"version":83,"date":"30 December 2026","title":"Wind through the garden","note":"In the Unreal garden, flowers hold a solid shape between mornings and the wren stays clearer in flight. Watch stronger gusts sweep through the grass. Look closely at the new stone path, loose soil and knotted bed rails. The planting guide now leaves room for signs, furniture and spreading pumpkins."},
 {"version":82,"date":"30 December 2026","title":"A larger garden, familiar faces","note":"Explore a larger Unreal starter garden with twenty more plant varieties and three living examples of each at different growth stages. Browse your original plant photos in the wooden Seeds, Shop, Orders and Guide panels, search the collection and save favourites. Woodland ground, varied background trees and mountain ridges frame the garden, and occasional breezes move through the leaves. Your existing starter progress is preserved."},
 {"version":81,"date":"30 December 2026","title":"Your first In Season garden","note":"The Unreal starter garden is ready to tend. Walk, sprint and double jump between sunny, shady and waterside beds. Plant, water, prune and gather into your basket; deliver a request and furnish your garden from the shop. Move planted pots, store their plants safely, rake paths and shape a small earth patch. Tab opens seeds, the shop and a guide. Your starter garden saves separately from your earlier gardens."},
 {"version":80,"date":"29 December 2026","title":"A garden growing before your eyes","note":"In the In Season prototype, each new morning gently grows your plants between their young, developing and mature forms. Browse twenty new flowers, ferns, grasses and crops with the square bracket keys, bringing the collection to twenty-five. Your existing plants keep their progress. Stone and timber around the birdbath have finer detail."},
 {"version":79,"date":"29 December 2026","title":"Watch the garden take shape","note":"In the In Season garden, young plants now develop from smaller clumps and buds into fuller growth. Fern fronds unfurl and lavender grows leafy crowns before flowering. Hold left Ctrl to kneel for a closer look. Aim near a plant to see its growth, watering state and what the next morning will bring."},
 {"version":78,"date":"29 December 2026","title":"Find a new place to grow","note":"In the In Season garden, use 9 to preview moving a plant, then settle it without losing its growth or water. Cancel freely or undo the move. Stone, bark and leaves have subtler surface variation, ripples fade across the birdbath, and established flowers rest beneath winter’s lower sunlight."},
 {"version":77,"date":"29 December 2026","title":"A little space for the wren","note":"In the experimental In Season garden, the wren flies to the pergola when you approach its birdbath. Step back or sit down and it can return; its flight also continues smoothly if a perch is pruned. Dusk gives the planting a little more soft light."},
 {"version":76,"date":"29 December 2026","title":"Smoother sweeps in In Season","note":"In the experimental In Season garden, quick planting and watering sweeps follow the ground more smoothly. Undo still restores the whole sweep at once."},
 {"version":75,"date":"4 November 2026","title":"Three potatoes for the kitchen garden","note":"Grow Kennebec, Red Pontiac and Purple Majesty potatoes. Watch their leafy plants develop and gather their differently coloured tubers when they are ready."},
 {"version":74,"date":"18 October 2026","title":"A little light for night walks","note":"Carry a torch with T or the touch tool tray and follow its beam while you explore or garden. Shop → Lighting now has path lanterns, tall lampposts and tripod floodlights alongside stone lanterns. Place them around your garden, aim floodlights where you need them, and watch them switch on at dusk."},
 {"version":72,"date":"16 October 2026","title":"A little woodland of mushrooms","note":"20 mushrooms have been added to the garden, from red-spotted fly agarics, pink oyster fans and honeycomb morels to striped turkey tails, scarlet elf cups, spiny puffballs, earthstars and branching golden coral. Plant them in shady corners and watch their young shapes develop."},
 {"version":71,"date":"16 October 2026","title":"A moon that waxes and wanes","note":"Watch a textured moon rise, cross the sky and set through a 28-day cycle of crescents, quarters and full moons. Look for pale daytime moons, brighter moonlit nights and clouds drifting across its face. Welcoming the next morning briefly follows the moon when it is up at night. Find its phase in the garden readout and Guide → Moon & night sky."},
 {"version":70,"date":"14 October 2026","title":"A second garden, a new challenge","note":"Keep your relaxed Free Garden and start a separate Challenge Garden. Tend thirsty plants, clear slow-growing weeds, spread mulch and connect soakers or planter drips to rain barrels and water tanks. Plan with a three-day forecast and deliver seasonal baskets. Neglected plants recover, and both gardens wait while you are away."},
 {"version":69,"date":"13 October 2026","title":"Orchards, rainforest crowns and desert shapes","note":"Discover 60 new plants: twenty fruit varieties, twenty cacti and succulents, and twenty rainforest trees, palms and ferns. Watch their young leaves, branches and harvests develop. Pumpkins now rest beside their vines with connected stalks, while fully grown giant and coast redwoods tower over the garden."},
 {"version":68,"date":"13 October 2026","title":"A special update","note":"Put a spring in your garden stroll: press Space to jump, then press Space again while you are in the air for a double jump. Land to jump again, and keep using your favourite gardening tool as you explore."},
 {"version":67,"date":"11 October 2026","title":"Smoother touch browsing","note":"Swipe over plant cards, orders and menu text to scroll, with a gentle glide that stops when you tap. Open a plant, then tap its large image to start planting. Returning to Seeds remembers your place, while sliders and text fields keep their usual touch controls."},
 {"version":66,"date":"11 October 2026","title":"Quicker browsing and signs you can edit in place","note":"Choose plant types directly from the main seed dropdown. Shop puts Decor and Equipment together, with illustrated cards for tool upgrades and fish stocking under Equipment. Aim at a nearby garden sign and press E or tap Edit sign to change it. Moving and arranging tips are in Guide."},
 {"version":65,"date":"11 October 2026","title":"A clearer garden menu","note":"The wooden menu stays beside your garden, with compact plant cards showing light, growing time, height and capacity. Browse a tidier Shop, find neighbour requests before your basket, and open just the Settings category you need. The Guide brings searchable help, your atlas, companions and quiet moments together. Settings and Close have familiar icons at the top."},
 {"version":64,"date":"10 October 2026","title":"A familiar garden on a larger touch screen","note":"Tablets and unfolded phones keep the familiar Seeds, Shop, Orders and Guide menus, with roomier layouts and plant details before you choose what to grow. Seeds and a compact tool tray sit beside your movement control, with the current action near your other thumb. Hold Water, Gather, Rake or the hoe action and drag to look with the same thumb. Adjust control size, edge spacing, height and handedness in Settings."},
 {"version":63,"date":"10 October 2026","title":"A tidier alpine hillside","note":"The steep Alpine Lookout hillside is free of its uphill path and chair, with the fence along the hilltop. The rear trail has a smoother corner, and the extra Alpine Lookout/Moon Garden sign is gone. The welcome screen has one simpler introduction. Your garden and any chairs you have moved stay yours."},
 {"version":62,"date":"9 October 2026","title":"Lighter walks through full gardens","note":"Moving around gardens with lots of plants and planters is smoother. Distant habitat planting and mountain woodland use less detail, while Auto graphics eases distant small-plant shadows. Nearby plants keep their detail, and Standard graphics keeps full habitat plant shadows."},
 {"version":61,"date":"8 October 2026","title":"Ten trails, one garden","note":"All ten garden trails have fuller, more thoughtfully grouped planting, softer soil edges and clearer directions. Follow fern-lined water, flowering meadow ribbons, herb borders and silver moonlit foliage. The mountain stream has natural rock shelves, gentler pools and finished stone crossings. Garden activities keep your place in the atlas, show basket ingredients and make collection care clearer."},
 {"version":60,"date":"8 October 2026","title":"A whole garden in finer detail","note":"Every plant in the 218-plant collection now shares the richer botanical style: shaped petals, distinctive leaves, varied branches, fleshy succulents and finer grasses. Seedlings, young plants, buds and selection portraits have been refreshed throughout. Your existing gardens, heights and cultivars carry on growing."},
 {"version":59,"date":"8 October 2026","title":"Ten plants in finer detail","note":"Discover more natural roses, orchids, cornflowers, snowdrops, hibiscus and fuchsias, alongside a finely branched Japanese maple, cascading golden forest grass and fleshy Mexican snowball rosettes. Their young leaves and buds have been refreshed too, with your existing gardens and cultivars kept intact."},
 {"version":58,"date":"8 October 2026","title":"Your own plant cultivars","note":"Discover unusual foliage and flower forms in a collection of 28 plants. Preserve a selection at the potting bench, name it and plant copies from My cultivars. Cross two flowering forms of the same species, grow four seedlings and choose the next generation. Your discoveries, parentage and nursery plants stay with your garden save."},
 {"version":57,"date":"8 October 2026","title":"Orchids, wildflowers & varied bushes","note":"Discover seventy new flowering plants: ten orchids, fifteen wildflowers, twenty-five cottage-garden favourites and twenty flowering bushes with distinct branches, leaves and blossom displays. Watch their leaves, buds and flowers develop, browse the plant collections, and sort all 218 plants from shortest to tallest or tallest to shortest to plan layered gardens."},
 {"version":56,"date":"8 October 2026","title":"Stone garden edges and clear crossings","note":"Low stone walls now surround the original garden and all ten new areas, with openings at the three river bridges. Solid rocky banks close the exposed map edges. The riverside path is clear of the old wall, and wider stone landings join the bridges smoothly, with the birch moved beside the path."},
 {"version":55,"date":"8 October 2026","title":"A mountain stream between the gardens","note":"A rocky ravine now separates the original garden from the ten new areas. Cross three arched stone bridges at the ends and centre, follow the bank path, and join the main garden trail. Watch flowing pools, little cascades and the outlet waterfall among weathered boulders, ferns and bank planting. Companions use the bridges too. Any plants from the former joining slope are kept in Stored plants, with ornaments moved to dry ground."},
 {"version":54,"date":"8 October 2026","title":"Weathered stone and more natural gardens","note":"Explore all ten gardens on warm stone paths with varied slabs, fine filled joints and neatly joined entrances. Weathered brick, quieter gravel, natural rock shapes and softer timber colours add detail throughout the gardens. Stream banks have more varied stones, and the moon pool has a fitted stone rim."},
 {"version":53,"date":"7 October 2026","title":"Clearer trails, fuller grass & moving water","note":"Garden signs sit beside the paths, the bluestone trail turns smoothly into the gardens, and the meadow fence has a clear walking opening. Terrace paving meets its first stair neatly. Mixed grass tufts continue across the joining slope, with steadier shadows. Lakes have gentle wind waves, streams follow their currents, and nearby water ripples with rain, watering and opening a stream gate. Reduced motion keeps the water still."},
 {"version":52,"date":"6 October 2026","title":"One connected garden landscape","note":"The original garden and all ten new gardens now share one continuous piece of land. Walk across the gently sloping lawn beside the bluestone path, with grass and ground colours blending between the gardens. Each garden keeps its milestone for planting and arranging."},
 {"version":51,"date":"6 October 2026","title":"Later planting rewards","note":"The new gardens now reward longer-term planting: Pollinator Meadow opens after 250 new plantings, the Kitchen Garden after 500, Orchard Clearing after 1,000 and the Old Glasshouse after 2,000. See your totals in Garden atlas and Guide. Existing saves use the higher targets while keeping their plants and arrangements."},
 {"version":50,"date":"6 October 2026","title":"Garden milestone rewards & movable displays","note":"Explore all ten gardens from the start and earn free, permanent access to planting and arranging them through game days, new plantings and neighbour requests. See each milestone and your progress in Garden atlas and Guide. Starter benches face their gardens, kitchen pocket planters face into the courtyard, and glasshouse shelves, pots and other loose displays can be moved or packed away. Existing gardens keep their planting while the new milestones apply."},
 {"version":49,"date":"6 October 2026","title":"Smoother woodland and moonlit entrances","note":"Fern Gully's slate path now sweeps smoothly around the stream into its bank path. The Moon Garden entrance follows the curved gravel courtyard, with neatly fitted stones that stay clear of the ground beneath them."},
 {"version":48,"date":"6 October 2026","title":"Neater path junctions","note":"Stone paths now meet with one tidy paving pattern at their splits. Fitted thresholds join courtyards, steps and bridges, with narrower approaches at small crossings and level finishes at garden entrances."},
 {"version":47,"date":"6 October 2026","title":"Bluestone between the gardens","note":"Follow a blue-grey stone trail between all ten gardens, with smaller paths that meet their boardwalks, steps, doorways and inner paths. A new route links the eastern approach to the shared trail. The atlas explains where you can plant, rearrange starter plants and change specialist collections."},
 {"version":46,"date":"6 October 2026","title":"A garden that belongs together","note":"Follow a connected garden trail with fitted entrances and clearer signs. Enjoy consistent weathered stone, timber and clay, mixed low planting, scattered leaves and softer ground transitions. Gentler daylight, cooler woodland shade and balanced evening colours bring all ten gardens together."},
 {"version":45,"date":"6 October 2026","title":"A more natural garden trail","note":"Explore richer ferns and collection plants, winding water with textured banks, fitted curved paths and weathered logs. Terrace pots sit clear of walls, glasshouse plants grow inside their pots beneath woven shade, and bridges have complete railings. Change the orchard and kitchen bed surfaces in the shop, and plant clear of rocks throughout your garden."},
 {"version":44,"date":"5 October 2026","title":"Firm ground on every trail","note":"Walk safely through all ten new gardens, with solid ground beneath their arrival points, paths and planting areas."},
 {"version":43,"date":"5 October 2026","title":"Gardens with their own rhythm","note":"Discover eighteen collection plants in water, fern, glasshouse, alpine and twilight gardens. Adjust water and shade, restore glasshouse bays, train and graft fruit trees, prepare harvest baskets, guide stream water and keep a pollinator journal. Each trail has its own activities and growing benefits."},
 {"version":42,"date":"5 October 2026","title":"Ten new garden trails","note":"Follow the eastern path or open Garden atlas to explore ten detailed new landscapes, from Reedwater and Fern Gully to a walled kitchen garden, Alpine Lookout and Moon Garden. Visit each freely, tend its starter planting, and find a bench to stay awhile. Your established garden keeps its plants and progress."},
 {"version":41,"date":"5 October 2026","title":"Plant beyond the garden bed","note":"Plant real flowers, herbs and little succulents in pots, raised beds, bowls, troughs, hanging baskets and vertical or tiered planters. Tend each pocket, carry the whole display with Move, and keep its plants safely in stored plants when you pack the container away."},
 {"version":40,"date":"5 October 2026","title":"A working garden shed","note":"Make compost, worm castings, mulch and starter mix from spare harvest. Collect rain for your planters, open shade cloth or a cold-frame lid, and welcome birds at a feeding table. Hives and insect hotels also give nearby plants a little help. Face equipment and press E, or open Working garden in the shop."},
 {"version":39,"date":"5 October 2026","title":"Choose your petal pace","note":"Choose Easy, Medium or Hard petal earnings in Settings. Easy keeps the familiar rate, while Medium and Hard make your next purchase take more planning. Change whenever you like; your existing petals, shop prices, refunds and plant growth stay the same."},
 {"version":38,"date":"5 October 2026","title":"Fruit that grows on its branches","note":"Young and ripening fruit now stays attached to the tree. Fruit trees have more varied fruit sizes, colours and hanging angles, with gentler spacing instead of repeated rows of identical fruit."},
 {"version":37,"date":"4 October 2026","title":"A lighter first visit","note":"The garden has a smaller first download, with shared artwork and lighter background files. Your detailed plants, animals and structures keep their familiar appearance, with the same garden sounds and saves."},
 {"version":36,"date":"4 October 2026","title":"Room for a fuller garden","note":"Fuller gardens are quicker to explore and tend, with Auto graphics keeping finer detail closest to you. Your plants keep their individual shapes, growing stages and familiar care tools. Choose Standard graphics for full plant shadows, or set your preferred 3D resolution in Settings."},
 {"version":35,"date":"4 October 2026","title":"Climbers that follow their supports","note":"Sweet peas and Clematis now climb nearby posts with leafy stems and small, naturally shaped flowers. The oversized rows of pink ovals are gone, and climbing growth follows structures when you rearrange them."},
 {"version":34,"date":"4 October 2026","title":"Detailed companions and quiet visitors","note":"Your cat and dog have richer coats, more detailed faces and gentler movement, with familiar petting, resting and stretching routines. Look for a russet fox, a spiny echidna and little rabbits whose hops carry them through the garden."},
 {"version":33,"date":"4 October 2026","title":"Take your garden with you","note":"Download a garden save from Settings to keep a copy or move it to another device. Upload a saved copy, preview its day and plant count, and choose whether to open it. Your previous garden is backed up and can be downloaded from Settings."},
 {"version":32,"date":"3 October 2026","title":"Make every bed your own","note":"Choose sand, pale Japanese gravel, bark mulch, slate, warm pebbles or dark compost in the garden shed. Buy each finish once, use it on any open bed, and switch back to garden soil freely. Your plants and shaped ground stay in place."},
 {"version":31,"date":"3 October 2026","title":"Little grasses, softer edges","note":"Twelve new low-growing plants bring creeping lawn grasses, compact fescues, dwarf mondo grass, striped sedges and golden sweet flag. Find them in Grasses, with their own young leaves and mature shapes."},
 {"version":30,"date":"3 October 2026","title":"A little space between visitors","note":"Visiting bird pairs now take separate approaches, arrive a moment apart and beat their wings at different times, with room to rest beside one another."},
 {"version":29,"date":"3 October 2026","title":"A garden view to welcome you","note":"The start and welcome screens now open onto a richly planted garden, keeping the familiar timber borders and simple controls."},
 {"version":28,"date":"3 October 2026","title":"Familiar friends, a richer garden","note":"The original cat, dog, bee, frog and rabbit return with their familiar movement. The other animals, structures and held tools keep their new shapes and finer details."},
 {"version":27,"date":"3 October 2026","title":"Softer coats and smoother movement","note":"Mammals and birds now bend smoothly through their bodies and necks, with distinct coats, finer plumage and a heavier wombat walk. Timber, stone, buildings and held tools have richer surface detail while keeping their familiar shapes."},
 {"version":26,"date":"3 October 2026","title":"Finer details up close","note":"Look closer at your cat's coat, the kookaburra's plumage and the grain of the garden bench. These first detail improvements bring softer hair, more distinct feather surfaces and naturally weathered timber."},
 {"version":25,"date":"3 October 2026","title":"Visitors with their own habits","note":"Watch for slow wombats, cautious echidnas and a rare fox beyond the garden. Four new birds arrive to perch or forage, while blue-banded bees, hoverflies, mantises, leaf insects and evening moths bring their own little routines."},
 {"version":24,"date":"3 October 2026","title":"A more lifelike garden","note":"Your companions and garden wildlife have new shapes, detailed coats, feathers, wings and eyes. Legs bend as animals step, birds fold their wings to rest, and fish sway their tails as they swim."},
 {"version":23,"date":"3 October 2026","title":"More places to make your own","note":"Discover ten new structures, from a potting bench and rain barrel to a gazebo, swing and tiered fountain. Familiar structures, the garden shed and bridges now have richer wood, stone, glass and finer details."},
 {"version":22,"date":"3 October 2026","title":"A smoother return to the garden","note":"Browser downloads now keep each update's game files together and automatically retry an incomplete piece, helping the garden open reliably after an update."},
 {"version":21,"date":"3 October 2026","title":"Enjoy an uninterrupted view","note":"Choose Enjoy the view, or press H, to tuck away the HUD, aiming guides and held tool. The garden keeps going around you. Press any key, or click or tap, to bring your usual view back."},
 {"version":20,"date":"3 October 2026","title":"Bamboo belongs with the grasses","note":"Find all six bamboo varieties alongside the ornamental grasses. Their size and place in your garden stay the same."},
 {"version":19,"date":"3 October 2026","title":"A comfortable watering-can handle","note":"The watering can has a smooth rounded rear handle with a dark grip, joined neatly to its body and easier to see while you hold it."},
 {"version":18,"date":"3 October 2026","title":"Water with a sweep","note":"Hold left click and sweep across the soil to water an area. Release to stop; the watering can keeps its usual reach and ground-growth bonus."},
 {"version":17,"date":"3 October 2026","title":"Flowers facing the garden","note":"Sweet pea flowers now have softly folded petals, and Clematis opens its pointed blooms around fine cream centres. Both climbers are clearer to enjoy up close."},
 {"version":16,"date":"3 October 2026","title":"Grasses, cacti and little rosettes","note":"Discover ten more ornamental grasses and twenty cacti and succulents in their own seed category. Look for striped blades, pink seed clouds, spiny barrels, branching pads, fleshy rosettes and tiny living stones. Search by their garden or botanical names."},
 {"version":15,"date":"3 October 2026","title":"Your watered garden welcomes you back","note":"Gardens with freshly watered ground can open again after a refresh or a move to zend.garden, keeping your saved progress."},
 {"version":14,"date":"3 October 2026","title":"Stay a while, together","note":"Sit on a bench, rest beneath a pergola or watch the pond. Call your cat and dog over, pet them, and invite them to settle beside you. Look out for a sunny cat stretch and a curious dog sniff."},
 {"version":13,"date":"3 October 2026","title":"Grow your first bloom together","note":"A short welcome walk now teaches planting, watering, a new morning, gathering and sharing a flower in your own garden. Skip whenever you like, resume after a break, or replay it from Settings."},
 {"version":12,"date":"3 October 2026","title":"Familiar frames, more garden","note":"The warm brown menus and decorative borders are back, with a slimmer sidebar that leaves more of your garden in view. Search, filters and favourites stay close, and shortcut instructions float as plain text."},
 {"version":11,"date":"3 October 2026","title":"Pack away garden structures","note":"Aim the Remove tool at a structure to turn it warm red and see what you will pack away. Removing it returns its full petal cost, and touch controls offer Undo."},
 {"version":10,"date":"3 October 2026","title":"A clearer view of your garden","note":"Larger, clearer text and quieter menu backgrounds make gardening easier to read. Plant portraits have lighter backdrops, desktop menus fit your window, and short screens can tuck away category buttons."},
 {"version":9,"date":"3 October 2026","title":"Know what your plants need","note":"Point at a plant to see its growth, watering and growing conditions. A gentle outline shows your target, and you can switch between plants sharing a spot."},
 {"version":8,"date":"3 October 2026","title":"Find your next favourite plant","note":"Search your seeds, filter by season, light, height, colour or visiting wildlife, and keep favourites and recently planted choices close. Shop previews help you choose garden decorations."},
 {"version":7,"date":"3 October 2026","title":"Watch your garden take shape","note":"Plants now grow through seedlings, young leaves and buds before flowering or ripening. Small differences in their shape make each planting feel a little more natural."},
 {"version":6,"date":"1 October 2026","title":"A new cozy home","note":"Zend Garden is moving to zend.garden. Visiting the old address can gently carry your garden across, keeping its original copy safe."},
 {"version":5,"date":"1 October 2026","title":"A little window into the garden’s growth","note":"You can now read what’s new, close it whenever you like, and find it again in Settings."},
 {"version":4,"date":"1 October 2026","title":"A clearer greenhouse roof","note":"The roof glass now follows the frame, making a tidier shelter for your plants."},
 {"version":3,"date":"1 October 2026","title":"Quiet whenever you choose","note":"Moving Music volume all the way down now silences the music completely. Nature sounds keep their own setting."},
 {"version":2,"date":"1 October 2026","title":"More room for calm","note":"Each garden area has a gentler tune of its own, with softer nature sounds and smoother changes as you wander."},
 {"version":1,"date":"28 September 2026","title":"A growing garden","note":"More plants to discover, clearer planting previews, easier gathering, and steadier touch controls for phones and tablets."}
]
const CURRENT_VERSION=RELEASES[0].version

static func unseen(settings: Dictionary) -> Array:
 return RELEASES.filter(func(entry): return entry.version>int(settings.get("updates_seen",0)))

static func maybe_show(g) -> bool:
 if g.smoke or not g.settings.intro_seen or is_instance_valid(g.welcome) or unseen(g.settings).is_empty(): return false
 # A new visitor has no older garden to update; history remains in Settings.
 if g.loaded_data.is_empty():
  g.settings.updates_seen=CURRENT_VERSION
  g.save_game()
  return false
 show(g,true)
 return true

static func quiet_frame(color: Color, margin: int=0) -> StyleBoxFlat:
 var style=StyleBoxFlat.new()
 style.bg_color=color
 style.set_corner_radius_all(12)
 style.set_content_margin_all(margin)
 return style

static func layout(g) -> void:
 if not g.updates_open or not is_instance_valid(g.welcome): return
 var viewport=g.get_viewport().get_visible_rect().size
 var size=Vector2(minf(520,viewport.x-32),minf(500,viewport.y-32))
 g.welcome.scale=Vector2.ONE
 g.welcome.size=size
 g.welcome.position=(viewport-g.welcome.size)*.5

static func show(g, only_unseen: bool=false) -> void:
 if is_instance_valid(g.welcome): return
 g.updates_open=true
 g.updates_return_to_game=not g.side_panel.visible
 if is_instance_valid(g.touch): g.touch.reset_gestures()
 Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
 g.welcome_backdrop=ColorRect.new()
 g.welcome_backdrop.color=Color(.04,.08,.06,.28)
 g.welcome_backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 g.welcome_backdrop.z_index=29
 g.ui.add_child(g.welcome_backdrop)
 var viewport=g.get_viewport().get_visible_rect().size
 var size=Vector2(minf(520,viewport.x-32),minf(500,viewport.y-32))
 g.welcome=g.panel_at((viewport-size)*.5,size)
 g.welcome.z_index=30
 g.welcome.add_theme_stylebox_override("panel",GardenTheme.frame("wood",Color.WHITE,20))
 var column=VBoxContainer.new()
 column.name="UpdateContent"
 column.add_theme_constant_override("separation",12)
 g.welcome.add_child(column)
 var heading=HBoxContainer.new()
 column.add_child(heading)
 var title=g.label("What’s new",25)
 title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
 heading.add_child(title)
 var close=g.button("×",func(): dismiss(g),Vector2(44,44))
 close.focus_mode=Control.FOCUS_ALL
 close.tooltip_text="Close what’s new"
 heading.add_child(close)
 column.add_child(g.label("Zend Garden · Update %d" % CURRENT_VERSION,14,GardenTheme.MUTED))
 var scroll=GardenMenuScroll.new()
 scroll.g=g
 scroll.name="UpdateHistory"
 scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
 scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
 scroll.custom_minimum_size.y=48
 scroll.get_v_scroll_bar().custom_minimum_size.x=6
 scroll.get_v_scroll_bar().add_theme_stylebox_override("scroll",quiet_frame(Color("2d2119")))
 for state in ["grabber","grabber_highlight","grabber_pressed"]:
  scroll.get_v_scroll_bar().add_theme_stylebox_override(state,quiet_frame(Color("a17d49")))
 column.add_child(scroll)
 var entries=VBoxContainer.new()
 entries.size_flags_horizontal=Control.SIZE_EXPAND_FILL
 entries.add_theme_constant_override("separation",18)
 scroll.add_child(entries)
 for entry in unseen(g.settings) if only_unseen else RELEASES:
  var group=VBoxContainer.new()
  group.add_theme_constant_override("separation",6)
  entries.add_child(group)
  var date=g.label("Update %d · %s" % [entry.version,entry.date],12,GardenTheme.MUTED)
  date.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
  group.add_child(date)
  for pair in [[entry.title,18],[entry.note,16]]:
   var text=g.label(pair[0],pair[1])
   text.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
   group.add_child(text)
 var done=g.button("Back to the garden" if g.updates_return_to_game else "Done",func(): dismiss(g),Vector2(0,44))
 done.name="DismissUpdates"
 done.focus_mode=Control.FOCUS_ALL
 column.add_child(done)
 layout(g)
 done.grab_focus()

static func dismiss(g) -> void:
 if not g.updates_open: return
 g.settings.updates_seen=maxi(CURRENT_VERSION,int(g.settings.get("updates_seen",0)))
 g.save_game()
 if is_instance_valid(g.welcome): g.welcome.queue_free()
 if is_instance_valid(g.welcome_backdrop): g.welcome_backdrop.queue_free()
 g.welcome=null
 g.welcome_backdrop=null
 g.updates_open=false
 if g.updates_return_to_game: g.resume_controls()
