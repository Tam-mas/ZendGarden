extends RefCounted

# Each habitat shares a handful of mesh prototypes. World-space transforms
# let the same rake and hoe passes that maintain the meadow maintain these.
const BLOOMS=["ivory","violet","gold"]
const PALETTES=[
 ["sedge","sedge","ivory"],["fern","fern","violet"],["stone","stone","tuft"],
 ["gold","violet","ivory","tuft"],["ivory","tuft"],["violet","gold"],
 ["fern","ivory"],["sedge","stone","violet"],["stone","stone","gold"],["ivory","ivory","fern"]]
var rng=RandomNumberGenerator.new()
var library={}
var st:SurfaceTool

func triangle(a:Vector3,b:Vector3,c:Vector3,color:Color) -> void:
 st.set_color(color.srgb_to_linear())
 st.add_vertex(a);st.add_vertex(b);st.add_vertex(c)

func leaf(base:Vector3,tip:Vector3,width:Vector3,arch:float,color:Color) -> void:
 var mid=base.lerp(tip,.55)+Vector3.UP*arch
 var ridge=mid+Vector3.UP*width.length()*.45
 triangle(base,mid-width,ridge,color.darkened(.28))
 triangle(base,ridge,mid+width,color.darkened(.17))
 triangle(mid-width,tip,ridge,color)
 triangle(mid+width,ridge,tip,color.lightened(.06))

func bloom(color:Color) -> void:
 for j in 3:
  var ray=Vector3.RIGHT.rotated(Vector3.UP,j*2.40)
  var base=ray*.035
  var head=ray*(.095+j*.018)+Vector3.UP*(.30+j*.074)
  var stem=Color("607b32")
  for side in [Vector3.RIGHT*.005,Vector3.BACK*.005]:
   triangle(base-side,head-side,head+side,stem)
   triangle(base-side,head+side,base+side,stem)
  var axis=Vector3.UP.lerp(ray,.26).normalized()
  var tangent=axis.cross(ray).normalized()
  leaf(base.lerp(head,.32),base.lerp(head,.52)+tangent*.09,ray*.021,.02,stem)
  for k in 9:
   var d=tangent.rotated(axis,k*TAU/9.)
   var edge=axis.cross(d)*.014
   var end=head+d*.054+axis*(.009+.008*sin(k*4.))
   triangle(head,end-edge,end+edge,color)
   triangle(end-edge,end+d*.008,end+edge,color.lightened(.12))
   triangle(head+axis*.01,head+d*.018,head+d.rotated(axis,TAU/9.)*.018,Color("ffb22e"))

func stones() -> void:
 for j in 4:
  var center=Vector3.RIGHT.rotated(Vector3.UP,j*2.4)*(.073*j)
  var radius=.17/(1.+j*.55)
  var bottom=[]
  var upper=[]
  var shade=Color("756e62").lerp(Color("ada795"),rng.randf())
  for k in 7:
   var d=Vector3.RIGHT.rotated(Vector3.UP,k*TAU/7.)*radius*rng.randf_range(.83,1.18)
   bottom.append(center+d-Vector3.UP*.06)
   upper.append(center+d*.74+Vector3.UP*radius*rng.randf_range(.33,.73))
  for k in 7:
   triangle(bottom[k-1],bottom[k],upper[k],shade.darkened(.2))
   triangle(bottom[k-1],upper[k],upper[k-1],shade.darkened(.12))
   triangle(upper[k-1],upper[k],center+Vector3.UP*radius*.84,shade.lightened(rng.randf()*.1))

func prototype(kind:String) -> ArrayMesh:
 if library.has(kind):return library[kind]
 st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 if kind=="stone":stones()
 elif kind in BLOOMS:bloom(Color(["fff6d8","aa80eb","ffc036"][BLOOMS.find(kind)]))
 else:
  for j in 14:
   var ray=Vector3.RIGHT.rotated(Vector3.UP,j*2.39996)
   var width=ray.cross(Vector3.UP)
   var length=rng.randf_range(.6,1.1)
   var green=Color("40602b").lerp(Color("99ae50"),rng.randf())
   if kind=="fern":
    leaf(ray*.01,(ray*.22+Vector3.UP*.13)*length,width*.044,.105,green.darkened(.22))
   else:
    var h=.46 if kind=="sedge" else .23
    leaf(ray*.058,(ray*.16+Vector3.UP*h)*length,width*.013,.045,green)
 st.generate_normals();st.index()
 var mesh=st.commit()
 var mat=StandardMaterial3D.new()
 mat.vertex_color_use_as_albedo=true
 mat.cull_mode=BaseMaterial3D.CULL_DISABLED
 mat.roughness=.9
 mesh.surface_set_material(0,mat)
 library[kind]=mesh
 return mesh

