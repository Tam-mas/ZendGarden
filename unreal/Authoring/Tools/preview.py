"""Render the actual Unreal source meshes. Use a background Blender session or standalone bpy."""
import os, json, zlib, struct, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
art=ROOT/'Authoring/SourceArt'
work=ROOT/'Authoring/Work'
work.mkdir(exist_ok=True)
layout=json.loads((ROOT/'Content/Garden/layout.json').read_text())
s=bpy.data.scenes.new('In Season')
s.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
for backend in ('OPTIX','CUDA','METAL','HIP','ONEAPI'):
    try:
        prefs.compute_device_type=backend
        prefs.refresh_devices()
    except (TypeError,RuntimeError):
        continue
    cards=[d for d in prefs.devices if d.type==backend]
    if cards:
        for d in prefs.devices:d.use=d.type==backend
        s.cycles.device='GPU'
        print('Cycles',backend,[d.name for d in cards])
        break
else: print('Cycles CPU fallback')
mats={}
def material(name):
    if name in mats:return mats[name]
    m=mats[name]=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    def node(kind):return tree.nodes.new('ShaderNode'+kind)
    link=tree.links.new
    b=tree.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value={'Water':.1,'Slate':.39,'Bronze':.37}.get(name,.69)
    if name=='Glow':
        b.inputs['Emission Color'].default_value=(1,.48,.14,1)
        b.inputs['Emission Strength'].default_value=.32
    if name=='Pine':b.inputs['Base Color'].default_value=(.046,.093,.063,1)
    if (art/(name+'Color.png')).exists():
        tex=node('TexImage')
        tex.image=bpy.data.images.load(str(art/(name+'Color.png')))
        vc=node('VertexColor');vc.layer_name='Tint'
        mult=node('MixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
        link(tex.outputs[0],mult.inputs[1]);link(vc.outputs[0],mult.inputs[2])
        link(mult.outputs[0],b.inputs['Base Color'])
        if name.endswith('Leaf'):
            link(tex.outputs['Alpha'],b.inputs['Alpha'])
            diffuse=node('BsdfTranslucent')
            link(mult.outputs[0],diffuse.inputs[0])
            mix=node('MixShader');mix.inputs[0].default_value=.23
            link(b.outputs[0],mix.inputs[1]);link(diffuse.outputs[0],mix.inputs[2])
            link(mix.outputs[0],tree.nodes.get('Material Output').inputs[0])
        normal=node('TexImage')
        normal.image=bpy.data.images.load(str(art/(name+'Normal.png')))
        normal.image.colorspace_settings.name='Non-Color'
        mapping=node('NormalMap');mapping.inputs['Strength'].default_value=.5
        link(normal.outputs[0],mapping.inputs['Color']);link(mapping.outputs[0],b.inputs['Normal'])
    return m

meshes={}
for name,surf in layout['surfaces'].items():
    raw=zlib.decompress((art/(name+'.zmesh')).read_bytes()[4:])
    n,count=struct.unpack_from('<II',raw)
    v=np.frombuffer(raw,'<f4',n*11,8).reshape(-1,11)
    tri=np.frombuffer(raw,'<u4',count,n*44+8).reshape(-1,3)
    mesh=meshes[name]=bpy.data.meshes.new(name)
    mesh.from_pydata(v[:,:3].tolist(),[],tri.tolist())
    mesh.update()
    uv=mesh.uv_layers.new()
    uv.data.foreach_set('uv',(v[tri.ravel(),6:8]*[1,-1]+[0,1]).astype('f').ravel())
    c=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
    c.data.foreach_set('color',np.column_stack([v[:,8:11],np.ones(n)]).astype('f').ravel())
    mesh.materials.append(material(surf))
    if surf.endswith(('Leaf','Bark')) or surf=='Ridge':
        mesh.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype=bool))
        mesh.normals_split_custom_set_from_vertices(v[:,3:6].tolist())
for key,x,y,z,k,a in layout['instances']:
    obj=bpy.data.objects.new(key,meshes[key]);s.collection.objects.link(obj)
    obj.location=(x,y,z);obj.scale=(k,k,k);obj.rotation_euler.z=math.radians(a)
def point(obj,direction):obj.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Bench walk',bpy.data.cameras.new('Lens'))
s.collection.objects.link(cam);s.camera=cam
cam.location=(0,-5.95,1.54);cam.data.lens=23;cam.data.clip_end=950
point(cam,(0,1,-.084))
sun=bpy.data.objects.new('Spring',bpy.data.lights.new('Spring','SUN'))
sun.data.energy=5.3;sun.data.angle=.045;sun.data.color=(1,.83,.62)
s.collection.objects.link(sun);point(sun,(.7,.8,-.91))
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True
sky=s.world.node_tree.nodes.new('ShaderNodeTexSky')
sky.sky_type='HOSEK_WILKIE';sky.sun_direction=(-.72,.49,.52);sky.turbidity=3.4
bg=s.world.node_tree.nodes.get('Background')
s.world.node_tree.links.new(sky.outputs[0],bg.inputs['Color'])
bg.inputs[1].default_value=2.3
s.view_settings.exposure=.95
s.cycles.samples=int(os.getenv('SAMPLES','8'))
s.cycles.transparent_max_bounces=24
s.cycles.max_bounces=3;s.cycles.use_denoising=True
s.render.resolution_x=int(os.getenv('WIDTH','1024'))
s.render.resolution_y=round(s.render.resolution_x*9/16)
s.render.resolution_percentage=100
s.render.filepath=str(work/'Birdbath.png')
if os.getenv('BLEND'):
    bpy.data.libraries.write(str(work/'Birdbath.blend'),{s},path_remap='RELATIVE_ALL',compress=True)
bpy.ops.render.render(scene=s.name,write_still=True)
