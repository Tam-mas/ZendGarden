extends RefCounted

const Woods = preload("res://scripts/season_woods.gd")

static func record(key,pose:Transform3D) -> Dictionary:
 return {"model":key,"position":[pose.origin.x,pose.origin.y,pose.origin.z],
  "yaw":pose.basis.orthonormalized().get_euler().y,"scale":pose.basis.get_scale().x}

static func seasons(g,failures:Array) -> void:
 var banks=g.get_tree().get_nodes_in_group("bank_grass")
 var total=0
 for bank in banks:
  var mm=bank.multimesh
  total+=mm.instance_count
  for i in mm.instance_count:
   # The headless dummy renderer returns identity transforms. Check source poses
   # on both backends and verify the uploaded buffer on the graphics backend.
   var p=bank.get_meta("poses")[i].origin
   if DisplayServer.get_name()!="headless" and not mm.get_instance_transform(i).origin.is_equal_approx(p):
    failures.append("Grass transform changed after upload")
    break
   var stream=GardenRavine.stream(p.z)
   if GardenRavine.walkable(p) or absf(p.x-stream.x)<stream.w+.31 or p.y<=stream.y:
    failures.append("Grass outside bank: "+str(p))
    break
 if banks.size()!=10 or total<3000:failures.append("Sparse bank grass")
 print("BANK_GRASS: ",total)
 var leaves=Woods.foliage.get("birch0")
 var evergreen=Woods.foliage.get("spruce0")
 var grass=g.world_root.get_node("MeadowGrass").material_override
 if not leaves or not evergreen or not grass is ShaderMaterial:
  failures.append("Missing weather materials")
  return
 if not leaves.get_shader_parameter("deciduous") or evergreen.get_shader_parameter("deciduous"):
  failures.append("Incorrect winter canopy")
 for i in 4:
  Woods.weather(i*12+1,.5,1. if i==3 else 0.,true)
  if Woods.surface_weather!=Vector4(.5,float(i==3),float(i==2),float(i==3)):failures.append("Landscape weather")
  for mat in [leaves,evergreen,grass]:
   if mat.get_shader_parameter("season")!=i or mat.get_shader_parameter("motion")!=0.:
    failures.append("Season or reduced motion")
   if mat.get_shader_parameter("wet")!=.5 or mat.get_shader_parameter("snow")!=float(i==3):
    failures.append("Precipitation response")
 Woods.weather(1,0.,0.,false)
 if grass.get_shader_parameter("motion")<=0.:failures.append("Wind failed to resume")
 g.climate.apply(g)

# Flatten the separate habitat parents while keeping shared lantern meshes.
static func export_meshes(trim:Array,label:String) -> Error:
 var root=Node3D.new()
 root.name=label
 for item in trim:
  var part=MeshInstance3D.new()
  part.mesh=item.mesh
  part.name=item.name
  part.transform=item.global_transform if item.is_inside_tree() else item.transform
  root.add_child(part,true)
  part.owner=root
 var doc=GLTFDocument.new()
 var state=GLTFState.new()
 var result=doc.append_from_scene(root,state)
 if result==OK:result=doc.write_to_filesystem(state,"res://build/woodland/"+label+".glb")
 root.free()
 return result

