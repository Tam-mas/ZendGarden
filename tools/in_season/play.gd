extends SceneTree

const SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
const WEATHER = ["Sun", "Mist", "Rain"]
const PLANTS = ["Lavender", "Hydrangea", "Iris", "Camellia", "Daffodil", "Fern"]
const SAVE = "user://in_season_v1.cfg"
class GardenWorld extends Node3D:
    func _input(event):
        get_tree().handle_input(event)

var world = GardenWorld.new()
var camera = Camera3D.new()
var env = Environment.new()
var sun = DirectionalLight3D.new()
var hud = Label.new()
var help_open = false
var bird = Node3D.new()
var ground = ShaderMaterial.new()
var rain = CPUParticles3D.new()
var sound = AudioStreamPlayer.new()
var scene
var season = 0
var weather = 0
var vine = 1
var branch = 0
var cuts = []
var preview = false
var seed = 0
var planted = []
var seated = true
var quiet = false
var time = 0.0
var test = "--check" in OS.get_cmdline_user_args()

func _initialize():
    start.call_deferred()

func part(id):
    return scene.find_child(id,true,false)

var wind = Shader.new()
var lamps = []

const GROVE = {"Birch":7,"Cherry":3,"Willow":2}
var bare = ShaderMaterial.new()

func update_trees():
    for species in GROVE:
        for index in GROVE[species]:
            var tree = part(species+str(index))
            for mesh in tree.find_children("*","MeshInstance3D",true,false):
                if mesh.name.begins_with("BloomFlower"):
                    mesh.visible = season == 0
                    continue
                for i in mesh.mesh.get_surface_count():
                    var original = mesh.mesh.surface_get_material(i)
                    if not original.resource_name.begins_with("Leaf "): continue
                    if season == 3:
                        mesh.set_surface_override_material(i,bare)
                    elif season == 2:
                        var leaf = original.duplicate()
                        leaf.albedo_color *= {"Birch":Color("ffce52"),"Cherry":Color("ef7141"),"Willow":Color("dbbf6e")}[species]
                        mesh.set_surface_override_material(i,leaf)
                    else:
                        mesh.set_surface_override_material(i,null)

func dress(node,grass):
    for i in node.mesh.get_surface_count():
        var color = node.mesh.surface_get_material(i).albedo_color
        if not grass:
            if season == 1: color = Color("567830").lightened(i*.045)
            if season == 2: color = [Color("cf4813"),Color("ed9929"),Color("d86a16"),Color("b33112")][i%4]
        var mat = node.get_surface_override_material(i)
        if not mat:
            mat = ShaderMaterial.new()
            mat.shader = wind
            node.set_surface_override_material(i,mat)
        mat.set_shader_parameter("pigment",color)
        mat.set_shader_parameter("blade",grass)
        mat.set_shader_parameter("wet",[0.,.18,.93][weather])
        mat.set_shader_parameter("frost",.71 if season == 3 else 0.)

func lanterns():
    var timber = part("Courtyard")
    for i in timber.mesh.get_surface_count():
        var mat = timber.mesh.surface_get_material(i)
        if mat.resource_name == "ffce72":
            mat.emission_enabled = true
            mat.emission = Color("ffbc52")
            mat.emission_energy_multiplier = 1.6
    for p in [Vector3(3.65,.76,4),Vector3(-1.6,.76,-1),Vector3(2.9,.76,-4),Vector3(-2,.76,-7)]:
        var lamp = OmniLight3D.new()
        world.add_child(lamp)
        lamp.position = p
        lamp.light_color = Color("ffad51")
        lamp.omni_range = 2.1
        lamps.append(lamp)

var mirror = Camera3D.new()
var lake = ShaderMaterial.new()
var ripple_age = 10.
var shore_audio = AudioStreamPlayer.new()
var muted = false
var rock = ShaderMaterial.new()

func reflect_view():
    mirror.position = camera.position
    mirror.position.y = -.06-camera.position.y
    mirror.rotation = Vector3(-camera.rotation.x,camera.rotation.y,0)
    mirror.fov = camera.fov

