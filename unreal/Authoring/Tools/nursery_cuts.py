"""Pick whole organs from the pinned mature ProcThreeTree topology.

Each index refers to a connected surface, never to a triangle inside it.
Record the mature roots before assigning the rebuilt corollas and blades.
"""
import json
import numpy as np
from scipy.spatial import cKDTree
from botanical_detail import root, read, write, faces

growth=root/'Content/Garden/growth.json'
plants=json.loads(growth.read_text())
adult={x['id']:x['stages'][2] for x in plants['plants']}


def barrel_flowers():
    # The original barrel has one continuous skin. Give it six independent
    # flower heads on the crown so a snip never leaves a hole in the ribs.
    stage=adult['BarrelCactus']
    v,ix=read(stage['key'])
    if len(v)!=3298+4698*4:
        assert stage.get('crownFlowers')==6 and len(v)==3298+4698*4+6*16*63
        return
    petals=[]
    t,u=np.mgrid[0:1:9j,-1:1:7j]
    for head in range(6):
        angle=head*np.pi/3+.16*np.sin(head*4)
        centre=np.array([.145*np.cos(angle),.145*np.sin(angle),.682])
        for j in range(16):
            a=j*2.4+angle
            radius=(.004+.049*t**1.6)*(1-.39*j/16)
            width=(.001+.017*np.sin(np.pi*t)**.7)*u
            z=.086*t-.024*t**3+.006*t*u*u+.013*t*j/16
            pos=centre+np.stack([radius*np.cos(a)-width*np.sin(a),
                                 radius*np.sin(a)+width*np.cos(a),z],-1)
            norm=np.cross(np.gradient(pos,axis=1),np.gradient(pos,axis=0))
            norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
            color=np.stack([.66+.34*t,.18+.58*t,.022+.12*t],-1)
            petals.append(np.concatenate([pos,norm,((u+1)*.23)[...,None],(.55+.41*t)[...,None],color],-1))
    indices=np.vstack([ix,faces(len(petals),9,7)+len(v)])
    write(stage['key'],np.vstack([v,np.array(petals).reshape(-1,11)]),indices)
    stage.update(crownFlowers=6,triangles=len(indices))
    growth.write_text(json.dumps(plants,indent=2,ensure_ascii=False)+'\n')


def clumps(points,limit):
    # Deterministic farthest-seed clustering keeps each outlying blade
    # selectable. A clump is represented by its closest actual shoot.
    if len(points)<=limit:return np.arange(len(points))
    chosen=[0]
    d=np.full(len(points),np.inf)
    while len(chosen)<limit:
        d=np.minimum(d,np.sum((points-points[chosen[-1]])**2,axis=1))
        chosen.append(int(np.argmax(d)))
    return cKDTree(points[chosen]).query(points)[1]


