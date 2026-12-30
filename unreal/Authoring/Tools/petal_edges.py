"""Sculpt the individual parametric grids exported by ProcThreeTree.

Run after grow_stages.mjs and before starter_catalogue.py. The growth manifest
records baked stages so that partial catalogue regeneration stays repeatable.
"""
import json
import zlib
from collections import defaultdict

import numpy as np
from numpy import pi, sin, cos
from scipy.interpolate import CubicSpline
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from botanical_detail import read, write, faces, unit, root

# The original U column count, V row count and organ type identify a patch.
# Never treat a closed seed capsule, stalk or centre disk as a flat blade.
designs = {
    'Dahlia': {(3,5):'quill',(3,8):'toothed'},
    'Peony': {(5,5):'ruffle',(3,6):'lance'},
    'Zinnia': {(9,8):'spoon',(3,5):'lance'},
    'Coneflower': {(9,13):'ray',(5,18):'toothed'},
    'BlackEyedSusan': {(9,13):'ray',(5,18):'lance'},
    'Cornflower': {(9,13):'fringe',(5,9):'lance'},
    'Cosmos': {(9,13):'scallop'},
    'Daisy': {(9,13):'ray',(5,18):'toothed'},
    'Poppy': {(7,9):'silk'},
    'Tulip': {(7,9):'cup',(7,10):'strap'},
    'Iris': {(9,13):'fall',(5,15):'strap'},
    'Cattleya': {(9,11):'orchid',(29,17):'lip',(9,17):'strap'},
    'Sunflower': {(5,10):'ray',(7,19):'toothed'},
    'SweetViolet': {(5,9):'spoon',(9,9):'spoon'},
    'Daffodil': {(5,8):'star',(5,9):'strap'},
    'Crocus': {(5,13):'cup',(5,10):'cup',(3,9):'strap'},
    'Basil': {(7,9):'quilt',(5,6):'quilt'},
    'Lettuce': {(15,21):'lettuce'},
    'Strawberry': {(9,25):'serrate'},
    'Pepper': {(7,12):'lance'},
    'AutumnFern': {(3,7):'pinna'},
    'Aloe': {(13,21):'aloe'},
    'Houseleek': {(13,17):'rosette'},
    'SnowballEcheveria': {(11,13):'wax'},
    'Jade': {(11,11):'jade'}
}
thick = {'wax','rosette','jade','aloe'}
blades = {'toothed','lance','strap','serrate','quilt','lettuce','pinna'}
# Depth of the central channel, rim curl, edge frequency and fold amplitude.
petals = {
    'quill':(.48,.20,3,.023),'ruffle':(.31,.24,8,.12),
    'spoon':(.20,.18,4,.031),'ray':(.17,.09,4,.043),
    'fringe':(.28,.13,7,.12),'scallop':(.14,.08,6,.063),
    'silk':(.18,.06,9,.078),'cup':(.19,.28,3,.029),
    'fall':(.22,.23,7,.08),'orchid':(.15,.18,6,.064),
    'lip':(.28,.25,12,.113),'star':(.17,.11,3,.039)
}


def grids(v,ix):
    graph=coo_matrix((np.ones(ix.size),(ix.ravel(),ix[:,[1,2,0]].ravel())),shape=(len(v),len(v)))
    _,lab=connected_components(graph,directed=False)
    groups=defaultdict(list)
    counts=np.bincount(lab)
    for ids in np.split(np.argsort(lab,kind='stable'),np.cumsum(counts)[:-1]):
        # Each export grid starts a new row at the same U.
        starts=np.flatnonzero(v[ids,6]==v[ids[0],6])
        if len(starts)<2 or starts[1]<2 or len(starts)*starts[1]!=len(ids):
            continue
        w=int(starts[1])
        groups[(w,len(starts))].append(ids)
    return {key:np.asarray(value) for key,value in groups.items()}


