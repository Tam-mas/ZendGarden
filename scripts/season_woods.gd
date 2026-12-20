extends RefCounted

# Raw GLBs stay outside the web importer and remain usable in Blender and UE.
const FOLDER = "res://desktop/trees/"
const SPECIES = {29:"birch",30:"maple",31:"olive",32:"willow",33:"magnolia"}
static var library: Dictionary = {}


# Share a material between all instances of each mesh, including the batched banks.
const AUTUMN = {"birch":"ffbc30","willow":"e2bc59","maple":"e74117","oak":"ed7221"}
static var foliage: Dictionary = {}
static var last_weather = Vector4i(-1,-1,-1,-1)

static func dress(node:Node3D,key:String) -> void:
 var leaf=node.find_child("leaf",true,false) as MeshInstance3D
 if not leaf:return
 if not foliage.has(key):
  var source=leaf.mesh.surface_get_material(0) as StandardMaterial3D
  if not source:return
  var species=key.left(-1)
  var mat=ShaderMaterial.new()
  mat.shader=preload("res://shaders/woodland_canopy.gdshader")
  mat.set_shader_parameter("atlas",source.albedo_texture)
  mat.set_shader_parameter("veins",source.normal_texture)
  mat.set_shader_parameter("cutoff",source.alpha_scissor_threshold)
  mat.set_shader_parameter("deciduous",AUTUMN.has(species))
  mat.set_shader_parameter("autumn_color",Color(AUTUMN.get(species,"ffffff")))
  foliage[key]=mat
  last_weather.x=-1
 leaf.set_surface_override_material(0,foliage[key])

static var surface_weather=Vector4.ZERO

static func weather(day:int,rain:float,snow:float,reduced:bool) -> void:
 if OS.has_feature("web"):return
 # Quantize the gradual climate transition to avoid uploading uniforms every frame.
 var season=GardenClimate.SEASONS.find(GardenClimate.season(day))
 var state=Vector4i(season,roundi(rain*64),roundi(snow*64),int(reduced))
 if state==last_weather:return
 last_weather=state
 surface_weather=Vector4(state.y/64.,state.z/64.,float(season==2),float(season==3))
 RenderingServer.global_shader_parameter_set("garden_weather",surface_weather)
 for mat in foliage.values():
  mat.set_shader_parameter("season",season)
  mat.set_shader_parameter("wet",state.y/64.)
  mat.set_shader_parameter("snow",state.z/64.)
  mat.set_shader_parameter("motion",0. if reduced else .75+state.y/64.)

static func meadow_material() -> ShaderMaterial:
 if not foliage.has("meadow"):
  var mat=ShaderMaterial.new()
  mat.shader=preload("res://shaders/woodland_grass.gdshader")
  foliage["meadow"]=mat
  last_weather.x=-1
 return foliage.meadow

# Keep the separate scatter off the paths and out of the stream. Small
# sections can disappear behind the bends without hiding the entire bank.
static func banks(g,mesh:Mesh,material:Material) -> void:
 var rng=RandomNumberGenerator.new()
 rng.seed=75038
 for reach in 10:
  var poses=[]
  for j in 2200:
   var z=GardenConnectedLand.NORTH+12.*reach+rng.randf_range(.1,11.9)
   var x=rng.randf_range(28.68,41.22)
   var p=Vector3(x,0,z)
   if GardenRavine.bridge_at(p,2.1)>=0:continue
   var water=GardenRavine.stream(z)
   if absf(x-water.x)<water.w+.32:continue
   var height=GardenRavine.ground(x,z)
   if height<water.y+.15:continue
   var density=.64+.22*sin(z*1.7+x)+.16*cos(x*3.-z*.6)
   if rng.randf()>density:continue
   p.y=height-.075
   var size=rng.randf_range(1.1,2.45)
   var basis=Basis(Vector3.UP,TAU*rng.randf()).scaled(Vector3(1.35,size,1.35))
   poses.append(Transform3D(basis,p))
  var mm=MultiMesh.new()
  mm.transform_format=MultiMesh.TRANSFORM_3D
  mm.use_colors=true
  mm.mesh=mesh
  mm.instance_count=poses.size()
  for j in poses.size():
   mm.set_instance_transform(j,poses[j])
   mm.set_instance_color(j,Color("486139").lerp(Color("94a14c"),rng.randf()))
  var patch=MultiMeshInstance3D.new()
  patch.name="BankGrass"+str(reach)
  patch.multimesh=mm
  if "--woodland-test" in OS.get_cmdline_user_args():patch.set_meta("poses",poses)
  patch.material_override=material
  patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  patch.visibility_range_end=52
  g.world_root.add_child(patch)
  patch.add_to_group("bank_grass")

