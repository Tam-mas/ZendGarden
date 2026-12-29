"""Build shared, centimetre-accurate meshes from TreeGen and Blender. Run in isolated bpy."""
import json, math, random, struct, zlib
from pathlib import Path
import bpy
import numpy as np
from PIL import Image
from math import cos, sin, pi, tau
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'Authoring/SourceArt'
WORK = ROOT/'Authoring/Work'
layout = {'surfaces':{},'instances':[], 'forks':[]}
random.seed(156)
rng = np.random.default_rng(3429)
pick, uniform = random.choice, random.uniform
# Coordinates are metres, right / forward / up. Swap X,Y when importing to Unreal.
def emit(name, surface, pos, normals, uv, tint, tris):
    xyz=np.asarray(pos,dtype='<f4')
    normals=np.asarray(normals,dtype='<f4')
    uv=np.asarray(uv,dtype='<f4')
    tris=np.asarray(tris,dtype='<u4').reshape(-1,3)
    tint=np.broadcast_to(np.asarray(tint,dtype='<f4'),xyz.shape)
    assert len(tris) and tris.max()<len(xyz)
    vertices=np.column_stack((xyz,normals,uv,tint)).astype('<f4')
    assert vertices.shape[1]==11 and np.isfinite(vertices).all()
    blob=struct.pack('<II',len(xyz),tris.size)+vertices.tobytes()+tris.tobytes()
    (OUT/(name+'.zmesh')).write_bytes(struct.pack('<I',len(blob))+zlib.compress(blob,6))
    layout['surfaces'][name]=surface

def place(name,x,y,z=0,scale=1,angle=0):
    layout['instances'].append([name,round(x,4),round(y,4),round(z,4),round(scale,4),round(angle,4)])

def xyz(a):
    return [a[0],-a[2],a[1]]