func setup_lake():
    var surface = SubViewport.new()
    surface.world_3d = root.world_3d
    surface.render_target_update_mode = SubViewport.UPDATE_ALWAYS
    surface.size = root.size / 2
    root.size_changed.connect(func(): surface.size = (root.size / 2).max(Vector2i(2,2)))
    world.add_child(surface)
    surface.add_child(mirror)
    mirror.environment = env
    mirror.cull_mask = 2
    for label in ["Ridges","Forest","Rushes","Shore","Jetty","WaterLilies"]:
        part(label).layers = 3
    reflect_view()
    lake.shader = Shader.new()
    lake.shader.code = FileAccess.get_file_as_string("res://tools/in_season/lake.gdshader")
    lake.set_shader_parameter("sun_dir",sun.global_basis.z)
    lake.set_shader_parameter("reflection",surface.get_texture())
    part("Lake").material_override = lake
    rock.shader = Shader.new()
    rock.shader.code = FileAccess.get_file_as_string("res://tools/in_season/mountains.gdshader")
    part("Ridges").material_override = rock

func lakeside():
    seated = false
    camera.position = Vector3(-1.45,1.75,-11.18)
    camera.rotation = Vector3(-.135,-.32,0)

func move_walker(step):
    var target = camera.position + step
    target.x = clamp(target.x,-9.85,9.85)
    if target.z < -9.94:
        if camera.position.z >= -9.94 and abs(target.x+1.45) > .73:
            target.z = -9.94
        else:
            target.x = clamp(target.x,-2.18,-.72)
    target.z = clamp(target.z,-13.54,9.85)
    target.y = 1.63 + .12*smoothstep(9.74,10.14,-target.z)
    camera.position = target

