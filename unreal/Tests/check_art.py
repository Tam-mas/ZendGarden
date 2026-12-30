"""Validate the exact layout, zlib streams, material inputs and imported assets."""
from pathlib import Path
import numpy as np
import ast
import json
import math
import re
import struct
import sys
import zlib

root = Path(__file__).resolve().parents[1]
art = root/'Authoring/SourceArt'
layout = json.loads((root/'Content/Garden/layout.json').read_text())
surfaces = dict(layout['surfaces'])
starter_lawn = json.loads((root/'Content/Garden/starter_lawn.json').read_text())
surfaces.update(starter_lawn['surfaces'])
scenery=json.loads((root/'Content/Garden/scenery.json').read_text())
surfaces.update(scenery['surfaces'])
kit=json.loads((root/'Content/Garden/home_kit.json').read_text())
assert len(kit['items'])==16
surfaces.update(kit['surfaces'])
interface=json.loads((root/'Content/Garden/interface.json').read_text())
pond=json.loads((root/'Content/Garden/pond.json').read_text())
assert set(pond)=={'PondBank','PondBed','PondBloom','PondSurface','PondLight'}
if '--pond-imported' in sys.argv:
    directory=root/'Content/InSeason'
    for key in ['SM_'+k for k in pond]+['M_'+m for m in set(pond.values())]:
        assert (directory/(key+'.uasset')).stat().st_size>0,key
    sys.exit(0)
sounds = ['day','night','rain','bath_birds']
if '--imported' in sys.argv:
    directory = root/'Content/InSeason'
    keys = ['SM_'+k for k in surfaces]+['M_'+m for m in set(surfaces.values())]+sounds+interface['textures']+['GardenWind','M_Gravel']
    missing = [k for k in keys if not (directory/(k+'.uasset')).is_file()]
    if missing:
        sys.exit('Missing imported assets including '+', '.join(missing[:4]))
    sys.exit(0)

workshop=json.loads((root/'Content/Garden/furniture.json').read_text())
workshop['surfaces'].update(json.loads((root/'Content/Garden/hand_tools.json').read_text()))
items=workshop['items']
assert len(items)==42 and len(set(i['key'] for i in items))==42
if '--workshop-imported' in sys.argv:
    names=['SM_'+k for k in workshop['surfaces']]+['M_'+m for m in set(workshop['surfaces'].values())]
    names.extend(f'Shop{i:02d}' for i in range(len(items)))
    for name in names:
        assert (root/'Content/InSeason'/(name+'.uasset')).stat().st_size>0,name
    sys.exit(0)
botany=json.loads((root/'Content/Garden/botany.json').read_text())
grove=json.loads((root/'Content/Garden/arboretum.json').read_text())
assert len(grove)==82
bark_maps={mesh:plant['bark'] for plant in grove if 'bark' in plant for mesh in plant['meshes']}
assert len(bark_maps)==105
botany.update({mesh:'Grove' for plant in grove for mesh in plant['meshes']})
if '--botany-imported' in sys.argv:
    names=['SM_'+k for k in botany]+['M_'+m for m in set(botany.values())|{'LivingLeaf','LivingWood'}]
    names+=['M_GroveTree']+['M_Grove'+bark for bark in set(bark_maps.values())]
    for name in names:
        assert (root/'Content/InSeason'/(name+'.uasset')).stat().st_size>0,name
    sys.exit(0)
surfaces.update(botany)
surfaces.update(pond)
surfaces.update(workshop['surfaces'])
original=set(re.findall(r'"kind":"([^"]+)"',(root.parent/'scripts/catalogue.gd').read_text()))
assert original|{'chair'}=={item['id'] for item in items}
header=(root/'Source/ZendGarden/StarterState.h').read_text().replace('#include "ExtraObjects.inl"',(root/'Source/ZendGarden/ExtraObjects.inl').read_text())
assert re.findall(r'\{"[^"]+","([^"]+)"',header.split('ObjectSpec Objects[]={')[1].split('};')[0])==[i['key'] for i in items]
for i,item in enumerate(items):
    group=workshop['groups'][item['key']]
    assert group and set(group)<=surfaces.keys()
    photo=root/'Authoring/Shop'/f'Shop{i:02d}.png'
    assert struct.unpack_from('>II',photo.read_bytes(),16)==(384,216),photo
