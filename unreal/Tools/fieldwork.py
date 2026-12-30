"""Publish a compact set of actual Unreal screenshots and the handheld replay."""
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tests'))
from check_botany import compare, SANCTUARY

hands,before,after = map(Path,sys.argv[1:])
subprocess.run([sys.executable,root/'Tests/check_tools.py',hands],check=True)
poses,old,new=compare(before,after,SANCTUARY)
out=root/'Previews/Fieldwork'
out.mkdir(exist_ok=True)
(out/'timings.json').write_text(json.dumps({'before':old,'after':new},indent=2)+'\n')


def picture(key,paths,width):
    images=[]
    for path in paths:
        im=Image.open(path).convert('RGB')
        im.thumbnail((width,round(width*9/16)),Image.Resampling.LANCZOS)
        images.append(im)
    w,h=images[0].size
    combined=Image.new('RGB',(w*len(images)+4*(len(images)-1),h),'#162d23')
    for i,im in enumerate(images):
        combined.paste(im,((w+4)*i,0))
    combined.save(out/(key+'.jpg'),quality=93,subsampling=0,optimize=True)


for key,i in [('Trowel',16),('Can',42),('Pour',52),('Pruners',99),('Trug',129),('Rake',140)]:
    picture(key,[hands/f'Hands{i:03d}.png'],1440)
picture('Dahlia',[hands/f'Hands{i:03d}.png' for i in (99,107)],960)
for key in ('AcerBough','HydrangeaCane'):
    picture(key,[hands/f'{key}{i}.png' for i in (1,2)],960)
for key in ('Lawn','West','Clouds','Highlands','Peony','Crocus','Afterglow','Rain','Pond','Foxglove'):
    picture(key,[folder/(key+'.png') for folder in (before,after)],960)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','15','-i',str(hands/'Hands%03d.png'),
                '-frames:v','150','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',
                '-movflags','+faststart',str(out/'Tools.mp4')],check=True)
print(out)
