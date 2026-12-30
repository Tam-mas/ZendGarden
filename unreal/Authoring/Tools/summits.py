"""Build the four long views from USGS 3DEP one-third arc-second DEMs.

These are scaled pieces of real topography assembled around a fictional
valley. Only the offline authoring step uses the GeoTIFFs. See Docs/Summits.md.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from joinery import art, surface, save, unit

# Source tile, landmark coordinates, bearing looking into the mountains,
# width, depth ahead of and beyond the landmark, valley floor, vertical scale.
VIEWS = (
    ('n38w120',-119.637,37.733,-25, 5360,1260,1580,1190,.196), # El Capitan
    ('n37w119',-118.2921,36.5787,-90, 12300,8150,3090,2420,.118), # Mount Whitney
    ('n44w111',-110.80236,43.74125,-88, 11600,6220,3560,2170,.119), # Grand Teton
    ('n38w120',-119.5349,37.746,135, 6180,2360,1440,1320,.157), # Half Dome
)
W,H=8192,512
# Radius in metres. All angles use the pre-import right / forward axes.
NEAR,FAR=335,945
MODE=('nearest','wrap')


def ease(a):
    a=np.clip(a,0,1)
    return a*a*(3-2*a)


def survey(directory):
    # Each quarter starts in the next valley. Overlap the outer shoulders
    # without blurring the exposed profiles in the centre of the view.
    a=np.arange(W)*360/W
    t=np.linspace(0,1,H)[:,None]
    z=np.zeros((H,W),np.float32)
    snowbelt=np.zeros(W)
    for index,(key,lon,lat,angle,width,front,back,floor,rise) in enumerate(VIEWS):
        data=np.load(Path(directory)/(key+'.npz'))
        u=((a-20-index*90+180)%360-180)/90
        cols=np.nonzero(abs(u)<.6)[0]
        q=u[cols]
        alpha=ease((.6-abs(q))/.2)
        bearing=np.radians(angle)
        side=q*width
        deep=t*(front+back)-front
        east=side*np.cos(bearing)+deep*np.sin(bearing)
        north=deep*np.cos(bearing)-side*np.sin(bearing)
        i=(lon-data['lon']+east/(111320*np.cos(np.radians(lat))))*10800
        j=(data['lat']-lat-north/111100)*10800
        dem=data['z']
        assert i.min()>0 and i.max()<dem.shape[1]-1 and j.min()>0 and j.max()<dem.shape[0]-1,key
        h=map_coordinates(dem,[j,i],order=1)
        # Let the saddles fall between distinct ranges. Remove the front
        # cut of the DEM under the intervening wooded slopes.
        z[:,cols]+=alpha*np.maximum((h-floor)*rise,0)*(1-.28*ease((abs(q)-.29)/.19))
        if index in (1,2):
            snowbelt[cols]+=alpha
    z*=ease(t/.24)*ease((1-t)/.165)
    return z-6,snowbelt.astype('f')


def shadows(z):
    # The distant terrain stays out of the virtual shadow maps. Trace a
    # broad occlusion cone towards the sunny sky over the garden instead.
    j,i=np.indices(z.shape,dtype='f')
    r=NEAR+j*((FAR-NEAR)/(H-1))
    a=i*(np.pi*2/W)
    x,y=r*np.sin(a),r*np.cos(a)
    shade=np.zeros_like(z)
    for step in (5,11,19,33,52,77,110,153,209,278):
        sx,sy=x+step*.92,y-step*.39
        v=(np.hypot(sx,sy)-NEAR)*((H-1)/(FAR-NEAR))
        u=np.arctan2(sx,sy)*(W/(2*np.pi))%W
        alt=map_coordinates(z,[v,u],order=1,mode='nearest')
        shade=np.maximum(shade,(alt-z)/step)
    return ease((shade-.48)/.65)


def warp(z,shade):
    # DEM cells on a near-vertical wall cover far more surface than cells
    # in the basin. Give the cliff faces their share of vertices and texels.
    dr=(FAR-NEAR)/(H-1)
    slope=np.diff(gaussian_filter(z,(.7,.9),mode=MODE),axis=0)/dr
    cost=gaussian_filter(np.hypot(1,slope),(1.1,4.5),mode=MODE)
    arc=np.concatenate([np.zeros_like(z[:1]),cost.cumsum(0)])
    arc/=arc[-1:]
    span=np.linspace(0,1,H)
    rows=np.arange(H)
    v=np.array([np.interp(span,c,rows) for c in arc.T],dtype='f').T.copy()
    uv=[v,np.broadcast_to(np.arange(W,dtype='f'),v.shape)]
    def sample(f):return map_coordinates(f,uv,order=1)
    return NEAR+v*dr,sample(z),sample(shade)


def relief(r,z):
    a=np.arange(W,dtype='f')*(2*np.pi/W)
    p=np.stack([r*np.sin(a),r*np.cos(a),z],axis=-1)
    u=(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1))*.5
    return p,unit(np.cross(u,np.gradient(p,axis=0)))


def paint(r,z,shadow,belt):
    # Broad colour follows the relief. Sample it onto the final vertices.
    rng=np.random.default_rng(9281)
    j,i=np.indices(z.shape,dtype='f')
    def field(width,depth):
        src=rng.standard_normal((H//depth,W//width),dtype=np.float32)
        return map_coordinates(src,[j/depth,i/width],order=3,mode='grid-wrap')
    bedding=field(32,12)
    wash=field(14,73)+.62*field(5,51)
    grain=field(2,2)
    chip=rng.standard_normal(z.shape,dtype=np.float32)
    _,normal=relief(r,z)
    up=normal[...,2]
    # Exposed granite carries long water stains. Break the tilted strata
    # along two intersecting sets of joints, with brighter chipped edges.
    fault=field(10,34)+.15*bedding+.06*grain
    vein=field(29,5)+.23*field(12,9)+.07*grain
    seam=np.exp(-8*np.minimum(abs(fault),abs(vein)))
    wet=ease(wash*.43-.08)*ease((.79-up)*5)
    pocket=gaussian_filter(z,(5,10),mode=MODE)-z
    gully=gaussian_filter(z,(15,31),mode=MODE)-z
    cavity=np.clip(.97-.027*pocket-.008*gully,.42,1.06)
    facet=.92+.12*bedding+.063*grain+.052*chip-.32*seam-.36*wet+.077*np.tanh(5*fault)
    granite=np.array([.445,.406,.354],dtype='f')+belt[None,:,None]*np.array([-.26,-.18,-.057],dtype='f')
    c=granite*facet[...,None]
    # Dark conifer spurs alternate with light debris fans in the drainages.
    bare=ease((.63-up)*4+.11*chip+.13*grain)
    fans=ease((.04+.048*gully+.074*pocket+.085*bedding))*ease((up-.38)*4)
    height=z+4*grain+2*chip+9*bedding
    scrub=(1-bare)*(1-fans)*ease((161-height)/56)
    c+=(np.array([.75,.718,.66],dtype='f')-c)*(.51*fans)[...,None]
    pine=np.array([.066,.129,.108],dtype='f')*(.89+.18*grain+.22*chip)[...,None]
    c+=(pine-c)*scrub[...,None]
    # Accumulation is deepest on sheltered benches and in gullies. Sheer
    # ribs remain exposed even when the neighbouring cirque fills.
    snow=ease((height-125+1.8*pocket+.88*gully)/24)*ease((up-.21+.049*grain)*4.3)*belt
    c+=(np.array([.994,.998,1],dtype='f')-c)*snow[...,None]
    shade=shadow*(1-.28*snow)
    c*=(np.clip(cavity,.5,1)**.81)[...,None]
    c*=1-shade[...,None]*np.array([.51,.425,.27],dtype='f')
    return c


def granite():
    # Repeat only the fine detail. Three families of rock joints meet at
    # offsets, with oxidised stains following the more vertical fractures.
    rng=np.random.default_rng(1742)
    h,w=1024,2048
    y,x=np.indices((h,w),dtype='f')
    def field(k,j):
        src=rng.standard_normal((j,k),dtype=np.float32)
        return map_coordinates(src,[y*j/h,x*k/w],order=3,mode='grid-wrap')
    grain=field(572,322)
    flakes=field(149,116)
    b=field(41,35)
    r=field(15,8)
    chip=grain*.17+flakes*.29+b*.44+r*.64
    fault=field(34,8)+.25*chip
    band=field(13,37)+.33*chip
    split=field(66,23)+.18*chip
    margin=np.minimum(abs(fault),np.minimum(abs(band),abs(split)))
    crack=np.exp(-13*margin)
    edge=np.tanh(8*band)+.68*np.tanh(9*fault)
    stain=ease(.09+.6*field(126,8)+.42*fault)
    chip+=rng.standard_normal((h,w),dtype=np.float32)*.41
    colour=.836+.062*chip+.038*edge-.112*stain-.29*crack+.065*grain
    c=colour[...,None]+np.array([.027,.002,-.024],dtype='f')*b[...,None]
    depth=.47*chip+.63*edge-.88*crack
    def slope(axis):
        return .5*(np.roll(depth,-1,axis=axis)-np.roll(depth,1,axis=axis))
    n=unit(np.stack([-slope(1),slope(0),np.full_like(x,1.75)],-1))
    for name,img in [('Color',c),('Normal',n*.5+.5)]:
        Image.fromarray(np.round(np.clip(img,0,1)*255).astype('uint8')).save(art/('Summit'+name+'.png'))


def build(scene,directory):
    z,belt=survey(directory)
    r,z,shade=warp(z,shadows(z))
    colours=paint(r,z,shade,belt)
    granite()
    # Sixteen independently culled sectors share identical edge vertices,
    # normals and one wrap-safe UV strip, including the seam due east.
    rows=np.linspace(0,H-1,161).round().astype(int)
    p,n=relief(r[rows],z[rows])
    p=p[:,::2].copy()
    n=n[:,::2].copy()
    cols=p.shape[1]
    # A face at the very lip of a cliff can point away from the averaged
    # normal. Tilt each affected vertex only as far as needed for all six
    # incident faces. Work on the joined ring before cutting the wedges.
    left,right=p[:-1],np.roll(p[:-1],-1,axis=1)
    below,diagonal=p[1:],np.roll(p[1:],-1,axis=1)
    for face,corners in (
        (np.cross(right-left,below-left),((0,0),(0,1),(1,0))),
        (np.cross(below-diagonal,right-diagonal),((1,0),(0,1),(1,1)))):
        assert np.all(face[...,2]>0)
        for row,col in corners:
            normal=n[row:row+len(face)]
            f=np.roll(face,col,axis=1)
            limit=-(normal[...,:2]*f[...,:2]).sum(-1)/f[...,2]
            normal[...,2]=np.maximum(normal[...,2],limit+.01)
    n=unit(n)
    # Measure UV distance along the actual cliff, including the back of
    # each ridge. A signed height projection folds at the crest and leaves
    # degenerate tangents. Smooth across the wrap before dividing sectors.
    u=np.arange(cols)/cols
    span=np.linalg.norm(np.diff(p,axis=0),axis=2)
    arc=np.concatenate([np.zeros_like(span[:1]),span.cumsum(axis=0)])
    v=-gaussian_filter(arc,(0,2.5),mode=MODE)/59+.145*np.sin(24*np.pi*u)
    colours=colours[rows,::2]
    for k in range(16):
        first=k*cols//16
        indices=np.arange(first,first+cols//16+1)
        uv=np.stack([np.broadcast_to(indices*32/cols,(len(rows),len(indices))),v[:,indices%cols]],-1)
        name='Valley'+str(k+3)
        surface('Summit',p[:,indices%cols],colours[:,indices%cols],uv,n[:,indices%cols])
        save(name,'',True)
        scene['surfaces'][name]='Summit'
        scene['instances'].append([name,0,0,0,1,0])
    print('Summit sectors',cols,'x',len(rows),'peak',round(z.max()))
