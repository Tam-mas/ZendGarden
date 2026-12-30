"""Reuse the original Godot interface assets and catalogue portraits in Unreal."""
import ast,json,shutil
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1];ui=root.parent/'assets/ui';out=root/'Authoring/Interface';out.mkdir(exist_ok=True)
rows=ast.literal_eval((root.parent/'scripts/catalogue.gd').read_text().split('const ROWS = ',1)[1].split('\nconst ',1)[0].strip())
profiles=json.loads((root/'Docs/StarterCatalogue.json').read_text());plants=json.loads((root/'Content/Garden/plants.json').read_text())
plants.extend((r['id'],r['godot_name']) for r in profiles[len(plants):])
assert len(profiles)==len(plants)==225
metadata={'textures':[],'plants':[]}
def export(source,name,crop=False):
 with Image.open(source) as im:
  image=im.convert('RGBA')
  if crop:
   box=image.getchannel('A').getbbox()
   if box:image=image.crop((max(0,box[0]-4),max(0,box[1]-4),min(image.width,box[2]+4),min(image.height,box[3]+4)))
  image.thumbnail((512,512),Image.Resampling.LANCZOS);image.save(out/(name+'.png'))
 metadata['textures'].append(name)
for name in ['wood','parchment','button']:export(ui/(name+'.png'),'UI_'+name)
for name in ['can','shears','trowel','rake','torch']:export(ui/'tools'/(name+'.webp'),'UI_'+name,True)
for name in ['pot','bench','bath','stone','lantern','hive','bird_feeder','rain_barrel','compost_bays','insect_hotel','mulch_bin','trellis_screen','worm_farm','fountain','pond']:export(ui/'shop'/(name+'.webp'),'UI_'+name,True)
for i,((key,title),profile) in enumerate(zip(plants,profiles)):
 gid=profile['godot_id'];source=ui/'plants'/f'{gid:02d}.webp' if gid>=0 else out/('UI_'+key+'.png')
 export(source,f'UI_Plant{i}',True)
 category=rows[gid][1] if gid>=0 else 'Ferns'
 metadata['plants'].append({'id':i,'key':key,'name':title,'godot_id':gid,'category':category,'source':str(source.relative_to(root.parent)),'wildlife':rows[gid][6] if gid>=0 else 'none','colour':rows[gid][2] if gid>=0 else '71963a'})
(root/'Content/Garden/interface.json').write_text(json.dumps(metadata,indent=2)+'\n')
header='// Generated from the original Godot portraits and catalogue.\n#pragma once\nnamespace Zend {\n'
for field,cpp in [('category','PlantCategories'),('wildlife','PlantWildlife'),('colour','PlantColours')]:header+='inline constexpr const char* '+cpp+'[]={'+','.join(json.dumps(p[field]) for p in metadata['plants'])+'};\n'
(root/'Source/ZendGarden/InterfaceCatalogue.h').write_text(header+'}\n')
print('Prepared',len(metadata['textures']),'original-interface textures and 225 plant portraits.')
