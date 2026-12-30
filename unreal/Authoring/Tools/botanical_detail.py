"""Derive the near-view flower and fruit layers from the ProcThreeTree exports.

Run after organ_detail.py. The original stem and leaf pivots stay unchanged.
"""
from pathlib import Path
import json
import struct
import zlib
import numpy as np
from numpy import sin, cos, pi
from joinery import root, art, unit, frame

layers = {}
flowers = {
    # sprays in source head, vertices per card, florets, petals, edge colour
    'Hydrangea':(13,9,30,4,[.45,.59,.96]),
    'Snowball':(14,6,36,5,[.94,.93,.78]),
    'Lilac':(11,6,45,4,[.64,.34,.73]),
    'Spirea':(7,6,23,5,[.94,.42,.56])
}


def read(key):
    raw = zlib.decompress((art/(key+'.zmesh')).read_bytes()[4:])
    n,c = struct.unpack_from('<II',raw)
    return (np.frombuffer(raw,'<f4',11*n,8).reshape(n,11).copy(),
            np.frombuffer(raw,'<u4',c,8+n*44).reshape(-1,3))


def write(key,v,ix):
    assert np.isfinite(v).all() and ix.max()<len(v) and ix.min()>=0
    assert np.linalg.norm(v[:,3:6],axis=1).min()>.97
    raw = struct.pack('<II',len(v),ix.size)+v.astype('<f4').tobytes()+ix.astype('<u4').tobytes()
    (art/(key+'.zmesh')).write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw,6))


def faces(count,h,w):
    i = np.arange(count*h*w).reshape(-1,h,w)[:,:-1,:-1].ravel()
    return (i[:,None]+[0,1,w+1,0,w+1,w]).reshape(-1,3)


