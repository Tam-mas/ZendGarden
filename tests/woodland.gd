extends RefCounted

const Woods = preload("res://scripts/season_woods.gd")

static func record(key,pose:Transform3D) -> Dictionary:
 return {"model":key,"position":[pose.origin.x,pose.origin.y,pose.origin.z],
  "yaw":pose.basis.orthonormalized().get_euler().y,"scale":pose.basis.get_scale().x}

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
  for frame in range(2):await RenderingServer.frame_post_draw
  g.get_viewport().get_texture().get_image().save_png("res://build/woodland/ravine.png")
 g.get_tree().quit()
