"""Bridge stable Unreal plant IDs to the original Godot care rules."""
import ast,json,re,sys,struct,zlib,math
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=(root.parent/'scripts/catalogue.gd').read_text()
rows=ast.literal_eval(s.split('const ROWS = ',1)[1].split('\nconst ',1)[0].strip())
days=ast.literal_eval(re.search(r'const GROWTH_DAYS=(\[.*?\])',s).group(1))
seasons=ast.literal_eval(re.search(r'const SEASONAL=(\{.*?\})',s).group(1))
names=['Daisy','Cosmos','Golden forest grass',None,'Lavender','Purple coneflower','Black-eyed Susan','Cornflower','Poppy','Purple lupin','English bluebell','Sunflower','Iris',"Tulip 'Queen of Night'",'Rose',None,None,None,'Blue fescue','Pea','Strawberry','Tomato','Capsicum','Sunflower','Lily of the valley']
names+=['Foxglove','Hydrangea','Peony','Sweet pea','Sedge','Fountain grass','Rosemary','Camellia','Blueberry','Carrot','Lettuce','Pumpkin','Aloe vera','Golden barrel cactus','Prickly pear','Jade plant',"Dahlia 'Café au Lait'",'Tropical hibiscus','Zinnia','Cattleya orchid']
home=json.loads((root/'Content/Garden/home_species.json').read_text())
assert len(home)==len(set(a[0] for a in home))==80
for i,cat in enumerate(dict.fromkeys(r[1] for r in rows)):
    assert all(rows[r[0]][1]==cat for r in home[10*i:10*i+10])
names.extend(rows[r[0]][0] for r in home)
growth=json.loads((root/'Content/Garden/growth.json').read_text())['plants']
crowns=json.loads((root/'Content/Garden/crowns.json').read_text())
def spread(forms,w=1,h=1):
    # Maximum horizontal reach in cm near a rail, a sign, and taller furniture.
    # Allow each stage to grow from its root up to its largest visible size.
    radii=np.zeros(4)
    tree=forms['stages'][2]['recipe']['species'] in tree_species
    for form,scale in zip(forms['stages'],(.56,.868,1.)):
        groups=[form['key']]
        if tree:groups.append(form['stem_key'])
        if forms['id'] in crowns:
            alternate=form['key'][:-4]+'Crown'
            groups.extend([alternate+'Leaf',alternate+'Stem'])
        if 'organDetail' in form:groups.append(form['organDetail']['layer'])
        for key in groups:
            raw=zlib.decompress((root/'Authoring/SourceArt'/(key+'.zmesh')).read_bytes()[4:])
            n=struct.unpack_from('<I',raw)[0]
            xyz=np.frombuffer(raw,dtype='<f4',count=n*11,offset=8).reshape(n,11)[:,:3].astype(float)
            reach=100*w*np.hypot(xyz[:,0],xyz[:,1])
            # High branches overhang furniture. Count lower branches and wood
            # at every age, including when small versions of tall trees grow.
            for j,limit in enumerate((.12,.68,100.,2.05 if tree else 100.)):
                radii[j]=max(radii[j],np.max(reach*np.minimum(scale,limit/np.maximum(h*xyz[:,2],.001))))
    return [math.ceil(v) for v in radii]
tree_species={row[2] for row in home if rows[row[0]][1]=='Trees' or row[1] in ('RiverGum','SnowGum','LillyPilly')}
assert len(names)==len(growth)==125
records=[]
for (key,label),name,forms in zip(json.loads((root/'Content/Garden/plants.json').read_text()),names,growth):
    i=next((j for j,r in enumerate(rows) if r[0]==name),-1)
    if len(records)>=45:assert (i,key,label)==(*home[len(records)-45][:2],name)
    r=rows[i] if i>=0 else [label,'Grasses','',0,9,'shade']
    mask=sum(1<<['Spring','Summer','Autumn','Winter'].index(v) for v in seasons.get(i,[])) or 15
    records.append(dict(id=key,spread_cm=spread(forms),godot_id=i,godot_name=name,days=days[i] if i>=0 else 9,layer=r[3],condition=r[5],seasons=mask,height=forms['stages'][2]['bounds']['max'][2],mapping='original care profile' if i>=0 else 'new low fern: nine-day shade profile'))
