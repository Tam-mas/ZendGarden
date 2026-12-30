"""Round ProcThreeTree flower grids after petal_edges.py. Dimensions are metres."""
import json
import zlib

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from petal_edges import grids, assemble, read, write, unit, resize, root

# Target ribs, rows, longitudinal shoulder, rim pleat, curl, and spread.
# Short flowers need fewer sections than flowers with large, folded lips.
profiles = {
    'double': (11,10,.66,.023,.17,1.04),
    'bowl': (13,13,.62,.042,.14,1.12),
    'cup': (13,14,.63,.012,.08,1.11),
    'silk': (15,13,.71,.048,.07,1.07),
    'ray': (9,12,.76,.013,.055,1.04),
    'star': (11,13,.62,.017,.071,1.02),
    'frill': (13,13,.67,.062,.16,1.05),
    'wing': (9,10,.58,.022,.15,1.06),
    'bell': (7,9,.61,.018,.12,1.02),
    'spike': (5,6,.59,.012,.064,1.04),
    'lace': (3,5,.63,.008,.06,1.03),
}
styles = {
    'Dahlia':'double','Peony':'bowl','Poppy':'silk','Zinnia':'ray',
    'Tulip':'cup','Crocus':'cup','Coneflower':'ray','Daisy':'ray',
    'Cosmos':'silk','SweetViolet':'wing','Sunflower':'star',
    'BlackEyedSusan':'ray','Iris':'frill','Daffodil':'star',
    'Cattleya':'frill','Cornflower':'frill','Lupine':'spike',
    'Bluebell':'bell','WoodlandSunflower':'ray','Pea':'wing',
    'LilyOfTheValley':'bell','Foxglove':'bell','SweetPea':'wing',
    'Campion':'silk','Yarrow':'lace','Flannel':'star',
    'ChocolateLily':'star','Snowdrop':'cup','Snapdragon':'wing',
    'Columbine':'bell','Chamomile':'ray',
}
tubes = {'LilyOfTheValley':(19,8),'Foxglove':(13,5),'Columbine':(9,13)}
half_atlas = {'Dahlia','Peony','Tulip','Cattleya'}


def finish(patch,p,closed=False):
    du=np.gradient(p,axis=2)
    if closed:
        p[:,:,-1]=p[:,:,0]
        du[:,:,0]=du[:,:,-1]=p[:,:,1]-p[:,:,-2]
    normal=unit(np.cross(du,np.gradient(p,axis=1)))
    patch[...,:3]=p
    patch[...,3:6]=np.where((np.linalg.norm(normal,axis=-1)<.9)[...,None],
                           unit(patch[...,3:6]),normal)
    patch[...,8:]=np.clip(patch[...,8:],0,1)
    if closed:
        patch[:,:,-1,3:6]=patch[:,:,0,3:6]
        patch[:,:,-1,8:]=patch[:,:,0,8:]
    return patch


def trumpet(grid,key):
    # Preserve the ring closures and the little lobes around the bell.
    grid[:,:,-1,:6]=grid[:,:,0,:6]
    _,h,w,_=grid.shape
    result=resize(grid,h+4,w)
    u=np.linspace(0,1,w)
    width=2*w-1
    patch=resize(result,h+4,width)
    p=CubicSpline(u,result[...,:3],axis=2,bc_type='periodic')(np.linspace(0,1,width))
    if key=='Foxglove':
        x,t=np.meshgrid(np.linspace(0,2*np.pi,width),np.linspace(0,1,h+4))
        spots=np.maximum(0,np.sin(x*7+3*t)*np.cos(t*17+x*2))**5
        patch[...,8:]*=1-.49*spots[...,None]
    return finish(patch,p,True)