assert len([r for r in scenery['instances'] if r[0].startswith('Slope')])>9000
for directory in ['Content/Python','Authoring/Tools']:
    for source in (root/directory).glob('*.py'):
        ast.parse(source.read_text(), filename=str(source))
assert len(layout['forks']) == 4
assert [f[0] for f in layout['forks']] == [1,2,3,7]
for fork,*point in layout['forks']:
    assert len(point) == 3 and all(math.isfinite(n) for n in point)
    assert all('Maple'+part+str(fork) in surfaces for part in ['Bark','Leaf'])
for key,x,y,z,scale,angle in layout['instances']:
    assert key in surfaces and scale>0 and all(map(math.isfinite,(x,y,z,scale,angle)))
assert {'Wren','PortWing','StarboardWing','Ripple','Wet','Drop','Glow','Pool','Lamp','MapleBark','MapleLeaf'} <= surfaces.keys()
total = 0
for key,material in surfaces.items():
    data = (art/(key+'.zmesh')).read_bytes()
    raw = zlib.decompress(data[4:])
    n,count = struct.unpack_from('<II',raw)
    assert 8+44*n+4*count == len(raw) == struct.unpack_from('<I',data)[0] <= 128*1024*1024
    assert n and count and count%3 == 0
    indices=np.frombuffer(raw,'<u4',count,8+44*n).reshape(-1,3)
    assert indices.max()<n,key
    if key.startswith('Grove'):
        points=np.frombuffer(raw,'<f4',n*11,8).reshape(n,11)
        assert np.isfinite(points).all() and np.allclose(np.linalg.norm(points[:,3:6],axis=1),1,atol=.001),key
    if key in bark_maps:
        for suffix in ['Color','Normal']:
            assert (art/(bark_maps[key]+suffix+'.png')).is_file(),key
        # First patch is the trunk. Its UV seam must close at every height
        # and the texture must never restart at a ring or run onto a blade.
        width=int(indices[0,2])
        assert width>=25,key
        # Each strip contains width-1 pairs of triangles. Stop at the
        # change of grid stride instead of guessing from the next limb's Z.
        pairs=int(np.flatnonzero(indices[::2,2]-indices[::2,0]!=width)[0])
        assert pairs%(width-1)==0,key
        rows=1+pairs//(width-1)
        assert rows>=26,key
        trunk=points[:rows*width].reshape(rows,width,11)
        assert trunk[0,:,2].max()<0 and trunk[-1,:,2].min()>0,key
        assert np.allclose(trunk[:,0,:6],trunk[:,-1,:6]),key
        span=trunk[:,-1,6:8]-trunk[:,0,6:8]
        assert np.allclose(span,[round(float(span[0,0])),0],atol=1e-5),key
        assert np.all(np.diff(trunk[:,:,7],axis=0)>0),key
        assert np.all(trunk[:,:,7]>4),key
        woody=points[:,7]>3.5
        assert np.all(woody[indices]==woody[indices[:,:1]]),key
    if key.startswith('CraftWear'):
        # A weight seam would leave stitching floating off the moving glove.
        assert material=='Canvas' and count//3<30000
        weights={}
        for x,y,z,nx,ny,nz,flex,curl,r,g,b in struct.iter_unpack('<11f',raw[8:8+44*n]):
            assert .97<nx*nx+ny*ny+nz*nz<1.03
            assert -1.6<=flex<=1.6 and 0<=curl<=1
            assert weights.setdefault((x,y,z),(flex,curl))==(flex,curl)
        if 'Sleeve' in key:assert set(weights.values())=={(0,0)}
        else:assert max(abs(w[0]) for w in weights.values())>.15 and max(w[1] for w in weights.values())>.8
    tags=root/'Authoring/Shoots'/(key+'.shoot')
    if tags.exists():
        membership=zlib.decompress(tags.read_bytes())
        assert len(membership)==n and 0<max(membership)<=28,key
        # A triangle crossing a shoot boundary would tear under a cut.
        if key in bark_maps:
            assert not any(membership[:rows*width]),key
        slots=np.frombuffer(membership,np.uint8)[indices]
        assert np.all(slots==slots[:,:1]),key
    total += count//3
    if material not in {'Plumage','Pine','Glow','Ripple','Turf','PondWater','Metal','Glass','Canvas','Grove','Silk','AppleSkin','PearSkin','LemonSkin'}:
        for suffix in ['Color','Normal']:
            texture=art/(material+suffix+'.png')
            assert texture.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n',texture
