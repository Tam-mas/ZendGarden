"""Generate Willow Water in metres. Local X is right, Y is forward, Z is up."""
import json
import struct
import zlib
from pathlib import Path
import numpy as np
from numpy import sin, cos, pi

root = Path(__file__).resolve().parents[2]
art = root/'Authoring/SourceArt'
rng = np.random.default_rng(8573)
rand = rng.uniform
waterline = .136
parts = {}


class Mesh:
    def __init__(self, key, material):
        self.key = key
        self.vertices, self.faces = [], []
        self.count = 0
        parts[key] = material

    def patch(self, x, y, z, colour, uv=None, back=False):
        xyz = np.stack(np.broadcast_arrays(x, y, z), -1)
        i, j = xyz.shape[:2]
        normal = np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0))
        normal /= np.maximum(1e-12, np.linalg.norm(normal, axis=2, keepdims=True))
        # The Unreal mesh builder packs linear vertex colours to sRGB bytes.
        rgb = np.clip(np.broadcast_to(colour, xyz.shape), 0, 1)
        linear = np.where(rgb < .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4)
        if uv is None:
            uv = np.stack((xyz[..., 0]+.38*xyz[..., 2], xyz[..., 1]+.65*xyz[..., 2]), -1)*1.7
        self.vertices.append(np.concatenate((xyz, normal, uv, linear), -1).reshape(-1, 11))
        k = np.arange(i*j).reshape(i, j)[:-1, :-1].ravel() + self.count
        faces = k[:, None]+np.array([0, 1, j, j, 1, j+1])
        self.faces.append(faces)
        self.count += i*j
        if back:
            self.patch(xyz[::-1,:,0], xyz[::-1,:,1], xyz[::-1,:,2], rgb[::-1]*.78, uv[::-1])

    def save(self):
        v = np.concatenate(self.vertices).astype('<f4')
        ix = np.concatenate(self.faces).astype('<u4').ravel()
        assert np.isfinite(v).all() and np.linalg.norm(v[:,3:6], axis=1).min()>.99
        raw = struct.pack('<II', len(v), len(ix))+v.tobytes()+ix.tobytes()
        (art/(self.key+'.zmesh')).write_bytes(struct.pack('<I', len(raw))+zlib.compress(raw))
        print(self.key, len(ix)//3, 'triangles', v[:,:3].min(0), v[:,:3].max(0))


bank = Mesh('PondBank', 'Granite')
basin = Mesh('PondBed', 'Granite')
light = Mesh('PondLight', 'Glow')
blooms = Mesh('PondBloom', 'Plumage')
glass = Mesh('PondSurface', 'PondWater')


def grid(rows, cols):
    return np.linspace(0,1,rows+1)[:,None], np.linspace(0,1,cols+1)[None,:]


def shore(a, r=1):
    radius = r*(1+.091*sin(3*a+.15)+.041*cos(5*a-.45)+.026*sin(8*a+2))
    return 1.415*radius*cos(a), 1.13*radius*sin(a)+.11*sin(2*a)*r


# Radial cross-section. The basin comes up through the water into the bank.
# Decreasing angle gives the exported triangles upward normals.
t, a = grid(90, 256)
a = -2*pi*a
r = .0005+1.235*t
x,y = shore(a,r)
grain = .36*cos(x*27+y*18)+.22*sin(y*34-x*10)+.27*sin(13*x-8*y)+.15*cos(y*87+x*55)
z = np.interp(r,[0,.6,.83,.93,1,1.05,1.13,1.235],[.016,.022,.052,.096,.153,.161,.096,-.012])
z = z + grain*(.004+.013*t**2)
colour = np.array([.012,.048,.051]) + np.clip((r-.42)*1.85,0,1)[...,None]**2*np.array([.187,.262,.205])
turf = np.clip(1.7*grain+.34*sin(39*x)*cos(45*y)+5*(r-1),0,1)
loam = np.array([.17,.142,.093])+turf[...,None]*[.068,.202,.006]
colour = np.where((r>.976)[...,None],loam,colour)
basin.patch(x,y,z,colour*(1+.37*grain[...,None]))
t, a = grid(48,256)
x,y = shore(-2*pi*a,.0005+1.008*t)
# Red stores shore proximity. Green stores a second, softer optical depth mask.
glass.patch(x,y,waterline,np.stack(np.broadcast_arrays(t**4,1-t*t,.1),-1))


def rock(cx,cy,cz,w,d,h,yaw,pebble=False):
    # Rounded, fractured slabs with tilted bedding planes. Never repeat a boulder.
    u,v = grid(5 if pebble else 16, 8 if pebble else 32)
    b=(u-.5)*pi
    a=v*2*pi
    phase=rand(0,6)
    f=rand(.54,.88) if not pebble else .9
    def bevel(q):
        return np.sign(q)*np.abs(q)**f
    erosion=1+.081*sin(3*a+phase+2*b)+.055*sin(5*a-3*b)+.032*cos(9*a+phase+b*4)
    dx=w*bevel(cos(b)*cos(a))*erosion
    dy=d*bevel(cos(b)*sin(a))*erosion
    # Bedding stays tilted, but each pole converges to a single plane.
    dz=h*bevel(sin(b))*(1+(erosion-1)*cos(b)**2)+dx*rand(-.22,.22)+dy*rand(-.18,.18)
    x=cx+dx*cos(yaw)-dy*sin(yaw)
    y=cy+dx*sin(yaw)+dy*cos(yaw)
    z=cz+dz
    grey=rand(.23,.64)*np.array([rand(.79,1.18),rand(.83,1.03),rand(.79,1.07)])
    wet=np.clip((z-waterline+.01)*19,0,1)
    band=sin(x*29+y*24+sin(y*26)+z*76+phase)
    spots=sin(37*x+9*y)*cos(31*y)+.44*cos(91*x-62*y)+.28*sin(172*y)
    shade=(.4+.6*wet)*(.89+.085*band+.11*spots)
    moss=np.clip((spots-.34)*2,0,1)*np.clip((dz/h+.17)*1.6,0,1)
    rgb=grey*shade[...,None]
    if not pebble:
        rgb=rgb*(1-moss[...,None]*.79)+np.array([.21,.33,.05])*moss[...,None]*.8
    bank.patch(x,y,z,rgb)
    patch=bank.vertices[-1].reshape(*x.shape,11)
    for row in (0,-1):
        patch[row,:,:3]=patch[row,:,:3].mean(0)
        # Average the adjacent ring, since there is no tangent at the pole.
        n=patch[1 if row==0 else -2,:-1,3:6].mean(0)
        patch[row,:,3:6]=n/np.linalg.norm(n)
    seam=patch[:,0,3:6]+patch[:,-1,3:6]
    patch[:,0,3:6]=patch[:,-1,3:6]=seam/np.linalg.norm(seam,axis=1,keepdims=True)


# A rock outcrop on the far bank, two low beaches and smaller broken stone groups.
for i in range(28):
    a=2*pi*(i+rand(-.24,.24))/28
    x,y=shore(a,1.047)
    size=rand(.75,1.25)
    if i in (3,4,5,10,15,25): size*=1.42
    if i in (0,1,9,18,19,20,21): size*=.54
    rock(x,y,.116,.205*size,.145*size,.135*size,a+pi/2+rand(-.45,.45))
for i in range(485):
    a=rand(0,2*pi)
    r=rand(.81,1.202)
    x,y=shore(a,r)
    size=rand(.012,.073)*(1.48 if i<79 else 1)
    z=np.interp(r,[.8,.93,1.04,1.13,1.21],[.045,.091,.149,.09,.004])
    rock(x,y,z,size,size*rand(.52,.97),size*rand(.39,.84),a+rand(0,3),True)


def lily(x,y,size,angle):
    u,v=grid(10,62)
    a=-.19-v*(2*pi-.38)
    r=(.002+u)*size*(1+.035*sin(7*a)+.024*cos(16*a))
    z=waterline+.004+rand(0,.007)+.013*u**3*(1+.51*sin(5*a))+.002*cos(a)
    veins=(.54+.26*cos(17*a+1.2*u)**18+.13*sin(6*a)+.16*u)
    rgb=np.array([.036,.132,.037])*veins[...,None]*rand(.72,1.25)
    blooms.patch(x+r*cos(a+angle), y+.93*r*sin(a+angle), z, rgb,back=True)


def flower(x,y,size):
    for count,span,rise in [(13,1,.36),(11,.84,.59),(8,.64,.72),(17,.26,.48)]:
        for i in range(count):
            a=2*pi*i/count+rand(-.08,.08)+span*5
            t,v=grid(8,5)
            v=v*2-1
            w=(.012+sin(t*pi)**.76)*v*span*.234
            length=t*span+.046
            z=.018+size*(rise*t**1.5+.063*v*v*sin(pi*t)+.04*t*sin(3*a))
            pink=np.array([.98,.76,.79])-(.19+.54*t[...,None]**2)*[.04,.74,.39]
            colour=pink*(1-.11*v[...,None]**2) if span>.3 else [.99,.49,.027]
            blooms.patch(x+size*(length*cos(a)+w*sin(a)),y+size*(length*sin(a)-w*cos(a)),waterline+z,colour,back=True)


for x,y,n in [(-.58,.20,12),(.64,.44,10),(.82,-.28,6),(-.86,-.35,4)]:
    for j in range(n):
        a=j*2.4
        d=.114*np.sqrt(j)
        lily(x+d*cos(a),y+d*sin(a),rand(.067,.139),rand(0,6.28))
for x,y,size in [(-.51,.22,.121),(-.82,.135,.083),(.62,.40,.102),(.79,-.29,.072)]:
    flower(x,y,size)


def fringe(x,y,height,blades,base=.073):
    for i in range(blades):
        a=rand(0,2*pi)
        dx,dy=cos(a),sin(a)
        t,u=grid(8,2)
        h=rand(.51,1.1)*height
        spread=rand(.21,.96)*height
        radial=rand(.016,.084)+t**1.6*spread
        w=(2*u-1)*rand(.005,.016)*(1.02-t**1.3)
        z=base+h*(t-.45*t**3*spread/height)+abs(w)*.46
        tone=np.array([rand(.07,.18),rand(.18,.315),rand(.023,.05)])
        blooms.patch(x+radial*dx-w*dy,y+radial*dy+w*dx,z,tone*(.37+.89*t[...,None]),back=True)


for a,h in [(.32,.36),(.54,.48),(.90,.51),(1.32,.27),(1.72,.39),(2.06,.52),(2.23,.47),(2.6,.31),(3.22,.2),(3.6,.19),(4.27,.15),(5.56,.21),(5.98,.31)]:
    for j in range(4):
        x,y=shore(a+rand(-.086,.086),rand(.92,1.113))
        fringe(x,y,h*rand(.64,1.07),int(rand(32,56)))
# Gravel and wiry tufts trail into the lawn instead of a clean soil seam.
for j in range(975):
    a=rand(0,2*pi)
    r=rand(1.035,1.244)
    x,y=shore(a,r)
    if abs(x)>1.88: continue
    size=rand(.007,.032)
    z=np.interp(r,[1.035,1.05,1.13,1.235],[.158,.161,.096,-.012])
    rock(x,y,z,size,size*rand(.58,.94),size*rand(.42,.8),a,True)
for j in range(148):
    a=rand(0,2*pi)
    r=rand(1.085,1.236)
    x,y=shore(a,r)
    if abs(x)>1.69 or cos(a*9)<-.63: continue
    z=np.interp(r,[1.05,1.13,1.235],[.161,.096,-.012])
    fringe(x,y,rand(.054,.18),int(rand(8,17)),z-.029)

# Six-sided snow-viewing lantern. The lower slab, legs, pierced chamber
# and upturned eaves sit on one stone above the waterline.
def turn(mesh,x,y,sides,profile,tone,roof=False):
    z,r=np.array(profile).T
    a=np.linspace(0,2*pi,sides+1)[None,:]+.25
    radius=r[:,None]
    lift=.038*(radius/.349)**4*(.55+.45*cos(6*(a-.25))) if roof else 0.
    mesh.patch(x+radius*cos(a),y+radius*sin(a),z[:,None]+lift,tone)


cx,cy=1.19,.915
rock(cx,cy,.119,.293,.245,.164,.78)
stone=[.46,.50,.49]
for a in [.25,2.344,4.439]:
    turn(bank,cx+.15*cos(a),cy+.15*sin(a),8,[(.148,.073),(.23,.067),(.33,.042),(.43,.054)],stone)
turn(bank,cx,cy,6,[(.387,.003),(.387,.174),(.407,.24),(.45,.24),(.471,.198),(.478,.002)],stone)
turn(light,cx,cy,6,[(.47,.134),(.668,.134)],[1,.75,.4])
for i in range(6):
    a=.25+pi*i/3
    turn(bank,cx+.152*cos(a),cy+.152*sin(a),6,[(.465,.037),(.679,.037)],stone)
    for j in (-1,1):
        b=a+.524+j*.174
        turn(bank,cx+.128*cos(b),cy+.128*sin(b),6,[(.47,.006),(.67,.006)],[.17,.16,.11])
turn(bank,cx,cy,6,[(.645,.007),(.65,.208),(.679,.225),(.694,.225),(.702,.006)],stone)
turn(bank,cx,cy,60,[(.678,.01),(.669,.16),(.662,.291),(.667,.34),(.688,.349),(.705,.338),
                      (.713,.292),(.733,.205),(.78,.119),(.813,.072),(.82,.002)],stone,True)
turn(bank,cx,cy,16,[(.8,.066),(.832,.086),(.85,.067),(.874,.042),(.91,.065),(.943,.061),
                      (.966,.042),(.995,.003)],stone)
for mesh in (bank,basin,blooms,glass,light):
    mesh.save()
(root/'Content/Garden/pond.json').write_text(json.dumps(parts,indent=2)+'\n')
