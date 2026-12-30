"""Use verified in-game captures for the comparison gallery and register links."""
from pathlib import Path
from html import escape
from PIL import Image
import json
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
report=Path(sys.argv[1])
subprocess.run([sys.executable,str(root/'Tests/check_grove.py'),str(report)],check=True)
out=root/'Previews/Grove'
out.mkdir(exist_ok=True)
catalogue=json.loads((root/'Docs/StarterCatalogue.json').read_text())
trees=[*range(75,85),89,91,92]
details={'HomeAerial':'The four walks','Orchard':'The orchard walk','GumBark':'River gum from the path',
         'OliveBark':'Olive branches','Bank':'Stone lantern on the far bank',
         'WaterLilies':'Water lilies','PondDusk':'Willow Water at dusk'}
beds={f'HomeBed{k:03d}':f"{catalogue[k]['godot_name']} · {catalogue[k]['height']:.1f} m" for k in trees}

def publish(key):
    with Image.open(report/(key+'.png')) as frame:
        frame=frame.convert('RGB')
        frame.save(out/(key+'.jpg'),quality=95,subsampling=0)
        if key in beds or key in ('WillowWater','HomeAerial'):
            frame.resize((1280,720),Image.Resampling.LANCZOS).save(out.parent/'Collection'/(key+'.jpg'),quality=94)

def figures(items):
    return '\n'.join(f'<figure><a href="{key}.jpg"><img loading="lazy" src="{key}.jpg" alt="{escape(title)}"></a><figcaption>{escape(title)}</figcaption></figure>' for key,title in items.items())

for key in ['WillowWater',*details,*beds]:
    publish(key)
page=(root/'Tools/grove.html').read_text()
(out/'index.html').write_text(page.replace('<!-- details -->',figures(details)).replace('<!-- trees -->',figures(beds)))
print(out)