print(f"Passed garden state checks, {len(surfaces)} source meshes, {total:,} unique triangles, "
      f"{len(layout['instances']):,} placements and four maple forks.")

# Stage provenance and bounds must match the actual exported geometry, not just filenames.
growth=json.loads((root/'Content/Garden/growth.json').read_text())
assert growth['thresholds']==[.5,.85] and len(growth['plants'])==125
for plant in growth['plants']:
    stages=plant['stages']
    assert [s['stage'] for s in stages]==['Young','Developing','Mature']
    assert stages[0]['triangles']>0 and stages[2]['triangles']>0
    for stage in stages:
        key=stage['key']
        assert key in surfaces
        raw=zlib.decompress((art/(key+'.zmesh')).read_bytes()[4:])
        n,count=struct.unpack_from('<II',raw)
        assert count//3==stage['triangles'] and count>18,key
        if plant['id'] in ('Hydrangea','Spirea','Snowball','Lilac','Apple','Lemon','Pear'):
            detail=stage['organDetail']
            assert detail['count']>0 and all(map(math.isfinite,detail['focus']))
            if plant['id'] in ('Apple','Lemon','Pear'):
                # The coarse mesh consists of exactly the same seam and sampled grid points.
                assert botany[detail['layer']]==botany[detail['layer']+'Far']==plant['id']+'Skin'
                far=zlib.decompress((art/(detail['layer']+'Far.zmesh')).read_bytes()[4:])
                assert struct.unpack_from('<II',far)==(detail['count']*7*8,detail['count']*6*7*6)
                skin=zlib.decompress((art/(detail['layer']+'.zmesh')).read_bytes()[4:])
                assert struct.unpack_from('<I',skin)[0]==detail['count']*19*29
                start=8
                for row in range(detail['count']*19):
                    offset=start+44*row*29
                    assert struct.unpack_from('<6f',skin,offset)==struct.unpack_from('<6f',skin,offset+44*28),key
                for i in range(detail['count']):
                    for row in range(7):
                        for col in range(8):
                            source=8+44*((i*19+row*3)*29+col*4)
                            dest=8+44*((i*7+row)*8+col)
                            assert skin[source:source+44]==far[dest:dest+44],key
            else:
                assert botany[detail['layer']]=='Silk'
                petals=4 if plant['id'] in ('Hydrangea','Lilac') else 5
                mesh=zlib.decompress((art/(detail['layer']+'.zmesh')).read_bytes()[4:])
                assert struct.unpack_from('<II',mesh)==(detail['florets']*(20*petals+29),detail['florets']*(24*petals+30)*3)
                del mesh
        if plant['id']=='Rose':
            assert stage['roseSpirals']==7
        vertices=np.frombuffer(raw,'<f4',n*11,8).reshape(n,11)
        # Sculpted blades should have unit-length normals. The two ends of
        # each succulent ring meet in space but sample different UVs.
        if 'corolla' in stage:
            info=stage['corolla']
            assert info['count']>0 and info['sourceTriangles']>18
            # A twisted final rib once folded the rim back into the tulip.
            # Compare each corresponding normal across the last three steps.
            tips={'Dahlia':(11,10),'Tulip':(13,14),'Peony':(13,13),'Crocus':(13,14)}
            if plant['id'] in tips and stage['stage']=='Mature':
                w,h=tips[plant['id']]
                start=n-info['count']*w*h
                assert start>=0
                for end in range(start+w*h,n+1,w*h):
                    for i in range(end-3*w,end):
                        assert sum(a*b for a,b in zip(vertices[i][3:6],vertices[i-w][3:6]))>=0,key
            assert np.all(abs((vertices[:,3:6]**2).sum(axis=1)-1)<.03),key
        if 'sculpture' in stage:
            assert np.all(abs((vertices[:,3:6]**2).sum(axis=1)-1)<.03),key
            for style,num in stage['sculpture']['organs'].items():
                if style not in ('jade','rosette','wax','aloe'):
                    continue
                h,w=(11,11) if style=='jade' else (23,17)
                start=n-num*h*w
                assert start>=0,key
                for at in range(start,n,w):
                    a,b=vertices[at],vertices[at+w-1]
                    assert np.array_equal(a[:6],b[:6]) and np.array_equal(a[8:],b[8:]),key
        for axis in range(3):
            assert abs(vertices[:,axis].min()-stage['bounds']['min'][axis])<.0001,key
            assert abs(vertices[:,axis].max()-stage['bounds']['max'][axis])<.0001,key