def nursery(key,geometry):
    p,label,start,n=geometry
    a=p[start]
    b=p[start+n-1]
    mid=np.add.reduceat(p,start,axis=0)/n[:,None]
    ids=np.zeros(len(n),int)
    order=np.arange(len(n))
    def size(num):return np.flatnonzero(n==num)
    def runs(main):
        ids[:]=np.searchsorted(main,order,side='right')
    def attach(anchor,children):
        ids[children]=ids[anchor[cKDTree(a[anchor]).query(a[children])[1]]]
    def singles(main,limit=28):
        ids[main]=1+clumps(mid[main],limit)
    def pairs(main):
        singles(main)
        ids[main+1]=ids[main]
    def spokes(main):
        runs(main)
        # Keep all the tissues of a head together even after the petal
        # resampling pass moved them to the back of the vertex buffer.
        extra=adult[key].get('corolla',{}).get('count',0)
        if extra:
            cut=len(n)-extra
            stem=order[:cut]
            if extra%len(main)==0 and key not in ('Campion','Artichoke','Columbine','Chamomile','Snapdragon','Lupine','SweetPea'):
                ids[cut:]=1+np.arange(extra)//(extra//len(main))
            else:
                attach(stem,order[cut:])

    grasses=('Grass BlueFescue Sedge FountainGrass FeatherGrass Switchgrass BloodGrass '
             'MoorGrass HairGrass QuakingGrass PinkMuhly Bentgrass SheepFescue Lomandra Lavender').split()
    if key in grasses:
        # Rooted blades, blades around the rim and their seed panicles.
        seeds=np.flatnonzero((b[:,2]-a[:,2])>.13*p[:,2].max())
        singles(seeds,14)
        attach(seeds,order[ids==0])
    elif key.endswith('Fern'):
        stems=size(174)
        runs(stems)
        ids[n==273]=0
        ids[ids>0]=1+clumps(mid[stems],28)[ids[ids>0]-1]
    elif key in ('Poppy','Lupine','Yarrow','SweetViolet','Foxglove'):
        main=size(63)
        if key=='Foxglove':main=main[a[main,2]<.01]
        spokes(main)
    elif key in ('Cornflower','WoodlandSunflower','Iris','SweetPea','Zinnia','Campion',
                 'Flannel','ChocolateLily','Daffodil','Snapdragon','Chamomile','Artichoke','Asparagus'):
        main=np.flatnonzero((n==n[0])&(a[:,2]<.004)&(b[:,2]>a[:,2]))
        main=main[np.r_[True,np.diff(main)>1]]
        spokes(main)
    elif key=='LilyOfTheValley':spokes(np.arange(0,183,61))
    elif key=='Columbine':spokes([0,304,562])
    elif key=='Cattleya':
        spokes([0,11,22])
        ids[33:45]=0   # non-flowering pseudobulbs
        ids[n==221]=np.repeat([1,2,3,0,0,0],2)
    elif key in ('Tomato','Pepper','Aubergine','Pea'):
        main=size(84)
        runs(main)
        if key=='Pepper':ids[n==208]=ids[n==14]
        roots=main[n[main-1]==42]
        ids[roots-1]=ids[roots]
    elif key=='Strawberry':
        for i,berry in enumerate(size(627)):
            ids[berry-1:berry+93]=i+1
    elif key=='Sunflower':
        singles(size(14))
        ids[n==247]=ids[n==14]
    elif key in ('Cucumber','Pumpkin'):
        # Side leaves and their petioles, protecting the fruit and runner.
        pairs(size(510)-1)
    elif key=='Carrot':runs(size(63))
    elif key=='Radish':runs(size(42))
    elif key=='Lettuce':singles(size(465))
    elif key=='Beetroot':runs(size(135)-1)
    elif key=='Basil':
        runs(size(45))
        attach(size(4),size(208))
    elif key=='Maize':singles(size(65))
    elif key=='Rhubarb':
        # Leave the central flower stalk and its panicle standing.
        for j,leaf in enumerate(size(803)):
            ids[leaf-2:leaf+1]=j+1
    elif key=='Leek':pairs(size(14))
    elif key=='Aloe':
        singles(size(391))
        attach(size(391),size(4))
    elif key in ('SnowballEcheveria','Houseleek','Haworthia'):
        singles(order,22)
    elif key=='Jade':
        runs(size(99)[1:])
        attach(size(35),size(121))
    elif key=='PandaPlant':runs(size(88))
    elif key=='Lithops':runs(size(378)[::2])
    elif key=='BunnyEars':runs(size(221)[[1,4]])
    elif key=='PricklyPear':
        pads=size(609)
        # Preserve pads supporting the terminal branches.
        terminals=pads[np.r_[np.diff(a[pads,2])<.04,True]]
        runs(pads)
        table=np.zeros(len(pads)+1,int)
        table[ids[terminals]]=np.arange(1,len(terminals)+1)
        ids=table[ids]
    elif key=='OldMan':runs(size(693))
    elif key=='OrganPipe':runs(size(567))
    elif key=='Saguaro':runs(size(558))
    elif key=='Fishhook':ids[n==35]=1+np.arange(126)//18
    elif key=='BarrelCactus':ids[n==63]=1+np.arange(96)//16
    elif key in ('FlyAgaric','Inkcap','Morel','Porcini'):runs(size(130))
    elif key in ('PearlOyster','PinkOyster'):pairs(size(250))
    elif key=='TurkeyTail':pairs(size(133))
    elif key in ('Milkcap','Chanterelle'):pairs(order[::2])
    elif key=='Puffball':singles(order)
    else:raise ValueError(key)
    assert 2<=ids.max()<=28,(key,ids.max())
    points=[]
    for j in range(1,ids.max()+1):
        items=np.flatnonzero(ids==j)
        # From the attachment to a distal point on real tissue. Ignore
        # tiny spines and pollen grains when choosing the pick segment.
        body=items[n[items]>=min(n[items].max(),8)]
        origin=a[body[0]]
        if key in grasses or key in ('SnowballEcheveria','Houseleek','Haworthia','Lettuce'):
            anchor=body[np.linalg.norm(mid[body]-mid[body].mean(0),axis=1).argmin()]
            origin=a[anchor]
            body=[anchor]
        cloud=p[np.concatenate([np.arange(start[i],start[i]+n[i]) for i in body])]
        tip=cloud[np.linalg.norm(cloud-origin,axis=1).argmax()]
        assert np.linalg.norm(tip-origin)>.002,(key,j)
        points.append((origin,tip))
    return ids[label],points