static func ground_cover(g,failures:Array) -> void:
 var counts={}
 var layout=[]
 var models={}
 var water=g.get_node("GardenWater")
 for batch in g.get_tree().get_nodes_in_group("understory"):
  var index=batch.get_meta("habitat")
  var kind=batch.get_meta("kind")
  var poses=batch.get_meta("poses")
  counts[index]=counts.get(index,0)+poses.size()
  if not batch.is_in_group("meadow_grass"):failures.append("Cannot rake "+kind)
  if not models.has(kind):
   var part=MeshInstance3D.new()
   part.name=kind
   part.mesh=batch.multimesh.mesh
   models[kind]=part
  for i in poses.size():
   var pose=poses[i]
   var pos=pose.origin
   if GardenAreaTransitions.on_path(index,pos) or absf(pos.y-GardenTerrain.point(pos).y+.02)>.001:
    failures.append("Misplaced "+kind+" at "+str(pos))
    break
   if DisplayServer.get_name()!="headless" and not batch.multimesh.get_instance_transform(i).origin.is_equal_approx(pos):
    failures.append("Ground cover transform")
    break
   for surface in water.surfaces:
    if g.area_roots[index].is_ancestor_of(surface.node) and water.contains(surface.node,pos,.16):
     failures.append("Wet "+kind+" at "+str(pos))
   layout.append(record(kind,pose))
 print("GARDEN COVER: ",layout.size()," across ",counts)
 if counts.size()!=10 or models.size()!=7:failures.append("Missing habitat or model")
 if export_meshes(models.values(),"Understory")!=OK:failures.append("Ground cover export")
 for part in models.values():part.free()
 var output=FileAccess.open("res://build/woodland/understory.json",FileAccess.WRITE)
 output.store_string(JSON.stringify(layout))
 output.close()

