"""Bake numerical shader inputs. Run with Python, NumPy, SciPy and Pillow."""
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/textures/garden-path'
ORIGIN = (-20, -112)
SIZE = 2048
RATE = 16
AA = 3


def triangles(asset, prefix):
    """Read the uncompressed, identity-transform Blender mesh exports."""
    with asset.open('rb') as f:
        f.seek(12)
        size, tag = struct.unpack('<I4s', f.read(8))
        assert tag == b'JSON'
        doc = json.loads(f.read(size))
        f.read(8)
        data = f.read()

    def array(index):
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        assert 'byteStride' not in view
        dtype = {5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
        offset = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(data, dtype, a['count'] * (3 if a['type'] == 'VEC3' else 1), offset)

    for node in doc['nodes']:
        if 'mesh' not in node or not node['name'].startswith(prefix):
            continue
        assert not set(node).intersection(('translation', 'scale', 'matrix', 'rotation'))
        for prim in doc['meshes'][node['mesh']]['primitives']:
            xyz = array(prim['attributes']['POSITION']).reshape(-1, 3)
            yield xyz[array(prim['indices']).reshape(-1, 3)][:, :, [0, 2]]


def distances():
    mask = Image.new('L', (SIZE*AA, SIZE*AA))
    draw = ImageDraw.Draw(mask)

    def fill(polygons, offset=(0, 0)):
        for polygon in polygons:
            points = np.floor((np.asarray(polygon) + offset - np.array(ORIGIN))*RATE*AA)
            draw.polygon(points.astype(int).ravel().tolist(), fill=255)

    assets = ROOT / 'assets'
    areas = assets / 'areas'
    layout = json.loads((areas/'layout.json').read_text())['areas']
    for area in layout:
        parts = list(triangles(areas/(area['kind']+'.glb'), 'Arrival path fitted network'))
        assert len(parts) >= 2
        for part in parts:
            fill(part, area['center'])
    turn = json.loads((areas/"reedwater_turn.json").read_text())
    fill([np.array(turn["rim"])[:, [0, 2]]], layout[0]["center"])
    fill(json.loads((areas/'connecting_trail.json').read_text())['polygons'])
    for z in (6, -48, -102):
        fill([[(25.5, z-1.4), (44, z-1.4), (44, z+1.4), (25.5, z+1.4)]])
    for part in triangles(assets/'environment/lake_garden.glb', 'LimestonePathsAndWalls'):
        # The game removes the old rear wall.
        fill(part[np.abs(part[:, :, 1].mean(axis=1)+24.5) >= .65])
    inside = np.asarray(mask.resize((SIZE, SIZE), Image.Resampling.BOX)) >= 128
    d = distance_transform_edt(~inside) - distance_transform_edt(inside)
    # Zero at the boundary halfway between neighbouring samples.
    d = (d - np.sign(d)*.5) / RATE
    Image.fromarray(np.clip(np.rint(128 + d*128), 0, 255).astype('uint8')).save(OUT/'path-distance.png')


def detail():
    # Periodic height channels for short grass, soil granules and mineral grain.
    rng = np.random.default_rng(7919)
    n = 1024
    def noise(radius):
        a = gaussian_filter(rng.standard_normal((n, n)), radius, mode='wrap')
        return a/a.std()
    blades = np.zeros((n,n))
    x, y = rng.random((2, 95000))*n
    angle = rng.uniform(0, np.pi*2, len(x))
    length = rng.uniform(5, 24, len(x))
    height = rng.uniform(.2, 1, len(x))
    for t in np.linspace(0, 1, 24):
        ix = ((x+np.cos(angle)*length*t).astype(int)) % n
        iy = ((y+np.sin(angle)*length*t).astype(int)) % n
        np.maximum.at(blades, (iy, ix), height*(1.-.64*t))
    blades = gaussian_filter(blades, .55, mode='wrap')
    grit = np.maximum(noise(2.8)-.83, 0)*.24 + .41 + noise(.6)*.11
    mineral = .5 + noise(23)*.09 + noise(6)*.07 + noise(1.5)*.085 + noise(.3)*.08
    packed = np.stack((.24+blades*.86+noise(5)*.05, grit, mineral), axis=-1)
    Image.fromarray(np.clip(packed*255, 0, 255).astype('uint8')).save(OUT/'terrain-grain.png')


if __name__ == '__main__':
    distances()
    detail()