func start():
    root.add_child(world)
    var doc = GLTFDocument.new()
    var state = GLTFState.new()
    if doc.append_from_file("res://build/season/Garden.glb", state) != OK:
        printerr("Build Garden.glb with garden.py first")
        quit(1)
        return
    scene = doc.generate_scene(state)
    world.add_child(scene)
    var water = ShaderMaterial.new()
    water.shader = Shader.new()
    water.shader.code = """
shader_type spatial;
void fragment(){
    vec2 p = (INV_VIEW_MATRIX * vec4(VERTEX,1.)).xz;
    float ripple = sin(p.y*21.+TIME*2.+sin(p.x*4.)) * cos(p.x*7.+TIME);
    ALBEDO = mix(vec3(.032,.19,.18),vec3(.26,.52,.64),.49+ripple*.24);
    ROUGHNESS = .21;
    NORMAL = normalize(NORMAL + vec3(.06*ripple,.03*sin(p.y*63.+TIME),0.));
}"""
    part("BathWater").material_override = water
    ground.shader = Shader.new()
    ground.shader.code = FileAccess.get_file_as_string("res://tools/in_season/ground.gdshader")
    var court = part("Paving")
    ground.set_shader_parameter("soil",court.mesh.surface_get_material(0).albedo_texture)
    court.set_surface_override_material(0,ground)
    for i in part("Paving").mesh.get_surface_count():
        var slate = part("Paving").mesh.surface_get_material(i)
        slate.albedo_color = Color("aaa8a9")
    bare.shader = Shader.new()
    bare.shader.code = "shader_type spatial; void fragment(){discard;}"
    lanterns()
    wind.code = FileAccess.get_file_as_string("res://tools/in_season/foliage.gdshader")
    var meadow = part("Meadow")
    dress(meadow,true)
    for offset in [Vector3(.095,0,.13),Vector3(-.11,0,.068)]:
        var extra = meadow.duplicate()
        scene.add_child(extra)
        extra.position = offset
    world.add_child(camera)
    camera.fov = 56
    camera.near = .04
    bench()
    world.add_child(sun)
    sun.rotation_degrees = Vector3(-17,149,0)
    sun.shadow_enabled = true
    sun.directional_shadow_max_distance = 30
    env.background_mode = Environment.BG_SKY
    env.sky = Sky.new()
    var sky_material = ShaderMaterial.new()
    sky_material.shader = Shader.new()
    sky_material.shader.code = FileAccess.get_file_as_string("res://tools/in_season/morning.gdshader")
    sky_material.set_shader_parameter("sun_dir",sun.global_basis.z)
    env.sky.sky_material = sky_material
    env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
    root.msaa_3d = Viewport.MSAA_2X
    sun.shadow_bias = .035
    sun.shadow_normal_bias = .7
    sun.shadow_blur = 2.0
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("c7daf1")
    env.ambient_light_energy = .52
    env.fog_enabled = true
    env.fog_sky_affect = .09
    env.fog_sun_scatter = .23
    env.fog_light_color = Color("a1b8c5")
    camera.environment = env
    setup_lake()
    world.add_child(bird)
    bird.position = Vector3(2.3,1.0,1.48)
    var bird_state = GLTFState.new()
    if doc.append_from_file("res://assets/wildlife/songbird.glb",bird_state) != OK:
        quit(1)
        return
    bird.add_child(doc.generate_scene(bird_state))
    world.add_child(rain)
    rain.amount = 2600
    rain.lifetime = 1.1
    rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
    rain.emission_box_extents = Vector3(10,1,10)
    rain.position.y = 7
    rain.direction = Vector3(.1,-1,0)
    rain.spread = 4
    rain.initial_velocity_min = 5
    rain.initial_velocity_max = 7
    rain.mesh = BoxMesh.new()
    rain.mesh.size = Vector3(.006,.15,.006)
    rain.mesh.material = StandardMaterial3D.new()
    rain.mesh.material.albedo_color = Color(.83,.94,1,.48)
    rain.mesh.material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
    world.add_child(shore_audio)
    var shore_loop = AudioStreamWAV.load_from_file("res://assets/audio/waterside.wav")
    shore_loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
    shore_loop.loop_end = roundi(shore_loop.get_length()*shore_loop.mix_rate)
    shore_audio.stream = shore_loop
    shore_audio.volume_db = -50
    if not test and "--capture" not in OS.get_cmdline_user_args():
        shore_audio.play()
    world.add_child(sound)
    sound.stream = AudioStreamWAV.load_from_file("res://assets/audio/rain.wav")
    sound.volume_db = -14
    sound.finished.connect(func():
        if weather == 2: sound.play())
    root.add_child(hud)
    hud.position = Vector2(24,24)
    var panel = StyleBoxFlat.new()
    panel.bg_color = Color("101e1bd4")
    panel.set_corner_radius_all(9)
    panel.set_content_margin_all(14)
    panel.border_width_left = 3
    panel.border_color = Color("f5ce90")
    hud.add_theme_stylebox_override("normal",panel)
    hud.add_theme_font_size_override("font_size",15)
    hud.add_theme_color_override("font_color",Color("fff5dc"))
    hud.add_theme_constant_override("line_spacing",7)
    hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
    var cfg = ConfigFile.new()
    if not test and "--capture" not in OS.get_cmdline_user_args() and cfg.load(SAVE) == OK:
        cuts = cfg.get_value("garden","cuts",[])
        vine = cfg.get_value("garden","vine",1)
        for record in cfg.get_value("garden","plants",[]):
            grow(record[0],record[1])
    update_garden()
    if test:
        check.call_deferred()
    elif "--capture" in OS.get_cmdline_user_args():
        quiet = "--hud" not in OS.get_cmdline_user_args()
        if "--hud" not in OS.get_cmdline_user_args(): hud.hide()
        if "--lake" in OS.get_cmdline_user_args():
            lakeside()
            reflect_view()
        if "--autumn" in OS.get_cmdline_user_args(): season = 2
        if "--winter" in OS.get_cmdline_user_args(): season = 3
        if "--rain" in OS.get_cmdline_user_args(): weather = 2
        if "--mist" in OS.get_cmdline_user_args(): weather = 1
        update_garden()
        await RenderingServer.frame_post_draw
        var filename = "bench" if season == 0 and weather == 0 else SEASONS[season]+"-"+WEATHER[weather]
        if "--lake" in OS.get_cmdline_user_args(): filename = "Lake-"+WEATHER[weather]
        if not quiet: filename = "playing"
        var err = root.get_texture().get_image().save_png("res://build/season/"+filename+".png")
        if err != OK:
            quit(1)
            return
        quit()
    else:
        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func bench():
    seated = true
    camera.position = Vector3(0,1.23,6.97)
    camera.rotation = Vector3(-.045,0,0)

func persist():
    if test or "--capture" in OS.get_cmdline_user_args(): return
    var cfg = ConfigFile.new()
    cfg.set_value("garden","cuts",cuts)
    cfg.set_value("garden","vine",vine)
    cfg.set_value("garden","plants",planted)
    if cfg.save(SAVE) != OK: push_error("Garden save failed")

func grow(index,pos):
    var plant = part(PLANTS[index]).duplicate()
    world.add_child(plant)
    plant.set_meta("species",PLANTS[index])
    plant.position = pos
    plant.rotation.y = planted.size()*2.4
    plant.scale *= .72 + .07*(planted.size()%6)
    planted.append([index,pos])

