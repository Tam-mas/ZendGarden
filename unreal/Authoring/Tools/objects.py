"""Build garden furniture studies in a separate background Blender process."""
import sys,json,math
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import garden as g
ROOT=g.ROOT
existing=json.loads((ROOT/'Content/Garden/layout.json').read_text())
g.layout=existing

def vessel(name,material,profile,n=96):
    verts=[];faces=[]
    for j,(r,z) in enumerate(profile):
        for i in range(n):
            a=2*math.pi*i/n
            verts.append((r*math.cos(a),r*math.sin(a),z))
            if j: faces.append(((j-1)*n+i,(j-1)*n+(i+1)%n,j*n+(i+1)%n,j*n+i))
    faces.extend([tuple(reversed(range(n))),tuple(range((len(profile)-1)*n,len(profile)*n))])
    original=g.emit
    def cylindrical(key,surface,points,normals,_uv,tint,tris):
        points=np.asarray(points);normals=np.asarray(normals);flat=np.asarray(tris).reshape(-1)
        # Duplicate UV seam corners while preserving the smooth lathe normals.
        triangles=points[flat].reshape(-1,3,3)
        u=(np.arctan2(triangles[:,:,1],triangles[:,:,0])/(2*math.pi))%1
        seams=np.ptp(u,axis=1)>.5
        u[seams]+=u[seams]<.5
        uv=np.stack([u*3,triangles[:,:,2]*2],axis=-1).reshape(-1,2)
        original(key,surface,points[flat],normals[flat],uv,tint,np.arange(len(flat)))
    try:
        g.emit=cylindrical
        g.sculpture(name,material,verts,faces,smooth=True)
    finally: g.emit=original

def timbers(name,parts,bevel=.008):
    # Preserve each board's longitudinal grain instead of projecting one world-axis texture.
    chunks=[]
    original=g.emit
    def collect(_name,_surface,points,normals,uv,tint,tris):
        chunks.append((np.asarray(points),np.asarray(normals),np.asarray(tris)))
    try:
        g.emit=collect
        for row in parts: g.planks(name,'Oak',[row],bevel)
    finally: g.emit=original
    positions=[];normals=[];coords=[];tints=[];faces=[];offset=0
    for i,((points,vectors,tris),row) in enumerate(zip(chunks,parts)):
        centre=np.asarray(row[:3]);dims=np.asarray(row[3:]);length=int(dims.argmax())
        uv=np.empty((len(points),2));local=points-centre
        face_axis=abs(vectors).argmax(axis=1)
        for normal_axis in range(3):
            mask=face_axis==normal_axis
            across=next(a for a in range(3) if a!=length and a!=normal_axis)
            if normal_axis==length:
                axes=[a for a in range(3) if a!=length]
                uv[mask]=local[mask][:,axes]*[6,1.5]
            else:
                uv[mask,0]=local[mask,length]*1.1
                uv[mask,1]=local[mask,across]*2.5
        uv+=np.array([i*.379,i*.613])
        tone=.90+.12*(.5+.5*math.sin(i*2.399))
        positions.append(points);normals.append(vectors);coords.append(uv)
        tints.append(np.tile([tone,tone*.98,tone*.94],(len(points),1)))
        faces.append(tris+offset);offset+=len(points)
    original(name,'Oak',np.concatenate(positions),np.concatenate(normals),np.concatenate(coords),np.concatenate(tints),np.concatenate(faces))

# Smooth turned stone with a thick rolled rim and a carved foot; retain the water height.
vessel('Bath','Granite',[(.24,0),(.25,.025),(.25,.065),(.23,.09),(.19,.12),(.18,.16),(.145,.20),(.125,.30),(.112,.56),(.12,.66),(.16,.73),(.18,.77),(.26,.80),(.39,.855),(.48,.925),(.495,.97),(.49,.991),(.475,.999),(.45,.996),(.431,.981),(.424,.952),(.367,.900),(.25,.874),(.01,.87)])
# A slatted chair with armrests, rails and a low shelf on the potting bench.
chair=[(i*.104,0,.45,.096,.52,.044) for i in range(-2,3)]
chair += [(i*.104,.235,.73,.096,.042,.48) for i in range(-2,3)]
for x in [-.265,.265]:
    chair += [(x,y,.225,.055,.055,.45) for y in [-.21,.21]]
    chair += [(x,0,.405,.065,.56,.07),(x,0,.67,.072,.59,.038),(x,-.20,.56,.045,.045,.22)]
