"""Deterministic surface and geometry pass after ProcThreeTree and scenery.py."""
from pathlib import Path
import json, math, struct, zlib
import numpy as np
from scipy.ndimage import map_coordinates, zoom
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image

root=Path(__file__).resolve().parents[2]
art=root/'Authoring/SourceArt'
manifest=root/'Content/Garden/scenery.json'
scene=json.loads(manifest.read_text())
rng=np.random.default_rng(763)
rand=rng.uniform
N=1024
y,x=np.mgrid[0:N,0:N]/N

def noise(w,h):
    return zoom(rng.standard_normal((h,w)),(N/h,N/w),mode='grid-wrap',grid_mode=True,order=3)

def save(name,data):
    Image.fromarray(np.clip(data,0,255).astype('uint8')).save(art/(name+'.png'))

def surface(key,colour,height):
    save(key+'Color',colour)
    dx,dy=[(np.roll(height,1,axis=a)-np.roll(height,-1,axis=a))*.5 for a in (1,0)]
    normal=np.stack([dx,dy,np.ones_like(dx)],-1)
    save(key+'Normal',127.5+127.5*normal/np.linalg.norm(normal,axis=-1,keepdims=True))

# Quarter-sawn boards with interrupted growth rings, knot eyes, checks and pores.
flow=y+.008*noise(4,8)+.002*noise(14,30)
eyes=np.zeros_like(x)
for i in range(9):
    dx=(x-rand(0,1)+.5)%1-.5
    dy=(y-rand(0,1)+.5)%1-.5
    d=np.hypot(dx*1.7,dy)
    flow-=dy*.86*np.exp(-d*d/.0032)
    eyes+=np.exp(-d*d/.00038)*(.76+.24*np.cos(390*d))
grain=np.sin(2*np.pi*(flow*42+1.6*noise(3,7)+.11*noise(12,63)))
fibres=map_coordinates(noise(13,670),[flow*N,x*N],mode='grid-wrap')
pits=np.maximum(0,noise(130,960)-1.3)
tone=.96+.07*noise(4,15)+.04*noise(16,64)+.065*fibres-.16*np.maximum(0,grain)**5-.62*eyes-.17*pits
surface('Cedar',tone[...,None]*[159,111,73]+noise(610,780)[...,None]*4,tone*.9+fibres*.09)

# Loose dark loam, clods, flecks of decomposing wood, sand and small mineral inclusions.
clumps=noise(23,23)*.5+noise(68,68)*.36+noise(160,160)*.24
grit=noise(400,400)
pebbles=np.clip((noise(86,86)-1.67)*2,0,1)
chips=np.clip((noise(62,286)-1.85)*2,0,1)
tone=1+.14*clumps+.12*grit+.12*noise(880,880)
height=clumps*1.42+grit*.26+pebbles*1.35+chips*.58
surface('Loam',tone[...,None]*[88,60,43]+pebbles[...,None]*[47,52,49]+chips[...,None]*[50,37,17],height)
save('LoamORM',np.stack([222+23*clumps,238-22*pebbles,0*x],-1))

def mesh(key,material,verts,faces):
    v=np.asarray(verts,'<f4').reshape(-1,11)
    ix=np.asarray(faces,'<u4').reshape(-1,3)
    raw=struct.pack('<II',len(v),ix.size)+v.tobytes()+ix.tobytes()
    (art/(key+'.zmesh')).write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw,6))
    scene['surfaces'][key]=material

# A unit length of eased timber, with independent face UVs. Runtime scales
# each profile to the actual board length; the grain follows the long axis.
for length in (140,180,260,310,330,380,410,620):
    v=[];f=[]
    section=[(-.029,-.05),(.029,-.05),(.035,-.044),(.035,.044),(.029,.05),(-.029,.05),(-.035,.044),(-.035,-.044)]
    for j,(a,b) in enumerate(section):
        c,d=section[(j+1)%8];dist=math.hypot(d-b,c-a);start=len(v)
        for px,pz,t,u in [(a,b,-.5,0),(c,d,-.5,dist), (c,d,.5,dist),(a,b,.5,0)]:
            v.append([px,t,pz,(d-b)/dist,0,(a-c)/dist,(t+.5)*length/163+j*.32,j*.111+u*1.9,1,1,1])
        f.extend([(start,start+2,start+1),(start,start+3,start+2)])
    for sign in (-1,1):
        s=len(v)
        for a,b in section:v.append([a,.5*sign,b,0,sign,0,a*3,b*3,.73,.72,.69])
        for i in range(1,7):f.append((s,s+i,s+i+1) if sign<0 else (s,s+i+1,s+i))
    mesh('Rail'+str(length),'Cedar',v,f)