flower_forms=[p for p in growth['plants'] if 'corolla' in p['stages'][2]]
assert len(flower_forms)==31
assert len({p['stages'][2]['corolla']['style'] for p in flower_forms})==11
assert sum('corolla' in stage for p in flower_forms for stage in p['stages'])==65
shoots=(root/'Source/ZendGarden/Shoots.h').read_text()
offsets=list(map(int,shoots.split('ShootOffset[]={')[1].split('}')[0].split(',')))
assert len(offsets)==251 and offsets[0]==0 and offsets[-1]==shoots.count('\n{{')
assert sum(a<b for a,b in zip(offsets,offsets[1:126]))==125
for i,(a,b) in enumerate(zip(offsets,offsets[1:])):
    assert (i>=125 and b==a) or 2<=b-a<=28
    name=growth['plants'][i%125]['id']+('Crown' if i>=125 else '')
    for part in ['Leaf','Stem','Floret','Peel','PeelFar']:
        if name+part not in surfaces:continue
        path=root/'Authoring/Shoots'/(name+part+'.shoot')
        assert path.exists()==(b>a),name
        if b>a:
            ids=set(zlib.decompress(path.read_bytes()))
            assert max(ids)<=b-a,name
            if part=='Stem' or (part=='Leaf' and name+'Stem' not in surfaces):
                assert ids-{0}==set(range(1,b-a+1)),name
print('Passed all 125 botanical growth sequences and 375 authored stage bounds.')

# Keep the data catalogue, runtime IDs and object assemblies in agreement.
catalogue=json.loads((root/'Content/Garden/plants.json').read_text())
assert [p[0] for p in catalogue]==[p['id'] for p in growth['plants']]
assert len({p[0] for p in catalogue})==125
assert [p[0] for p in catalogue[:5]]==['Daisy','Cosmos','Grass','Fern','Lavender']
header=(root/'Source/ZendGarden/PlantCatalogue.h').read_text()
for key,name in catalogue: assert '"'+key+'"' in header and '"'+name+'"' in header
objects=json.loads((root/'Content/Garden/objects.json').read_text())
assert len(objects)==9 and len({o['id'] for o in objects})==9
for obj in objects:
    assert obj['span']>0 and obj['parts']
    for key,x,y,z,scale in obj['parts']:
        assert key in surfaces and scale>0 and all(map(math.isfinite,(x,y,z,scale)))
print('Passed stable plant catalogue and nine object assemblies.')

for mesh in starter_lawn['meshes']:
    raw = zlib.decompress((art/(mesh['key']+'.zmesh')).read_bytes()[4:])
    n, count = struct.unpack_from('<II', raw)
    assert count//3 == mesh['triangles'] and mesh['removed'] > 0
    for v in struct.iter_unpack('<11f',raw[8:8+44*n]):
        x,y = v[1]*100,v[0]*100
        assert not any(a<=x<=b and c<=y<=d for a,b,c,d in starter_lawn['areas_cm'])
print('Passed four clipped starter lawns; no grass vertices occupy the work areas.')

