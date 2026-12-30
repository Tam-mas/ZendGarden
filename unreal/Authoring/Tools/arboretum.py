"""The last 82 original catalogue entries, in stable save order.

Use the pinned ProcThreeTree boughs (Shoots.h) for broadleaf architecture.
Build fronds, flowers, fruit, canes and fungi as curved surfaces with a shared
vertex-pigment material. Each mature shoot owns its attached organs.
"""
import ast
import json
import re
import zlib
from functools import lru_cache
from math import cos, sin, pi
import numpy as np
from joinery import root, unit, frame, X,Y,Z
from botanical_detail import write
import tree_bark

gold=2.39996323
data=root/'Content/Garden'
src=root/'Source/ZendGarden'
rows=ast.literal_eval((root.parent/'scripts/catalogue.gd').read_text().split('const ROWS = ',1)[1].split('\nconst ',1)[0].strip())
# Code, species habit and approximate garden specimen height in metres.
beds={
    10:('climber',1.36),11:('shield',.34),12:('carpet',.15),13:('moss',.08),18:('shield',.11),
    36:('paw',.89),37:('button',.64),60:('jasmine',1.4),61:('jasmine',1.16),62:('jasmine',.92),
    68:('bamboo',3.4),69:('bamboo',3.1),70:('bamboo',3.7),71:('bamboo',2.87),72:('bamboo',2.4),
    78:('conifer',10.5),79:('conifer',8.7),80:('bamboo',6.8),82:('fig',4.2),96:('spear',1.6),
    103:('sprouts',.78),105:('palmate',1.34),123:('lobed',.35),134:('beans',.19),
    153:('orchid',.53),154:('orchid',.61),156:('orchid',.34),178:('allium',1.08),
    183:('pink',.37),184:('spire',.61),185:('nigella',.47),189:('heart',.63),191:('plume',.84),
    193:('phlox',.96),197:('mantle',.38),212:('fuchsia',1.17),
    218:('mango',4.9),219:('banana',3.7),220:('papaya',3.8),221:('pitaya',1.4),
    222:('guava',3.6),223:('lychee',4.45),224:('longan',4.87),225:('jackfruit',5.8),
    226:('starfruit',3.74),229:('loquat',4.05),230:('mulberry',3.82),231:('tamarillo',2.85),
    232:('breadfruit',5.1),237:('custard',3.6),246:('fishbone',.34),247:('whip',.52),
    248:('night',.64),253:('pearls',.27),254:('tail',.35),257:('jaws',.14),
    258:('fern',2.9),259:('fern',3.3),260:('fern',3.9),261:('fern',3.45),262:('fern',4.74),
    263:('fern',1.62),264:('palm',6.9),265:('palm',6.24),266:('fan',4.5),
    267:('fishtail',5.3),268:('palm',5.95),269:('fig',7.65),270:('kapok',8.3),
    271:('conifer',8.5),272:('conifer',7.8),274:('bean',5.8),275:('quandong',6.7),
    276:('candlenut',6.1),277:('lauan',7.46),285:('mane',.24),291:('earthstar',.137),
    296:('trumpet',.18),297:('coral',.235),299:('potato',.53),300:('potato',.64),301:('potato',.48)
}
assert len(beds)==82

def tint(hexcode):
    return (np.array(list(bytes.fromhex(hexcode)))/255.)**2.2

def radial(a):
    return X*cos(a)+Y*sin(a)

@lru_cache(None)
def grid(m,n):
    t,u=np.mgrid[0:1:complex(m),-1:1:complex(n)]
    q=np.arange(m*n).reshape(m,n)[:-1,:-1].reshape(-1,1)
    return t[...,None],u[...,None],(q+[0,1,n,n,1,n+1]).reshape(-1,3)

def patch(p,c,wood=False,uv=None):
    global count
    m,n=p.shape[:2]
    t,u,f=grid(m,n)
    # Interpolate the darker base, midvein and outer rim independently.
    if uv is None:
        uv=np.concatenate([u*.5+.5,t+int(wood)*2],-1)
    else:
        # Split the wrap for UV interpolation but smooth the seam normals.
        seams.append(count+np.arange(m)*n)
        p[:,-1]=p[:,0]
    vertices.append(np.concatenate([p,uv,np.broadcast_to(c,p.shape)],-1).reshape(-1,8))
    indices.append(f+count)
    tags.append(np.full(m*n,slot,np.uint8))
    count+=m*n