static func run(g) -> void:
 g.set_process(false)
 g.set_physics_process(false)
 var failures=[]
 var trees=[]
 var woods=g.world_root.get_node_or_null("RavineWoods")
 if not woods:
  printerr("TreeGen assets unavailable")
  g.get_tree().quit(1)
  return
 for species in ["birch","willow","maple","olive","magnolia","pine","spruce","oak"]:
  for i in 2:
   var key=species+str(i)
   var packed=Woods.template(key)
   if not packed:
    failures.append(key)
    continue
   var model=packed.instantiate()
   var leaf=model.find_child("leaf",true,false)
   if not leaf or not leaf.mesh.surface_get_material(0).albedo_texture:failures.append(key+" missing leaf texture")
   else:
    var image=leaf.mesh.surface_get_material(0).albedo_texture.get_image()
    if image.is_compressed():image.decompress()
    if image.get_used_rect().get_area()==0:failures.append(key+" transparent foliage")
   model.free()
 for item in woods.get_meta("placements"):
  var p=item.transform.origin
  if GardenRavine.walkable(p) or GardenRavine.bridge_at(p,3.75)>=0 or p.y<=GardenRavine.stream(p.z).y:
   failures.append("Unsafe placement "+str(p))
  trees.append(record(item.model,item.transform))
 var trim=g.get_tree().get_nodes_in_group("garden_ironwork")
 if g.get_tree().get_nodes_in_group("fixed_lanterns").size()!=13:failures.append("Missing lamp lights")
 if trim.size()!=15:failures.append("Incomplete garden ironwork")
 for item in trim:
  if not item.mesh.get_aabb().has_volume():failures.append("Empty ornament")
  if str(item.name).begins_with("PierLamp"):
   if item.mesh.get_aabb().end.y>1.:failures.append("Unexpected bracket on pier lamp")
   var pos=item.global_position
   var crossing=GardenRavine.bridge_at(pos,1.65)
   if crossing<0 or GardenRavine.bridge_at(pos,1.49)>=0 or not is_equal_approx(pos.y,GardenRavine.deck(pos.x,GardenRavine.BRIDGES[crossing])+1.10):
    failures.append("Misaligned pier lantern")
 var pane=preload("res://scripts/garden_ironwork.gd").pane
 var clock=g.clock_time
 for hour in [.5,.9]:
  g.clock_time=hour
  g.update_lighting()
  if not pane or (pane.emission_energy_multiplier>0.)!=(hour>.5):failures.append("Lantern cycle")
 g.clock_time=clock
 g.update_lighting()
 seasons(g,failures)
 var banks=trees.size()
 if banks<65 or woods.get_child_count()<8:failures.append("Incomplete forest")
 for node in g.world_root.find_children("*","Node3D",true,false):
  if node.has_meta("treegen"):trees.append(record(node.get_meta("treegen"),node.global_transform))
 if trees.size()-banks<15:failures.append("Missing garden trees")
 print("WOODLAND: ",banks," bank trees, ",trees.size()-banks," landmarks. Errors: ",failures)
 if not failures.is_empty():
  g.get_tree().quit(1)
  return
 DirAccess.make_dir_recursive_absolute("res://build/woodland")
 ground_cover(g,failures)
 if not failures.is_empty():
  printerr(failures.slice(0,6))
  g.get_tree().quit(1)
  return
 if export_meshes(trim,"Ironwork")!=OK:failures.append("Ironwork export failed")
 var output=FileAccess.open("res://build/woodland/layout.json",FileAccess.WRITE)
 output.store_string(JSON.stringify(trees,"  "))
 output.close()
 if DisplayServer.get_name()!="headless":
  g.ui.hide();g.touch.hide();g.player.hide();g.photo_mode=true
  g.clock_time=.39;g.climate.current=Vector3.ZERO;g.climate.snow=0
  g.update_lighting();g.climate.apply(g);g.camera.fov=66
  g.camera.global_position=Vector3(34.7,3.6,6)
  g.camera.look_at(Vector3(35,.3,-11))
  var paths_only="--paths-only" in OS.get_cmdline_user_args()
  var cover_only="--cover-only" in OS.get_cmdline_user_args()
  var structures_only="--structures-only" in OS.get_cmdline_user_args()
  for view in [["ravine",1,0.],["autumn",25,0.],["winter",37,1.]]:
   if structures_only or cover_only or paths_only:continue
   g.day=view[1]
   g.climate.snow=view[2]
   g.update_lighting()
   g.climate.apply(g)
   for frame in range(2):await RenderingServer.frame_post_draw
   var path="res://build/woodland/"+view[0]+".png"
   if g.get_viewport().get_texture().get_image().save_png(path)!=OK:failures.append(path)
  for shot in [
   ["reedwater-turn",Vector3(65.1,3.15,6.55),Vector3(63.8,1.37,5.1),.41,5,0.],
   ["paving",Vector3(82.75,2.25,-19.5),Vector3(82.5,1.32,-21.5),.40,5,0.],
   ["rainy-walk",Vector3(82.75,2.25,-19.5),Vector3(82.5,1.32,-21.5),.40,5,0.],
   ["stepping",Vector3(-6,2.75,6.1),Vector3(-5.9,1.15,2.8),.43,5,0.],
   ["bridge-walk",Vector3(27.1,2.75,6),Vector3(31,1.7,6),.40,5,0.],
   ["wildflowers",Vector3(82,2.39,-19),Vector3(81,1.55,-25),.41,5,0.],
   ["rockery",Vector3(58,6.2,-99),Vector3(61,2.8,-102),.41,5,0.],
   ["waterside",Vector3(61,2.6,3),Vector3(57,1.3,-2),.43,5,0.],
   ["glasshouse",Vector3(59,3.25,-61),Vector3(56,3.36,-71),.39,1,0.],
   ["kitchen",Vector3(81,3.05,-37),Vector3(80,3.12,-43),.69,25,0.],
   ["crossing",Vector3(26,2.9,6),Vector3(36,2.45,6),.755,25,0.],
   ["frost",Vector3(26,2.9,6),Vector3(36,2.45,6),.39,37,1.],
   ["meadow",Vector3(84,3.1,-17),Vector3(78,1.9,-26),.41,25,0.]]:
   if paths_only and not shot[0] in ["reedwater-turn","wildflowers","paving","rainy-walk","stepping","bridge-walk"]:continue
   if cover_only and not shot[0] in ["wildflowers","rockery","waterside","meadow"]:continue
   if structures_only and not shot[0] in ["crossing","frost","kitchen"]:continue
   g.camera.global_position=shot[1]
   g.camera.look_at(shot[2])
   g.climate.current=Vector3(1,1,.35) if shot[0]=="rainy-walk" else Vector3.ZERO
   g.clock_time=shot[3];g.day=shot[4];g.climate.snow=shot[5]
   g.update_lighting();g.climate.apply(g);g.night_lights.update_lights()
   for frame in range(2):await RenderingServer.frame_post_draw
   var path="res://build/woodland/"+shot[0]+".png"
   if g.get_viewport().get_texture().get_image().save_png(path)!=OK:failures.append(path)
 g.get_tree().quit(0 if failures.is_empty() else 1)