work_area = (root/'Source/ZendGarden/StarterState.h').read_text().split('inline bool WorkArea',1)[1].split('\n}',1)[0]
rectangles = [[float(n) for n in r] for r in re.findall(r'Inside\(X,Y,(-?\d+),(-?\d+),(-?\d+),(-?\d+)\)',work_area)]
assert rectangles == starter_lawn['areas_cm'], 'Regenerate starter_lawn.py after changing the work areas'

# Original-photo provenance, shrub stems, and continuous surroundings are part of the build.
assert len(interface['plants'])==307 and len(interface['textures'])==330
assert sum(p['godot_id']<0 for p in interface['plants'])==4
profiles=json.loads((root/'Docs/StarterCatalogue.json').read_text())
assert len(profiles)==len(interface['plants'])
assert len({p['godot_id'] for p in profiles if p['godot_id']>=0})==302
assert len({p['category'] for p in interface['plants'][125:]})==8
for k,(p,care) in enumerate(zip(interface['plants'],profiles)):
    assert p['id']==k and care['godot_id']==p['godot_id'] and care['id']==p['key']
    if k>=125:
        assert p['name']==care['godot_name'] and (root.parent/p['source']).is_file()
        assert care['height']>0 and care['days']>0 and care['seasons'] in range(1,16)
for name in ('WearBareGrip','WearBareShears','WearBareSleeve','Portrait','Apron','Arm','Calf','Boot',
             'Thigh','Koi0','Koi1','Koi2'):
    assert workshop['surfaces']['Craft'+name+'Canvas']=='Canvas'
grove_header=(root/'Source/ZendGarden/GroveShoots.h').read_text()
ends=list(map(int,grove_header.split('GroveOffset[]={')[1].split('}')[0].split(',')))
assert len(ends)==83 and ends[0]==0 and ends[-1]==grove_header.count('\n{{')
for i,spec in enumerate(grove,225):
    assert len(spec['meshes'])==3 and spec['id']==profiles[i]['id']
    assert spec['height']==profiles[i]['height'] and spec['godot_id']==profiles[i]['godot_id']
    slots=set(zlib.decompress((root/'Authoring/Shoots'/(spec['meshes'][-1]+'.shoot')).read_bytes()))
    assert slots-{0}==set(range(1,1+ends[i-224]-ends[i-225])),spec['id']
    assert len({(art/(m+'.zmesh')).read_bytes() for m in spec['meshes']})==3
print('Passed the 182 new bed profiles, eight categories, character wardrobe and koi.')
for key in interface['textures']:
    assert (root/'Authoring/Interface'/(key+'.png')).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
for plant in growth['plants']:
    for stage in plant['stages']:
        if stage.get('stem_key'): assert stage['stem_key'] in surfaces
assert 'WoodlandFloor' in scenery['surfaces'] and 'StarterGround' in scenery['surfaces']
assert len(scenery['instances'])>400
for key,x,y,z,scale,angle in scenery['instances']:
    assert key in surfaces and scale>0 and all(map(math.isfinite,(x,y,z,scale,angle)))
print('Passed original interface portraits, woody companions and expanded scenery.')

# Each summit wedge is independently culled. Adjacent edges must share
# their positions, lighting normals and texture phase even at the wrap.
summits=[f'Valley{i}' for i in range(3,19)]
assert {key for key,value in scenery['surfaces'].items() if value=='Summit'}==set(summits)
for suffix in ('Color','Normal'):
    header=(art/f'Summit{suffix}.png').read_bytes()[:24]
    assert struct.unpack_from('>II',header,16)==(2048,1024)
edges=[]
for key in summits:
    assert [r for r in scenery['instances'] if r[0]==key]==[[key,0,0,0,1,0]]
    raw=zlib.decompress((art/(key+'.zmesh')).read_bytes()[4:])
    n,count=struct.unpack_from('<II',raw)
    assert (n,count)==(161*257,160*256*6)
    v=np.frombuffer(raw,'<f4',n*11,8).reshape(n,11)
    f=np.frombuffer(raw,'<u4',count,8+44*n).reshape(-1,3)
    assert np.isfinite(v).all() and np.allclose(np.linalg.norm(v[:,3:6],axis=1),1,atol=.0001)
    a,b,c=v[f.T,:3]
    normal=np.cross(b-a,c-a)
    assert np.all(normal[:,2]>0) and np.all((normal[:,None]*v[f,3:6]).sum(2)>0),key
    rows=v.reshape(161,257,11)
    assert np.all(np.diff(np.linalg.norm(rows[:,:,:2],axis=2),axis=0)>0)
    assert np.all(np.diff(rows[:,:,7],axis=0)<0),key
    assert np.all(np.diff(rows[:,:,6],axis=1)>0),key
    edges.append(rows[:,[0,-1],:8].copy())
