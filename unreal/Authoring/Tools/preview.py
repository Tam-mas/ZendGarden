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
scenery=json.loads((ROOT/'Content/Garden/scenery.json').read_text())
layout['surfaces'].update(scenery['surfaces']);layout['surfaces']['Earth']='Ground'
layout['instances']=[r for r in layout['instances'] if r[0] not in scenery['replace']]+scenery['instances']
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
else:
    if os.getenv('REQUIRE_GPU')=='1':
        raise RuntimeError('No supported Cycles GPU found. Check Blender build and graphics driver.')
    print('Cycles CPU fallback')
dusk=os.getenv('DUSK')=='1'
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
    if name=='Plumage':
        vc=node('VertexColor');vc.layer_name='Tint'
        link(vc.outputs[0],b.inputs['Base Color'])
    if name=='Glow':
        b.inputs['Emission Color'].default_value=(1,.48,.14,1)
        b.inputs['Emission Strength'].default_value=4 if dusk else .12
    if name=='Pine':b.inputs['Base Color'].default_value=(.046,.093,.063,1)
    if (art/(name+'Color.png')).exists():
        tex=node('TexImage')
        tex.image=bpy.data.images.load(str(art/(name+'Color.png')))
        if name in ('Ground','Soil','Gravel','Forest'):
            position=node('NewGeometry');scale=node('VectorMath');scale.operation='SCALE';scale.inputs[3].default_value=.8
            link(position.outputs['Position'],scale.inputs[0]);link(scale.outputs['Vector'],tex.inputs['Vector'])
        vc=node('VertexColor');vc.layer_name='Tint'
        mult=node('MixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
        link(tex.outputs[0],mult.inputs[1]);link(vc.outputs[0],mult.inputs[2])
        if dusk and name in ('MapleLeaf','WillowLeaf','CherryLeaf','Meadow'):
            tone=node('MixRGB');tone.blend_type='MULTIPLY';tone.inputs[0].default_value=1
            tone.inputs[2].default_value=(2.9,.63,.24,1) if name!='Meadow' else (1.2,.75,.53,1)
            link(mult.outputs[0],tone.inputs[1]);mult=tone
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
        if name in ('Ground','Soil','Gravel','Forest'):link(scale.outputs['Vector'],normal.inputs['Vector'])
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
    if dusk and key=='Glow':
        bulb=bpy.data.objects.new('Evening',bpy.data.lights.new('Lantern','POINT'))
        bulb.data.energy=42;bulb.data.color=(1,.42,.14);bulb.data.shadow_soft_size=.19
        bulb.data.use_shadow=False
        bulb.location=(x,y,z+.75);s.collection.objects.link(bulb)
if not dusk:
    wren=bpy.data.objects.new('Wren',meshes['Wren']);s.collection.objects.link(wren)
    wren.location=(-.50,-1.272,.994);wren.rotation_euler.z=2.38;wren.scale=(1.25,)*3
def point(obj,direction):obj.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Bench walk',bpy.data.cameras.new('Lens'))
s.collection.objects.link(cam);s.camera=cam
cam.location=(-.26,-5.1,1.44);cam.data.lens=22;cam.data.clip_end=950
point(cam,(.066,1,-.101))
sun=bpy.data.objects.new('Spring',bpy.data.lights.new('Spring','SUN'))
sun.data.energy=.42 if dusk else 4.2;sun.data.angle=.099;sun.data.color=(1,.83,.62)
s.collection.objects.link(sun);point(sun,(-.76,.68,-.92))
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True
sky=s.world.node_tree.nodes.new('ShaderNodeTexSky')
if bpy.app.version < (5,0,0):
    sky.sky_type='HOSEK_WILKIE'
    sky.sun_direction=(.72,-.49,.52)
    sky.turbidity=3.4
else:
    sky.sun_disc=False
    sky.sun_elevation=.58
bg=s.world.node_tree.nodes.get('Background')
s.world.node_tree.links.new(sky.outputs[0],bg.inputs['Color'])
bg.inputs[1].default_value=1.2
if dusk:
    s.world.node_tree.links.remove(bg.inputs[0].links[0])
    bg.inputs[0].default_value=(.11,.19,.35,1)
    bg.inputs[1].default_value=.85
# Distance haze uses camera depth, leaving the planting bed crisp.
s.view_layers[0].use_pass_z=True
if bpy.app.version >= (5,0,0):
    comp=bpy.data.node_groups.new('Lake air','CompositorNodeTree')
    s.compositing_node_group=comp
    comp.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    output=comp.nodes.new('NodeGroupOutput')
else:
    s.use_nodes=True
    comp=s.node_tree
    output=comp.nodes.get('Composite')
nodes=comp.nodes
layers=nodes.get('Render Layers') or nodes.new('CompositorNodeRLayers')
layers.scene=s
if bpy.app.version >= (5,0,0):
    # Blender 5 uses the shared shader math and mix nodes in compositor trees.
    mix=nodes.new('ShaderNodeMix');mix.data_type='RGBA'
    depth=nodes.new('ShaderNodeMapRange');depth.clamp=True
    factor, foreground, haze, result = mix.inputs[0], mix.inputs[6], mix.inputs[7], mix.outputs[2]
else:
    mix=nodes.new('CompositorNodeMixRGB')
    depth=nodes.new('CompositorNodeMapRange');depth.use_clamp=True
    factor, foreground, haze, result = mix.inputs[0], mix.inputs[1], mix.inputs[2], mix.outputs[0]
depth.inputs[1].default_value=9
depth.inputs[2].default_value=163
depth.inputs[3].default_value=0
depth.inputs[4].default_value=.59
haze.default_value=(.11,.21,.36,1) if dusk else (.55,.68,.76,1)
link=comp.links.new
link(layers.outputs['Depth'],depth.inputs[0])
link(depth.outputs[0],factor)
link(layers.outputs[0],foreground)
link(result,output.inputs[0])
s.view_settings.exposure=-.35
s.cycles.samples=int(os.getenv('SAMPLES','64'))
s.cycles.sample_clamp_indirect=3
s.cycles.adaptive_threshold=.02
s.cycles.transparent_max_bounces=24
import _cycles
s.cycles.max_bounces=3
s.cycles.use_denoising=getattr(_cycles, 'with_openimagedenoise', False)
s.render.resolution_x=int(os.getenv('WIDTH','1024'))
s.render.resolution_y=round(s.render.resolution_x*9/16)
s.render.resolution_percentage=100
s.render.filepath=str(Path(os.environ.get('GARDEN_RENDER_DIR',work))/'Birdbath.png')
if os.getenv('BLEND'):
    bpy.data.libraries.write(str(work/'Birdbath.blend'),{s},path_remap='RELATIVE_ALL',compress=True)
bpy.ops.render.render(scene=s.name,write_still=True)