def assemble(v,ix,changed,patches):
    # Untouched organs retain their exact original triangles and winding.
    mask=changed[ix]
    assert (mask==mask[:,:1]).all()
    remap=np.cumsum(~changed)-1
    points=[v[~changed]]
    indices=[remap[ix[~mask[:,0]]]]
    count=len(points[0])
    for patch in patches:
        n,h,w,_=patch.shape
        points.append(patch.reshape(-1,11))
        indices.append(faces(n,h,w)+count)
        count+=n*h*w
    return np.concatenate(points),np.concatenate(indices)


def resize(grid,h,w):
    for axis,n in [(2,w),(1,h)]:
        if grid.shape[axis]!=n:
            grid=CubicSpline(np.linspace(0,1,grid.shape[axis]),grid,axis=axis)(np.linspace(0,1,n))
    return grid


def carve(grid,style,random,opening):
    n,h,w,_=grid.shape
    if style in petals:
        grid=resize(grid,max(h,10 if style=='quill' else 16),max(w,9 if style=='quill' else 15))
    elif style in blades and style!='pinna':
        grid=resize(grid,max(h,31 if style in ('serrate','lettuce') else 16),max(w,13))
    elif style in thick and style!='jade':
        grid=resize(grid,max(h,23),max(w,17))
    n,h,w,_=grid.shape
    x,t=np.meshgrid(np.linspace(-1,1,w),np.linspace(0,1,h))
    phase=random(0,2*pi,(n,1,1))
    twist=random(-1,1,(n,1,1))
    edge=abs(x)
    pos=grid[...,:3].copy()
    rgb=grid[...,8:].copy()
    normal=unit(grid[...,3:6])
    centre=pos[:,:,w//2:w//2+1]
    across=pos-centre
    span=np.linalg.norm(np.ptp(pos,axis=(1,2)),axis=-1)[:,None,None]
    if style in thick:
        # Sealed, fleshy leaves. All radial functions must agree at ±pi.
        theta=x*pi
        ridge=cos(2*theta)**6
        rim=abs(cos(theta))**8
        blush={'wax':.36,'rosette':.82,'jade':.39,'aloe':.08}[style]
        tint=np.clip(t**4*(.7+.5*cos(phase))+rim*t*.45,0,1)*blush
        centre=pos[:,:,:-1].mean(2,keepdims=True)
        pos+=(pos-centre)*((.083*sin(5*theta+t*3+phase)+.047*ridge)*sin(t*pi))[...,None]
        pos[...,2]+=span*t**2*(.073*twist+.046*cos(phase+5*t))
        if style=='aloe':
            spot=(.5+.5*cos(theta*7+phase+18*t))**16*(.5+.5*sin(20*t+phase))**8
            rgb+=spot[...,None]*np.array([.069,.079,.021])
        if style=='wax':
            rgb=rgb*[.57,.79,.93]+np.array([.014,.036,.058])
        rgb=rgb*(1.-tint[...,None])+np.array([.41,.032,.046])*tint[...,None]
        rgb*=((.39+.64*t**.62)*(1.+.14*cos(phase)))[...,None]
    elif style in blades:
        teeth={'serrate':13,'toothed':10,'quilt':7,'lance':6,'lettuce':8}.get(style,4)
        vein=t*teeth-edge*(1.08-.33*edge)+twist*.34
        secondary=np.exp(-((vein-np.round(vein))*7)**2)
        midrib=np.exp(-x*x*114)
        serration={'serrate':.19,'toothed':.122,'lettuce':.151,'quilt':.066}.get(style,.019)
        bite=np.exp(-((t-.51-.31*twist)*26)**2)*(x*twist>.57)*edge**5
        pos+=across*((serration*(.33-abs(2*(vein-np.floor(vein)) -1))*edge**2-.14*bite)*sin(t*pi))[...,None]
        lift=.017*midrib+.011*secondary-.028*x*x+.031*x*twist+.016*sin(8*t+phase)*edge
        if style=='lettuce':
            lift+=edge**2*(.058*cos(35*t+phase)+.027*sin(46*t+x))
        if style=='strap':
            lift+=.034*edge**2+.041*x*sin(t*4+phase)
        pos+=normal*(span*sin(t*pi)*lift)[...,None]
        pos[...,2]+=span*(.052*twist-.046)*t*t
        pale=.19*midrib+.084*secondary*(1.-edge)+.09*edge**6
        rgb*=((.51+.51*t**.45+.14*cos(phase)+pale)*(1-.33*bite))[...,None]
        rgb+=((midrib*.017+secondary*.005)*sin(pi*t))[...,None]*[.79,1.,.25]
        rgb+=bite[...,None]*[.052,.019,.004]
    else:
        channel,curl,flutes,wave=petals[style]
        flute=sin(x*pi*flutes+phase+.81*t)
        vein=cos(19*x+.7*sin(t*4+phase))**8
        # Narrow, folded throats become looser and asymmetric at the margin.
        lift=channel*edge**2*sin(t*pi)*.32+curl*t**3*(.48+.34*twist)
        lift+=wave*flute*(.08+.46*edge**2)*t+.063*twist*x*t
        lift+=.022*vein*sin(pi*t)-.028*sin(t*pi)
        if style=='quill':
            lift+=.082*t*t+.049*edge**3
        if style=='fall':
            lift-=.133*t**3
        pos+=normal*(lift*span*opening*t)[...,None]
        pos+=across*((.09*twist+.084*flute*edge**2)*t)[...,None]
        pos-=(pos-pos[:,0:1])*((.075*edge**2+.04*flute+.024*sin(phase))*t**5)[...,None]
        rgb*=((.30+.63*t**.64+.12*vein+.16*cos(phase))*(.91+.075*x))[...,None]
        rgb+=np.array([.048,.019,.006])*((1.-t)**3)[...,None]
        if style in ('fall','lip','orchid'):
            throat=(np.exp(-x**2*9)*sin(t*pi)**3)[...,None]
            rgb=rgb*(1-.48*throat)+throat*np.array([.46,.179,.018])
        if style=='quill':
            rgb*=np.array([1.03,.39,.63])
        if style=='ruffle':
            rgb*=np.array([1.,.56,.67])
    # The welded seam of a thick leaf needs one shared tangent and normal.
    du=np.gradient(pos,axis=2)
    if style in thick:
        pos[:,:,-1]=pos[:,:,0]
        du[:,:,0]=du[:,:,-1]=pos[:,:,1]-pos[:,:,-2]
        rgb[:,:,-1]=rgb[:,:,0]
    new=unit(np.cross(du,np.gradient(pos,axis=1)))
    # At a tapered tip the original surface may collapse to a point.
    new=np.where((np.linalg.norm(new,axis=-1)<.95)[...,None],normal,new)
    if style in thick:
        new[:,:,-1]=new[:,:,0]
    return np.concatenate([pos,new,grid[...,6:8],np.clip(rgb,0,1)],axis=3)


def ambient(key,v,ix,groups):
    # Keep every plant and every stem. Sample whole ribs along each blade.
    # Retain closed seed cups and enough sides on stems for a rounded silhouette.
    changed=np.zeros(len(v),bool)
    patches=[]
    for (w,h),ids in groups.items():
        if w*h<10:
            continue
        grid=v[ids].reshape(-1,h,w,11)
        tube=np.linalg.norm(grid[:,:,0,:3]-grid[:,:,-1,:3],axis=-1).max()<1e-5
        nw=min(w,5 if tube else 3 if w>=5 else 2)
        nh=min(h,5 if h>=8 else 3)
        if w<=nw and h<=nh:
            continue
        # A pinna is wide at mid-span. Keep the kink on its central rib.
        if w==3 and key in ('Grass','Fern'):
            nw=3
            nh=4 if key=='Grass' else 3
        patch=grid[:,np.linspace(0,h-1,nh).round().astype(int)]
        patch=patch[:,:,np.linspace(0,w-1,nw).round().astype(int)]
        patches.append(patch)
        changed[ids]=True
    vertices,faces_=assemble(v,ix,changed,patches)
    write('Field'+key+'Leaf',vertices,faces_)
    print(key,'border',len(ix),'->',len(faces_),flush=True)


def underlight(v,ix):
    # Bake local occlusion from area-weighted samples of the actual canopy.
    # Smooth 3D density avoids discontinuities across adjacent petal grids.
    p=v[:,:3]
    tri=p[ix]
    area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
    if not area.sum():
        return
    dist=np.clip(np.ptp(p[:,2])*.083,.012,.072)
    # Sum area into an object-space voxel volume, then convolve a small upper
    # hemisphere. Cost is paid once at authoring time, even for dense ferns.
    from scipy.ndimage import gaussian_filter, map_coordinates
    cell=dist*.24
    xyz=(p-p.min(0))/cell+9
    centres=xyz[ix].mean(axis=1).round().astype(int)
    volume=np.zeros(np.ceil(xyz.max(0)).astype(int)+10)
    np.add.at(volume,tuple(centres.T),area/cell**2)
    sigma=2.9
    volume=gaussian_filter(volume,sigma)*sigma*2.5066
    cover=map_coordinates(volume,(xyz+[0,0,2.8]).T,order=1)
    shade=np.clip(cover-.52,0,3.8)
    v[:,8:]*=np.exp(-.24*shade[:,None]*[1.,.84,1.12])


def sculpt(key,stage,index):
    v,ix=read(stage['key'])
    groups=grids(v,ix)
    if index==2 and key in ('Daisy','Cosmos'):
        ambient(key,v,ix,groups)
    edits=defaultdict(int)
    changed=np.zeros(len(v),bool)
    patches=[]
    for (w,h),style in designs[key].items():
        ids=groups.get((w,h))
        if ids is None:
            continue
        grid=v[ids].reshape(-1,h,w,11)
        # Some stages have stalk tubes with the same resolution as petals.
        width=np.linalg.norm(grid[:,:,0,:3]-grid[:,:,-1,:3],axis=-1).max(1)
        use=(width<.00001) if style in thick else (width>.0001)
        ids=ids[use]
        if not len(ids):
            continue
        grid=grid[use]
        assert np.allclose(grid[:,:,:,6],grid[:,0:1,:,6]),stage['key']
        assert np.allclose(grid[:,:,:,7],grid[:,:,0:1,7]),stage['key']
        random=np.random.default_rng(zlib.crc32((key+style+str(h)).encode())).uniform
        patches.append(carve(grid.astype(float),style,random,(.37,.69,1)[index]))
        edits[style]+=len(ids)
        changed[ids]=True
    v,ix=assemble(v,ix,changed,patches)
    # Some original violet buds have zero normals at their poles.
    gaps=np.linalg.norm(v[:,3:6],axis=1)<.97
    if gaps.any():
        from scipy.spatial import cKDTree
        neighbours=cKDTree(v[~gaps,:3]).query(v[gaps,:3])[1]
        v[gaps,3:6]=unit(v[~gaps,3:6][neighbours])
    underlight(v,ix)
    write(stage['key'],v,ix)
    stage.update(triangles=len(ix),bounds=dict(min=v[:,:3].min(0).tolist(),max=v[:,:3].max(0).tolist()),
                 sculpture=dict(organs=dict(edits),occlusion=True))
    print(stage['key'],dict(edits),len(ix),flush=True)


if __name__=='__main__':
    folder=root/'Content/Garden'
    data=json.loads((folder/'growth.json').read_text())
    layout=json.loads((folder/'layout.json').read_text())
    for k in ('Grass','Fern','Lavender','Daisy','Cosmos'):
        layout['surfaces']['Field'+k+'Leaf']=k+'Leaf'
        if k not in designs:
            v,ix=read(k+'Leaf')
            ambient(k,v,ix,grids(v,ix))
    for plant in data['plants']:
        key=plant['id']
        if key in designs:
            for i,stage in enumerate(plant['stages']):
                if 'sculpture' not in stage:
                    sculpt(key,stage,i)
                    (folder/'growth.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    (folder/'layout.json').write_text(json.dumps(layout,separators=(',',':')))
