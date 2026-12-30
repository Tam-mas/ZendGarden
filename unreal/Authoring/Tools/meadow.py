"""Create seamless short grass, path aggregate and broken earth for the Unreal garden."""
import json
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
from joinery import unit, art, surface, root, save

rng=np.random.default_rng(36214)
rand=rng.uniform
N=1024
y,x=np.mgrid[:N,:N]


def noise(radius):
    a=gaussian_filter(rng.standard_normal(x.shape),radius,mode='wrap')
    return a/a.std()


def maps(key,colour,h,roughness):
    dy,dx=[np.roll(h,1,k)-np.roll(h,-1,k) for k in (0,1)]
    n=unit(np.stack([dx,-dy,2*np.ones_like(x)],-1))
    ambient=np.clip(231+28*(h-gaussian_filter(h,4,mode='wrap')),130,255)
    for name,a in [('Color',colour),('Normal',127.5+127.5*n),
                   ('ORM',np.stack([ambient,roughness,0*x],-1))]:
        Image.fromarray(a.clip(0,255).astype(np.uint8)).save(art/(key+name+'.png'))


def lawn():
    # Layers of tapered, curved blades follow patches of bent turf. Paint
    # stems and their shadows through the tile boundary with wrapped indices.
    lush=noise(30)
    base=4.7*noise(6)+6*noise(1.4)+4*noise(.36)
    c=np.array([69.,86.,42.])+base[...,None]+lush[...,None]*[-2,4,2]
    h=.14*noise(2)+.17*noise(7)
    lay=noise(16)
    for layer in range(12):
        a,b=rng.integers(N,size=(2,4048,1))
        angle=lay[a,b]*2.1+rand(-1.76,1.76,a.shape)
        t=np.linspace(0,1,36)
        length=rand(5,31,a.shape)
        r=rand(-.35,.35,a.shape)*t*t*length
        side=t*length
        i=np.rint(a+side*np.cos(angle)-r*np.sin(angle)).astype(int)%N
        j=np.rint(b+side*np.sin(angle)+r*np.cos(angle)).astype(int)%N
        dry=rand(0,1,a.shape)**5
        tone=rand(.62,1.24,a.shape)*(.58+.6*t+.059*layer)
        leaf=(np.array([82.,111.,48.])+dry[...,None]*[52,1,8])*tone[...,None]
        c[(i+1)%N,j]*=.73
        c[i,j]=leaf
        h[i,j]=tone*.49
        c[(i+1)%N,j]+=leaf*.091
    # Damp pockets of fine moss creep into the shorter grass.
    state=rng.bit_generator.state
    spores=noise(.84)
    mat=np.clip((noise(23)+.33*noise(5)+.15*spores-1.02)*1.19,0,.91)
    cushion=np.array([63,83,28])+(8*spores+7*noise(2))[...,None]
    c=c*(1-mat[...,None])+cushion*mat[...,None]
    h=h*(1-mat)+mat*(.34+.18*spores)
    rng.bit_generator.state=state
    c=gaussian_filter(c,(.39,.39,0),mode='wrap')
    maps('Ground',c,gaussian_filter(h,.59,mode='wrap'),221+noise(3)*8)


def gravel():
    # Rounded aggregate in a sandy matrix. Preserve a little dark grout.
    warp=noise(1.6)
    centres=rand(0,N,(16250,2))
    d,idx=cKDTree(centres,boxsize=N).query(np.stack([x+.48*warp,y+.42*noise(1.4)],-1),k=2)
    edge=np.clip((d[:,:,1]-d[:,:,0])*.33,0,1)
    dome=np.exp(-.021*d[:,:,0]**2)*np.sqrt(edge)
    stone=rand(-36,35,(len(centres),1))[idx[:,:,0]]
    grit=noise(.39)*11+noise(6)*5
    c=np.array([125.,111.,93.])+grit[...,None]+stone
    c+=dome[...,None]*[26,28,29]
    maps('Gravel',c,dome*1.3+grit*.021,235-28*dome)


