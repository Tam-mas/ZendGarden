"""Check PNG transport and scene changes without any third-party image library."""
from pathlib import Path
import struct
import re
import sys
import zlib
from hashlib import sha256


def read_frame(path):
    data = path.read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError(f'{path} is not a PNG')
    payload = bytearray()
    cursor = 8
    dims = None
    while cursor < len(data):
        length,kind = struct.unpack_from('>I4s',data,cursor)
        end = cursor + 8 + length
        if end+4 > len(data) or zlib.crc32(data[cursor+4:end]) != struct.unpack_from('>I',data,end)[0]:
            raise ValueError(f'Damaged chunk in {path}')
        if kind == b'IHDR':
            dims = struct.unpack_from('>II',data,cursor+8)
        elif kind == b'IDAT':
            payload.extend(data[cursor+8:end])
        elif kind == b'IEND':
            if not dims or min(dims) < 100 or not payload:
                raise ValueError(f'Missing screen image in {path}')
            pixels = zlib.decompress(payload)
            if len(pixels) < dims[0]*dims[1]:
                raise ValueError(f'Incomplete frame in {path}')
            print(f'{path.name}   {dims[0]} x {dims[1]}')
            return dims,pixels
        cursor = end+4
    raise ValueError(f'Incomplete PNG in {path}')


PLANTS=('Daisy','Cosmos','Grass','Fern','Lavender')
STAGES=('Young','Developing','Mature')


def requested_views():
    names=['Spring','AutumnRain']
    if '--scenes' in sys.argv or '--plants' in sys.argv:
        names+=['WinterBench','SummerPergola','BirdbathClose']
    if '--plants' in sys.argv:
        names += [plant+stage for plant in PLANTS for stage in STAGES]
    return names


def check_performance(directory, dimensions):
    log=(directory/'engine.log').read_text()
    samples=re.findall(r'In Season timing (\w+) \| (\d+) frames \| ([\d.]+) fps \| p95 ([\d.]+) ms',log)
    expected=set(requested_views())
    if dimensions != (2560,1440) or len(samples)!=len(expected) or {s[0] for s in samples}!=expected:
        raise ValueError('Performance check needs every requested view at 2560 x 1440')
    settings=re.findall(r'In Season settings \| screen ([\d.]+) \| vsync ([\d.]+) \| cap ([\d.]+)',log)
    if len(settings)!=len(expected) or any(tuple(map(float,row))!=(100.,0.,0.) for row in settings):
        raise ValueError('Performance check needs 100% render scale, VSync off and an uncapped run')
    for label,frames,fps,p95 in samples:
        print(f'{label}: {frames} frames, {fps} FPS, p95 {p95} ms')
        if int(frames)<600 or float(fps)<60 or float(p95)>16.67:
            raise ValueError(f'{label} did not meet the 60 FPS / p95 16.67 ms target')


def check(directory):
    seen=set()
    resolution=None
    names=requested_views()
    for name in names:
        dims,pixels=read_frame(directory/(name+'.png'))
        digest=sha256(pixels).digest()
        if (resolution is not None and dims!=resolution) or digest in seen:
            raise ValueError(f'Expected a distinct scene at the same resolution: {name}')
        seen.add(digest)
        resolution=dims
    log=(directory/'engine.log').read_text()
    if f'Verified {len(names)} scenes' not in log:
        raise ValueError('The scene gameplay assertions did not pass')
    if '--plants' in sys.argv:
        growth=re.findall(r'In Season growth (\w+) \| day (\d+) \| growth ([\d.]+) \| stage (\d+) \| mesh (\w+)',log)
        expected=[]
        for plant in PLANTS:
            for index,stage in enumerate(STAGES):
                mesh='SM_'+plant+('' if index==2 else stage)+'Leaf'
                expected.append((plant+stage,str(index+1),f'{.28+index*.36:.2f}',str(index),mesh))
        if growth!=expected:
            raise ValueError('Expected all five plants to progress through three real watered mornings and mesh forms')
    if '--performance' in sys.argv: check_performance(directory,resolution)


if __name__ == '__main__':
    check(Path(sys.argv[1]))
