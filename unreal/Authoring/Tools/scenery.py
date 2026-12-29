"""Author irregular ridges and grouped tree stands; preserve all gameplay coordinates."""
from pathlib import Path
import json,math,struct,zlib
import numpy as np
root=Path(__file__).resolve().parents[2];art=root/'Authoring/SourceArt'
rng=np.random.default_rng(8282)
botany=json.loads((root/'Content/Garden/scenery_botany.json').read_text())
result={'surfaces':{},'instances':[],'replace':['Needle','Hill0','Hill1','Hill2','Hill3'],'generator':'scenery.py / ProcThreeTree','seed':8282}
for tree in botany['trees']:
 for p in tree['parts']:result['surfaces'][p['key']]=p['key']
# Broad, offset basins with fractured ridgelines, gullies and a low outlet.
def height(a,t,ring):
 crest=.55+.15*np.sin(a*3.1+ring*1.7)+.12*np.cos(a*7+ring)+.065*np.sin(a*17+ring*2)+.03*np.cos(a*37)
 if ring==0:crest=.55+.15*np.sin(a*3.1)+.12*np.cos(a*7)+.025*np.sin(a*17)
 gullies=np.abs(np.sin(a*19+t*6+np.sin(a*7)))**1.7
 shoulder=np.maximum(0,np.sin(np.clip(t,0,1)*np.pi))**.76
 outlet=.62+.38*np.minimum(1,np.abs(np.sin(a+ring*.18))*2.7)
 return shoulder*(crest*([10,48,105,185][ring])-(1-t)*gullies*[.8,5,9,16][ring])*outlet-1.1
for ring,(start,width) in enumerate([(34,83),(98,155),(215,265),(420,420)]):
 n,m=448,57;a,t=np.meshgrid(np.arange(n)*math.tau/n,np.linspace(0,1,m));radius=start+t*width+(6+ring*7)*np.sin(a*5+ring)+(4+ring*5)*np.sin(a*9+t*2)
 x=radius*np.sin(a)+ring*9;y=radius*np.cos(a)-ring*13;z=height(a,t,ring)
 xyz=np.stack((x,y,z),-1);du=np.roll(xyz,-1,axis=1)-np.roll(xyz,1,axis=1);dv=np.gradient(xyz,axis=0);normal=np.cross(du,dv);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
 if normal[...,2].mean()<0:normal=-normal
 slope=1-np.clip(normal[...,2],0,1);alt=np.clip((z/[18,42,90,155][ring])-.25,0,1)
 forest=np.array([.27,.34,.22]);rock=np.array([.64,.64,.57]);mix=np.clip(slope*1.7+alt*.7,0,1)[...,None]
 colour=forest*(1-mix)+rock*mix;colour*=.85+.15*np.sin(a*23+t*6)[...,None]
 if ring>=2:
  snow=np.clip((z-[0,0,67,116][ring])/25,0,.8)*(1-slope)
  colour=colour*(1-snow[...,None])+np.array([.86,.88,.86])*snow[...,None]
 verts=np.concatenate((xyz,normal,np.stack((x*.027,y*.027),-1),colour),axis=-1).astype('<f4').reshape(-1,11)
 faces=[]
 for j in range(m-1):
  for i in range(n):
   u=j*n+i;v=j*n+(i+1)%n;faces.extend([(u,v+n,u+n),(u,v,v+n)])
 ix=np.array(faces,dtype='<u4');raw=struct.pack('<II',len(verts),ix.size)+verts.tobytes()+ix.tobytes();key=f'Valley{ring}'
 (art/(key+'.zmesh')).write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw,6));result['surfaces'][key]='Forest' if ring==0 else 'Ridge';result['instances'].append([key,0,0,0,1,0])
 # Uneven stands: open gullies, clear ridgelines and several crown shapes, not rows of cones.
 if ring==0:
  for k in range(320):
   angle=float(rng.uniform(0,math.tau));radial=float(rng.uniform(.03,.63));h=float(height(angle,radial,ring))
   cluster=math.sin(angle*11)+math.cos(angle*7+radial*14)
   if h<.4 or cluster<-.7:continue
   r=start+radial*width+6*math.sin(angle*5)+4*math.sin(angle*9+radial*2)
   px,py=r*math.sin(angle),r*math.cos(angle);kind=int(rng.choice([0,1,2],p=[.42,.42,.16]));scale=float(rng.uniform(.45,1.25));yaw=float(rng.uniform(0,360))
   for part in ['Bark','Leaf']:result['instances'].append([f'Distant{kind}{part}',px,py,h-.12,scale,yaw])
# Low stone granules make the bed edge and paving contact readable at eye height.
for k in range(400):
 x,y=rng.uniform(-9.7,9.7,2);p=1.27+.92*math.sin(y*.43+.64)
 if abs(x-p)>.95:continue
 result['instances'].append([f'Slate{k%5}',float(x),float(y),.015,float(rng.uniform(.018,.05)),float(rng.uniform(0,360))])
# Expanded starter ground; the original visual-study ground keeps its dimensions.
points=[(-16,-20,-.006),(16,-20,-.006),(16,20,-.006),(-16,20,-.006)]
v=np.array([[x,y,z,0,0,1,x*.8,y*.8,1,1,1] for x,y,z in points],dtype='<f4');ix=np.array([0,1,2,0,2,3],dtype='<u4');raw=struct.pack('<II',4,6)+v.tobytes()+ix.tobytes()
(art/'StarterGround.zmesh').write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw));result['surfaces']['StarterGround']='Ground'
# Continuous woodland floor fills the space between the playable rectangle and foothills.
points=[(-120,-120,-.025),(120,-120,-.025),(120,120,-.025),(-120,120,-.025)]
v=np.array([[x,y,z,0,0,1,x*.8,y*.8,1,1,1] for x,y,z in points],dtype='<f4');raw=struct.pack('<II',4,6)+v.tobytes()+ix.tobytes()
(art/'WoodlandFloor.zmesh').write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw));result['surfaces']['WoodlandFloor']='Ground';result['instances'].append(['WoodlandFloor',0,0,0,1,0])
(root/'Content/Garden/scenery.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
print('Wrote four irregular ridge meshes and',len(result['instances']),'scenery placements')
