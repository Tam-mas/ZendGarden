"""Shape a forest basin, a broken limestone shoulder and distant alpine peaks.
Run after highlands.py and ground_layers.py with the survey cache directory.
Uses their ProcThreeTree atlas. See Docs/Summits.md.
"""
import argparse
import json
import summits
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image
from joinery import art, root, save, surface, unit

rng=np.random.default_rng(28975)
rand=rng.uniform
field=rand(-1.,1.,(512,512))
tau=np.pi*2


def noise(x,y,scale,seed=0):
    return map_coordinates(field,[y/scale+33*seed,x/scale+57*seed],order=3,mode='grid-wrap')


def texture():
    # Stone grain follows the beds of sediment. Periodic noise keeps mips seamless.
    y,x=np.mgrid[:1024,:1024]/1024
    def layer(k,j):
        return map_coordinates(field[:j,:k],[y*j,x*k],order=3,mode='grid-wrap')
    r=layer(6,5)+.54*layer(21,17)+.25*layer(52,46)+.12*layer(121,106)
    # Oblique joint sets intersect great dipping beds. Break the regular
    # spacing with warped, tiled coordinates and chipped edges.
    a=x+.009*r
    b=y+.016*r+.018*layer(7,2)
    bands=np.sin(tau*(b*7+a*2))
    joints=np.minimum(abs(np.sin(tau*(a*4-b*2+.24*layer(9,5)))),
                      abs(np.cos(tau*(a*2+b*3+.14*layer(4,8)))))
    splits=np.exp(-joints*11)*np.clip(.72+layer(9,12),0,1)
    grain=.58*layer(65,113)+.38*layer(182,255)+.15*layer(395,492)
    creases=np.exp(-np.abs(bands)*13)
    # Joint-bounded rock facets at two scales, with chipped margins.
    # The nearest two cell distances give the distance to a crack.
    def blocks(k,j,seed):
        u=a*k+.21*r
        v=b*j+.25*r
        i0,j0=np.floor(u).astype(int),np.floor(v).astype(int)
        first=np.full_like(x,10.)
        second=first.copy()
        colour=np.zeros_like(x)
        for di in (-1,0,1):
            for dj in (-1,0,1):
                i,h=i0+di,j0+dj
                key=(h%j+seed,i%k)
                du=u-i-.5+.42*field[key]
                dv=v-h-.5+.42*field[seed+h%j,70+i%k]
                d=du*du+dv*dv
                colour=np.where(d<first,field[seed+h%j,112+i%k],colour)
                second=np.minimum(second,np.maximum(d,first))
                first=np.minimum(first,d)
        edge=np.exp(-10*(second-first))
        return colour*(1-edge)-1.1*edge
    joint=blocks(6,10,17)+.46*blocks(22,31,37)
    h=r*5+bands*2-creases*2.2+grain*.68-3.4*splits+joint*4
    value=144+17*r+8*bands-14*creases+16*grain-28*splits+38*joint
    c=value[...,None]*[1.,1.008,.975]
    n=unit(np.stack([-np.gradient(h,axis=1),np.gradient(h,axis=0),np.full_like(x,2.1)],-1))
    for suffix,img in [('Color',c),('Normal',(n+1)*127.5)]:
        Image.fromarray(img.clip(0,255).astype(np.uint8)).save(art/('Ridge'+suffix+'.png'))


