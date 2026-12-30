"""Build lower cost ProcThreeTree stands, and small three-dimensional lawn details."""
import json
from joinery import surface, save, unit, root, np, X, Y, Z, cos, sin, pi
from botanical_detail import read, write

path = root/'Content/Garden/scenery.json'
scene = json.loads(path.read_text())
random = np.random.default_rng(8721)
rand = random.uniform


def grove(k):
    # Preserve a scattered subset of whole branchlets. Collapse each curled
    # six-point card to a quad, with extra area to retain the crown density.
    v,ix = read(f'Distant{k}Leaf')
    cards = v.reshape(-1,6,11)
    assert np.all(ix.reshape(-1,12)//6==np.arange(len(cards))[:,None])
    selected = cards[random.choice(len(cards),len(cards)//[7,6,8][k],replace=False)]
    leaves = selected[:,[0,2,3,5],:].copy()
    centre = leaves[:,:,:3].mean(axis=1,keepdims=True)
    leaves[:,:,:3] = centre+(leaves[:,:,:3]-centre)*[2.01,1.89,2.36][k]
    t = np.arange(len(selected))[:,None]*4+[0,1,3,0,3,2]
    key = f'Thicket{k}Leaf'
    write(key,leaves.reshape(-1,11),t)
    scene['surfaces'][key] = f'Distant{k}Leaf'
    # Quantise small twigs away and retain the actual trunk, branch junctions,
    # UV splits and colour. Lighting follows the source instead of a flat card.
    bark,faces = read(f'Distant{k}Bark')
    xyz = bark[:,:3]
    cells,index = np.unique(np.round(xyz/.116),axis=0,return_inverse=True)
    index=index.ravel()
    avg=np.zeros((len(cells),3))
    np.add.at(avg,index,xyz)
    bark[:,:3] = (avg/np.bincount(index)[:,None])[index]
    p = bark[faces,:3]
    area = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    faces = faces[np.linalg.norm(area,axis=1)>.0003]
    used,idx = np.unique(faces,return_inverse=True)
    key = f'Thicket{k}Bark'
    write(key,bark[used],idx.reshape(-1,3))
    scene['surfaces'][key] = f'Distant{k}Bark'
    print('Tree',k,'near',len(ix)+len(p),'far',t.size//3+len(faces))


def fan(k):
    # Each 40 cm patch mixes mown blades, longer arching blades and seedlings.
    # Their tips share the planting and clearance masks of the existing lawn.
    verts,triangles=[],[]
    for i in range(21+6*k):
        a,b=rand(-.198,.198,2)
        direction=rand(0,pi*2)
        h=rand(.041,.104)*(1+.105*k)
        pigment=np.array([.044,.101,.009])*rand(.61,1.23)+[.006*k,.003*k,.002*k]
        for _ in range(4):
            angle=direction+rand(-2.6,2.6)
            dx,dy=cos(angle),sin(angle)
            height=h*rand(.44,1.27)
            width=rand(.0014,.0042)
            lean=height*rand(.4,1.36)
            start=len(verts)
            for t,side in [(0,-1),(0,1),(.53,-1),(.53,1),(1,0)]:
                reach=.005+lean*t**1.58
                w=side*width*(1-.51*t)
                normal=unit(np.array([-dx*(1-t),-dy*(1-t),.45+t]))
                verts.append([a+dx*reach-dy*w,b+dy*reach+dx*w,height*(t*1.85-t*t*.85)-.009,
                              *normal,a,b,*pigment*(.23+.93*t)])
            triangles.extend([[start,start+2,start+1],[start+1,start+2,start+3],[start+2,start+4,start+3]])
    write(f'Sward{k}',np.array(verts),np.array(triangles))


def carpet(k):
    # Clover rosettes and plantain in gaps between grass fans.
    u,v = np.meshgrid(np.linspace(-1,1,4),np.linspace(.01,.99,5))
    for i in range(6+k):
        p = rand([-.171,-.167,.014],[.171,.167,.048])
        angle = rand(0,pi*2)
        for j in range(3 if i%3 else 7):
            a = angle+j*2*pi/(3 if i%3 else 7)
            d,t = X*cos(a)+Y*sin(a),Y*cos(a)-X*sin(a)
            r = rand(.029,.042) if i%3 else rand(.064,.087)
            w = .55 if i%3 else .165
            width = sin(v*pi)**.59*w
            xyz = p+r*(v[...,None]*d+(u*width)[...,None]*t+(
                .317*v+.091*u*u+.137*sin(4*v))[...,None]*Z)
            shade = np.array([.032,.107,.011])*rand(.62,1.24)
            color = shade*(.64+.43*v+.49*np.exp(-98*(v-.47-.14*abs(u))**2))[...,None]
            surface('Turf',xyz,color)
        # Narrow green stalk.
        s,h = np.meshgrid(np.linspace(0,2*pi,5),[0,1])
        stem = p+[0,0,-p[2]-.006]+np.stack([.001*cos(s),.001*sin(s),h*(p[2]+.006)],-1)
        surface('Turf',stem,[.024,.057,.006],wrap=True)
    # A few pale meadow daisies, kept sparse so they do not resemble harvests.
    if k in (1,4):
        for j in range(10):
            a=2*pi*j/10
            l=.013*v
            w=.003*u*sin(v*pi)**.62
            surface('Turf',p+np.stack([l*cos(a)-w*sin(a),l*sin(a)+w*cos(a),.003*v+.003],-1),[.81,.72,.48])
        surface('Turf',p+np.stack([u*.003,(v-.5)*.006,.006-.001*u*u],-1),[.61,.29,.008])
    # Windfall in the shorter border grass. Raised central ribs, curled
    # margins and a narrow petiole share the existing groundcover batch.
    if k in (0,1,3):
        d=np.random.default_rng(962+k)
        u,v=np.meshgrid(np.linspace(-1,1,7),np.linspace(.01,.99,10))
        for j in range(1+(k==0)):
            a=d.uniform(0,2*pi)
            w=.017*u*sin(pi*v)**.78*(1+.12*cos(23*v))
            l=v*d.uniform(.049,.084)
            h=.004+.007*u*u+.005*sin(4*v)+.005*v+.002*np.exp(-24*u*u)
            at=d.uniform([-.14,-.14,0],[.14,.14,0])
            p=at+np.stack([l*cos(a)-w*sin(a),l*sin(a)+w*cos(a),h],-1)
            colour=np.array([.24,.112,.021])*(.7+.28*v+.49*np.exp(-24*u*u))[...,None]
            surface('Turf',p,colour)
    scene['surfaces'].update(save(f'Understory{k}',exact=True))


if __name__=='__main__':
    for k in range(3):
        grove(k)
    for k in range(5):
        fan(k)
        carpet(k)
    path.write_text(json.dumps(scene,separators=(',',':'))+'\n')
