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
    sways=leaf or key=='Meadow'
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
    ground=key in ('Ground','Soil','Gravel','Forest')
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
            coverage=node('PerInstanceCustomData',-1280,1030,data_index=0,const_default_value=1.)
            interp=node('VertexInterpolator',-1040,1030);connect(coverage,interp,'Input')
            function=u.load_object(None,'/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA.DitherTemporalAA')
            if function is None: raise RuntimeError('Engine DitherTemporalAA function is unavailable')
            fade=graph.create_material_function_call(m,function,-820,1030)
            names=graph.get_material_expression_input_names(fade)
            alpha=next(n for n in names if 'alpha' in n.lower())
            connect(interp,fade,alpha)
            mask=node('Multiply',-540,1030);connect(tex,mask,'A','A');connect(fade,mask,'B')
            output(mask,'OPACITY_MASK')
        if ground:connect(uv,tex,'UVs')
        if key=='Water':
            pan=node('Panner',-1120,520,speed_x=.009,speed_y=.005)
            connect(pan,tex,'UVs')
        bump=node('TextureSample',-700,440,texture=normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        if key=='Water':connect(pan,bump,'UVs')
        if ground:connect(uv,bump,'UVs')
        output(bump,'NORMAL')
    else:
        tex=constant({'Pine':(.036,.095,.064),'Glow':(1,.61,.21),'Ripple':(.4,.6,.69)}.get(key,(1,1,1)),-1300,0)
    if key=='Ground':
        gravel=imported(art/'GravelColor.png')
        gt=node('TextureSample',-1300,1400,texture=gravel,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR);connect(uv,gt,'UVs')
        mask=custom('float2 p=World.xy; float trail=abs(p.y-(127+92*sin(p.x*.0043+.64))); float ring=min(max(abs(abs(p.x)-1200),abs(p.y)-1040),max(abs(abs(p.y)-1000),abs(p.x)-1240)); float d=min(trail,ring); float edge=4*sin(p.x*.21)*sin(p.y*.17); return 1-smoothstep(39,58,d+edge);',['World']);connect(world,mask,'World')
        blend=node('LinearInterpolate',-700,1400);connect(tex,blend,'A');connect(gt,blend,'B');connect(mask,blend,'Alpha');tex=blend
    if ground:
        macro=custom('return .78+.17*sin(World.x*.0019+sin(World.y*.0023))+.05*sin(World.x*.021)*cos(World.y*.017);',['World']);connect(world,macro,'World');tex=mul(tex,macro,-900,1700)
    tint=node('VectorParameter',-940,-450,parameter_name='Tint',default_value=u.LinearColor(1,1,1,1))
    base=mul(mul(tex,vc,-930,-80),tint,-640,-80)
    if leaf:
        # Shared ProcThreeTree geometry retains small, stable differences between specimens.
        variation=node('LinearInterpolate',-480,-380,const_a=.88,const_b=1.06)
        connect(node('PerInstanceRandom',-720,-580),variation,'Alpha')
        base=mul(base,variation,-250,-80)
    output(base,'BASE_COLOR')
    rough=node('ScalarParameter',-400,260,parameter_name='Roughness',
        default_value={'Water':.11,'Slate':.38,'Bronze':.31,'Granite':.61}.get(key,.72))
    if key in ('Slate','Granite','Oak','Bronze','Soil') or key.endswith('Bark'):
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
        # Shared passing fronts, long still intervals, anchored roots.
        clock=node('CollectionParameter',-2200,-1000,collection=wind,parameter_name='Clock')
        enabled=node('CollectionParameter',-2200,-1200,collection=wind,parameter_name='Enabled')
        bend=custom('float c=fmod(max(0,Clock-World.x*.0014-World.y*.0006),29); float e=sin(saturate((c-7)/8)*3.14159265); e=e*e; float w=e*(.65+.35*sin(Clock*2.7+World.x*.003+World.y*.002)); return float3(3.2,1.3,.1)*w*Pin*Enabled;',['World','Clock','Enabled','Pin'],'CMOT_FLOAT3')
        connect(world,bend,'World');connect(clock,bend,'Clock');connect(enabled,bend,'Enabled');connect(vc,bend,'Pin','A');output(bend,'WORLD_POSITION_OFFSET')
    graph.recompile_material(m)
    if not editor.save_loaded_asset(m,False):raise RuntimeError(dst)
    return m

materials={key:surface(key) for key in sorted(set(layout['surfaces'].values()))}
for key,material in layout['surfaces'].items():
    if cached('SM_'+key,fingerprint([art/(key+'.zmesh'),root/'Source/ZendGarden/ZendAssets.cpp'],material)):continue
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
