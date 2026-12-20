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
  if Woods.bank_material.get_shader_parameter("snow")!=float(i==3):failures.append("Snow on banks")
  for mat in [leaves,evergreen,grass]:
   if mat.get_shader_parameter("season")!=i or mat.get_shader_parameter("motion")!=0.:
    failures.append("Season or reduced motion")
   if mat.get_shader_parameter("wet")!=.5 or mat.get_shader_parameter("snow")!=float(i==3):
    failures.append("Precipitation response")
 Woods.weather(1,0.,0.,false)
 if grass.get_shader_parameter("motion")<=0.:failures.append("Wind failed to resume")
 g.climate.apply(g)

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
 var output=FileAccess.open("res://build/woodland/layout.json",FileAccess.WRITE)
 output.store_string(JSON.stringify(trees,"  "))
 output.close()
 if DisplayServer.get_name()!="headless":
  g.ui.hide();g.touch.hide();g.player.hide();g.photo_mode=true
  g.clock_time=.39;g.climate.current=Vector3.ZERO;g.climate.snow=0
  g.update_lighting();g.climate.apply(g);g.camera.fov=66
  g.camera.global_position=Vector3(34.7,3.6,6)
  g.camera.look_at(Vector3(35,.3,-11))
  for view in [["ravine",1,0.],["autumn",25,0.],["winter",37,1.]]:
   g.day=view[1]
   g.climate.snow=view[2]
   g.update_lighting()
   g.climate.apply(g)
   for frame in range(2):await RenderingServer.frame_post_draw
   var path="res://build/woodland/"+view[0]+".png"
   if g.get_viewport().get_texture().get_image().save_png(path)!=OK:failures.append(path)
 g.get_tree().quit(0 if failures.is_empty() else 1)