def orchard(key,stage):
    # The skin grids were appended by organ_detail.py after the woody calyx.
    info = stage['organDetail']
    name = stage['key'][:-4]+'Peel'
    if info.get('layer')!=name:
        v,ix = read(stage['key'])
        n = len(v)-info['count']*19*29
        skin = v[n:]
        mask = ix[:,0]>=n
        assert mask.sum()==info['count']*18*28*2
        write(name,skin,ix[mask]-n)
        v,ix = v[:n],ix[~mask]
        write(stage['key'],v,ix)
        stage['triangles'] = int(ix.size//3)
        stage['bounds'] = dict(min=v[:,:3].min(0).tolist(),max=v[:,:3].max(0).tolist())
    else:
        skin,_ = read(name)
    layers[name] = key+'Skin'
    # Keep the same seam, crown and calyx on the lower resolution fruit.
    grid = skin.reshape(-1,19,29,11)
    coarse = grid[:,::3,::4]
    write(name+'Far',coarse.reshape(-1,11),faces(len(grid),7,8))
    layers[name+'Far'] = key+'Skin'
    info['layer'] = name


def surface(p,colour,uv):
    norm = unit(np.cross(np.gradient(p,axis=2),np.gradient(p,axis=1)))
    linear = np.clip(np.broadcast_to(colour,p.shape),.0001,1)**2.2
    v = np.concatenate((p,norm,np.broadcast_to(uv,p.shape[:-1]+(2,)),linear),-1)
    return v.reshape(-1,11),faces(*p.shape[:3])


def bloom(key,stage):
    n,card,count,petals,tint = flowers[key]
    name = stage['key'][:-4]+'Floret'
    random = np.random.default_rng(zlib.crc32(name.encode())).uniform
    v,_ = read(stage['key'])
    heads = v[v[:,7]>.5].reshape(-1,n,card,11)
    assert len(heads)==stage['organDetail']['count']
    tips,roots,normals,sizes,hues = [],[],[],[],[]
    for head in heads:
        # Each spray radiates from the end of a real ProcThreeTree stalk.
        origin = head[0,-3:,:3].mean(0)
        u,w,axis = frame(origin-head[0,:3,:3].mean(0))
        scale = np.linalg.norm(np.ptp(head[1:,:,:3].reshape(-1,3),axis=0))*.303
        hue = np.array(tint)*random(.84,1.15,3)
        spin = random(0,6.28)
        for j in range(count):
            t = (j+.4)/count
            a = spin+j*2.399963+random(-.21,.21)
            radial = u*cos(a)+w*sin(a)
            if key=='Lilac':
                radius = (.32-.218*t)*scale
                lift = (1.81*t+.05)*scale
                out = unit(radial+axis*(.28+1.55*t**4))
                r = scale*(.155-.056*t)
            else:
                radius = np.sqrt(t)*scale*(1.02 if key=='Spirea' else .93)
                depth = {'Snowball':.92,'Hydrangea':.702,'Spirea':.32}[key]
                lift = (depth*(1-t)**.55+.053)*scale
                out = unit(radial*depth*np.sqrt(t)+axis*(1-.73*t))
                r = scale*(.241 if key=='Hydrangea' else .19)
            pos = origin+radial*radius*random(.91,1.14)+axis*(lift+scale*random(-.091,.1))
            tips.append(pos)
            roots.append(origin)
            sizes.append(r*random(.68,1.23))
            normals.append(unit(out+random(-.32,.32,3)))
            hues.append(hue*random(.76,1.15))
    tip,root_point,axis,rgb = map(np.array,(tips,roots,normals,hues))
    up = np.array([frame(d)[0] for d in axis])
    across = np.cross(axis,up)
    radius = np.array(sizes)
    # Tessellate batches of four/five overlapping, keeled petals. Alternating
    # offsets prevent z fighting at the throat. Use soft rolled rims.
    batches = []
    for j in range(petals):
        a = j*2*pi/petals+random(-.11,.11,(len(tip),1))
        direction = up*cos(a)+across*sin(a)
        lateral = np.cross(axis,direction)
        length = radius*random(.88,1.13,len(tip))
        s,t = np.meshgrid(np.linspace(-1,1,5),[0,.35,.76,1])
        span = .093+.525*sin(t*2.33)
        end = t*(1-.19*s*s*t**2-.044*np.exp(-20*s*s)*t**4)
        curl = .192*s*s*t+.178*t*t-.045*sin(t*pi)+.037*(j%2)
        p = tip[:,None,None]+length[:,None,None,None]*(
            direction[:,None,None]*end[...,None]+lateral[:,None,None]*(s*span)[...,None]+
            axis[:,None,None]*(curl+t*random(-.13,.22,(len(tip),1,1)))[...,None])
        c = rgb[:,None,None]*(.51+.48*t+.084*s*s)[...,None]
        c += np.array([.091,.053,.028])*(1-t)[...,None]
        batches.append(surface(p,c,np.stack([s*.5+.5,t],-1)))
    # Pollen buttons, sculpted around the flower face instead of camera-facing dots.
    a,b = np.meshgrid(np.linspace(0,2*pi,7),[-.07,.96,1.49])
    button = tip[:,None,None]+radius[:,None,None,None]*.201*(
        up[:,None,None]*(cos(a)*cos(b))[...,None]+across[:,None,None]*(sin(a)*cos(b))[...,None]+
        axis[:,None,None]*(sin(b)+.32)[...,None])
    batches.append(surface(button,[.93,.673,.22],[.5,.5]))
    # Fine tapered pedicels support each outer floret.
    direction = unit(tip-root_point)
    side = np.array([frame(d)[0] for d in direction])
    a,t = np.meshgrid(np.linspace(0,2*pi,4),[0,1])
    stem = root_point[:,None,None]+(tip-root_point)[:,None,None]*t[...,None]+(
        side[:,None,None]*cos(a)[...,None]+np.cross(direction,side)[:,None,None]*sin(a)[...,None]
        )*radius[:,None,None,None]*(.096-.054*t)[...,None]
    batches.append(surface(stem,[.19,.31,.066],[.1,.1]))
    offset=0
    triangles=[]
    for patch,ix in batches:
        triangles.append(ix+offset)
        offset+=len(patch)
    write(name,np.concatenate([a for a,b in batches]),np.concatenate(triangles))
    layers[name]='Silk'
    stage['organDetail'].update(layer=name,florets=len(tip))


def roses(stage):
    # Rebuild each thirty-petal ProcThreeTree bloom around its receptacle.
    # The central spiral stays furled while the outer guard petals turn back.
    if stage.get('roseSpirals'):
        return
    v,ix = read(stage['key'])
    selected = (v[:,6]<.5)&(v[:,7]>.5)&(v[:,8]>v[:,9]*1.35)
    heads = v[selected].reshape(-1,30,6,5,11)
    assert len(heads)==7 and not np.any(np.ptp(selected[ix].astype(int),axis=1))
    remap = np.cumsum(~selected)-1
    triangles = [remap[ix[~selected[ix[:,0]]]]]
    keep = v[~selected]
    patches = [keep]
    offset = len(keep)
    rand = np.random.default_rng(88).uniform
    opening = dict(Young=.18,Developing=.55,Mature=1.)[stage['stage']]
    u,t = np.meshgrid(np.linspace(-1,1,10),np.linspace(0,1,9))
    for head in heads:
        base = head[:,0,2,:3].mean(0)
        axis = unit(head[:,-1,2,:3].mean(0)-base)
        a,b,axis = frame(axis)
        span = rand(.83,1.08)
        spin = rand(0,6.28)
        hue = rand([.69,.007,.061],[.945,.053,.19])
        for j in range(30):
            outer = ((30-j)/30)**.87
            theta = spin+j*2.399963+rand(-.12,.12)
            edge = .915+.09*sin(u*3.6+theta)+.04*sin(8*u+theta)
            s = t*(1-.13*u*u*t+.07*t*edge)
            roll = opening*outer
            radius = (.004+.076*outer*(.23+.77*opening))*(.03+sin(s*1.81))
            radius += (.019*roll+.004)*(s**5)*edge-.004*u*u*s
            angle = theta+(.66+.66*(1-outer))*u*(.27+.73*sin(s*1.99))+.54*(1-outer)*s
            height = (.095-.027*roll)*s-.048*roll**1.45*s**4
            height += .007*edge*s+.012*roll*u*u*s+.003*u*s*sin(theta)
            xyz = base+span*((radius*cos(angle))[...,None]*a+(radius*sin(angle))[...,None]*b+height[...,None]*axis)
            colour = hue*(.26+.48*s+.18*outer+.09*u)[...,None]+np.array([.0,.031,.028])*(s**6)[...,None]
            uv = np.stack([.25+u*.159,.57+.357*t],-1)
            block,faces_ = surface(xyz[None],colour**(1/2.2),uv)
            patches.append(block)
            triangles.append(faces_+offset)
            offset += len(block)
    v,ix = np.concatenate(patches),np.concatenate(triangles)
    write(stage['key'],v,ix)
    stage.update(roseSpirals=len(heads),triangles=len(ix),
                 bounds=dict(min=v[:,:3].min(0).tolist(),max=v[:,:3].max(0).tolist()))


if __name__=='__main__':
    path = root/'Content/Garden/growth.json'
    growth = json.loads(path.read_text())
    for plant in growth['plants']:
        key = plant['id']
        for stage in plant['stages']:
            if key=='Rose':
                roses(stage)
                continue
            if key in flowers:
                bloom(key,stage)
            elif key in ('Lemon','Apple','Pear'):
                orchard(key,stage)
            else:
                continue
            print(stage['key'],stage['organDetail']['layer'],flush=True)
        # Save each species as a unit so later runs can reuse split skin grids.
        if key in flowers or key in ('Rose','Lemon','Apple','Pear'):
            path.write_text(json.dumps(growth,indent=2,ensure_ascii=False)+'\n')
    (root/'Content/Garden/botany.json').write_text(json.dumps(layers,indent=2)+'\n')
