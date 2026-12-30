"""Build a translucent cloud layer over Unreal's atmospheric sky."""
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder='/Game/InSeason'
assets=u.AssetToolsHelpers.get_asset_tools()
editor=u.EditorAssetLibrary
graph=u.MaterialEditingLibrary
task=u.AssetImportTask()
for k,v in dict(filename=str(root/'Authoring/SourceArt/CloudLight.png'),automated=True,
                destination_path=folder,replace_existing=True,save=True).items():
    task.set_editor_property(k,v)
assets.import_asset_tasks([task])
light=editor.load_asset(folder+'/CloudLight')
light.set_editor_property('srgb',False)
light.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
assert editor.save_loaded_asset(light,False)
name='M_CloudLight'
if editor.does_asset_exist(folder+'/'+name):
    mat=editor.load_asset(folder+'/'+name)
    graph.delete_all_material_expressions(mat)
else:
    mat=assets.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('two_sided',True)
mat.set_editor_property('use_translucency_vertex_fog',False)


def node(kind,x,y,**properties):
    expr=graph.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
    for k,v in properties.items():
        expr.set_editor_property(k,v)
    return expr


def custom(x,y,code,inputs,channels):
    pins=[]
    for key in inputs:
        pin=u.CustomInput()
        pin.set_editor_property('input_name',key)
        pins.append(pin)
    result=node('Custom',x,y,code=code,inputs=pins,
                output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(channels)))
    for key,source in inputs.items():
        src,pin=source if isinstance(source,tuple) else (source,'')
        assert graph.connect_material_expressions(src,pin,result,key),key
    return result


direction=node('CameraVectorWS',-1400,0)
time=node('CollectionParameter',-1400,270,collection=editor.load_asset(folder+'/GardenWind'),parameter_name='Clock')
rain=node('ScalarParameter',-840,530,parameter_name='Rain',default_value=0.)
late=node('ScalarParameter',-840,660,parameter_name='Dusk',default_value=0.)
uv=custom(-1180,-350,"""
float3 ray=-ViewDir;
float2 plane=ray.xy/(max(ray.z,0.)+.185);
return plane*.205+float2(.38,.61)+T*float2(.00034,.00016);
""",dict(ViewDir=direction,T=time),2)
sample=node('TextureSample',-780,-240,texture=light,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
assert graph.connect_material_expressions(uv,'',sample,'UVs')
color=custom(-370,-200,"""
float glow=pow(saturate(dot(-ViewDir,normalize(float3(.47,.88,.19)))),6.);
float3 noon=lerp(float3(.096,.143,.198),float3(.92,.914,.889),Light.g*Light.g);
float3 sunset=lerp(float3(.109,.117,.201),float3(.71,.34,.189),Light.b);
sunset+=glow*float3(.46,.24,.098)*(.51+Light.b);
float3 storm=lerp(float3(.105,.137,.164),float3(.37,.435,.49),Light.g);
return lerp(lerp(noon,sunset,Late),storm*(1.-Late*.55),Rain);
""",dict(ViewDir=direction,Light=sample,Late=late,Rain=rain),3)
opacity=custom(-380,230,"""
float thin=smoothstep(.36,.86,Veil);
float bank=saturate(1.08*Mass+.18*thin);
float sky=lerp(bank,.62+.37*bank,Rain);
return sky*smoothstep(.038,.26,-ViewDir.z);
""",dict(ViewDir=direction,Mass=(sample,'R'),Veil=(sample,'A'),Rain=rain),1)
assert graph.connect_material_property(color,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
assert graph.connect_material_property(opacity,'',u.MaterialProperty.MP_OPACITY)
graph.recompile_material(mat)
assert editor.save_loaded_asset(mat,False)
