"""Shape a forest basin, a broken limestone shoulder and distant alpine peaks.
Run after highlands.py and ground_layers.py. Uses their ProcThreeTree atlas.
"""
import json
import numpy as np
from scipy.ndimage import map_coordinates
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
    bands=np.sin(tau*(y*22+x*3+r*.34))
    grain=.58*layer(65,113)+.38*layer(182,255)+.15*layer(395,492)
    creases=np.exp(-np.abs(bands)*13)
    h=r*5+bands*1.2-creases*.8+grain*.52
    value=153+26*r+6*bands-9*creases+21*grain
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
    n,m=[(704,69),(896,81),(1280,96)][ring]
    a,t=np.meshgrid(np.linspace(0,tau,n+1),np.linspace(0,1,m))
    radius=start+width*t+width*.066*np.sin(5*a+ring)+width*.036*np.sin(11*a+2*t)
    x,y=radius*np.sin(a),radius*np.cos(a)
    scale=width*.222
    warp=noise(x,y,scale,2)
    dx=x+scale*.25*warp
    dy=y+scale*.21*noise(x,y,scale,1)
    folds=noise(dx,dy,scale*.62,7)
    spur=noise(dx,dy,scale*.27,4)
    stone=noise(dx,dy,scale*.104,5)
    detail=noise(dx,dy,scale*.054,8)
    band=.65+.145*np.sin(3*a+ring*2.3)+.102*np.cos(8*a+ring*.9)+.15*warp
    relief=.21*(1-abs(folds))+.089*(.5-abs(spur))+.041*stone+.017*detail
    slope=np.maximum(0,np.sin(t*np.pi))**(1+ring*.29)
    z=-3+height*(band+relief)*slope
    p=np.stack([x,y,z],-1)
    u=np.gradient(p,axis=1)
    u[:,0]=u[:,-1]=p[:,1]-p[:,-2]
    normal=unit(np.cross(u,np.gradient(p,axis=0)))
    up=normal[...,2]
    rock=np.clip((.714-up)*3.21+.23*spur+.14*stone+.037*ring,0,1)
    grass=np.array([[.24,.354,.203],[.236,.326,.286],[.318,.376,.401]])[ring]
    cliffs=np.array([[.433,.447,.378],[.514,.531,.515],[.487,.536,.604]])[ring]
    # Contiguous heather, moss on wet shelves and shadow under the trees.
    # A continuous canopy colour also reads when foliage falls below a pixel.
    grove=noise(x,y,39,10)
    wet=noise(x+.32*dy,y,14,11)
    pockets=np.clip(.54+.57*grove+.33*folds+.24*wet,0,1)
    forest=pockets*np.clip((177-z)/44,0,1)*np.clip((up-.32)*2.55,0,1)
    heath=grass+[.13,.097,.009]*np.clip(.47+.55*wet-.33*spur,0,1)[...,None]
    floor=heath+([.085,.221,.175]-heath)*forest[...,None]
    ledge=np.clip(.44+.27*wet+.33*stone+.14*detail,0,1)
    cliffs=cliffs*(.73+.42*ledge[...,None])
    rock*=1-.64*forest
    c=floor+(cliffs-floor)*rock[...,None]
    # Darker north faces and cool crevices survive the distant haze.
    flank=np.clip(.82+.46*normal[...,0]-.31*normal[...,1],.38,1.08)
    c*=(flank*(.88+.10*folds+.071*stone+.047*detail+.082*spur))[...,None]
    if ring==2:
        snow=np.clip((z-156+18*stone+8*detail+17*spur)/29,0,1)*np.clip((up-.32)*1.95,0,1)
        c=c*(1-snow[...,None])+np.array([.94,.959,.985])*snow[...,None]
    uv=np.stack([(x+y*.26)*.046,(y-x*.24+z*1.22)*.051],-1)
    surface('Ridge',p,c,uv,normal)
    save('Valley'+str(ring+1),'',True)
    # Draw only on the inward-facing slope. Clumps break up along streams
    # and actual cliffs. Sort by species later in the renderer.
    j,i=np.nonzero((z>2)&(z<171)&(t<.60)&(rock<.86)&(up>.49)&(a<tau))
    grove=noise(x[j,i],y[j,i],39,10)
    density=np.clip(.68+.41*folds[j,i]+.35*spur[j,i]+.31*stone[j,i]+.31*grove,.015,1)
    density*=np.clip((177-z[j,i])/41,.04,1)
    keep=rand(size=len(j))<density*[.39,.58,.59][ring]
    for row,col,clump in zip(j[keep],i[keep],grove[keep]):
        h=z[row,col]
        # Birch gathers in low sheltered valleys, conifers dominate windward slopes.
        kind=int(rng.integers(0,3 if h>48 or clump<-.12 else 5))
        s=rand(.48,1.27)*(1+.145*clump)*np.clip(1.25-h/215,.49,1.1)
        # Interpolate within a real terrain triangle instead of placing rows.
        r,b=rand(0,1,2)
        if r+b>1:r,b=1-r,1-b
        X,Y,Z=(1-r-b)*p[row,col]+r*p[row+1,col]+b*p[row,col+1]
        scene['instances'].append([f'Slope{kind}Plumage',round(X,3),round(Y,3),round(Z-.24,3),
                                   round(s,3),round(-np.degrees(a[row,col])+rand(-18,18),2)])
    print('Belt',ring+1,'peak',round(z.max()),'trees',int(keep.sum()))


if __name__=='__main__':
    path=root/'Content/Garden/scenery.json'
    scene=json.loads(path.read_text())
    scene['instances']=[r for r in scene['instances'] if not r[0].startswith('Slope')]
    # Young mixed woodland covers the transition between the lawn and
    # the first ridge. Low clearings follow the same drainage as the heath.
    forest=np.random.default_rng(4508)
    for x,y in forest.uniform(-117,117,(6500,2)):
        r=np.hypot(x,y)
        if 70<r<115 and max(abs(x)/67,abs(y)/60)>1:
            group=np.sin(x*.24+.6*np.sin(y*.38))+.8*np.cos(.28*y+.14*x)
            if group<-.42:continue
            k=forest.integers(0,5)
            scene['instances'].append([f'Slope{k}Plumage',round(x,3),round(y,3),-.45,
                round(forest.uniform(.34,.84)+.13*group,3),round(-np.degrees(np.arctan2(x,y))+forest.uniform(-17,17),2)])
    texture()
    crowns()
    for i,profile in enumerate(((91,171,37),(198,298,109),(380,540,258))):
        ridge(scene,i,*profile)
    path.write_text(json.dumps(scene,separators=(',',':'))+'\n')
