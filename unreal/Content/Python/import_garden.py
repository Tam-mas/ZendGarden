"""Run once with the Unreal Editor Python commandlet after building ZendGardenEditor."""
import json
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
editor.make_directory(target)

def imported(path):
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
    if editor.does_asset_exist(dst):
        m=editor.load_asset(dst)
        graph.delete_all_material_expressions(m)
    else:
        m=tools.create_asset(name,target,u.Material,u.MaterialFactoryNew())
    leaf=key.endswith('Leaf')
    sways=leaf or key=='Meadow'
    m.set_editor_property('two_sided',sways or key in ['Pine','Ridge','Water'])
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if key=='Ripple' else
                          u.BlendMode.BLEND_MASKED if leaf else u.BlendMode.BLEND_OPAQUE)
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
    vc=node('VertexColor',-1280,-300)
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
        if leaf:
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
        if key=='Water':
            pan=node('Panner',-1120,520,speed_x=.009,speed_y=.005)
            connect(pan,tex,'UVs')
        bump=node('TextureSample',-700,440,texture=normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        if key=='Water':connect(pan,bump,'UVs')
        output(bump,'NORMAL')
    else:
        tex=constant({'Pine':(.036,.095,.064),'Glow':(1,.61,.21),'Ripple':(.4,.6,.69)}.get(key,(1,1,1)),-1300,0)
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
    output(rough,'ROUGHNESS')
    if key=='Ripple':
        output(node('ScalarParameter',-420,500,parameter_name='WaveOpacity',default_value=.12),'OPACITY')
    if key in ('Glow','Ripple'):
        output(mul(base,node('ScalarParameter',-670,680,parameter_name='Light',default_value=.2),-270,650),'EMISSIVE_COLOR')
    if sways:
        output(mul(base,node('Constant',-710,180,r=.37),-380,85),'SUBSURFACE_COLOR')
        # A common world-space gust reaches nearby plants together. Vertex alpha pins the base.
        xyz=node('WorldPosition',-1600,-980)
        dot=node('DotProduct',-1220,-930)
        connect(xyz,dot,'A');connect(constant((.0017,.00076,.0004),-1600,-750),dot,'B')
        wave=node('Add',-935,-980)
        connect(dot,wave,'A')
        connect(mul(node('Time',-1580,-1290),node('Constant',-1570,-1450,r=.19),-1210,-1230),wave,'B')
        gust=node('Sine',-725,-940);connect(wave,gust,'Input')
        anchored=node('Multiply',-565,-925)
        connect(gust,anchored,'A');connect(vc,anchored,'B','A')
        output(mul(anchored,constant((.87,.36,.075),-560,-680),-230,-855),'WORLD_POSITION_OFFSET')
    graph.recompile_material(m)
    if not editor.save_loaded_asset(m,False):raise RuntimeError(dst)
    return m

materials={key:surface(key) for key in sorted(set(layout['surfaces'].values()))}
for key,material in layout['surfaces'].items():
    mesh=u.ZendAssets.import_garden_mesh(key,materials[material])
    if not mesh or not editor.save_loaded_asset(mesh,False):raise RuntimeError('Mesh import failed '+key)
for key in ['day','rain','night','bath_birds']:
    clip=imported(root.parent/'assets/audio'/(key+'.wav'))
    clip.set_editor_property('looping',True)
    editor.save_loaded_asset(clip,False)
(root/'Saved/import-complete.txt').write_text(str(len(layout['surfaces'])))
u.log('Zend Garden assets ready')