def crowns():
    # A curved screen plus a shorter offset fan at the base. Keep the pine
    # and spruce taper distinct, with smaller saplings near the timberline.
    for i,tile in enumerate((0,1,1,2,3)):
        width=[4.75,4.2,6.3,7.4,6.9][i]
        height=[13.9,11.6,11.1,8.7,10.1][i]
        for layer in range(2):
            u,v=np.meshgrid(np.linspace(-.5,.5,4),np.linspace(0,1,3))
            w=width*(1 if layer==0 else .70)
            # Separate the companion sapling from the parent silhouette.
            x=w*u+layer*w*(.49 if i%2 else -.59)+v*v*width*(i-2)*.022
            y=w*(.72*u*u-.09+layer*(.4*u+.12))
            p=np.stack([x,y,v*height*(1-(.26+.061*i)*layer)-.68],-1)
            uv=np.stack([(tile+layer)%2+.5+u*.984,tile//2+.994-v*.988],-1)*.5
            n=unit(np.stack([u*.91,-.44+u*.47,.62+v*.43],-1))
            c=(.34+.48*v[...,None])*np.array([[.79,.96,.91],[.68,.84,.83],[.71,.85,.78],
                                             [.85,.91,.66],[.91,.89,.59]])[i]
            surface('HillsideLeaf',p,c,uv,n)
        save(f'Slope{i}Plumage','',True)


def ridge(scene,ring,start,width,height):
    # Periodic world-space sampling keeps lighting continuous through north.
    n,m=[(704,69),(1152,94)][ring]
    a,t=np.meshgrid(np.linspace(0,tau,n+1),np.linspace(0,1,m))
    radius=start+width*t+width*.066*np.sin(5*a+ring)+width*.036*np.sin(11*a+2*t)
    x,y=radius*np.sin(a),radius*np.cos(a)
    # Long glacial valleys with hanging side valleys. Trace a continuous,
    # offset watershed, then cut cirques into the inner face. Each divide
    # has a short scarp towards the valley and a long dip slope behind.
    scale=width*.32
    warp=noise(x,y,scale*1.6,2)
    crest=.49+.056*np.sin(4*a+ring)+.047*warp
    dx=x+scale*.19*warp
    dy=y+scale*.17*noise(x,y,scale,1)
    folds=noise(dx,dy,scale*.77,7)
    spur=noise(dx,dy,scale*.32,4)
    stone=noise(dx,dy,scale*.115,5)
    detail=noise(dx,dy,scale*.048,8)
    def eased(v):
        q=np.clip(v,0,1)
        return q*q*(3-2*q)
    r=t-crest
    mass=.715+.159*np.cos(3*a+ring*2.3)+.122*np.cos(7*a+ring*.86)+.134*warp
    # Channels run downhill, staying coherent across several rock beds.
    az=a+.069*folds+.021*spur+.38*r+.018*stone
    channel=noise(np.cos(az)*start,np.sin(az)*start,scale*.41,13)
    valley=eased(.39+.8*channel)
    toe=eased(t/.48)
    dip=1-eased((r-.01)/.39)
    shelf=eased((r+.19+.067*folds-.054*valley+.017*spur)/.102)
    cliffs=(.62*toe+.38*shelf)*dip
    flutes=noise(np.sin(az)*start,np.cos(az)*start,scale*.085,14)
    cuts=(.183*valley+.041*abs(flutes)+.076*abs(spur))*eased(t/.3)
    crestline=.085*folds+.074*spur+.047*stone+.025*detail
    shape=(mass-cuts+crestline)*cliffs
    if ring==0:
        shape=(mass+.068*folds+.046*spur+.016*stone)*np.sin(t*np.pi)**1.38
    else:
        # Bedded strata with variable strike and weathered breaks in the
        # cliff wall. Smooth the talus fan, retain the scarps above it.
        # Angled faults running across the spurs expose blocks of harder
        # rock. A ridge is sharp along the divide but fans out into scree.
        joint=noise(dx+dy*.61,dy*.38-dx*.33,scale*.26,15)
        fracture=np.minimum(abs(joint),abs(spur+.27*stone))
        shape+=cliffs*(.028*np.tanh(9*joint)-.029*np.exp(-9*fracture))
        beds=shape*6+dx*.0021-dy*.0018+stone*.096
        shape+=.015*np.tanh(4*np.sin(tau*beds))*cliffs
        mode=('nearest','wrap')
        debris=gaussian_filter(shape,(2,2),mode=mode)
        shape=debris+(shape-debris)*(.19+.81*eased((t-.12)/.23))
    z=-3+height*shape
    z[:,0]=z[:,-1]=(z[:,0]+z[:,-1])*.5
    p=np.stack([x,y,z],-1)
    u=np.gradient(p,axis=1)
    u[:,0]=u[:,-1]=p[:,1]-p[:,-2]
    normal=unit(np.cross(u,np.gradient(p,axis=0)))
    # Keep interpolated normals above the horizon on the steepest scarps.
    normal=unit(normal+[0,0,.17])
    up=normal[...,2]
    # Dark granite walls, warm scree aprons and isolated snow in bowls,
    # never a blanket of white on the vertical faces.
    mode=('nearest','wrap')
    hollow=gaussian_filter(z,(5,6),mode=mode)-z
    occlusion=np.clip(1.-hollow/(height*.052),.36,1.08)
    grove=noise(x,y,39,10)
    wet=noise(x+.32*dy,y,14,11)
    pockets=eased(.66+.44*grove+.25*folds+.23*wet)
    treeline=eased((118-z+10*grove+7*spur)/50)*eased((up-.5)*3.1)
    forest=pockets*treeline
    heath=np.array([.244,.336,.202])+[.167,.134,.057]*eased(.48+.41*wet-.29*spur)[...,None]
    floor=heath+([.096,.188,.127]-heath)*forest[...,None]
    rock=np.maximum(eased((.82-up)*3.6+.21*stone),eased((z+13*spur-73)/52))
    ledge=np.clip(.45+.25*wet+.24*stone+.18*detail,0,1)
    granite=np.array([.414,.439,.471])+ledge[...,None]*[.172,.142,.093]
    scree=eased((up-.67)*4)*eased((z-50)/60)
    granite+=scree[...,None]*[.091,.076,.047]
    c=floor+(granite-floor)*rock[...,None]
    if ring:
        cracks=np.exp(-fracture*7)
        # Exposed vertical stone has dark, damp breaks and lighter ledges.
        ledges=.83+.15*np.tanh(4*np.sin(tau*beds))-.29*cracks
        c*=(1+rock*(ledges-.99))[...,None]
    c*=(occlusion**.61*(.93+.08*folds+.093*stone+.079*detail+.071*spur))[...,None]
    # Cylindrical coordinates avoid plan-view projection streaks on cliffs.
    uv=np.stack([a/tau*[32,54][ring],-(z+radius*.43)/37],-1)
    # Limit the normal only where a neighbouring rock wall folds back
    # against an adjacent face. Keep the rest of the crags angular.
    for step in (0,1):
        q=p[step:m-1+step,step:n+step]
        across=p[step:m-1+step,1-step:n+1-step]-q
        along=p[1-step:m-step,step:n+step]-q
        f=np.cross(across,along)
        v=normal[step:m-1+step,step:n+step]
        v[np.sum(v*f,axis=-1)<=0]=[0,0,1]
    surface('Ridge',p,c,uv,normal)
    save('Valley'+str(ring+1),'',True)
    # Draw only on the inward-facing slope. Clumps break up along streams
    # and actual cliffs. Sort by species later in the renderer.
    j,i=np.nonzero((z>2)&(z<124)&(t<.60)&(rock<.86)&(up>.49)&(a<tau))
    grove=noise(x[j,i],y[j,i],39,10)
    density=np.clip(.68+.41*folds[j,i]+.35*spur[j,i]+.31*stone[j,i]+.31*grove,.015,1)
    density*=treeline[j,i]
    keep=rand(size=len(j))<density*[.54,.42][ring]
    for row,col,clump in zip(j[keep],i[keep],grove[keep]):
        h=z[row,col]
        # Birch gathers in low sheltered valleys, conifers dominate windward slopes.
        kind=int(rng.integers(0,3 if h>48 or clump<-.12 else 5))
        s=rand(.19,.54)*(1+.145*clump)*np.clip(1.06-h/154,.26,1.)
        # Interpolate within a real terrain triangle instead of placing rows.
        r,b=rand(0,1,2)
        if r+b>1:r,b=1-r,1-b
        X,Y,Z=(1-r-b)*p[row,col]+r*p[row+1,col]+b*p[row,col+1]
        scene['instances'].append([f'Slope{kind}Plumage',round(X,3),round(Y,3),round(Z-.24,3),
                                   round(s,3),round(-np.degrees(a[row,col])+rand(-18,18),2)])
    print('Belt',ring+1,'peak',round(z.max()),'trees',int(keep.sum()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',help='Folder containing the three survey windows')
    args=parser.parse_args()
    path=root/'Content/Garden/scenery.json'
    scene=json.loads(path.read_text())
    scene['instances']=[r for r in scene['instances'] if not r[0].startswith('Slope') and scene['surfaces'][r[0]]!='Summit' and r[0]!='Valley3']
    # Young mixed woodland covers the transition between the lawn and
    # the first ridge. Low clearings follow the same drainage as the heath.
    forest=np.random.default_rng(4508)
    for x,y in forest.uniform(-117,117,(6500,2)):
        r=np.hypot(x,y)
        if 70<r<115 and max(abs(x)/78,abs(y)/60)>1:
            group=np.sin(x*.24+.6*np.sin(y*.38))+.8*np.cos(.28*y+.14*x)
            if group<-.42:continue
            k=forest.integers(0,5)
            scene['instances'].append([f'Slope{k}Plumage',round(x,3),round(y,3),-.45,
                round(forest.uniform(.29,.67)+.085*group,3),round(-np.degrees(np.arctan2(x,y))+forest.uniform(-17,17),2)])
    texture()
    crowns()
    for i,profile in enumerate(((104,164,19),(204,296,53))):
        ridge(scene,i,*profile)
    summits.build(scene,args.cache)
    path.write_text(json.dumps(scene,separators=(',',':'))+'\n')