def petal(grid,key,style,random):
    n,h,w,_=grid.shape
    cols,rows,shoulder,wave,curl,spread=profiles[style]
    # Reconstruct each edge from a smooth centre and a transverse frame.
    # Keep the point of attachment. Don't amplify noisy old tip normals.
    base=grid[...,:3]
    centre=base.mean(2)
    half=(base[:,:,-1]-base[:,:,0])*.5
    length=np.linalg.norm(np.diff(centre,axis=1),axis=-1).sum(1)[:,None,None]
    radius=np.linalg.norm(half,axis=-1).max(1)[:,None,None]
    t=np.linspace(0,1,rows)
    x,t2=np.meshgrid(np.linspace(-1,1,cols),t)
    def curve(a,sigma):
        smooth=gaussian_filter1d(a,sigma,axis=1,mode='nearest')
        smooth[:,0]=a[:,0]
        return CubicSpline(np.linspace(0,1,h),smooth,axis=1)(t)[:,:,None,:]
    mid=curve(centre,.58)
    # Tips on the older grids sometimes twist through a right angle.
    # Continue the frame from the broad part of the petal instead.
    broad=max(1,int(.60*(h-1)))
    half[:,broad+1:]=half[:,broad:broad+1]
    side=unit(curve(half,1.1))
    if h>=8:
        start=int(.72*(rows-1))
        direction=(mid[:,start]-mid[:,start-2])*.5
        for i in range(start+1,rows):
            mid[:,i]=mid[:,start]+direction*(i-start)

    tangent=unit(np.gradient(mid,axis=1))
    side=unit(side-tangent*(side*tangent).sum(-1,keepdims=True))
    face=unit(np.cross(side,tangent))
    phase=random.uniform(-np.pi,np.pi,(n,1,1))
    bend=random.uniform(-1,1,(n,1,1))
    # A rounded cap begins behind the tip. Map the sides onto an arc,
    # with the last row still wide enough for smooth lighting across it.
    q=np.clip((t2-shoulder)/(1-shoulder),0,1)
    width=(.052+.948*np.sin(np.minimum(1,t2/shoulder)*np.pi*.5)**.86)
    width=width*(1-.69*q**2.45)*radius*spread*(1+.072*bend)
    # Work in physical width as the rows narrow. A rim defined only in UV
    # space can double back at a corner, flipping the last row of normals.
    rim=x*(1-.69*q**2.45)
    depth=(1-np.sqrt(1-.91*rim*rim))*q**2
    cap=np.minimum(radius*.224,length*.085)
    along=length*(.016*bend+.026*np.cos(phase))*t2**2-cap*depth
    folds=wave*np.sin(rim*np.pi*2+phase+1.1*t2)*q**2
    along+=radius*folds*.52
    arch=(.16+.11*np.cos(phase))*rim*rim*np.sin(t2*np.pi)
    roll=arch+curl*q*q*(.5+np.cos(phase))+.12*rim*bend*t2+folds
    if style=='double':
        roll+=.24*rim*rim*t2
    if key=='Campion':
        along-=radius*.24*q**3*np.exp(-x*x*25)
    if key in ('Tulip','Snowdrop'):
        roll+=.15*rim*rim*t2
    lateral=width*x+radius*.095*np.sin(phase)*t2**2
    p=mid+side*lateral[...,None]+tangent*along[...,None]+face*(radius*roll)[...,None]
    result=resize(grid,rows,cols)
    # Keep the original root centre without inheriting reversed root ribs.
    p[:,0]=centre[:,0,None,:]+side[:,0]*x[0,:,None]*np.minimum(radius*.052,length*.021)
    p[:,1:-1]=.19*p[:,:-2]+.62*p[:,1:-1]+.19*p[:,2:]
    # Silk highlights converge towards the throat. Edge colour is independent
    # of how many triangles are used for the rib.
    rib=.5+.5*np.cos(x*19+np.sin(phase+3*t2))
    tint=(.94+.075*rib+.10*np.abs(x)**4+.068*bend+.085*t2)
    if style in ('bell','spike','wing','lace') or key in ('Campion','Flannel','Chamomile','WoodlandSunflower','ChocolateLily','Snowdrop'):
        tint*=.68+.39*t2**.65
    result[...,8:]*=tint[...,None]
    return finish(result,p)


def round_flowers(plant,stage):
    key=plant['id']
    v,ix=read(stage['key'])
    changed=np.zeros(len(v),bool)
    pieces=[]
    for (w,h),ids in grids(v,ix).items():
        if h<3 or w<2:
            continue
        g=v[ids].reshape(-1,h,w,11)
        u,v0=g[:,0,0,6],g[:,0,0,7]
        # Match actual petal regions in the two atlas layouts. An adjacent
        # tile contains the pollen, anthers and seed heads.
        use=((u<.5)&(v0>.5)) if key in half_atlas else ((u>.75)&(v0>.5)&(v0<.75))
        closed=np.linalg.norm(g[:,:,0,:3]-g[:,:,-1,:3],axis=-1).max(1)<1e-5
        tube=tubes.get(key)==(w,h)
        use &= closed if tube else ~closed
        if not use.any():
            continue
        patch=g[use].astype(float)
        rng=np.random.default_rng(zlib.crc32((key+str(w)).encode()))
        pieces.append(trumpet(patch,key) if tube else petal(patch,key,styles[key],rng))
        changed[ids[use]]=True
    if not pieces:
        return
    v,new=assemble(v,ix,changed,pieces)
    # Some original buds have zero normals right at a pole.
    gaps=np.linalg.norm(v[:,3:6],axis=-1)<.97
    if gaps.any():
        from scipy.spatial import cKDTree
        v[gaps,3:6]=unit(v[~gaps,3:6][cKDTree(v[~gaps,:3]).query(v[gaps,:3])[1]])
    write(stage['key'],v,new)
    count=sum(len(g) for g in pieces)
    stage.update(triangles=len(new),bounds=dict(min=v[:,:3].min(0).tolist(),max=v[:,:3].max(0).tolist()),
                 corolla=dict(count=count,style=styles[key],sourceTriangles=len(ix)))
    print(stage['key'],count,len(ix),'->',len(new),flush=True)


if __name__=='__main__':
    path=root/'Content/Garden/growth.json'
    data=json.loads(path.read_text())
    for plant in data['plants']:
        if plant['id'] in styles:
            for stage in plant['stages']:
                if 'corolla' not in stage:
                    round_flowers(plant,stage)
                    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
