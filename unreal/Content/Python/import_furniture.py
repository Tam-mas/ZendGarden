"""Workshop assets. Run after the garden and pond materials are available."""
import json
from pathlib import Path
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
editor = u.EditorAssetLibrary
graph = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
target = '/Game/InSeason'
catalogue = json.loads((root/'Content/Garden/furniture.json').read_text())
catalogue['surfaces'].update(json.loads((root/'Content/Garden/hand_tools.json').read_text()))


def finish(name,glass):
    dst = target+'/'+name
    mat = (editor.load_asset(dst) if editor.does_asset_exist(dst) else
           tools.create_asset(name,target,u.Material,u.MaterialFactoryNew()))
    graph.delete_all_material_expressions(mat)
    graph.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES,True)

    def output(prop,node,**values):
        expr = graph.create_material_expression(mat,getattr(u,'MaterialExpression'+node),-375,ord(prop[0])*50-3600)
        for k,v in values.items():
            expr.set_editor_property(k,v)
        assert graph.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+prop))

    if glass:
        mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        enum = u.TranslucencyLightingMode
        mode = next(k for k in dir(enum) if k.replace('_','').lower()=='tlmsurfaceperpixellighting')
        mat.set_editor_property('translucency_lighting_mode',getattr(enum,mode))
        mat.set_editor_property('screen_space_reflections',True)
        output('BASE_COLOR','Constant3Vector',constant=u.LinearColor(.063,.174,.151,1))
        output('OPACITY','Constant',r=.21)
        output('ROUGHNESS','Constant',r=.093)
    else:
        output('BASE_COLOR','VertexColor')
        output('METALLIC','Constant',r=.67)
        # Fine flecks break up the specular lobe on powder coat and brass.
        pos = graph.create_material_expression(mat,u.MaterialExpressionWorldPosition,-1020,650)
        rough = graph.create_material_expression(mat,u.MaterialExpressionCustom,-420,650)
        pin = u.CustomInput()
        pin.set_editor_property('input_name','P')
        rough.set_editor_property('inputs',[pin])
        rough.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
        rough.set_editor_property('code',"""
float3 q = P*.94;
float grit = sin(q.x*11+q.z*7)*sin(q.y*15-q.z*9);
float weather = cos(q.x*.8+sin(q.y))*cos(q.z*1.3+q.y*.54);
return .367+.069*weather+.075*grit;
""")
        assert graph.connect_material_expressions(pos,'',rough,'P')
        assert graph.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
    graph.recompile_material(mat)
    assert editor.save_loaded_asset(mat,False)


finish('M_Metal',False)
finish('M_Glass',True)
for key,material in catalogue['surfaces'].items():
    surface = editor.load_asset(target+'/M_'+material)
    assert surface,material
    mesh = u.ZendAssets.import_garden_mesh(key,surface)
    assert mesh and editor.save_loaded_asset(mesh,False),key
for path in sorted((root/'Authoring/Shop').glob('Shop*.png')):
    task = u.AssetImportTask()
    for key,value in dict(filename=str(path),automated=True,replace_existing=True,
                          destination_path=target,save=True).items():
        task.set_editor_property(key,value)
    tools.import_asset_tasks([task])
    image = editor.load_asset(target+'/'+path.stem)
    image.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI)
    image.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
    assert editor.save_loaded_asset(image,False)
u.log('Workshop catalogue imported')