for left,right in zip(edges,edges[1:]+edges[:1]):
    delta=left[:,1]-right[:,0]
    delta[:,6]-=np.round(delta[:,6])
    assert np.allclose(delta,0)
print('Passed sixteen measured mountain sectors, triangle winding and all UV and normal joins.')
for key in ('Valley0','Valley1','Valley2'):
    raw=zlib.decompress((art/(key+'.zmesh')).read_bytes()[4:]);n,count=struct.unpack_from('<II',raw)
    vertices=list(struct.iter_unpack('<11f',raw[8:8+44*n]));indices=struct.unpack_from('<'+str(count)+'I',raw,8+44*n)
    for i in range(0,count,300):
        a,b,c=(vertices[indices[i+j]] for j in range(3));u=[b[j]-a[j] for j in range(3)];v=[c[j]-a[j] for j in range(3)]
        normal=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        assert sum(normal[j]*a[j+3] for j in range(3))>0,key
for k in range(3):
    def triangle_count(prefix):
        return sum(struct.unpack_from('<II',zlib.decompress((art/f'{prefix}{k}{part}.zmesh').read_bytes()[4:]))[1]//3
                   for part in ('Bark','Leaf'))
    assert 0<triangle_count('Thicket')<triangle_count('Distant')*.15
print('Passed ridge face winding against authored outward normals.')


# Nothing in the undulating turf may pierce the flat hoe pad or paths.
def detail_mesh(key):
    raw=zlib.decompress((art/(key+'.zmesh')).read_bytes()[4:])
    n,count=struct.unpack_from('<II',raw)
    return list(struct.iter_unpack('<11f',raw[8:8+44*n])),list(struct.iter_unpack('<III',raw[8+44*n:]))
ground,_=detail_mesh('StarterGround')
assert -.021 < min(v[2] for v in ground) < max(v[2] for v in ground) < 0
for key in [k for k in surfaces if k.startswith(('Sward','Rail'))]:
    vertices,faces=detail_mesh(key)
    for i,j,k in faces:
        a,b,c=vertices[i],vertices[j],vertices[k]
        u=[b[d]-a[d] for d in range(3)]
        v=[c[d]-a[d] for d in range(3)]
        normal=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        assert sum(normal[d]*a[d+3] for d in range(3))>0,key
for k in range(3):
    key=f'RootEarth{k}'
    vertices,faces=detail_mesh(key)
    assert surfaces[key]=='Loam' and max(math.hypot(*v[:2]) for v in vertices)<.14
    assert all(v[2]<-.01 for v in vertices[-27:]) and min(v[5] for v in vertices)>0
    for row in range(7):
        a,b=vertices[row*27],vertices[row*27+26]
        assert math.dist(a[:3],b[:3])<1.e-6
cloud=(art/'CloudLight.png').read_bytes()
assert struct.unpack_from('>IIBB',cloud,16)==(2048,2048,8,6),'Expected RGBA cloud lighting atlas'
for key in ('Ground','Loam','Gravel','Ridge'):
    for channel in ('Color','Normal'):
        assert struct.unpack_from('>II',(art/(key+channel+'.png')).read_bytes(),16)==(1024,1024)
assert sum(r[0].startswith('Slope') for r in scenery['instances'])>15000
for i in range(5):
    verts,faces=detail_mesh(f'Slope{i}Plumage')
    assert len(faces)<=24 and all(0<=min(v[6:8])<=max(v[6:8])<=1 for v in verts)