def botany():
    for species in ('Cherry','Maple','Willow','Daisy','Lavender','Grass','Fern','Cosmos'):
        desc=json.loads((WORK/(species+'.json')).read_text())
        # Keep four independent limbs. Other branches are combined to reduce draw calls.
        ids=[1,2,3,7] if species=='Maple' else []
        for fork in desc['perches']:
            if fork['group'] in ids:
                layout['forks'].append([fork['group'], *xyz(fork['tip'])])
        for part in desc['out']:
            name=part['name']
            for suffix in ('Color','Normal'):
                raw=(WORK/(name+suffix+'.rgba')).read_bytes()
                im=Image.frombytes('RGBA',(part['width'],part['height']),raw)
                # TreeGen's first row corresponds to v=0. Normal maps are OpenGL.
                if suffix=='Normal':im=im.convert('RGB')
                im.save(OUT/(name+suffix+'.png'))
            n=part['n']
            with open(WORK/(name+'.bin'),'rb') as f:
                def block(width,dtype='<f4',count=n):
                    return np.fromfile(f,dtype,count*width).reshape(count,width)
                pos,normal,uv,tint=block(3),block(3),block(2),block(3)
                tris=block(3,'<u4',part['count']//3)
                groups=block(1,'<u2').ravel()
                assert not f.read(1)
            pos=pos[:,[0,2,1]]*[1,-1,1]
            normal=normal[:,[0,2,1]]*[1,-1,1]
            groups[~np.isin(groups,ids)]=0
            for i in [0]+ids:
                faces=tris[groups[tris[:,0]]==i]
                unique,local=np.unique(faces.ravel(),return_inverse=True)
                emit(name+(str(i) if i else ''),name,pos[unique],normal[unique],uv[unique],
                     np.clip(tint[unique] * 1.25,0,1),local)
    place('CherryBark',-3.9,1.15,0,.86,17)
    place('CherryLeaf',-3.9,1.15,0,.86,17)
    for i in ['','1','2','3','7']:
        for part in ('Bark','Leaf'):place('Maple'+part+i,3.75,-.35,0,.89)
    for x,y,k,a in [(5.6,8,.94,56),(-9.6,6,.73,102),(-9,-7,.81,212),(10,-6,.76,45)]:
        for part in ('Bark','Leaf'):place('Willow'+part,x,y,0,k,a)

def textures():
    # Tileable fractal noise, with elongated grain for the timbers.
    for name,rgb,rough in [('Slate',(102,101,94),.32),('Oak',(105,74,47),.58),
             ('Granite',(156,151,132),.72),('Soil',(69,65,40),.88),
             ('Meadow',(134,161,74),.88),('Water',(73,116,128),.115),
             ('Ridge',(87,105,98),.85),('Bronze',(70,57,36),.38)]:
        size=512
        h=np.zeros((size,size))
        for n in (4,8,16,32,64,128,256,512):
            arr=rng.normal(size=(n,max(2,n//(10 if name=='Oak' else 1))))
            # Resize one seamless tile surrounded by neighbours.
            f=Image.fromarray(np.tile(arr,(3,3)).astype('f')).resize((size*3,size*3),Image.Resampling.BICUBIC)
            h+=np.array(f)[size:2*size,size:2*size]/(n/4)**.32
        h/=h.std()
        grain=h*.165+rng.normal(0,.035,h.shape)
        if name=='Water':grain*=.16
        col=np.clip((1+grain[:,:,None])*np.array(rgb),0,255).astype('uint8')
        slope=.056 if name=='Water' else .32
        v=np.stack([(np.roll(h,1,a)-np.roll(h,-1,a))*slope for a in [1,0]]+[np.ones_like(h)],axis=-1)
        v/=np.linalg.norm(v,axis=-1,keepdims=True)
        Image.fromarray(col).save(OUT/(name+'Color.png'))
        Image.fromarray(((v+1)*127.5).astype('uint8')).save(OUT/(name+'Normal.png'))

# Work on a new data block for each asset. Never clear an existing scene.
def sculpture(name,surface,verts,faces,bevel=0,smooth=False,colors=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    if bevel:
        mod=obj.modifiers.new('Worn edges','BEVEL')
        mod.width=bevel
        mod.segments=3
    deps=bpy.context.evaluated_depsgraph_get()
    evaluated=obj.evaluated_get(deps)
    m=evaluated.to_mesh()
    m.calc_loop_triangles()
    points=np.array([v.co[:] for v in m.vertices])
    norm=np.array([v.normal[:] for v in m.vertices])
    ix=np.array([t.vertices[:] for t in m.loop_triangles])
    # Box projection split on face normal. Keep terrain and water smooth.
    if smooth:
        emit(name,surface,points,norm,points[:,:2]*.8,colors if colors is not None else [1]*3,ix)
    else:
        flat=ix.ravel()
        vectors=np.repeat([t.normal[:] for t in m.loop_triangles],3,axis=0)
        uv=np.empty((len(flat),2))
        for axis in range(3):
            mask=abs(vectors).argmax(axis=1)==axis
            uv[mask]=np.delete(points[flat[mask]],axis,axis=1)
        emit(name,surface,points[flat],vectors,uv*1.5,[1]*3,np.arange(len(flat)))
    evaluated.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)

def planks(name,surface,parts,bevel=.009):
    vertices=[]; faces=[]
    for x,y,z,w,d,h in parts:
        o=len(vertices)
        for k in (-1,1):
            for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
                vertices.append((x+i*w/2,y+j*d/2,z+k*h/2))
        for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            faces.append(tuple(o+i for i in f))
    sculpture(name,surface,vertices,faces,bevel)

def lathe(name,surface,profile,n=64,stone=False):
    verts=[]; faces=[]
    for j,(r,h) in enumerate(profile):
        for i in range(n):
            a=tau*i/n
            radius=r*(1+.085*sin(3*a)+.073*cos(7*a)+.068*sin(5*a)) if stone else r
            verts.append((cos(a)*radius,sin(a)*radius*(.78 if stone else 1),h))
            if j:
                u=j*n+i;v=j*n+(i+1)%n
                faces.append((u-n,v-n,v,u))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(verts)-n,len(verts))))
    sculpture(name,surface,verts,faces,.005 if not stone else .012)

def furniture():
    lathe('Bath','Granite',[(.245,0),(.24,.09),(.20,.115),(.185,.15),(.154,.19),(.14,.3),
        (.114,.59),(.14,.7),(.185,.735),(.187,.78),(.27,.8),(.4,.855),(.485,.93),
        (.494,.975),(.48,.994),(.436,.993),(.423,.951),(.365,.897),(.24,.874),(.01,.87)])
    lathe('Pool','Water',[(.421,.95),(.425,.964)])
    for kind in ['Pool','Bath']:place(kind,-.83,-.95)
    bench=[(0,i*.098,.464,1.95,.09,.046) for i in range(-2,3)]
    bench += [(0,.227,.58+i*.108,1.95,.048,.093) for i in range(4)]
    for x in [-.815,.815]:
        bench += [(x,.204,.5,.074,.075,1),(x,-.2,.225,.074,.075,.45),(x,0,.403,.09,.52,.08),
                  (x,0,.685,.085,.57,.045),(x,-.195,.56,.047,.048,.22)]
    bench += [(0,0,.312,1.68,.056,.096)]
    planks('Bench','Oak',bench)
    place('Bench',-2.8,.65,0,1,24)
    beams=[(x,y,1.23,.142,.142,2.46) for x in [-1.28,1.28] for y in [-1.62,1.62]]
    beams += [(x,0,2.46,.145,4.08,.2) for x in [-1.28,1.28]]
    beams += [(0,i*.45,2.62,3.32,.088,.16) for i in range(-4,5)]
    beams += [(1.28,i*.26,1.28,.037,.036,2.12) for i in range(-6,7)]
    beams += [(1.32,0,i*.27,.04,3.24,.044) for i in range(1,9)]
    planks('Pergola','Oak',beams)
    place('Pergola',2.58,2.41)
    lathe('Lamp','Bronze',[(.12,0),(.12,.055),(.045,.096),(.035,.56),(.135,.61),(.13,.644),
          (.042,.655),(.042,.867),(.176,.87),(.175,.889),(.053,.96),(.023,1.01)],12)
    lathe('Glow','Glow',[(.098,.64),(.095,.877)],12)
    for x,y in [(2.46,-2.65),(.78,1.63),(3.79,5.46),(-4,-2.61),(-5.4,5.9)]:
        place('Lamp',x,y);place('Glow',x,y)
    for i in range(5):
        lathe('Slate'+str(i),'Slate',[(.38,-.12),(.451,-.04),(.423,.012),(.375,.029)],13+i,True)
    lathe('Wet','Soil',[(.34,0),(.335,.008)],19,True)
    lathe('Ripple','Ripple',[(.353,0),(.353,.003),(.348,.003),(.348,0)],64)
    # Restrict the ripple to its rim in the renderer.
    lathe('Drop','Water',[(.001,0),(.001,.105)],5)


def path(y):return 1.27+.92*sin(.43*y+.64)
def valley():
    for i in range(31):
        y=-9.25+i*.603
        place('Slate'+str(i%5),path(y)+uniform(-.12,.12),y,0,uniform(.87,1.23),uniform(-15,15))
    for i in range(300):
        y=uniform(-9.8,9.45)
        place('Slate'+str(i%5),path(y)+pick([-1,1])*uniform(.39,.7),y,.005,uniform(.03,.16),uniform(0,360))
    for name,mat,y0,y1,z in [('Earth','Soil',-10,10,-.006),('Lake','Water',-360,360,-.52)]:
        w=10 if name=='Earth' else 360
        sculpture(name,mat,[(-w,y0,z),(w,y0,z),(w,y1,z),(-w,y1,z)],[(0,1,2,3)])
        place(name,0,0)
    # Receding folds of an alpine basin, with a lower saddle around the lake outlet.
    for ring,radius in enumerate([57,109,182,282]):
        verts=[]; faces=[];colors=[]
        for j in range(36):
            for i in range(384):
                a=i*tau/384
                r=radius*(.82+j*.014+.07*sin(a*6+ring)+.06*cos(3*a))
                h=(.31+.076*sin(7*a+ring)+.05*cos(11*a+2*ring)+.034*cos(a*23)
                    +.016*sin(a*47))*(.23+.78*min(abs(sin(a+.12*ring))*2,1))
                z=radius*h*(1-abs(j-24)/24)**1.2+uniform(-.009,.009)*radius-2
                verts.append((r*sin(a),r*cos(a),z))
                colors.append([.29,.4,.35] if z<.19*radius else [.86,.83,.76])
                if j:
                    u=j*384+i;v=j*384+(i+1)%384
                    faces.append((u-384,u,v,v-384))
                if ring==0 and 1<=z and j<22 and random.random()<.51:
                    place('Needle',verts[-1][0],verts[-1][1],z-.58,uniform(.7,2.2),i)
        sculpture('Hill'+str(ring),'Ridge',verts,faces,smooth=True,colors=colors)
        place('Hill'+str(ring),0,0)
    for i in range(160):
        a=tau*i/160; x,y=cos(a),sin(a); k=10/max(abs(x),abs(y))
        place('Slate'+str(i%5),x*k,y*k,-.12,uniform(1,2.6),uniform(0,360))
    for i in range(560):
        x,y=uniform(-9.8,9.8),uniform(-9.8,9.8)
        if abs(x-path(y))<.62 or math.hypot(x+.83,y+.95)<.5 or (abs(x+2.8)<1.15 and abs(y-.65)<.6):continue
        if abs(x)<2 and -5.9<y<-1.9:continue
        s=sin(x*2.5+y*.6)+cos(y*1.6)
        kind='Grass' if s<-.4 else 'Fern' if s<.33 else 'Daisy' if s<1.2 else pick(['Cosmos','Lavender'])
        place(kind+'Leaf',x,y,-.008,uniform(.65,1.32),uniform(0,360))
    for i in range(42):
        y=uniform(-4.6,4.7)
        place('DaisyLeaf',path(y)+pick([-1,1])*uniform(.55,.86),y,0,uniform(.4,.67),uniform(0,360))
    for i in range(32):
        a=uniform(0,tau);r=uniform(.36,1.13)
        place(pick(['FernLeaf','DaisyLeaf','GrassLeaf']),-.83+cos(a)*r,-.95+sin(a)*r,0,uniform(.4,.87),uniform(0,360))

def details():
    # One continuous feathered lawn, leaving a walkable path and an open planting bed.
    for cell in range(4):
        verts=[];faces=[];colors=[]
        for j in range(4200):
            x=uniform(-10,10);y=uniform(-10,10)
            if (x>0)+2*(y>0)!=cell:continue
            gap=abs(x-path(y))
            if gap<uniform(.37,.62) or (abs(x+2.8)<1 and abs(y-.65)<.47):continue
            if -3.9<y<-2 and -2.1<x<.22:continue
            if math.hypot(x+.83,y+.95)<.25:continue
            length=uniform(.07,.22)*min(1,gap)
            for b in range(16):
                u=x+uniform(-.17,.17);v=y+uniform(-.17,.17)
                ang=uniform(0,tau); c,d=cos(ang),sin(ang)
                w=uniform(.005,.014);h=length*uniform(.62,1.35)
                idx=len(verts)
                for t in (0,.54,1):
                    for side in (-1,1):
                        dx=side*w*(1.03-t)
                        verts.append((u+t*t*h*(.66*c+.24)-dx*d,v+t*t*h*.8*d+dx*c,t*h-.013))
                        colors.append((.35+.5*t,.35+.6*t,.3+.34*t))
                    if t:faces.append((idx,idx+1,idx+3,idx+2));idx+=2
        name='Meadow'+str(cell)
        sculpture(name,'Meadow',verts,faces,smooth=True,colors=colors);place(name,0,0)
    # The mossy carpet and cropped lawn share open gravel seams.
    for i in range(340):
        x=uniform(-9.9,9.9);y=uniform(-9.9,9.9)
        if abs(x-path(y))<.87 or (-4<y<-2 and -2.1<x<.22):continue
        place('GrassLeaf',x,y,-.009,uniform(.45,1.17),uniform(0,360))
    for i in range(162):
        y=uniform(-5,5)
        x=path(y)+pick([-1,1])*uniform(.68,2.3)
        if -4<y<-2 and -2.1<x<.22:continue
        place(pick(['DaisyLeaf','GrassLeaf','GrassLeaf','LavenderLeaf','FernLeaf']),x,y,-.007,uniform(.4,.85),uniform(0,360))
    # A pine silhouette broken into drooping whorls, for the distant banks.
    verts=[];faces=[];colors=[]
    for j in range(41):
        angle=j*2.4;r=(1-j/47)*uniform(.19,.43)
        x,y=cos(angle)*r,sin(angle)*r
        height=.26+j*.042
        i=len(verts)
        verts += [(0,0,height+.37),(x-y*.4,y+x*.4,height),(x*1.36,y*1.36,height+.12),
                  (x+y*.4,y-x*.4,height-.04),(0,0,height-.17)]
        colors += [(1,1,1),(.35,.45,.3),(.8,.93,.76),(.6,.65,.55),(.28,.3,.2)]
        for f in ((0,1,2),(0,2,3),(0,3,4),(0,4,1),(4,3,2),(4,2,1)):faces.append(tuple(i+n for n in f))
    sculpture('Needle','Pine',verts,faces,smooth=True,colors=colors)
    # A climbing evergreen traces the outer upright and canopy.
    verts=[];faces=[];colors=[]
    for j in range(16):
        for i in range(110):
            t=i/109
            a=uniform(0,tau);u=cos(a);v=sin(a)
            x=3.84-.12*cos(t*16+j) if t<.52 else 3.84-(t-.52)*5.5
            y=1.95+1.53*cos(j*4.2)+.11*sin(t*34)
            z=min(t*5.1,2.67)+.055*sin(t*36+j*6)
            l=uniform(.085,.213);w=l*.27;idx=len(verts)
            verts.extend([(x,y,z),(x+u*l*.42-w*v,y+v*l*.42+w*u,z+.04),
                          (x+u*l*.5,y+v*l*.5,z+.055),(x+u*l,y+v*l,z+uniform(-.129,.06)),
                          (x+u*l*.42+w*v,y+v*l*.42-w*u,z+.04)])
            colors.extend([(uniform(.42,.89),uniform(.56,1),.52)]*5)
            for f in [(0,2,1),(1,2,3),(2,4,3),(0,4,2)]:faces.append(tuple(idx+n for n in f))
    sculpture('Climber','Meadow',verts,faces,smooth=True,colors=colors);place('Climber',0,0)

if __name__=='__main__':
    botany()
    textures()
    furniture()
    valley()
    details()
    (ROOT/'Content/Garden/layout.json').write_text(json.dumps(layout,separators=(',',':')))
    print('Built',len(layout['surfaces']),'shared assets and',len(layout['instances']),'placements')