# The pollinator ribbon is 1.55 m wide. Measure across the curve, since
# a fixed east-west offset leaves bare strips on the inside of each turn.
static func walk_distance(p:Vector2) -> float:
 var d=INF
 for j in range(-15,16):
  var z=clampf(p.y+j*.1,-9.,6.)
  d=minf(d,p.distance_squared_to(Vector2(3.*sin(z*.4),z)))
 return sqrt(d)

# Water clearances include the two adjustable sluice channels, even when dry.
static func clear(index:int,p:Vector2) -> bool:
 var x=p.x;var z=p.y
 if absf(x)>9.7 or absf(z)>9.7:return false
 if p.distance_to(GardenAreas.ACTIVITY_SIGNS[index])<1.:return false
 var bench=GardenAreaFurnishings.BENCHES[index]
 if p.distance_to(Vector2(bench.x,bench.z))<1.1:return false
 match index:
  0:return Vector2((x+1.4)/4.65,z/4.2).length()>1.
  1:return absf(x-sin(z*.42)-.30*sin(z*.83))>1.25
  3:return walk_distance(p)>.91
  4:return absf(x)>6.05 or absf(z)>6.5
  5:return absf(x)>7.4 or absf(z)>7.5
  6:return absf(x)>4.99 or absf(z)>6.
  7:return absf(x-1.5*sin(z*.4))>1.32 and (z< -7.6 or z>.65 or (absf(absf(x)-3.)>.58 and (z< -1.1 or absf(x)>3.6)))
  9:return (p+Vector2(1,0)).length()>3.75
 return true

func batch(g,index:int,kind:String,poses:Array) -> void:
 var mm=MultiMesh.new()
 mm.transform_format=MultiMesh.TRANSFORM_3D
 mm.mesh=prototype(kind)
 mm.instance_count=poses.size()
 for i in poses.size():mm.set_instance_transform(i,poses[i])
 var node=MultiMeshInstance3D.new()
 node.name="Understory%d_%s"%[index,kind]
 node.multimesh=mm
 node.visibility_range_end=42.
 node.extra_cull_margin=.15
 node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node.set_meta("poses",poses)
 node.set_meta("kind",kind)
 node.set_meta("habitat",index)
 node.material_override=preload("res://scripts/season_woods.gd").understory_material(kind)
 g.world_root.add_child(node)
 node.add_to_group("meadow_grass")
 node.add_to_group("understory")

func build(g) -> void:
 if OS.has_feature("web"):return
 for index in 10:
  rng.seed=78100+index
  var center=GardenAreaCatalogue.center(index)
  var groups={}
  var patches=[]
  for bed in GardenAreaMaterials.planted_margins.get(index,[]):
   patches.append(bed)
  # Follow the outside of the bends in the pollinator walk.
  if index==3:
   for j in 26:
    var z=-7.5+j*.52
    for sign_x in [-1,1]:
     var spread=1.35+.29*cos(z*1.3+sign_x)+.48*absf(cos(z*.4))
     patches.append(Vector4(3.*sin(z*.4)+sign_x*spread,z,1.,.61))
  var patch_index=0
  for patch in patches:
   var kind=PALETTES[index][patch_index%PALETTES[index].size()]
   patch_index+=1
   var count=int(36.*patch.z*patch.w)+10
   for j in count:
    var unit=Vector2.RIGHT.rotated(rng.randf()*TAU)*sqrt(rng.randf())
    var p=Vector2(patch.x,patch.y)+unit*Vector2(patch.z,patch.w)
    if not clear(index,p):continue
    var pos=center+Vector3(p.x,0,p.y)
    if GardenAreaTransitions.on_path(index,pos):continue
    var model=kind if rng.randf()<(.23 if kind in BLOOMS else .47) else "tuft"
    var scale=rng.randf_range(.64,1.23)
    if index==3:
     var verge=smoothstep(.90,1.64,walk_distance(p))
     if verge<.14:model="tuft"
     scale*=lerpf(.36,1.,verge)
    if model=="stone":scale*=rng.randf_range(.65,1.55)
    pos=GardenTerrain.point(pos)-Vector3.UP*.02
    if not groups.has(model):groups[model]=[]
    groups[model].append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*scale),pos))
  for kind in groups:batch(g,index,kind,groups[kind])