# Varied sawn, split and water-worn flags. Separate rims catch low light.
for k in range(5):
    v=[];f=[];n=[8,10,7,12,9][k];power=[.52,.85,.6,.92,.48][k]
    ring=[]
    for i in range(n):
        a=(i+rand(-.2,.2))*math.tau/n
        ring.append([math.copysign(abs(w)**power,w)*r*rand(.87,1.1) for w,r in zip((math.cos(a),math.sin(a)),(.45,.318))])
    col=[[.81,.9,1.04],[1.12,1.02,.86],[.65,.73,.78],[1,.97,.93],[.94,.87,.79]][k]
    for j,(scale,z,nz) in enumerate([(1,-.11,.08),(1,.006,.28),(.96,.023,.75),(.89,.029,1)]):
        for i,(a,b) in enumerate(ring):
            normal=np.array([a*(1-nz)*3,b*(1-nz)*3,nz]);normal/=np.linalg.norm(normal)
            v.append([a*scale,b*scale,z+rand(-.004,.004),*normal,a+k*.31,b+k*.57,*np.multiply(col,[.55,.75,.94,1][j])])
            if j:
                s=(j-1)*n+i;t=(j-1)*n+(i+1)%n;f.extend([(s,t,t+n),(s,t+n,s+n)])
    v.append([0,0,.032,0,0,1,k*.31,k*.57,*col])
    for i in range(n):f.append((3*n+i,3*n+(i+1)%n,4*n))
    mesh('Slate'+str(k),'Slate',v,f)

# Curved, folded blades in loose fans. A small set of instanced patches
# allows mowing around placed objects and paths without rebuilding meshes.
for k in range(5):
    v=[];f=[]
    for tuft in range(14+4*k):
        a,b=rand(-.2,.2,2);direction=rand(0,math.tau);h=rand(.045,.093)*(1+k*.18)
        shade=np.array([.19,.29,.057])*rand(.67,1.18)+np.array([.04,.01,.004])*k*.32
        for blade in range(5):
            angle=direction+rand(-2.4,2.4);dx,dy=math.cos(angle),math.sin(angle)
            height=h*rand(.5,1.2);width=rand(.0022,.006);lean=height*rand(.45,1.29);s=len(v)
            for t,side in [(0,-1),(0,1),(.44,-1),(.44,1),(1,0)]:
                reach=.006+lean*t**1.65;w=side*width*(1-.6*t)
                normal=np.array([-dx*(1-t),-dy*(1-t),.44+t]);normal/=np.linalg.norm(normal)
                v.append([a+dx*reach-dy*w,b+dy*reach+dx*w,height*(t*1.85-t*t*.85)-.009,*normal,a,b,*shade*(.32+.88*t)])
            f.extend([(s,s+2,s+1),(s+1,s+2,s+3),(s+2,s+4,s+3)])
    mesh('Sward'+str(k),'Turf',v,f)

# Shallow relief stays below the frames and paths. World coordinates match
# the analytic height used for grass roots and planted specimens.
def grid(key,material,w,h,n,m,z):
    a,b=np.meshgrid(np.linspace(-w/2,w/2,n),np.linspace(-h/2,h/2,m))
    c=z(a,b);dy,dx=np.gradient(c,h/(m-1),w/(n-1))
    normals=np.stack([-dx,-dy,np.ones_like(c)],-1);normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
    colour=np.ones_like(normals)
    v=np.concatenate([np.stack([a,b,c],-1),normals,np.stack([a,b],-1),colour],axis=-1)
    s=np.arange(n*m).reshape(m,n)[:-1,:-1].ravel()
    mesh(key,material,v,np.stack([s,s+1,s+n,s+1,s+n+1,s+n],-1))
grid('StarterGround','Ground',104,88,441,521,lambda a,b:-.010+.005*np.sin(a*3+b)*np.cos(2*b)+.004*np.sin(5*b-2*a))
grid('BedEarth','Loam',1,1,97,97,lambda a,b:np.clip((.5-np.maximum(abs(a),abs(b)))*24,0,1)*(.0024*rng.standard_normal(a.shape)+.004*np.sin(35*a)*np.cos(26*b)))
manifest.write_text(json.dumps(scene,separators=(',',':'))+'\n')

# The ProcThreeTree pumpkin has two solid ribbed fruits in the same mesh
# as its vines. Route leaf blades over the shoulders without moving fruit.
path=art/'PumpkinLeaf.zmesh'
raw=zlib.decompress(path.read_bytes()[4:]);n,c=struct.unpack_from('<II',raw)
v=np.frombuffer(raw,offset=8,count=n*11,dtype='<f4').reshape(-1,11).copy()
f=np.frombuffer(raw,offset=8+44*n,dtype='<u4').reshape(-1,3)
edges=coo_matrix((np.ones(c),(f.ravel(),np.roll(f,1,axis=1).ravel())),shape=(n,n))
_,groups=connected_components(edges,directed=False)
counts=np.bincount(groups)
fruit=np.flatnonzero(counts>1000)
assert len(fruit)==2
for part in fruit:
    p=v[groups==part,:3];centre=(p.max(0)+p.min(0))/2
    radius=(p.max(0)-p.min(0))/2
    r=np.linalg.norm((v[:,:2]-centre[:2])/(radius[:2]+.025),axis=1)
    lift=centre[2]+(radius[2]+.014)*np.sqrt(np.clip(1-r*r,0,1))
    leaves=(counts[groups]>=400)&(counts[groups]<1000)&(r<1.1)
    v[leaves,2]=np.maximum(v[leaves,2],lift[leaves])
mesh('PumpkinLeaf','PumpkinLeaf',v,f)
print('Generated cedar boards, loam, five flags, curved lawn fans and pumpkin clearance.')
