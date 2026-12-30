"""Publish two silent, fixed-step Unreal replays and matched lighting timings."""
from pathlib import Path
import json
import subprocess
import sys

from PIL import Image

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tests'))
from check_botany import compare,SANCTUARY

if len(sys.argv) not in (2,4):
    sys.exit("Use close_work.py HANDS_RUN [BEFORE AFTER]")
run=Path(sys.argv[1])
subprocess.run([sys.executable,root/'Tests/check_tools.py',run,'-ZendCloseWork'],check=True)
out=root/'Previews/CloseWork'
out.mkdir(parents=True,exist_ok=True)
if len(sys.argv)==4:
    _,old,new=compare(Path(sys.argv[2]),Path(sys.argv[3]),SANCTUARY)
    (out/'timings.json').write_text(json.dumps(dict(before=old,after=new),indent=2)+'\n')
for key,count in [('Gear',384),('Snip',360)]:
    dest=out/(key+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',str(run/(key+'%03d.png')),
        '-frames:v',str(count),'-an','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
        '-movflags','+faststart',str(dest)],check=True)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,duration,nb_frames','-of','json',str(dest)]))['streams'][0]
    assert int(meta['nb_frames'])==count and float(meta['duration'])==count/24
    print(key,meta)
for name,frame in [('Pour',76),('Rake',313),('Shears',124),('Basket',157)]:
    with Image.open(run/f'Gear{frame:03d}.png') as im:
        im.convert('RGB').save(out/(name+'.jpg'),quality=93,subsampling=0,optimize=True)
for i,name in enumerate(['Fern','Lettuce','Pepper','Cactus','Mushroom','Lupine']):
    pair=Image.new('RGB',(1924,540),'#101c19')
    for j,offset in enumerate([25,47]):
        with Image.open(run/f'Snip{60*i+offset:03d}.png') as im:
            pair.paste(im.convert('RGB').resize((960,540),Image.Resampling.LANCZOS),(964*j,0))
    pair.save(out/(name+'.jpg'),quality=93,subsampling=0,optimize=True)
