extends RefCounted

# Mount points follow build_ravine.py and build_distinct_areas.py. Merge
# rods by finish so the ornament count doesn't become a draw call count.
const IRON=0
const BRASS=1
const GLASS=2
static var lantern: ArrayMesh
static var pane: StandardMaterial3D
var surfaces: Array[SurfaceTool]=[]

func _init() -> void:
 for i in 3:
  var st=SurfaceTool.new()
  st.begin(Mesh.PRIMITIVE_TRIANGLES)
  surfaces.append(st)

func rod(a:Vector3,b:Vector3,r:float,finish:int=IRON,tip:float=-1.,sides:int=8) -> void:
 var tube=CylinderMesh.new()
 tube.radial_segments=sides
 tube.rings=0
 tube.height=a.distance_to(b)
 tube.bottom_radius=r
 tube.top_radius=r if tip<0 else tip
 var pose=Transform3D(Basis(Quaternion(Vector3.UP,a.direction_to(b))),(a+b)*.5)
 surfaces[finish].append_from(tube,0,pose)

func mesh(count:int) -> ArrayMesh:
 var result=ArrayMesh.new()
 for i in count:
  surfaces[i].commit(result)
  var mat=StandardMaterial3D.new()
  mat.albedo_color=Color(["254541","bc8a48","ffdda1"][i])
  mat.metallic=[.55,.78,0.][i]
  mat.roughness=[.44,.34,.24][i]
  if i==GLASS:
   pane=mat
   mat.emission_enabled=true
   mat.emission=Color("ffbb61")
   mat.emission_energy_multiplier=0.
  result.surface_set_material(i,mat)
 return result

static func lamp_mesh() -> ArrayMesh:
 if not lantern:lantern=new().build_lamp()
 return lantern

func build_lamp() -> ArrayMesh:
 # Turned foot, flared glazed chamber, projecting copper roof and finial.
 for ring in [[0.,.07,.21,.17,IRON],[.07,.11,.16,.16,BRASS],[.11,.21,.13,.19,IRON],
              [.21,.61,.155,.20,GLASS],[.60,.64,.225,.225,BRASS],[.64,.8,.27,.055,IRON],
              [.8,.85,.065,.065,BRASS],[.85,.96,.05,0.,BRASS]]:
  rod(Vector3.UP*ring[0],Vector3.UP*ring[1],ring[2],ring[4],ring[3])
 for i in 8:
  var arm=Vector3.RIGHT.rotated(Vector3.UP,TAU*i/8.)
  rod(arm*.155+Vector3.UP*.2,arm*.2+Vector3.UP*.62,.016)
 return mesh(3)

static func mount(parent:Node3D,model:ArrayMesh,pos:Vector3,label:String) -> void:
 var part=MeshInstance3D.new()
 part.mesh=model
 part.name=label
 part.position=pos
 part.visibility_range_end=75
 parent.add_child(part,true)
 part.add_to_group("garden_ironwork")
 if model==lantern:
  var light=OmniLight3D.new()
  light.position.y=.42
  light.omni_range=5.
  light.light_color=Color("ffbf74")
  light.visible=false
  part.add_child(light)
  light.add_to_group("fixed_lanterns")

func bridges(root:Node3D) -> void:
 for z in GardenRavine.BRIDGES:
  for x in [28.42,41.58]:
   for side in [-1,1]:
    mount(root,lamp_mesh(),Vector3(x,GardenRavine.deck(x,z)+1.1,z+side*1.64),"PierLamp")

func kitchen(root:Node3D) -> void:
 # The pendant hangs from the arch crown, above the head of the player.
 rod(Vector3(0,.85,0),Vector3(0,1.26,0),.029)
 rod(Vector3(0,1.13,0),Vector3(0,1.23,0),.08,BRASS,.14)
 mount(root,mesh(2),Vector3(0,3.49,7),"ArchHook")
 mount(root,lamp_mesh(),Vector3(0,3.49,7),"ArchLamp")

func glasshouse(root:Node3D) -> void:
 # A sunburst fills each end rib. Keep the moving vent bays open.
 for end in [-5.43,5.43]:
  var hub=Vector3(0,3.6,end)
  rod(hub+Vector3.LEFT*4.4,hub+Vector3.RIGHT*4.4,.065)
  for i in range(1,12):
   var angle=PI*i/12.
   var ray=Vector3(4.4*cos(angle),2.*sin(angle),0)
   rod(hub,hub+ray,.026)
  for i in 24:
   var a=PI*i/24.
   var b=PI*(i+1)/24.
   rod(hub+Vector3(cos(a),sin(a),0)*.61,hub+Vector3(cos(b),sin(b),0)*.61,.036,BRASS)
  rod(hub+Vector3.FORWARD*.09,hub+Vector3.BACK*.09,.19,BRASS,.19,24)
  rod(hub+Vector3.UP*1.98,hub+Vector3.UP*2.55,.105,BRASS,0.)
  for side in [-1,1]:
   rod(hub+Vector3(side*4.4,-.99,0),hub+Vector3(side*3.41,0,0),.052)
 for side in [-1,1]:
  var eave=Vector3(side*4.48,3.6,0)
  rod(eave+Vector3.FORWARD*5.54,eave+Vector3.BACK*5.54,.087)
  for z in [-5.43,5.43]:
   var foot=Vector3(side*4.52,1.28,z)
   rod(foot,foot+Vector3.UP*2.32,.057)
   for y in [.15,.57,2.15]:
    rod(foot+Vector3.UP*y,foot+Vector3.UP*(y+.07),.073,BRASS)
 mount(root,mesh(2),Vector3.ZERO,"GlasshouseFanlights")
