"""Assemble the full-scale environment for review in Blender and UE5."""
from pathlib import Path
import json
import bpy
from mathutils import Matrix

root = Path(__file__).resolve().parents[2]
out = root / "build/woodland"
layout = json.loads((out / "layout.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load_meshes(path, named=False):
    bpy.ops.object.select_all(action='DESELECT')
    if 'FINISHED' not in bpy.ops.import_scene.gltf(filepath=str(path)):
        raise RuntimeError(path)
    bpy.context.view_layer.update()
    nodes = list(bpy.context.selected_objects)
    meshes = [(n.data, n.matrix_world.copy()) for n in nodes if n.type == 'MESH']
    assert meshes, path
    if named:
        meshes = {n.name: [(n.data, n.matrix_world.copy())] for n in nodes if n.type == 'MESH'}
    for n in nodes:
        bpy.data.objects.remove(n, do_unlink=True)
    return meshes


def collection(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def place(group, parts, transform, prefix):
    for mesh, local in parts:
        obj = bpy.data.objects.new(prefix + "_" + mesh.name, mesh)
        group.objects.link(obj)
        obj.matrix_world = transform @ local


for name in ('lake_garden', 'alpine_ravine'):
    place(collection(name), load_meshes(root / f'assets/environment/{name}.glb'), Matrix.Identity(4), name)

areas = json.loads((root / 'assets/areas/layout.json').read_text())['areas']
for area in areas:
    name = area['kind']
    x, z = area['center']
    place(collection(name), load_meshes(root / f'assets/areas/{name}.glb'), Matrix.Translation((x,-z,0)), name)

ironwork = load_meshes(out / 'Ironwork.glb')
assert len(ironwork) == 15, 'Expected 13 lamps, one hook and the glasshouse fittings'
place(collection('Garden ironwork'), ironwork, Matrix.Identity(4), 'Ironwork')

# Match the fitted insert between the boardwalk and the tight stone bend.
turn = json.loads((root/'assets/areas/reedwater_turn.json').read_text())
ox, oz = areas[0]['center']
verts = [(ox+x, -oz-z, y) for x, y, z in turn['rim'] + [turn['center']]]
count = len(verts)-1
insert = bpy.data.meshes.new('Reedwater turn')
insert.from_pydata(verts, [], [(count, i, (i-1) % count) for i in range(count)])
flags = next(obj for obj in scene.objects if obj.type == 'MESH'
             and obj.name.startswith('reedwater_') and 'cut garden flagstone' in obj.name)
insert.materials.append(flags.data.materials[0])
uv = insert.uv_layers.new()
for loop in insert.loops:
    x, y, _ = verts[loop.vertex_index]
    uv.data[loop.index].uv = (x/1.15, y/1.15)
flags.users_collection[0].objects.link(bpy.data.objects.new('Reedwater turn', insert))

# The game constructs these banks at runtime from its 25 cm elevation grid.
grid = json.loads((root / 'assets/areas/ravine.json').read_text())
rows = grid['ground']
width = len(rows[0])
verts = [(grid['west']+x*grid['step'], -grid['north']-z*grid['step'], h)
         for z,row in enumerate(rows) for x,h in enumerate(row)]
faces = []
for z in range(len(rows)-1):
    for x in range(width-1):
        i = z*width+x
        faces.extend([(i,i+width,i+1),(i+1,i+width,i+width+1)])
bank = bpy.data.meshes.new('Riverbank')
bank.from_pydata(verts, [], faces)
soil = bpy.data.materials.new('Riverbank loam')
soil.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.12,.15,.053,1)
bank.materials.append(soil)
scene.collection.objects.link(bpy.data.objects.new('Riverbank', bank))

library = {}
trees = collection('ProcThreeTree')
for index, tree in enumerate(layout):
    key = tree['model']
    if key not in library:
        library[key] = load_meshes(root / f'desktop/trees/{key}.glb')
    x,y,z = tree['position']
    transform = Matrix.Translation((x,-z,y)) @ Matrix.Rotation(tree['yaw'],4,'Z') @ Matrix.Scale(tree['scale'],4)
    place(trees, library[key], transform, f'Tree_{index:03d}_{key}')
# Keep each clump linked to one of seven source meshes.
cover = json.loads((out / 'understory.json').read_text())
prototypes = load_meshes(out / 'Understory.glb', named=True)
understory = collection('Garden understory')
for index, item in enumerate(cover):
    x, y, z = item['position']
    transform = (Matrix.Translation((x, -z, y)) @ Matrix.Rotation(item['yaw'], 4, 'Z')
                 @ Matrix.Scale(item['scale'], 4))
    place(understory, prototypes[item['model']], transform, f'Cover_{index:04d}')
print('Ground cover', len(cover))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Valley.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=str(out/'Valley.glb'), export_animations=False, export_yup=True)
print('Exported',len(layout),'trees and',len(areas),'habitats')