timbers('CedarChair',chair,.008)
lakeside=[(0,i*.098,.464,1.95,.09,.046) for i in range(-2,3)]
lakeside += [(0,.227,.58+i*.108,1.95,.048,.093) for i in range(4)]
for x in [-.815,.815]:
    lakeside += [(x,.204,.5,.074,.075,1),(x,-.2,.225,.074,.075,.45),(x,0,.403,.09,.52,.08),(x,0,.685,.085,.57,.045),(x,-.195,.56,.047,.048,.22)]
lakeside += [(0,0,.312,1.68,.056,.096)]
timbers('Bench',lakeside,.009)
bench=[(i*.105,0,.87,.097,.64,.055) for i in range(-7,8)]
bench += [(x,y,.43,.075,.075,.86) for x in [-.68,.68] for y in [-.245,.245]]
bench += [(i*.12,0,.21,.11,.56,.04) for i in range(-5,6)]
bench += [(0,.27,1.02,1.57,.045,.24),(0,-.26,.76,1.44,.04,.15)]
timbers('PottingBench',bench,.007)
vessel('TerracottaPot','Terracotta',[(.17,0),(.18,.025),(.22,.36),(.242,.375),(.246,.415),(.233,.429),(.218,.42),(.209,.383),(.165,.07),(.02,.07)])
g.planks('StoneTrough','Granite',[(0,0,.07,1.25,.55,.14),(-.59,0,.22,.09,.55,.36),(.59,0,.22,.09,.55,.36),(0,-.23,.22,1.13,.09,.36),(0,.23,.22,1.13,.09,.36)],.025)
raised=[]
for z in [.095,.265,.435]:
    raised += [(0,-.46,z,1.55,.06,.16),(0,.46,z,1.55,.06,.16),(-.745,0,z,.06,.86,.16),(.745,0,z,.06,.86,.16)]
raised += [(x,y,.27,.075,.075,.54) for x in [-.72,.72] for y in [-.435,.435]]
timbers('RaisedBed',raised,.006)
g.planks('RaisedSoil','Soil',[(0,0,.405,1.40,.83,.09)],.018)
g.planks('PaverPanel','Slate',[(x*.405,y*.405,.025+.004*math.sin(x*2+y),.39,.39,.05) for x in [-1,0,1] for y in [-1,0,1]],.012)
g.planks('StudyGround','Soil',[(0,0,-.07,6,6,.12)],.01)
# Ceramic surface with wheel marks and small mineral speckles.
y,x=np.mgrid[0:512,0:512];rng=np.random.default_rng(1024)
marks=.05*np.sin(y*.28)+.02*np.sin(y*1.7)+rng.normal(0,.025,(512,512))
col=np.clip(np.array([168,83,52])*(1+marks[:,:,None]),0,255).astype('uint8')
Image.fromarray(col).save(g.OUT/'TerracottaColor.png')
h=marks;v=np.stack([np.roll(h,1,1)-np.roll(h,-1,1),np.roll(h,1,0)-np.roll(h,-1,0),np.ones_like(h)*2],axis=-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
Image.fromarray(((v+1)*127.5).astype('uint8')).save(g.OUT/'TerracottaNormal.png')
items=[
 ('BirdbathDetail','Carved stone birdbath',[['Bath',0,0,0,1],['Pool',0,0,0,1]],1.15),
 ('ChairDetail','Cedar garden chair',[['CedarChair',0,0,0,1]],1.15),
 ('BenchDetail','Slatted lakeside bench',[['Bench',0,0,0,1]],1.75),
 ('PottingDetail','Potting bench and terracotta',[['PottingBench',0,0,0,1],['TerracottaPot',0,.38,.9,.65]],1.8),
 ('PlanterDetail','Wheel-marked terracotta planter',[['TerracottaPot',0,0,0,1]],.65),
 ('TroughDetail','Weathered stone trough',[['StoneTrough',0,0,0,1]],1.35),
 ('RaisedBedDetail','Cedar raised bed',[['RaisedBed',0,0,0,1],['RaisedSoil',0,0,0,1]],1.65),
 ('PaversDetail','Soft-edged slate paving',[['PaverPanel',0,0,0,1]],1.45),
 ('LanternDetail','Bronze garden lantern',[['Lamp',0,0,0,1],['Glow',0,0,0,1]],1.1)
]
(ROOT/'Content/Garden/objects.json').write_text(json.dumps([dict(id=i,name=n,parts=p,span=s) for i,n,p,s in items],indent=2)+'\n')
(ROOT/'Content/Garden/layout.json').write_text(json.dumps(g.layout,separators=(',',':')))
print('Built nine object studies; preserved established placements.')
