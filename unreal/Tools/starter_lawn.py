"""Cut work areas out of the existing lawn geometry, retaining its authored blades."""
import json
import re
import struct
import zlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
art = root / 'Authoring/SourceArt'
source = (root / 'Source/ZendGarden/StarterState.h').read_text().split('inline bool WorkArea', 1)[1].split('\n}', 1)[0]
areas = [tuple(map(float, a)) for a in re.findall(r'Inside\(X,Y,(-?\d+),(-?\d+),(-?\d+),(-?\d+)\)', source)]
assert len(areas) == 7

def work(v):
    # Source art forward/right axes are mirrored by the Unreal importer.
    x, y = v[1] * 100, v[0] * 100
    return any(a <= x <= b and c <= y <= d for a, b, c, d in areas)

report = {'surfaces': {}, 'areas_cm': areas, 'meshes': []}
for i in range(4):
    key = f'Meadow{i}'
    raw = zlib.decompress((art / f'{key}.zmesh').read_bytes()[4:])
    n, count = struct.unpack_from('<II', raw)
    vertices = list(struct.iter_unpack('<11f', raw[8:8 + n * 44]))
    triangles = list(struct.iter_unpack('<III', raw[8 + n * 44:]))
    retained = [f for f in triangles if not any(work(vertices[j]) for j in f)]
    ids = sorted({j for f in retained for j in f})
    remap = {old: new for new, old in enumerate(ids)}
    out = struct.pack('<II', len(ids), len(retained) * 3)
    out += b''.join(struct.pack('<11f', *vertices[j]) for j in ids)
    out += b''.join(struct.pack('<III', *(remap[j] for j in f)) for f in retained)
    name = f'Starter{key}'
    (art / f'{name}.zmesh').write_bytes(struct.pack('<I', len(out)) + zlib.compress(out, 9))
    report['surfaces'][name] = 'Meadow'
    report['meshes'].append({'key': name, 'source': key, 'triangles': len(retained), 'removed': len(triangles) - len(retained)})
(root / 'Content/Garden/starter_lawn.json').write_text(json.dumps(report, indent=2) + '\n')
print('Cleared the starter work areas in four lawn meshes; original scenes are unchanged.')