from terraces import cultivars
titles=[p[1] for p in json.loads((root/'Content/Garden/plants.json').read_text())]
appearances=[(i,1.,1.,0.,0.,0.) for i in range(len(records))]
for i,source,w,h,pigment in cultivars:
    assert 0<=source<125 and i not in {p['godot_id'] for p in records}
    title,category,_,layer,_,condition,*_=rows[i]
    titles.append(title)
    rgb=[(v/255)**2.2 for v in bytes.fromhex(pigment)]
    # Negative red switches from flowers to leaf or cap pigment.
    if category in ('Cacti & succulents','Grasses','Mushrooms') or i in (93,273,298,100):rgb[0]*=-1
    appearances.append((source,w,h,*rgb))
    parent=records[source]
    spread_cm=spread(growth[source],w,h)
    mask=sum(1<<['Spring','Summer','Autumn','Winter'].index(v) for v in seasons.get(i,[])) or 15
    records.append(dict(id='Terrace'+str(i),spread_cm=spread_cm,godot_id=i,godot_name=title,
        days=days[i],layer=layer,condition=condition,seasons=mask,height=parent['height']*h,
        mapping='ProcThreeTree variant of '+parent['id']))
assert len(records)==225
for j,form in enumerate(json.loads((root/'Content/Garden/arboretum.json').read_text())):
    i=form['godot_id']
    name,category,_,layer,_,condition,*_=rows[i]
    titles.append(name)
    appearances.append((250+j,1.,1.,0.,0.,0.))
    mask=sum(1<<['Spring','Summer','Autumn','Winter'].index(v) for v in seasons.get(i,[])) or 15
    records.append(dict(id=form['id'],spread_cm=form['spread_cm'],godot_id=i,godot_name=name,
        days=days[i],layer=layer,condition=condition,seasons=mask,height=form['height'],
        mapping=form['habit']+' from '+(form['source'] or 'curved surfaces')))
assert len(records)==len(set(titles))==307
assert {p['godot_id'] for p in records}==set(range(-1,len(rows)))
text='// Generated by Tools/starter_catalogue.py from the original Godot catalogue.\n#pragma once\nnamespace Zend::Starter {\nstruct Profile { int GodotID,Days,Layer,Condition,Seasons; float Height; int Base,Sign,Crown,Clearance; };\ninline constexpr Profile Profiles[]={\n'
for r in records:text+='    {%d,%d,%d,%d,%d,%.6ff,%d,%d,%d,%d}, // %s\n'%(r['godot_id'],r['days'],r['layer'],['any','sun','shade','water'].index(r['condition']),r['seasons'],r['height'],*r['spread_cm'],r['id'])
text+='};\n}\n'
text+='namespace Zend::Starter {\ninline constexpr bool SecondCrown[]={'+','.join('true' if row['id'] in crowns else 'false' for row in records)+'};\n}\n'
# Atlas layout differs between the nature library (two tiles across)
# and the four-column wildflower and food plant exports.
tiles=[]
for plant in growth:
    species=plant['id']
    carved=bool({'sculpture','corolla'} & plant['stages'][2].keys())
    tiles.append(str(2 if species in ('Dahlia','Peony','Tulip','Cattleya','Basil') else 4 if carved else 0))
text+='namespace Zend::Starter {\ninline constexpr int AtlasTiles[]={'+','.join(tiles)+'};\n}\n'
text+='namespace Zend::Starter {\ninline constexpr int VarietyCount=307;\n'
text+='struct Appearance { int Parent; float Width,Height,Red,Green,Blue; };\n'
text+='inline constexpr Appearance Looks[]={\n'
for item,title in zip(appearances,titles):
    text+='    {%d,%.3ff,%.3ff,%.6ff,%.6ff,%.6ff}, // '%item+title+'\n'
text+='};\ninline constexpr const char* Titles[]={'+','.join(json.dumps(t,ensure_ascii=False) for t in titles)+'};\n}\n'
outputs={'Source/ZendGarden/StarterCatalogue.h':text,'Docs/StarterCatalogue.json':json.dumps(records,indent=2)+'\n'}
for name,data in outputs.items():
    if '--check' in sys.argv:assert (root/name).read_text()==data, f'Stale care profile: {name}; run Tools/starter_catalogue.py'
    else:(root/name).write_text(data)
print(f'Mapped {len(records)} plant care profiles; four new low ferns have explicit shade defaults.')