def shoot(a,b):
    global slot
    axes.append((a,b))
    slot=len(axes)

def rod(a,b,r,c,end=.56,sides=6):
    d=b-a
    x,y,_=frame(d)
    t,u,_=grid(2,sides+1)
    q=np.cos(u*pi)*x+np.sin(u*pi)*y
    patch(a+t*d+q*r*(1-t*(1-end)),c*(.85+.15*t),True)

def fruit(o,r,c,axis=Z,ratio=1,lobes=0,flute=.08,n=10):
    x,y,z=frame(axis)
    t,u,_=grid(max(5,n//2+1),n+1)
    a=u*pi
    w=(t-.5)*3.12
    ring=(x*np.cos(a)+y*np.sin(a))*np.cos(w)*(1-flute*np.cos(lobes*a) if lobes else 1)
    patch(o+r*(ring+ratio*np.sin(w)*z),c*(.55+.56*t)*(1+.06*np.sin(3*a)),True)

def blade(a,d,width,c,bend=.18,tip=.68,fold=.13,lobes=0,rows=5,normal=Z):
    length=np.linalg.norm(d)
    side=np.cross(d,normal)
    if side@side<1e-10:side=X
    side=unit(side)
    t,u,_=grid(rows,5 if rows>=6 else 3)
    edge=.012+np.sin(pi*t)**tip
    if lobes:edge*=1-.47*np.sin(t*pi*lobes)**6
    p=a+d*t+side*(u*width*edge)+normal*(length*bend*t*(1-t)*3+fold*width*u*u*edge)
    patch(p,c*(.72+.35*t+.13*(1-abs(u))))

def bloom(o,r,c,n=5,d=Z,cup=.26,slender=.42):
    x,y,z=frame(d)
    for j in range(n):
        a=j*2*pi/n+.18
        blade(o,r*((x*cos(a)+y*sin(a))*rand(.86,1.08)+z*cup),r*slender,
              c*rand(.82,1.13),-.09,.65,.44,rows=6 if r>.032 else 4,normal=z)
    fruit(o+.09*r*z,r*.215,tint('ffbd34'),z,.76,n=6)

def stem(a,b):
    rod(a,b,max(.0014,H*.004),leaf)

def wood(p,colour,uv):
    patch(p,colour,uv=uv)

def trunk(height,r,lean):
    wood(*tree_bark.bole(height,r,lean,code,kind,stage))
    return lambda t:height*t*Z+lean*t**1.5

def fronds():
    banana=kind=='banana'
    fern=kind=='fern'
    h=H*(.64 if fern else .745 if not banana else .58)
    r=H*(.043 if fern or banana else .021)
    path=trunk(h,r,radial(code)*h*.068)
    o=path(1)
    if code==268:
        for root in tree_bark.stilts(path,H,bark,stage):wood(*root)
    if kind in ('papaya','banana') and stage:
        for j in range(9):
            fruit(path(.83+j*.012)+radial(j*gold)*H*.037,H*.018,tint('a7b539'),Z,1.7,n=9)
    n=(6,10,15)[stage]+code%4
    for j in range(n):
        a=j*gold+code
        d=radial(a)
        side=radial(a+pi/2)
        f=j/n
        l=H*(.47 if fern else .368)*rand(.84,1.07)
        def point(t):
            return o+l*(d*t*(1-.65*f**4)+Z*(t*(.34+.84*f)-t*t*(.98-.62*f)))
        shoot(o,point(1))
        for b in range(7):rod(point(b/7),point((b+1)/7),l*(.013-.0016*b),leaf)
        if kind in ('fan','papaya'):
            for b in range(-14,15):
                angle=a+b*.079
                blade(point(.63),l*(radial(angle)*.48+Z*(f-.34)*.42),
                      l*.036,leaf*rand(.78,1.15),.14,.34,.43,rows=6)
            continue
        m=(10,16,23)[stage] if fern or banana else (13,22,31)[stage]
        for b in range(m):
            t=.12+.86*b/m
            length=l*(.205 if fern else .24)*(.15+sin(t*pi)**.62)
            for sign in (-1,1):
                out=side*sign+d*(.07 if banana else .21+t*.33)-Z*(.26 if fern else rand(.37,.86))
                width=l*(.58/m if banana else .042 if kind=='fishtail' else .017)
                blade(point(t),length*out,width,leaf*rand(.64,1.13),.22,.24 if banana else .67,.25,
                      lobes=4 if fern and stage==2 else 0,rows=9 if fern and stage==2 else 4)

def bamboo():
    c=tint({68:'779846',69:'cdb346',70:'463436',71:'6d9c95',72:'ae4e3c',80:'7f994e'}[code])
    for j in range((3,6,9)[stage]):
        d=radial(j*gold)
        a=.067*H*d*rand(.3,1)
        b=a+(Z+d*rand(.02,.16))*H*rand(.65,1)
        shoot(a,b)
        for k in range(11):
            v=a+(b-a)*k/11
            r=H*(.006 if code==80 else .0045)*(1-k/16)
            rod(v,v+(b-a)/11,r,c,.94,8)
            rod(v,v+(b-a)*.006,r*1.2,c*.53,.96,8)
            if k<4:continue
            side=radial(j*gold+k*2.68)
            end=v+H*(side*.107+Z*.092)
            rod(v,end,r*.37,leaf)
            for l in range((4,7,11)[stage]):
                blade(v+(end-v)*(.16+.82*l/11),H*.082*(side+.63*radial(l*gold)-Z*rand(.13,.86)),
                      H*.0067,leaf*rand(.67,1.24),.23,rows=4)

def conifer():
    path=trunk(H,.024*H,radial(code)*.026*H)
    for j in range((7,12,18)[stage]):
        f=.17+.795*j/18 if stage==2 else .17+.79*j/(7,12)[stage]
        d=radial(gold*j)
        a=path(f)
        l=(1.11-f)**.69*H*(.21 if code!=272 else .27)
        shoot(a,a+d*l)
        for k in range(4):
            e=radial(gold*j+pi*.5*k)
            b=a+l*(e+Z*rand(-.24,.26))
            t=np.linspace(0,1,6)[:,None]
            points=a+t*(b-a)-Z*l*.21*t*(1-t)
            wood(*tree_bark.limb(points,l*.035*(1-.925*t[:,0]),bark,7,gold*j+k))
            for m in range((6,11,18)[stage]):
                t=m/(6,11,18)[stage]
                start=a+(b-a)*t-Z*l*.21*t*(1-t)
                side=radial(gold*j+pi*.5*k+(-1)**m*1.21)
                size=l*(.34-.24*t)
                for i in (-1,0,1):
                    blade(start,size*(side+.55*e+Z*(.27+i*.54)),size*.24,
                          leaf*rand(.58,1.25),.09,.58,.46,3,7)

def forks(source):
    section=(src/'Shoots.h').read_text().split('// '+source+'\n',1)[1].split('//',1)[0]
    return np.array(re.findall(r'([-\d.]+)f',section),float).reshape(-1,2,3)[:,:,[1,0,2]]/100

def orchard():
    # Retain the angular distribution and branch order of each parent,
    # adjusting the span, height and apical dominance to the new tree.
    lines=forks(parent)
    top=lines[:,:,2].max()
    path=trunk(H*.92,.027*H,radial(code)*H*.052)
    for j,(base,tip) in enumerate(lines[:(7,13,23)[stage]]):
        a=path(.13+.74*base[2]/top)
        d=unit((tip-base)*[1,1,0])
        l=(.25+.136*cos(code))*(1.26-.54*base[2]/top)*H
        side=np.cross(d,Z)
        b=a+d*l+Z*H*(.86*(tip[2]-base[2])/top+.045)
        mid=a+(b-a)*.48+Z*l*.11
        shoot(a,b)
        r=H*(.013-.007*base[2]/top)
        points,branch=tree_bark.bough(a,mid,b,r,bark,stage,j*gold+code)
        wood(*branch)
        for k in range((4,7,11)[stage]):
            pos=(.5+.1*(k%6))*(len(points)-1)
            i=min(int(pos),len(points)-2)
            v=points[i]+(points[i+1]-points[i])*(pos-i)
            u=unit(radial(k*gold+j)+d*.18+Z*rand(-.36,1.41))
            w=v+u*H*rand(.058,.121)
            wood(*tree_bark.limb(np.array([v,w]),H*np.array([.0018,.00048]),bark,5,k+j))
            for q in range((6,10,16)[stage]):
                t=q/(6,10,16)[stage]
                e=unit(radial(q*gold+j+k)+u*.5+Z*rand(-.72,.65))
                s=H*(.076 if code in (218,225,232,229) else .056)*rand(.61,1.26)
                blade(v+t*(w-v),e*s,s*(.14 if code in (218,229,274) else .32),
                      leaf*rand(.66,1.21),.18,.72,.29,4 if code in (82,232) else 0,
                      9 if code in (82,232) else 3)
            if stage and k%4==0 and code<269 and (code!=225 or k==0):
                r={225:.126,226:.049,218:.068,223:.028,224:.022,230:.024}.get(code,.053)
                pivot=v if code!=225 else a
                for m in range(6 if code in (223,224,229,230) else 1):
                    centre=pivot+r*(radial(m*gold)*(.8 if m else 0)-Z*(1.48+.56*m))
                    rod(pivot,centre,.0032,leaf)
                    fruit(centre,r,accent*rand(.73,1.14),Z,
                          1.58 if code in (218,225,226,230,231) else 1.08,
                          5 if code==226 else 9 if code in (225,237) else 0,
                          .28 if code==226 else .06,12)


def dry():
    for j in range((4,7,12)[stage]):
        d=radial(gold*j)
        l=H*rand(.67,1.14)
        def point(t):
            return l*(d*(.22+.81*t)*t+Z*(1.03*t+.34*sin(t*pi))) if kind not in ('whip','pearls','tail') else l*(d*t*.66+Z*(2.8*t-2.45*t*t))
        shoot(0*Z,point(1))
        m=18 if kind in ('tail','whip','pearls') else 8
        if kind in ('lobed','fishbone','night','pitaya','jaws'):
            blade(0*Z,l*(d*.68+Z*rand(.38,.93)),l*(.23 if kind=='jaws' else .096),
                  leaf,.23,.45,.55,8 if kind=='fishbone' else 5,24)
        for k in range(m):
            v=point(k/m)
            rod(v,point((k+1)/m),H*(.031 if kind in ('whip','pitaya') else .012),leaf,.97)
            if kind in ('beans','pearls','tail'):
                side=radial(gold*k)
                fruit(v+.036*H*side,H*(.034 if kind=='pearls' else .057),leaf*rand(.8,1.2),side+.61*Z,
                      1 if kind=='pearls' else 1.63,n=7)
            if kind=='fishbone':
                for sign in (-1,1):
                    blade(v,l*(sign*np.cross(d,Z)*.145+Z*.094),l*.058,leaf,.04,.49,.4)
        if stage and j%4==0 and kind not in ('tail','pearls','beans'):
            for layer in range(3 if code==248 else 1):
                bloom(point(1),(.054 if kind!='night' else .14)*(1-.2*layer),accent,9,d+Z*.41,.26+.29*layer,.23)

def fungus():
    for j in range((3,6,9)[stage]):
        d=radial(j*gold)
        a=d*H*.24*np.sqrt(j)
        b=a+H*(Z+d*.32)*rand(.59,.99)
        shoot(a,b)
        if kind=='coral':
            def fork(v,w,r,level):
                rod(v,w,r,accent*(1+.13*level),.66)
                if level:
                    for sign in (-1,1):
                        u=radial(rand(0,6.28))*sign
                        fork(w,w+(u*.31+Z*.38)*H*(.3+.062*level),r*.64,level-1)
                else:fruit(w,r*.77,accent,n=6)
            fork(a,a+.31*(b-a),.045*H,3)
        elif kind=='trumpet':
            t,u,_=grid(12,18)
            p=a+t*(b-a)+(np.cos(u*pi)*X+np.sin(u*pi)*Y)*H*(.06+.23*t**4)
            patch(p+Z*.047*H*np.sin(6*pi*u)*t**5,accent*(.57+.61*t),True)
        elif kind=='earthstar':
            o=a+.33*(b-a)
            fruit(o,.26*H,accent,n=14)
            fruit(o+.247*H*Z,.076*H,accent*.24,n=8)
            for k in range(8):blade(o,H*(radial(k*pi/4)*.48-Z*.29),.113*H,accent*.52,.37)
        else:
            o=a+.64*(b-a)
            fruit(o,H*.38,accent,n=14)
            for k in range(63 if stage==2 else 24):
                f=k/63
                v=o+H*.364*(radial(k*gold)*np.sqrt(1-f*f)+f*Z)
                rod(v,v-H*Z*rand(.14,.39),H*.032,accent*rand(.78,1.16),.06,4)

def herb():
    low=kind in ('moss','shield','carpet','mantle')
    n=(4,7,10)[stage] if kind not in ('sprouts','spear','palmate','allium') else (2,3,4)[stage]
    for j in range(n):
        d=radial(gold*j+code)
        a=H*d*(.06 if not low else .55)*rand(.42,1.35)
        b=a+H*(Z*rand(.56,1.)+d*(.82 if low else rand(.03,.31)))
        shoot(a,b)
        stem(a,b)
        if kind in ('shield','mantle'):
            for k in range(12):
                blade(b,H*(radial(k*pi/6)*.54+.067*Z),.17*H,leaf,-.09,.38,.38)
        else:
            for m in range((4,8,12)[stage]):
                v=a+(b-a)*(.055+.68*m/12)
                if kind in ('climber','jasmine','fuchsia','phlox','plume','potato','carpet'):
                    v=a+(b-a)*(.08+.84*m/12)
                side=radial(gold*m+j)
                if kind in ('spear','allium','orchid','button','paw'):
                    blade(a,H*(side*.255+Z*rand(.18,.67)),H*.029,leaf,.24,rows=8)
                elif kind in ('nigella','palmate'):
                    for k in range(-3,4):
                        blade(v,radial(m*gold+j+k*.31)*H*(.23-.031*abs(k)),H*.009,leaf,.16,.85,.38)
                else:
                    blade(v,H*(side*rand(.15,.29)+Z*rand(-.12,.14)),H*(.105 if kind=='sprouts' else .064),
                          leaf*rand(.67,1.2),.27,.63,.42,3 if kind=='sprouts' else 0,8)
                if kind=='sprouts':
                    fruit(v+.032*H*side,H*.036,leaf*1.36,n=8)
                if kind=='moss':
                    fruit(v,H*.29,leaf*rand(.78,1.24),n=7)
        if not stage or code in (13,18,103,105):continue
        if kind in ('allium','button'):
            radius=H*.088
            for k in range(63 if kind=='allium' else 31):
                z=1-(k+.5)*2/(63 if kind=='allium' else 31)
                axis=Z*z+radial(k*gold)*np.sqrt(1-z*z)
                end=b+axis*radius*rand(.82,1.09)
                stem(b,end)
                if kind=='button':fruit(end,radius*.31,accent,n=6)
                else:bloom(end,.018,accent*rand(.73,1.28),5,axis,.62)
        elif kind in ('plume','spear','spire','paw','orchid','heart','fuchsia'):
            count_heads={'plume':73,'spear':27,'paw':11,'orchid':5,'spire':13}.get(kind,5)
            for q in range(count_heads):
                t=q/count_heads
                v=b+(a-b)*(.039+.36*t)
                side=radial(q*gold+j)
                end=v+H*(side*(.035+.105*t)+Z*(.075 if kind not in ('heart','fuchsia') else -.06))
                rod(v,end,H*.0021,leaf)
                if kind=='heart':
                    for sign in (-1,1):fruit(end+X*sign*.012,.016,accent,Z,1.23)
                    fruit(end-Z*.024,.007,tint('fff7ee'),Z,1.41)
                elif kind=='orchid':
                    bloom(end,.052,accent,5,side+Z*.26,.25,.12 if code==154 else .49)
                    blade(end,-Z*.038+side*.025,.021,tint('782557'),.14,normal=side)
                elif kind=='fuchsia':
                    bloom(end,.036,tint('e3376e'),4,-Z,.24)
                    bloom(end-Z*.02,.018,tint('863580'),6,-Z,.76)
                    rod(end,end-Z*.055,.0013,accent)
                elif kind=='spire':bloom(end,.024,accent,5,side+Z*.26)
                else:fruit(end,.008 if kind=='plume' else .015,accent*rand(.75,1.2),side+Z,1.51 if kind=='plume' else 3.1,n=6)
        else:
            for k in range(7 if kind in ('carpet','pink','phlox','mantle','jasmine','potato') else 1):
                v=b+radial(k*gold)*H*.046*np.sqrt(k)-Z*.006*k
                if k:stem(b,v)
                r={'climber':.078,'shield':.038,'carpet':.009,'mantle':.009,'nigella':.037,'potato':.017}.get(kind,.028)
                c=accent if kind!='potato' else tint({299:'faf7ef',300:'b398c7',301:'8058bf'}[code])
                bloom(v,r,c,8 if kind in ('climber','nigella') else 5,d*.58+Z,.24,.51)

def export():
    global seams,code,kind,H,stage,vertices,indices,tags,count,slot,axes,leaf,bark,accent,rand,parent
    offsets=[0]
    lines=[]
    forms=[]
    for code,(kind,H) in beds.items():
        parent=('Apple','Pear','Lemon','Olive','Magnolia')[code%5]
        tree=rows[code][3]==3
        build=({'fern':fronds,'banana':fronds,'palm':fronds,'papaya':fronds,'fan':fronds,
                'fishtail':fronds,'conifer':conifer,'bamboo':bamboo}.get(kind) or
               (orchard if tree else fungus if rows[code][1]=='Mushrooms' else
                dry if rows[code][1]=='Cacti & succulents' or kind=='pitaya' else herb))
        name=f'Grove{code}'
        record=dict(id=name,godot_id=code,habit=kind,source=parent if build==orchard else None,meshes=[])
        spread=np.zeros(4)
        for stage,scale in enumerate((.56,.868,1.)):
            vertices,indices,tags,axes=[],[],[],[]
            seams=[]
            count=slot=0
            rand=np.random.default_rng(12421+code).uniform
            leaf=tint(('5b893b','497549','71943b','538457','809955','749759')[code%6])
            if kind=='conifer':leaf=tint('376448' if code%2 else '396354')
            if code==261:leaf=tint('779d79')
            if build==dry:leaf=tint(('87a886','64a475','6e956c','92b896')[code%4])
            if build in (orchard,conifer,fronds):
                record['bark'],pigment=tree_bark.palette(code,kind)
                bark=np.array(pigment)
            accent=tint(rows[code][2])
            build()
            v=np.concatenate(vertices)
            f=np.concatenate(indices)
            # Average only within a patch. Preserve seams along the leaf fold
            # and between bark, petioles and the skin of each fruit.
            p=v[:,:3]
            a,b,c=p[f].transpose(1,0,2)
            face=np.cross(b-a,c-a)
            ns=np.zeros_like(p)
            for idx in f.T:np.add.at(ns,idx,face)
            if seams:
                left=np.concatenate(seams)
                right=np.concatenate([q+q[1]-q[0]-1 for q in seams])
                ns[left]=ns[right]=ns[left]+ns[right]
            ns[np.linalg.norm(ns,axis=1)<1e-13]=Z
            key=name+('Young','Developing','')[stage]+'Leaf'
            write(key,np.column_stack([p,unit(ns),v[:,3:5],v[:,5:].clip(0,1)]),f)
            record['meshes'].append(key)
            reach=100*np.linalg.norm(p[:,:2],axis=1)
            for j,limit in enumerate((.12,.68,100.,2.05 if tree else 100.)):
                spread[j]=max(spread[j],np.max(reach*np.minimum(scale,limit/np.maximum(p[:,2],.001))))
        assert 2<=len(axes)<=28 and len(np.concatenate(tags))==len(p)
        (root/'Authoring/Shoots'/(key+'.shoot')).write_bytes(zlib.compress(np.concatenate(tags).tobytes()))
        offsets.append(offsets[-1]+len(axes))
        for pair in axes:
            lines.append('{'+','.join('{'+','.join(f'{q:.4f}f' for q in end[[1,0,2]]*100)+'}' for end in pair)+'},')
        record.update(height=round(float(p[:,2].max()),6),spread_cm=np.maximum(1,np.ceil(spread)).astype(int).tolist())
        forms.append(record)
        print(name,rows[code][0],len(f),record['height'],flush=True)
    (data/'arboretum.json').write_text(json.dumps(forms,indent=2)+'\n')
    (src/'GroveShoots.h').write_text('// Generated by Authoring/Tools/arboretum.py\n#pragma once\n#include "Shoots.h"\nnamespace Zend::Starter {\n'
        'inline constexpr const char* GroveKeys[]={'+','.join('"'+r['id']+'"' for r in forms)+'};\n'
        'inline constexpr int GroveOffset[]={'+','.join(map(str,offsets))+'};\n'
        'inline constexpr Shoot GroveAxes[]={\n'+'\n'.join(lines)+'\n};\n}\n')

if __name__=='__main__':
    export()
