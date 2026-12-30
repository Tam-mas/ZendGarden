"""Build a spatial outlier filter for Unreal's starter camera, before the Slate overlay."""
import unreal as u

target = '/Game/InSeason'
key = 'M_GardenVisibility'
editor = u.EditorAssetLibrary
editor.make_directory(target)
graph = u.MaterialEditingLibrary
if editor.does_asset_exist(target+'/'+key):
    material = editor.load_asset(target+'/'+key)
    graph.delete_all_material_expressions(material)
else:
    material = u.AssetToolsHelpers.get_asset_tools().create_asset(key,target,u.Material,u.MaterialFactoryNew())

def pick(enum,name):
    return getattr(enum,next(k for k in dir(enum) if k.replace('_','').lower()==name.lower()))

material.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
material.set_editor_property('blendable_location',pick(u.BlendableLocation,'BLSceneColorAfterTonemapping'))
scene = graph.create_material_expression(material,u.MaterialExpressionSceneTexture,-600,0)
scene.set_editor_property('scene_texture_id',pick(u.SceneTextureId,'PPIPostProcessInput0'))
node = graph.create_material_expression(material,u.MaterialExpressionCustom,-240,0)
name = u.CustomInput()
name.set_editor_property('input_name','SampleColor')
node.set_editor_property('inputs',[name])
node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
node.set_editor_property('description','Suppress isolated dark samples without frame history')
node.set_editor_property('code','''
float2 uv=GetDefaultSceneTextureUV(Parameters,14);
float2 pixel=GetSceneTextureBufferSize(14).zw;
const float3 luma=float3(.2126,.7152,.0722);
float3 center=SampleColor.rgb;
float c=dot(center,luma);
float lo=10, hi=0;
float3 nearest=center;
// A real edge normally continues into another pixel. A single low sample
// encircled by lighter pixels is a candidate for replacement.
const float2 offsets[8]={float2(1,0),float2(-1,0),float2(0,1),float2(0,-1),
 float2(1,1),float2(-1,-1),float2(1,-1),float2(-1,1)};
[unroll] for(int i=0;i<8;i++){
    float2 q=ClampSceneTextureUV(uv+pixel*offsets[i],14);
    float3 n=SceneTextureLookup(q,14,false).rgb;
    float y=dot(n,luma);
    if(y<lo){ nearest=n;lo=y; }
    hi=max(hi,y);
}
float speck=smoothstep(.012,.062,lo-c);
float clean=1-.45*smoothstep(.20,.55,hi-lo);
return lerp(center,nearest,speck*clean*.93);
''')
assert graph.connect_material_expressions(scene,'Color',node,'SampleColor')
assert graph.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
graph.recompile_material(material)
assert editor.save_loaded_asset(material,False)
u.log('Garden visibility pass saved')