print('Passed 31 flower profiles, root collars, mountain stands and terrain textures.')
print('Passed lawn clearance and outward blade and timber normals.')


# StaticMeshBuilder packs vertex colours as sRGB. Check what the material
# will decode, including the two raised, front-facing pond surfaces.
tiles=set()
for item in kit['items']:
    verts,faces=detail_mesh(item['mesh'])
    ids=[]
    for v in verts:
        def byte(q):
            return round(255*(12.92*q if q<=.0031308 else 1.055*q**(1/2.4)-.055))
        u,w=(round(byte(q)*7/255) for q in v[8:10])
        ids.append(w*8+u)
    tiles.update(ids)
    assert all(ids[a]==ids[b]==ids[c] for a,b,c in faces)
    if item['mesh']=='KitPond':
        for t in (9,11):
            area=0
            for a,b,c in faces:
                if ids[a]==t:
                    v,x,y=verts[a],verts[b],verts[c]
                    area+=(x[0]-v[0])*(y[1]-v[1])-(x[1]-v[1])*(y[0]-v[0])
            assert area>1 and area<30, (t,area)
assert tiles==set(range(23)), tiles
print('Passed equipment texture coordinates, lily pads and water face orientation.')

# The light border meshes and alternate crowns must reuse the parent textures.
crowns=json.loads((root/'Content/Garden/crowns.json').read_text())
plants={p['id']:p for p in growth['plants']}
assert len(crowns)==6
for key,variants in crowns.items():
    assert len(variants)==3 and len({v['seed'] for v in variants})==1
    for stage,other in zip(plants[key]['stages'],variants):
        assert other['seed']!=stage['recipe']['seed']
        for part,label in [('Leaf','leaves'),('Stem','wood')]:
            model=other['key']+part
            base=stage['key'][:-4]+part
            assert surfaces[model]==surfaces[base]
            raw=zlib.decompress((art/(model+'.zmesh')).read_bytes()[4:])
            assert struct.unpack_from('<II',raw)[1]==3*other[label]
for name in ['Grass','Fern','Daisy','Cosmos','Lavender']:
    model='Field'+name+'Leaf'
    assert surfaces[model]==name+'Leaf'
    raw=zlib.decompress((art/(model+'.zmesh')).read_bytes()[4:])
    assert 0<struct.unpack_from('<II',raw)[1]//3<plants[name]['stages'][2]['triangles']
carved=[p for p in plants.values() if 'sculpture' in p['stages'][2]]
assert len(carved)==25
for plant in carved:
    for stage in plant['stages']:
        assert stage['sculpture']['occlusion']
        assert stage['stage']!='Mature' or stage['sculpture']['organs']
print('Passed 18 paired branch networks, 75 sculpted growth forms and five border reductions.')

# Prevent oversized inherited trunk radii and horizontal compression from
# returning to the garden at any of the three growth stages.
for k in [*range(75,85),89,91,92]:
    forms=growth['plants'][k]['stages']
    for form in forms:
        r=form['recipe']
        assert form['stem_key'] and .005<r['radius']/r['height']<.035
        assert r['flare']<=.25 and r['detail']=='closeup'
    assert forms[2]['bounds']['max'][2]>4
    assert forms[0]['recipe']['radius']<forms[1]['recipe']['radius']<forms[2]['recipe']['radius']
water,faces=detail_mesh('PondSurface')
level=water[0][2]
assert all(abs(v[2]-level)<.0001 and v[5]>.99 for v in water)
for key in pond:
    vertices,indices=detail_mesh(key)
    assert all(abs(v[0])<1.94 and abs(v[1])<1.92 for v in vertices)
    if key in ('PondBed','PondBank'):
        assert min(v[2] for v in vertices)<level<max(v[2] for v in vertices)
    if key=='PondBank':
        assert min(v[2] for v in vertices)<0
        # First 28 patches are the large stones. There must be a single
        # position and normal at both poles, even under asymmetric erosion.
        for i in range(28):
            for row in (0,16):
                start=(17*i+row)*33
                assert len({v[:6] for v in vertices[start:start+33]})==1
print('Passed planted tree proportions, pond footprint, waterline and bank checks.')
