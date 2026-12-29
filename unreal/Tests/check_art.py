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
