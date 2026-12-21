class_name GardenGroundFinish
extends RefCounted

static func detail(mat:ShaderMaterial) -> void:
 mat.set_shader_parameter("path_distance",preload("res://assets/textures/garden-path/path-distance.png"))
 mat.set_shader_parameter("terrain_grain",preload("res://assets/textures/garden-path/terrain-grain.png"))

static func material(soil: bool) -> ShaderMaterial:
 var mat=ShaderMaterial.new()
 mat.shader=load("res://shaders/ground_detail.gdshader")
 mat.set_shader_parameter("is_lawn",not soil)
 detail(mat)
 var texture_name="Garden_loam" if soil else "Meadow_earth"
 mat.set_shader_parameter("earth",load("res://assets/textures/"+texture_name+".webp"))
 mat.set_shader_parameter("relief",load("res://assets/textures/"+texture_name+"_normal.webp"))
 return mat

static func path(g, center: Vector3, width: float = 1.0) -> MeshInstance3D:
 if GardenConnectedLand.contains(center):return null
 var key="%d:%d" % [center.x,center.z]
 if g.raked_nodes.has(key) and is_instance_valid(g.raked_nodes[key]): g.raked_nodes[key].queue_free()
 var st=SurfaceTool.new()
 st.begin(Mesh.PRIMITIVE_TRIANGLES)
 for x in range(10):
  for z in range(10):
   var a=center+Vector3(-.5+x*.1,0,-.5+z*.1)*width
   for v in [a,a+Vector3(.1*width,0,0),a+Vector3(.1*width,0,.1*width),a,a+Vector3(.1*width,0,.1*width),a+Vector3(0,0,.1*width)]:
    st.set_uv(Vector2(v.x,v.z))
    st.add_vertex(GardenTerrain.point(v)+Vector3(0,.018,0))
 st.generate_normals()
 st.generate_tangents()
 var patch=MeshInstance3D.new()
 patch.name="RakedGround"
 patch.mesh=st.commit()
 patch.material_override=material(true)
 g.world_root.add_child(patch)
 g.raked_nodes[key]=patch
 # Shallow dark furrows make the rake direction visible, even on existing paths.
 for row in range(int(width/.14)):
  var x=center.x-width*.5+.07+row*.14
  for segment in range(5):
   var a=GardenTerrain.point(Vector3(x,0,center.z-width*.46+segment*width*.184))+Vector3(0,.027,0)
   var b=GardenTerrain.point(Vector3(x,0,center.z-width*.46+(segment+1)*width*.184))+Vector3(0,.027,0)
   GardenArt.branch(patch,a,b,.008,Color("6c5137"))
 # Clear procedural blades from the newly raked earth, including on save reload.
 for lawn in g.get_tree().get_nodes_in_group("meadow_grass"):
  var mm=lawn.multimesh
  for i in range(mm.instance_count):
   var t=mm.get_instance_transform(i)
   if absf(t.origin.x-center.x)<width*.5+.01 and absf(t.origin.z-center.z)<width*.5+.01:
    t.basis=Basis.IDENTITY.scaled(Vector3.ZERO)
    mm.set_instance_transform(i,t)
 return patch