func update_garden():
    update_trees()
    part("Daisies").visible = season < 2
    part("Seedheads").visible = season != 3
    dress(part("Seedheads"),true)
    for i in 6:
        var show_limb = i not in cuts and not (preview and i == branch)
        part("Limb"+str(i)).visible = show_limb
        var leaves = part("Leaves"+str(i))
        leaves.visible = show_limb and season != 3
        dress(leaves,false)
    dress(part("Meadow"),true)
    for lamp in lamps: lamp.light_energy = [1.2,2.,2.5][weather]
    for i in 5: part("Vine"+str(i)).visible = i < vine
    for n in scene.get_children()+world.get_children():
        if n.name.begins_with("Daffodil") or n.get_meta("species","") == "Daffodil": n.visible = season == 0
    env.sky.sky_material.set_shader_parameter("cloud_cover",[0.,.54,.95][weather])
    env.fog_sky_affect = [.09,.72,.5][weather]
    env.fog_sun_scatter = [.23,.06,.02][weather]
    rock.set_shader_parameter("snowline",[14.5,18.,15.,8.][season])
    lake.set_shader_parameter("rain",1. if weather == 2 else 0.)
    lake.set_shader_parameter("haze",[.08,.73,.46][weather])
    ground.set_shader_parameter("wet",[0.,.48,1.][weather])
    ground.set_shader_parameter("frost",.9 if season == 3 else 0.)
    part("Litter").visible = season == 2
    for i in part("Paving").mesh.get_surface_count():
        part("Paving").mesh.surface_get_material(i).roughness = [.77,.51,.29][weather]
    sun.light_energy = [1.22,.77,.4][weather]
    env.fog_light_color = [Color("a1b8c5"),Color("c6d0d0"),Color("8498ad")][weather]
    sun.light_color = [Color("ffd39b"),Color.WHITE,Color("ffd197"),Color("d6e6ff")][season]
    env.fog_density = [.013,.042,.026][weather]
    shore_audio.stream_paused = muted
    sound.volume_db = -80 if muted else -14
    rain.emitting = weather == 2
    if weather == 2 and not sound.playing: sound.play()
    if weather != 2: sound.stop()
    hud.visible = not quiet
    hud.text = "IN SEASON    ·    %s  /  %s       F1   Controls" % [SEASONS[season],WEATHER[weather]]
    if help_open:
        hud.text += "\n\nL    Jetty       B    Bench or walk       WASD    Move       H    Hide"
        hud.text += "\nC    Season      R    Weather      F    Birdbath     M    Audio"
        hud.text += "\nTab    Select limb      P    Preview      U    Undo"
        hud.text += "\nJ    Train jasmine (%d/5)      Esc    Release mouse" % vine
        hud.text += "\nQ    Choose plant      Click    Plant in soil"
    if preview:
        hud.text += "\nLimb %d    ·    Enter to cut    /    P to cancel" % (branch+1)
    elif camera.position.z < -9.94:
        hud.text += "\nClick   Ripple the water      B   Bench"
    elif seated:
        hud.text += "\nLimb %d    ·    %s      B   Stand" % [branch+1,"U   Restore cut" if branch in cuts else "P   Preview cut"]
    else:
        hud.text += "\n%s    ·    Q   Change      Click   Plant" % PLANTS[seed]
    hud.reset_size()

var filled = true
func handle_input(event):
    if scene == null: return
    if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        camera.rotation.y -= event.relative.x*.003
        camera.rotation.x = clamp(camera.rotation.x-event.relative.y*.003,-1.4,1.4)
    if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
        if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
            Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
            return
        var aim = -camera.global_basis.z
        if aim.y < -.05 and camera.position.z < -7.:
            var hit = camera.position - aim*(camera.position.y+.03)/aim.y
            if ripple(hit): return
        if aim.y < -.18:
            var p = camera.position - aim*camera.position.y/aim.y
            if abs(p.x)<9.8 and abs(p.z)<9.8 and abs(p.x+1.5*sin(p.z*.45))>1.1:
                grow(seed,p)
                persist()
                update_garden()
    if not event is InputEventKey or not event.pressed or event.echo: return
    match event.keycode:
        KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
        KEY_B:
            if seated:
                seated = false
                camera.position = Vector3(0,1.63,6.2)
            else: bench()
        KEY_M: muted = not muted
        KEY_L: lakeside()
        KEY_C: season = (season+1)%4
        KEY_R: weather = (weather+1)%3
        KEY_Q: seed = (seed+1)%PLANTS.size()
        KEY_F1: help_open = not help_open
        KEY_H: quiet = not quiet
        KEY_J: vine = mini(5,vine+1)
        KEY_F:
            filled = not filled
            part("BathWater").visible = filled
        KEY_TAB:
            branch = (branch+1)%6
            preview = false
        KEY_P: preview = not preview and branch not in cuts
        KEY_ENTER:
            if preview:
                cuts.append(branch)
                preview = false
        KEY_U:
            preview = false
            if cuts: branch = cuts.pop_back()
    update_garden()
    persist()

