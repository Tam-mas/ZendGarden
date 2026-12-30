"""Run once with the Unreal Editor Python commandlet after building ZendGardenEditor."""
import json,hashlib,os
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'Authoring/SourceArt'
target='/Game/InSeason'
editor=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
graph=u.MaterialEditingLibrary
layout=json.loads((root/'Content/Garden/layout.json').read_text())
layout['surfaces'].update(json.loads((root/'Content/Garden/starter_lawn.json').read_text())['surfaces'])
layout['surfaces'].update(json.loads((root/'Content/Garden/scenery.json').read_text())['surfaces'])
layout['surfaces'].update(json.loads((root/'Content/Garden/home_kit.json').read_text())['surfaces'])
rigid=tuple(row['key'] for row in json.loads((root/'Content/Garden/interface.json').read_text())['plants'] if row['category'] in ('Mushrooms','Cacti & succulents'))
layout['surfaces']['Earth']='Ground'
editor.make_directory(target)
wind=editor.load_asset(target+'/GardenWind') if editor.does_asset_exist(target+'/GardenWind') else tools.create_asset('GardenWind',target,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
params=[]
for name,value in [('Clock',0.),('Enabled',1.)]:
    p=u.CollectionScalarParameter();p.set_editor_property('parameter_name',name);p.set_editor_property('default_value',value);params.append(p)
if [str(p.get_editor_property('parameter_name')) for p in wind.get_editor_property('scalar_parameters')]!=['Clock','Enabled']:
    wind.set_editor_property('scalar_parameters',params)
editor.save_loaded_asset(wind,False)

# Cache each generated asset independently; a tree edit need not rebuild all 135 plant stages.
cache_path=root/'Saved/asset-import-cache.json'
try: previous=json.loads(cache_path.read_text())
except (OSError,ValueError):previous={}
if os.getenv('ZEND_FORCE_IMPORT')=='1':previous={}
written={};stats={'materials':0,'meshes':0,'textures_audio':0}
script_digest=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
def fingerprint(paths,extra=''):
    h=hashlib.sha256(extra.encode())
    for path in paths:
        h.update(str(path.relative_to(root) if path.is_relative_to(root) else path.name).encode())
        if path.exists():h.update(path.read_bytes())
    return h.hexdigest()
def cached(name,digest):
    written[name]=digest
    return previous.get(name)==digest and editor.does_asset_exist(target+'/'+name)

def imported(path):
    signature=fingerprint([path],script_digest)
    if cached(path.stem,signature):return editor.load_asset(target+'/'+path.stem)
    stats['textures_audio']+=1
    task=u.AssetImportTask()
    for key,value in dict(filename=str(path),automated=True,replace_existing=True,
                          destination_path=target,save=True).items():
        task.set_editor_property(key,value)
    tools.import_asset_tasks([task])
    obj=editor.load_asset(target+'/'+path.stem)
    if not obj:raise RuntimeError('No asset for '+str(path))
    return obj

def surface(key):
    name='M_'+key
    dst=target+'/'+name
    inputs=[art/(key+suffix+'.png') for suffix in ['Color','Normal','ORM']]
    if key=='Ground':inputs += [art/('Gravel'+suffix+'.png') for suffix in ['Color','Normal','ORM']]
    if cached(name,fingerprint(inputs,script_digest)):
        return editor.load_asset(dst)
    stats['materials']+=1
    if editor.does_asset_exist(dst):
        m=editor.load_asset(dst)
        graph.delete_all_material_expressions(m)
    else:
        m=tools.create_asset(name,target,u.Material,u.MaterialFactoryNew())
    leaf=key.endswith('Leaf')
    masked=leaf or key.endswith('Stem')
    sways=leaf or key in ('Meadow','Turf')
    m.set_editor_property('two_sided',sways or key in ['Pine','Ridge','Water'])
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if key=='Ripple' else
                          u.BlendMode.BLEND_MASKED if masked else u.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE if sways else u.MaterialShadingModel.MSM_DEFAULT_LIT)
    graph.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    def node(kind,x,y,**props):
        expr=graph.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y)
        for k,v in props.items():expr.set_editor_property(k,v)
        return expr
    def connect(src,dst,slot,out=''):
        if graph.connect_material_expressions(src,out,dst,slot):
            return
        if slot in ('Input','UVs') and graph.connect_material_expressions(src,out,dst,''):
            return
        raise RuntimeError(key+' input '+slot)
    def output(src,slot,out=''):
        if not graph.connect_material_property(src,out,getattr(u.MaterialProperty,'MP_'+slot)):
            raise RuntimeError(key+' output '+slot)
    def mul(a,b,x,y):
        expr=node('Multiply',x,y)
        connect(a,expr,'A');connect(b,expr,'B')
        return expr
    def constant(rgb,x,y):return node('Constant3Vector',x,y,constant=u.LinearColor(*rgb,1))
    def custom(code,names,kind='CMOT_FLOAT1'):
        inputs=[]
        for name in names:
            item=u.CustomInput();item.set_editor_property('input_name',name);inputs.append(item)
        return node('Custom',-1800,300,code=code,inputs=inputs,output_type=getattr(u.CustomMaterialOutputType,kind))
    vc=node('VertexColor',-1280,-300)
    world=node('WorldPosition',-2200,-600)
    ground=key in ('Ground','Soil','Loam','Gravel','Forest')
    if ground:
        uv=custom('return World.xy * 0.008;', ['World'],'CMOT_FLOAT2');connect(world,uv,'World')
    if (art/(key+'Color.png')).exists():
        color=imported(art/(key+'Color.png'))
        color.set_editor_property('srgb',True)
        editor.save_loaded_asset(color,False)
        normal=imported(art/(key+'Normal.png'))
        normal.set_editor_property('srgb',False)
        normal.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
        normal.set_editor_property('flip_green_channel',True)
        editor.save_loaded_asset(normal,False)
        tex=node('TextureSample',-1300,0,texture=color,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        if masked:
            # Real cutouts only. Growth now changes geometry at the root.
            output(tex,'OPACITY_MASK','A')
        if key=='HomeKit':
            # Each part retains the repeating UVs and texture pair of its Godot material.
            uv=custom('return (round(Tile.rg*7)*256+2+frac(UV)*252)/2048;', ['Tile','UV'],'CMOT_FLOAT2')
            connect(vc,uv,'Tile');connect(node('TextureCoordinate',-2200,900),uv,'UV')
        if ground or key=='HomeKit':connect(uv,tex,'UVs')
        if key=='Water':
            pan=node('Panner',-1120,520,speed_x=.009,speed_y=.005)
            connect(pan,tex,'UVs')
        bump=node('TextureSample',-700,440,texture=normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        if key=='Water':connect(pan,bump,'UVs')
        if ground or key=='HomeKit':connect(uv,bump,'UVs')
        output(bump,'NORMAL')
    else:
        tex=constant({'Pine':(.036,.095,.064),'Glow':(1,.61,.21),'Ripple':(.4,.6,.69)}.get(key,(1,1,1)),-1300,0)
    if key=='Ground':
        gravel=imported(art/'GravelColor.png')
        gt=node('TextureSample',-1300,1400,texture=gravel,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR);connect(uv,gt,'UVs')
        home=node('ScalarParameter',-1980,1120,parameter_name='HomeGarden',default_value=0.)
        mask=custom('float2 p=World.xy; float trail=abs(p.y-(127+92*sin(p.x*.0043+.64))); float ring=min(max(abs(abs(p.x)-1200),abs(p.y)-1040),max(abs(abs(p.y)-1000),abs(p.x)-1240)); float2 q=abs(p); float lanes=min(min(abs(q.y-1800),abs(q.y-2540)),min(abs(q.y-3240),abs(q.y-3940))); float across=min(abs(q.x-2120),abs(q.x-4550)); float side=max(min(abs(q.x-2950),abs(q.x-3750)),q.y-1800); float d=min(min(trail,ring),min(side,min(max(lanes,q.x-4550),max(across,q.y-3940)))); d=min(d,min(max(abs(q.y-5245),q.x-5000),max(abs(q.x-2115),abs(q.y-4592)-653))); if(Home>.5) d=min(trail,ring); float edge=4*sin(p.x*.21)*sin(p.y*.17); return 1-smoothstep(39,58,d+edge);',['World','Home']);connect(world,mask,'World');connect(home,mask,'Home')
        blend=node('LinearInterpolate',-700,1400);connect(tex,blend,'A');connect(gt,blend,'B');connect(mask,blend,'Alpha');tex=blend
    if key in ('Slate','Cedar'):
        variation=node('LinearInterpolate',-720,1750)
        connect(constant((.55,.66,.74) if key=='Slate' else (.66,.59,.53),-900,1750),variation,'A')
        connect(constant((1.26,1.10,.85) if key=='Slate' else (1.17,1.04,.94),-900,1850),variation,'B')
        connect(node('PerInstanceRandom',-950,1970),variation,'Alpha')
        tex=mul(tex,variation,-580,1750)
    if ground:
        macro=custom('return .78+.17*sin(World.x*.0019+sin(World.y*.0023))+.05*sin(World.x*.021)*cos(World.y*.017);',['World']);connect(world,macro,'World');tex=mul(tex,macro,-900,1700)
    tint=node('VectorParameter',-940,-450,parameter_name='Tint',default_value=u.LinearColor(1,1,1,1))
    base=mul(tex if key=='HomeKit' else mul(tex,vc,-930,-80),tint,-640,-80)
    if leaf:
        # Shared ProcThreeTree geometry retains small, stable differences between specimens.
        variation=node('LinearInterpolate',-480,-380,const_a=.88,const_b=1.06)
        connect(node('PerInstanceRandom',-720,-580),variation,'Alpha')
        base=mul(base,variation,-250,-80)
    output(base,'BASE_COLOR')
    rough=node('ScalarParameter',-400,260,parameter_name='Roughness',
        default_value={'Water':.11,'Slate':.38,'Bronze':.31,'Granite':.61}.get(key,.72))
    if key in ('Slate','Granite','Oak','Cedar','Bronze','Soil','Loam') or key.endswith('Bark'):
        grain=node('Desaturation',-1020,760)
        connect(tex,grain,'Input')
        variation=node('LinearInterpolate',-760,760,const_a=.72,const_b=1.22)
        connect(grain,variation,'Alpha')
        rough=mul(rough,variation,-220,300)
    if ground:
        orm=imported(art/(key+'ORM.png'));orm.set_editor_property('srgb',False);editor.save_loaded_asset(orm,False)
        packed=node('TextureSample',-1300,1950,texture=orm,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);connect(uv,packed,'UVs')
        output(packed,'AMBIENT_OCCLUSION','R')
        channel=node('ComponentMask',-900,1950,r=False,g=True,b=False,a=False);connect(packed,channel,'Input');rough=mul(rough,channel,-600,1950)
    output(rough,'ROUGHNESS')
    if key=='Ripple':
        output(node('ScalarParameter',-420,500,parameter_name='WaveOpacity',default_value=.12),'OPACITY')
    if key in ('Glow','Ripple'):
        output(mul(base,node('ScalarParameter',-670,680,parameter_name='Light',default_value=.2),-270,650),'EMISSIVE_COLOR')
    if sways:
        output(mul(base,node('Constant',-710,180,r=.37),-380,85),'SUBSURFACE_COLOR')
    if sways or key.endswith('Stem'):
        # A travelling front, two surges and a damped recoil. Stems and foliage
        # share the same position field. Fruit and stiff succulents stay put.
        amplitude=12.0
        if key in ('Meadow','Turf'):amplitude=15.0
        if key.startswith(('Distant','Cherry','Maple','Willow')):amplitude=5.0
        if key.startswith(rigid) or key.startswith(('Pumpkin','BarrelCactus','Aloe','PricklyPear','Jade','Carrot','Lettuce')):amplitude=0.0
        clock=node('CollectionParameter',-2200,-1000,collection=wind,parameter_name='Clock')
        enabled=node('CollectionParameter',-2200,-1200,collection=wind,parameter_name='Enabled')
        bend=custom('''
float t=fmod(max(0,Clock-dot(World.xy,float2(.0014,.0006))),29);
float rise=smoothstep(7,8.65,t);
float fall=1-smoothstep(11.1,14.4,t);
float surge=.62+.32*cos((t-9)*3.06)+.06*sin(t*8+dot(World.xy,float2(.02,-.01)));
float recoil=.19*smoothstep(12,13,t)*(1-smoothstep(13,15,t));
float lean=(rise*fall*surge-recoil)*Enabled;
float bend=lean*Pin;
float side=.35+.16*sin(t*2+World.x*.003);
return Strength*float3(bend,side*bend,-.18*bend*lean);
''',['World','Clock','Enabled','Pin','Strength'],'CMOT_FLOAT3')
        connect(node('Constant',-2200,-1400,r=amplitude),bend,'Strength')
        connect(world,bend,'World');connect(clock,bend,'Clock');connect(enabled,bend,'Enabled');connect(vc,bend,'Pin','A');output(bend,'WORLD_POSITION_OFFSET')
    graph.recompile_material(m)
    if not editor.save_loaded_asset(m,False):raise RuntimeError(dst)
    return m

materials={key:surface(key) for key in sorted(set(layout['surfaces'].values())|{'Gravel'})}
for key,material in layout['surfaces'].items():
    if cached('SM_'+key,fingerprint([art/(key+'.zmesh'),root/'Authoring/Shoots'/(key+'.shoot'),root/'Source/ZendGarden/ZendAssets.cpp']+([root/'Source/ZendGarden/Shoots.h'] if (root/'Authoring/Shoots'/(key+'.shoot')).exists() else []),material)):continue
    stats['meshes']+=1
    mesh=u.ZendAssets.import_garden_mesh(key,materials[material])
    if not mesh or not editor.save_loaded_asset(mesh,False):raise RuntimeError('Mesh import failed '+key)
for key in json.loads((root/'Content/Garden/interface.json').read_text())['textures']:
    image=imported(root/'Authoring/Interface'/(key+'.png'));image.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI);image.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON);editor.save_loaded_asset(image,False)
for key in ['day','rain','night','bath_birds']:
    clip=imported(root.parent/'assets/audio'/(key+'.wav'))
    clip.set_editor_property('looping',True)
    editor.save_loaded_asset(clip,False)
temporary=cache_path.with_suffix('.tmp');temporary.write_text(json.dumps(written,sort_keys=True)+'\n');temporary.replace(cache_path)
u.log('Zend import rebuilt '+json.dumps(stats,sort_keys=True))
(root/'Saved/import-complete.txt').write_text(str(len(layout['surfaces'])))
u.log('Zend Garden assets ready')
