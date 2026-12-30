"""Compile the moving water and import the five aligned meshes of Willow Water."""
from pathlib import Path
import json
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
target = '/Game/InSeason'
editor = u.EditorAssetLibrary
graph = u.MaterialEditingLibrary
name = 'M_PondWater'
if editor.does_asset_exist(target+'/'+name):
    water = editor.load_asset(target+'/'+name)
    graph.delete_all_material_expressions(water)
else:
    water = u.AssetToolsHelpers.get_asset_tools().create_asset(name,target,u.Material,u.MaterialFactoryNew())

water.set_editor_property('blend_mode', u.BlendMode.BLEND_TRANSLUCENT)
lighting = u.TranslucencyLightingMode
mode = next(k for k in dir(lighting) if k.replace('_','').lower()=='tlmsurfaceperpixellighting')
water.set_editor_property('translucency_lighting_mode', getattr(lighting,mode))
water.set_editor_property('screen_space_reflections', True)
water.set_editor_property('tangent_space_normal', False)
graph.set_base_material_usage(water,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES,True)


def node(kind,x,y,**kwargs):
    n=graph.create_material_expression(water,getattr(u,'MaterialExpression'+kind),x,y)
    for key,value in kwargs.items():
        n.set_editor_property(key,value)
    return n


def output(source,prop):
    assert graph.connect_material_property(source,'',getattr(u.MaterialProperty,'MP_'+prop)),prop


def custom(y,code,inputs,scalar=False):
    pins=[]
    for key in inputs:
        pin=u.CustomInput()
        pin.set_editor_property('input_name',key)
        pins.append(pin)
    kind=u.CustomMaterialOutputType
    n=node('Custom',-380,y,code=code,inputs=pins,output_type=kind.CMOT_FLOAT1 if scalar else kind.CMOT_FLOAT3)
    for key,source in inputs.items():
        assert graph.connect_material_expressions(source,'',n,key),key
    return n


mask=node('VertexColor',-1120,0)
pos=node('WorldPosition',-1120,300)
clock=node('Time',-1120,550)
view=node('CameraVectorWS',-1120,-220)
# World-space normals keep wave size and direction independent of object rotation.
waves=custom(180,'''
float2 p = P.xy;
float a = dot(p,float2(.24,.16))+1.1*T+.57*sin(p.y*.12-T*.33);
float b = dot(p,float2(-.11,.39))-.81*T+.44*sin(p.x*.07+T*.57);
float c = dot(p,float2(.42,.33))+.83*T+sin(a*.39);
float2 slope = float2(.023,.017)*cos(a)+float2(-.011,.033)*cos(b)+float2(.012,.009)*cos(c);
slope += .009*float2(sin(p.x*.9+b),cos(p.y*1.07+a));
return normalize(float3(slope*(.76-.49*Bed.r),1));
''',dict(P=pos,T=clock,Bed=mask))
output(waves,'NORMAL')
output(custom(-90,'return lerp(float3(.009,.05,.046),float3(.034,.103,.068),Bed.r);',dict(Bed=mask)),'BASE_COLOR')
output(custom(-320,'''
float f=pow(1-saturate(dot(V,W)),4);
return saturate(.155+.23*Bed.g+.64*f);
''',dict(V=view,W=waves,Bed=mask),True),'OPACITY')
output(node('Constant',-350,510,r=.06),'ROUGHNESS')
output(node('Constant',-350,650,r=.31),'SPECULAR')
graph.recompile_material(water)
assert editor.save_loaded_asset(water,False)
for key,material in json.loads((root/'Content/Garden/pond.json').read_text()).items():
    surface=editor.load_asset(target+'/M_'+material)
    assert surface,material
    mesh=u.ZendAssets.import_garden_mesh(key,surface)
    assert mesh and editor.save_loaded_asset(mesh,False),key
u.log('Willow Water pond imported')