func ripple(hit):
    if hit.z >= -10. or hit.z < -30.: return false
    if abs(hit.x+1.45) < .88 and hit.z > -13.74: return false
    lake.set_shader_parameter("impact",Vector2(hit.x,hit.z))
    ripple_age = 0.
    return true

func _process(dt):
    if not scene: return false
    time += dt
    if not seated:
        var move = Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),0,
            int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
        var was_on_jetty = camera.position.z < -9.94
        move_walker(move.normalized().rotated(Vector3.UP,camera.rotation.y)*dt*2.6)
        if was_on_jetty != (camera.position.z < -9.94): update_garden()
    reflect_view()
    if ripple_age < 4.:
        ripple_age += dt
        lake.set_shader_parameter("age",ripple_age)
    rain.position.z = minf(camera.position.z,0.)
    shore_audio.volume_db = lerpf(-49.,-12.,smoothstep(2.,12.,-camera.position.z))
    part("BathWater").visible = filled
    var perch = Vector3(2.3,1.0,1.48)
    if not filled or camera.position.distance_to(perch)<1.8:
        perch = Vector3(6,3.6+sin(time*3)*.2,-4)
    bird.position = bird.position.lerp(perch,1-exp(-dt*2))
    bird.rotation.y = sin(time*2)*.6
    return false

func press(code):
    var event = InputEventKey.new()
    event.pressed = true
    event.keycode = code
    root.push_input(event)

func check_grove():
    for species in GROVE:
        for index in GROVE[species]:
            var tree = part(species+str(index))
            var bloom = tree.find_child("BloomFlower*",true,false)
            if not bloom or bloom.visible != (season == 0): return false
            var foliage = tree.find_child("Foliage*",true,false)
            var count = 0
            for i in foliage.mesh.get_surface_count():
                if foliage.get_surface_override_material(i) == bare: count += 1
            if (count > 0) != (season == 3): return false
    return part("Seedheads").visible == (season != 3) and part("Daisies").visible == (season < 2)

func check():
    var spring = check_grove()
    press(KEY_B)
    var stood = not seated
    press(KEY_B)
    press(KEY_P)
    var hidden = not part("Limb0").visible and cuts.is_empty()
    press(KEY_F)
    var empty = not filled
    for key in [KEY_ENTER,KEY_J,KEY_F,KEY_C,KEY_C,KEY_R,KEY_R]: press(key)
    var ok = spring and check_grove() and stood and seated and hidden and empty and sound.playing and not part("Limb0").visible and cuts == [0] and part("Vine1").visible and filled and rain.emitting
    ok = ok and part("Litter").visible and ground.get_shader_parameter("wet") > .99
    press(KEY_F1)
    ok = ok and help_open and "WASD" in hud.text
    press(KEY_F1)
    press(KEY_U)
    press(KEY_C)
    ok = ok and check_grove() and part("Limb0").visible and not part("Leaves0").visible
    ok = ok and not part("Litter").visible and ground.get_shader_parameter("frost") > .8
    for i in PLANTS.size(): grow(i,Vector3(i,0,0))
    ok = ok and planted.size()==6
    press(KEY_R)
    await create_timer(.35).timeout
    press(KEY_L)
    move_walker(Vector3(3,0,-6))
    reflect_view()
    ok = ok and is_equal_approx(camera.position.z,-13.54) and abs(camera.position.x+1.45)<.75
    ok = ok and is_equal_approx(mirror.position.y,-camera.position.y-.06)
    ok = ok and ripple(Vector3(2,-.03,-16)) and not ripple(camera.position)
    press(KEY_M)
    ok = ok and muted and shore_audio.stream.get_length()>0.
    press(KEY_B)
    ok = ok and seated
    print("Garden interactions passed: ",ok)
    quit(0 if ok else 1)
