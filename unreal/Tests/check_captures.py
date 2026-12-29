"""Check PNG transport and scene changes without any third-party image library."""
from pathlib import Path
import struct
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


def check(directory):
    first,second = [read_frame(directory/name) for name in ('Spring.png','AutumnRain.png')]
    if first[0] != second[0] or first[1] == second[1]:
        raise ValueError('Expected two different frames at the same output resolution')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