def loam():
    # Soil crumbs, sand, pale perlite and torn threads of compost.
    s=noise(.46)
    dirt=noise(3)
    chunks=noise(6.4)
    coarse=noise(16)
    p=np.maximum(0,dirt*.61+chunks*.33+coarse*.28+s*.16)
    mineral=np.clip((noise(1.85)-2.05)*1.6,0,1)
    pale=np.clip((noise(.78)-1.77)*1.9,0,1)
    h=.44*dirt+.139*s+.36*chunks+1.1*p+.44*coarse+mineral*1.4+.44*pale
    c=np.array([75.,51.,37.])+(11*s+6*dirt+6*chunks+21*p)[...,None]
    c+=mineral[...,None]*[76,76,68]+pale[...,None]*[24,29,31]
    for _ in range(2):
        a,b=rng.integers(N,size=(2,710,1))
        theta=rand(0,6.28,a.shape)
        t=np.linspace(0,1,24)
        d=rand(4,19,a.shape)*t
        i=(a+d*np.cos(theta)+np.sin(t*4)).astype(int)%N
        j=(b+d*np.sin(theta)+1.25*np.sin(t*5)).astype(int)%N
        c[i,j]=np.array([136.,96.,64.])*rand(.58,1.24,(*a.shape,1))
        h[i,j]+=.5
    maps('Loam',c,gaussian_filter(h,.63,mode='wrap')*.66,237-23*mineral-10*p)


def blades(k):
    # Arching three-triangle blades and short fine turf mixed in the same fan.
    from botanical_detail import write
    count=33+7*k
    n=count*6
    origin=np.repeat(rand(-.18,.18,(count,1,2)),6,axis=0)
    angle=np.repeat(rand(0,6.28,(count,1)),6,axis=0)+rand(-2.7,2.7,(n,1))
    h=rand(.029,.087,(n,1))*(1+.065*k)
    h[::3]*=.52
    h[1::4]*=.38
    width=rand(.00094,.0031,(n,1))
    lean=rand(.52,1.63,(n,1))
    t=np.array([0,0,.56,.56,1])
    side=np.array([-1,1,-1,1,0])*width*(1-.62*t)
    u=.003+h*lean*t**1.62
    z=h*(1.86*t-.96*t*t)-.006
    dx,dy=np.cos(angle),np.sin(angle)
    p=np.stack([origin[:,:,0]+dx*u-dy*side,origin[:,:,1]+dy*u+dx*side,z],-1)
    normal=unit(np.stack([-dx*(1-.86*t),-dy*(1-.86*t),.65+0*dx+t],-1))
    rgb=rand(.55,1.31,(n,1,1))*np.array([.047,.111,.016])*(.21+.91*t[:,None])
    rgb[::9]*=[1.76,1.09,1.34]
    v=np.concatenate([p,normal,p[:,:,:2],rgb],-1)
    # Split the outer quad at the cross-section.
    faces=np.arange(n)[:,None]*5+[0,2,1,1,2,3,2,4,3]
    write('Sward'+str(k),v.reshape(-1,11),faces)


def root_mounds():
    # Reuse the physical loam material. Uneven skirts sink under the bed.
    path=root/'Content/Garden/scenery.json'
    scene=json.loads(path.read_text())
    a,t=np.meshgrid(np.linspace(0,2*np.pi,27),np.linspace(.006,1,7))
    for i in range(3):
        r=.118*t*(1+.105*np.sin(5*a+i)+.045*np.cos(9*a+t*2))
        z=.009*(1-t*t)+.003*np.sin(6*a+t*3)*t+.0035*np.sin(np.pi*t*2)-.022*t**4
        p=np.stack([r*np.sin(a),r*np.cos(a),z],-1)
        surface('Loam',p,(.61+.39*t)[...,None])
        k=f'RootEarth{i}'
        save(k,'',True)
        scene['surfaces'][k]='Loam'
    path.write_text(json.dumps(scene,separators=(',',':'))+'\n')


if __name__=='__main__':
    lawn()
    gravel()
    loam()
    state=rng.bit_generator.state
    for k in range(5):
        blades(k)
    rng.bit_generator.state=state
    for k in range(5):
        # Advance the original stream to keep the existing soil mounds.
        count=24+6*k
        rng.random(count*3+count*6*5)
    root_mounds()
    from ground_layers import carpet
    for k in range(5):
        carpet(k)
