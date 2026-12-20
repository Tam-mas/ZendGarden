extends RefCounted

# Raw GLBs stay outside the web importer and remain usable in Blender and UE.
const FOLDER = "res://desktop/trees/"
const SPECIES = {29:"birch",30:"maple",31:"olive",32:"willow",33:"magnolia"}
static var library: Dictionary = {}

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
