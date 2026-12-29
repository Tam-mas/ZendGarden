"""Validate the exact layout, zlib streams, material inputs and imported assets."""
from pathlib import Path
import array
import ast
import json
import math
import struct
import sys
import zlib

root = Path(__file__).resolve().parents[1]
art = root/'Authoring/SourceArt'
layout = json.loads((root/'Content/Garden/layout.json').read_text())
surfaces = layout['surfaces']
sounds = ['day','night','rain','bath_birds']
if '--imported' in sys.argv:
    directory = root/'Content/InSeason'
    keys = ['SM_'+k for k in surfaces]+['M_'+m for m in set(surfaces.values())]+sounds
    missing = [k for k in keys if not (directory/(k+'.uasset')).is_file()]
    if missing:
        sys.exit('Missing imported assets including '+', '.join(missing[:4]))
    sys.exit(0)

for directory in ['Content/Python','Authoring/Tools']:
    for source in (root/directory).glob('*.py'):
        ast.parse(source.read_text(), filename=str(source))
assert len(layout['forks']) == 4
assert [f[0] for f in layout['forks']] == [1,2,3,7]
for fork,*point in layout['forks']:
    assert len(point) == 3 and all(math.isfinite(n) for n in point)
    assert all('Maple'+part+str(fork) in surfaces for part in ['Bark','Leaf'])
for key,x,y,z,scale,angle in layout['instances']:
    assert key in surfaces and scale>0 and all(map(math.isfinite,(x,y,z,scale,angle)))
assert {'Wren','PortWing','StarboardWing','Ripple','Wet','Drop','Glow','Pool','Lamp','MapleBark','MapleLeaf'} <= surfaces.keys()
total = 0
for key,material in surfaces.items():
    data = (art/(key+'.zmesh')).read_bytes()
    raw = zlib.decompress(data[4:])
    n,count = struct.unpack_from('<II',raw)
    assert 8+44*n+4*count == len(raw) == struct.unpack_from('<I',data)[0] <= 128*1024*1024
    assert n and count and count%3 == 0
    indices = array.array('I',raw[8+44*n:])
    if sys.byteorder == 'big':
        indices.byteswap()
    assert max(indices) < n, key
    total += count//3
    if material not in {'Plumage','Pine','Glow','Ripple'}:
        for suffix in ['Color','Normal']:
            texture=art/(material+suffix+'.png')
            assert texture.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n',texture
print(f"Passed garden state checks, {len(surfaces)} source meshes, {total:,} unique triangles, "
      f"{len(layout['instances']):,} placements and four maple forks.")

# Stage provenance and bounds must match the actual exported geometry, not just filenames.
growth=json.loads((root/'Content/Garden/growth.json').read_text())
assert growth['thresholds']==[.5,.85] and len(growth['plants'])==25
for plant in growth['plants']:
    stages=plant['stages']
    assert [s['stage'] for s in stages]==['Young','Developing','Mature']
    assert stages[0]['triangles']>0 and stages[2]['triangles']>0
    for stage in stages:
        key=stage['key']
        assert key in surfaces
        raw=zlib.decompress((art/(key+'.zmesh')).read_bytes()[4:])
        n,count=struct.unpack_from('<II',raw)
        assert count//3==stage['triangles']
        vertices=list(struct.iter_unpack('<11f',raw[8:8+44*n]))
        for axis in range(3):
            assert abs(min(v[axis] for v in vertices)-stage['bounds']['min'][axis])<.0001,key
            assert abs(max(v[axis] for v in vertices)-stage['bounds']['max'][axis])<.0001,key
print('Passed all 25 botanical growth sequences and 75 authored stage bounds.')

# Keep the data catalogue, runtime IDs and object assemblies in agreement.
catalogue=json.loads((root/'Content/Garden/plants.json').read_text())
assert [p[0] for p in catalogue]==[p['id'] for p in growth['plants']]
assert len({p[0] for p in catalogue})==25
assert [p[0] for p in catalogue[:5]]==['Daisy','Cosmos','Grass','Fern','Lavender']
header=(root/'Source/ZendGarden/PlantCatalogue.h').read_text()
for key,name in catalogue: assert '"'+key+'"' in header and '"'+name+'"' in header
objects=json.loads((root/'Content/Garden/objects.json').read_text())
assert len(objects)==9 and len({o['id'] for o in objects})==9
for obj in objects:
    assert obj['span']>0 and obj['parts']
    for key,x,y,z,scale in obj['parts']:
        assert key in surfaces and scale>0 and all(map(math.isfinite,(x,y,z,scale)))
print('Passed stable plant catalogue and nine object assemblies.')
