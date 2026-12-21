"""Sample the baked signed distances independently of the renderer."""
import json
from pathlib import Path

from PIL import Image, ImageStat

root = Path(__file__).resolve().parents[1] / 'assets'
textures = root / 'textures/garden-path'
field = Image.open(textures / 'path-distance.png')
assert field.size == (2048, 2048)


def distance(x, z):
    pixel = field.getpixel((int((x + 20)*16), int((z + 112)*16)))
    return (pixel - 128)/128


routes = json.loads((root / 'areas/routes.json').read_text())
areas = json.loads((root / 'areas/layout.json').read_text())['areas']
assert len(areas) == len(routes['approaches']) == 10
for area, points in zip(areas, routes['approaches']):
    x, z = area['center']
    for dx, dz in points[3:-5]:
        assert distance(x+dx, z+dz) < -.25, (area['kind'], dx, dz)
for z in (6, -48, -102):
    assert distance(34, z) < -.9 and distance(34, z+1.7) > .15
# The winding flower walk must transition from worn stone to bare soil to lawn.
assert distance(80, -24) < -.65
assert .08 < distance(81.5, -24) < .25
assert distance(82, -24) > .4
grain = Image.open(textures / 'terrain-grain.png')
assert grain.size == (1024, 1024) and grain.mode == 'RGB'
assert min(ImageStat.Stat(grain).stddev) > 20
print('Path distance and ground detail checks passed')
