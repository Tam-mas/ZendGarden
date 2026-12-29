"""Render the four new low ferns as transparent cards in an isolated Blender process."""
import bpy,struct,zlib,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2];art=root/'Authoring/SourceArt';out=root/'Authoring/Interface'
scene=bpy.context.scene
for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
assert any(d.use for d in prefs.devices);scene.cycles.device='GPU'
scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
for pos,power,size in [((2,-4,4),350,3),((-3,1,3),180,3)]:
 data=bpy.data.lights.new('Softbox','AREA');data.energy=power;data.shape='DISK';data.size=size;obj=bpy.data.objects.new('Softbox',data);scene.collection.objects.link(obj);obj.location=pos;obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Portrait',bpy.data.cameras.new('Portrait'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO'
for key in ['Fern','BostonFern','OstrichFern','AutumnFern']:
 raw=zlib.decompress((art/(key+'Leaf.zmesh')).read_bytes()[4:]);n,count=struct.unpack_from('<II',raw);v=list(struct.iter_unpack('<11f',raw[8:8+44*n]));ix=list(struct.iter_unpack('<III',raw[8+44*n:]));mesh=bpy.data.meshes.new(key);mesh.from_pydata([p[:3] for p in v],[],ix);mesh.update();uv=mesh.uv_layers.new()
 for face in mesh.polygons:
  face.use_smooth=True
  for loop in face.loop_indices:uv.data[loop].uv=(v[mesh.loops[loop].vertex_index][6],1-v[mesh.loops[loop].vertex_index][7])
 colors=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 for i,p in enumerate(v):colors.data[i].color=(*p[8:11],1)
 obj=bpy.data.objects.new(key,mesh);scene.collection.objects.link(obj)
 mat=bpy.data.materials.new(key);mat.use_nodes=True;nodes=mat.node_tree.nodes;bsdf=nodes.get('Principled BSDF');tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(art/(key+'LeafColor.png')));vc=nodes.new('ShaderNodeVertexColor');vc.layer_name='Tint';mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mat.node_tree.links.new(tex.outputs['Color'],mix.inputs[1]);mat.node_tree.links.new(vc.outputs['Color'],mix.inputs[2]);mat.node_tree.links.new(mix.outputs['Color'],bsdf.inputs['Base Color']);mat.node_tree.links.new(tex.outputs['Alpha'],bsdf.inputs['Alpha']);bsdf.inputs['Roughness'].default_value=.72;mesh.materials.append(mat)
 lo=Vector(tuple(min(p[i] for p in v) for i in range(3)));hi=Vector(tuple(max(p[i] for p in v) for i in range(3)));center=(lo+hi)/2;cam.location=center+Vector((1.5,-3,1.5));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=max(hi.x-lo.x,hi.y-lo.y,hi.z-lo.z)*1.22
 scene.render.filepath=str(out/('UI_'+key+'.png'));bpy.ops.render.render(write_still=True);bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