static func downloaded(path:String) -> bool:
 if not FileAccess.file_exists(path):return false
 var file=FileAccess.open(path,FileAccess.READ)
 return file!=null and file.get_buffer(4).get_string_from_ascii()=="glTF"

static func enabled() -> bool:
 return not OS.has_feature("web") and not "--classic-trees" in OS.get_cmdline_user_args() and downloaded(FOLDER+"birch0.glb")

static func template(key:String) -> PackedScene:
 if library.has(key):return library[key]
 var path=FOLDER+key+".glb"
 var doc=GLTFDocument.new()
 var state=GLTFState.new()
 library[key]=null
 if not downloaded(path) or doc.append_from_file(path,state)!=OK:
  push_warning("Missing tree mesh, check Git LFS: "+path)
  return null
 var root=doc.generate_scene(state)
 if not root:return null
 var packed=PackedScene.new()
 if packed.pack(root)==OK:library[key]=packed
 root.free()
 return library[key]

static func landmark(g,id:int,index:int) -> Node3D:
 if enabled() and SPECIES.has(id):
  var key=SPECIES[id]+str(index%2)
  var tree=template(key)
  if tree:
   var node=tree.instantiate()
   dress(node,key)
   node.rotation.y=index*2.39996
   node.set_meta("treegen",key)
   return node
 return g.Art.plant(g.catalogue[id],true)

static func build(parent:Node3D) -> void:
 if not enabled():return
 var woods=Node3D.new()
 woods.name="RavineWoods"
 parent.add_child(woods)
 var rng=RandomNumberGenerator.new()
 rng.seed=38219
 var batches={}
 var placements=[]
 for side in [-1,1]:
  for i in range(52):
   var z=-106.5+i*2.29+rng.randf_range(-.32,.32)
   var x=29.2 if side<0 else 40.4
   x+=rng.randf_range(-.47,.47)
   var p=Vector3(x,GardenRavine.ground(x,z)-.12,z)
   var water=GardenRavine.stream(z)
   if GardenRavine.bridge_at(p,3.8)>=0 or absf(x-water.x)<water.w+.65 or p.y<water.y+.25:continue
   var key=["pine","spruce","birch","oak"][rng.randi_range(0,3)]+str(rng.randi_range(0,1))
   # Open the sight line from each stone crossing and recess roots on slopes.
   var size=rng.randf_range(.51,.89)
   if GardenRavine.bridge_at(p,8.)>=0:size*=.74
   p.y=maxf(water.y+.08,p.y-.14)
   var pose=Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*size),p)
   if not batches.has(key):batches[key]=[]
   batches[key].append(pose)
   placements.append({"model":key,"transform":pose})
 for key in batches:
  var packed=template(key)
  if not packed:continue
  var tree=packed.instantiate()
  dress(tree,key)
  var parts=[]
  GardenAreaFlora.collect(tree,Transform3D.IDENTITY,parts)
  tree.free()
  for part in parts:
   var group=MultiMeshInstance3D.new()
   var mm=MultiMesh.new()
   mm.transform_format=MultiMesh.TRANSFORM_3D
   mm.mesh=part.mesh
   mm.instance_count=batches[key].size()
   for j in range(mm.instance_count):
    mm.set_instance_transform(j,batches[key][j]*part.transform)
   group.multimesh=mm
   group.name=key+"_"+str(woods.get_child_count())
   woods.add_child(group)
 woods.set_meta("placements",placements)

static func understory_material(kind:String) -> ShaderMaterial:
 var key="understory_"+kind
 if not foliage.has(key):
  var mat=ShaderMaterial.new()
  mat.shader=preload("res://shaders/woodland_grass.gdshader")
  mat.set_shader_parameter("stone",kind=="stone")
  mat.set_shader_parameter("bloom",kind in ["gold","violet","ivory"])
  foliage[key]=mat
  last_weather.x=-1
 return foliage[key]
