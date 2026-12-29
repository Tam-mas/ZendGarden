"""Check PNG transport and scene changes without any third-party image library."""
from pathlib import Path
import struct
import re
import sys
import zlib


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


def check_performance(directory, dimensions):
    log=(directory/'engine.log').read_text()
    samples=re.findall(r'In Season timing (Spring|AutumnRain|WinterBench|SummerPergola|BirdbathClose) \| (\d+) frames \| ([\d.]+) fps \| p95 ([\d.]+) ms',log)
    expected={'Spring','AutumnRain'}
    if '--scenes' in sys.argv: expected.update(('WinterBench','SummerPergola','BirdbathClose'))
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
    first,second = [read_frame(directory/name) for name in ('Spring.png','AutumnRain.png')]
    if first[0] != second[0] or first[1] == second[1]:
        raise ValueError('Expected two different frames at the same output resolution')
    if '--scenes' in sys.argv:
        seen={first[1],second[1]}
        for name in ('WinterBench.png','SummerPergola.png','BirdbathClose.png'):
            dims,pixels=read_frame(directory/name)
            if dims!=first[0] or pixels in seen:
                raise ValueError(f'Expected a distinct scene at the same resolution: {name}')
            seen.add(pixels)
        if 'Verified 5 scenes' not in (directory/'engine.log').read_text():
            raise ValueError('The scene gameplay assertions did not pass')
    if '--performance' in sys.argv: check_performance(directory,first[0])


if __name__ == '__main__':
    check(Path(sys.argv[1]))
