"""Small garden visitors in the same right/forward/up frame as the plant library.
Generate once with Python 3. No plugins, downloaded models or engine dependencies.
"""
from pathlib import Path
import math
import zlib
import struct
import json

root = Path(__file__).resolve().parents[2]
art = root / 'Authoring/SourceArt'
vertices, indices = [], []


def add(p, normal, colour):
    vertices.append((*p, *normal, p[0]*4, p[1]*4, *colour))


def connect(start, count):
    for j in range(count):
        a, b = start+j, start+(j+1)%count
        indices.extend([a, b, a+count, b, b+count, a+count])


def save(key):
    raw = struct.pack('<II', len(vertices), len(indices))
    raw += b''.join(struct.pack('<11f', *v) for v in vertices)
    raw += struct.pack(f'<{len(indices)}I', *indices)
    (art/(key+'.zmesh')).write_bytes(struct.pack('<I', len(raw))+zlib.compress(raw, 9))
    vertices.clear()
    indices.clear()


def plumage(x,y,z,w,d,h,pitch,colour,taper=0):
    # Ellipsoidal feather groups, pitched about the lateral axis. Inputs in mm.
    c,s = math.cos(math.radians(pitch)),math.sin(math.radians(pitch))
    for i in range(11):
        t = math.pi*(i/10-.5)*.999
        start = len(vertices)
        for j in range(16):
            a = math.tau*j/16
            u,v,r = math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t)
            k = 1-v*taper
            p = ((x+w*u*k)/1000,(y+d*v*c-h*r*k*s)/1000,(z+d*v*s+h*r*k*c)/1000)
            n = (u/w,v*c/d-r*s/h,v*s/d+r*c/h)
            add(p, tuple(b/math.hypot(*n) for b in n), colour)
        if i: connect(start-16,16)


def bird():
    slate=(.039,.053,.065)
    black=(.008,.01,.016)
    buff=(.67,.59,.44)
    blue=(.049,.29,.68)
    plumage(0,-2,46,20,35,20,-18,slate)
    plumage(0,6,39,18,28,16,-8,buff)
    plumage(0,22,67,16,19,16,0,black)
    plumage(0,21,76,15,15,9,0,blue)
    plumage(0,46,66,4,12,3,-6,black,.78)
    for side in (-1,1):
        plumage(side*8,2,15,1,1.25,16,0,slate)
        for j in (-1,1):
            plumage(side*8+j*1.6,5,1,1,7,1,1,black)
        plumage(side*13,19,67,4,9,6,19,blue)
        plumage(side*12,32,70,3,3,3,0,black)
        plumage(side*14,33,71,.65,.7,.6,0,(.9,.91,.88))
        plumage(side*14,-8,49,8,28,12,-12,(.093,.099,.11))
        for i in range(5):
            plumage(side*(20-i),-15-i*2,45+i*2.6,2,22,2,-12,slate)
        plumage(side*17,1,54,5,13,6,-11,blue)
        for i in range(3):
            plumage(side*(1+i*1.4),-48,87,2.1,44-i*2,1.8,-51-i*3,(.018,.051,.089))
    save('Wren')
    # Shoulder-local flight feathers. The folded coverts stay on the body.
    for side,part in [(-1,'PortWing'),(1,'StarboardWing')]:
        for j in range(12):
            span=18+1.7*j
            sweep=5-j*1.3
            plumage(side*span,sweep,0,span+2,3.4,1.35,-3,
                    (.043+.006*j,.075+.005*j,.12+.005*j))
        plumage(side*14,1,2,17,9,3,0,blue)
        save(part)


def water():
    # Open annulus so that the sky reflection survives the spreading wave.
    for radius in (.344,.353):
        for j in range(96):
            a=math.tau*j/96
            add((radius*math.cos(a),radius*math.sin(a),0),(0,0,1),(.82,.94,1))
    connect(0,96)
    indices.reverse()
    save('Ripple')


if __name__=='__main__':
    bird()
    water()
    layout = root/'Content/Garden/layout.json'
    data=json.loads(layout.read_text())
    for part in ('Wren','PortWing','StarboardWing'):
        data['surfaces'][part]='Plumage'
    layout.write_text(json.dumps(data,separators=(',',':')))
