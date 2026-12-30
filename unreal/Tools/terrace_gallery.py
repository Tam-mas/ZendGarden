"""Export a field guide from a garden tour, starter test and sanctuary replay."""
from html import escape
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image

root=Path(__file__).resolve().parents[1]
out=root/'Previews/Terraces'
out.mkdir(parents=True,exist_ok=True)
tour=Path(sys.argv[1])
beds=Path(sys.argv[2]) if len(sys.argv)>2 else None
if beds:
    sky=Path(sys.argv[3])
    subprocess.run([sys.executable,root/'Tests/check_botany.py',sky,'--sanctuary'],check=True)
plants=json.loads((root/'Content/Garden/interface.json').read_text())['plants'][125:225]
assert len(plants)==100
subprocess.run([sys.executable,root/'Tests/check_tools.py',tour],check=True)
if beds:subprocess.run([sys.executable,root/'Tests/check_starter.py',beds],check=True)


def still(src,dest,width):
    with Image.open(src) as img:
        img.convert('RGB').resize((width,width*9//16),Image.Resampling.LANCZOS).save(dest,quality=91)


films=[]
for title,key,poster,shots in [
    ('Walking with the gardener','Walk','Walk045',[('Walk',120)]),
    ('Bare hands and two cuts on a maple','Pruning','Harvest063',[('Harvest',192),('Branch',84)]),
    ('Three koi in Willow Water','Koi','Stream071',[('Stream',120)]),
    ('Along the new terraces','Terraces','Terrace022',[('Terrace',180)])]:
    dest=out/(key+'.mp4')
    still(tour/(poster+'.png'),out/(key+'.jpg'),1280)
    cmd=['ffmpeg','-v','error','-y']
    for prefix,n in shots:
        cmd+=['-framerate','24','-i',str(tour/(prefix+'%03d.png'))]
    if len(shots)>1:
        cmd+=['-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0']
    cmd+=['-an','-threads','8','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)]
    # Encode once while the bed replay runs. Refresh if a newer capture exists.
    if not dest.exists() or any((tour/f'{prefix}{n-1:03d}.png').stat().st_mtime>dest.stat().st_mtime
                                for prefix,n in shots):
        subprocess.run(cmd,check=True)
    n=sum(n for _,n in shots)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,duration,nb_frames','-of','json',str(dest)]))['streams'][0]
    assert int(meta['nb_frames'])==n and float(meta['duration'])==n/24 and (meta['width'],meta['height'])==(1600,900)
    films.append(f'<figure><video controls playsinline preload="none" poster="{key}.jpg" src="{key}.mp4"></video>'
                 f'<figcaption>{title} <small>{n/24:g} s</small></figcaption></figure>')
    print(key,meta)

if not beds:sys.exit()
for view in ('Ridge','Highlands'):
    still(sky/(view+'.png'),out/(view+'.jpg'),1920)
cards=[]
for p in plants:
    k=p['id']
    name=escape(p['name'])
    category=escape(p['category'])
    still(beds/f'HomeBed{k:03d}.png',out/f'{k}.jpg',960)
    cards.append(f'<figure data-group="{category}"><a href="{k}.jpg"><img width="960" height="540" '
                 f'loading="lazy" alt="{name} at three stages" src="{k}.jpg"></a>'
                 f'<figcaption>{name} <small>{k+1:03d}</small></figcaption></figure>')
options=''.join(f'<option>{escape(c)}</option>' for c in dict.fromkeys(p['category'] for p in plants))
(out/'index.html').write_text("""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The planting terraces · Zend Garden</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:4vw;max-width:1560px;background:#13231e;color:#f8efdd;font:16px/1.55 system-ui}
h1,h2{font:normal clamp(34px,5vw,66px)/1.08 Georgia;margin:.28em 0}h2{font-size:clamp(28px,4vw,44px);margin-top:1.55em}
p{max-width:72ch;color:#c6d5c7}header,small{color:#ecc078;letter-spacing:.12em;font-size:13px;font-variant-numeric:tabular-nums}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:22px}
#beds{grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr))}
figure{margin:0}video,img{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#0f1d19;border-radius:6px}
figcaption{display:flex;justify-content:space-between;align-items:center;padding:.5em .1em}
nav{display:flex;gap:.6em;margin:1em 0;flex-wrap:wrap;align-items:center}select,input{background:#243c33;border:1px solid #668573;color:inherit;padding:.68em;border-radius:5px;font:inherit;max-width:100%}
</style>
<header>IN SEASON &nbsp; / &nbsp; ZEND GARDEN</header>
<h1>The planting terraces</h1>
<p>Four silent films from Unreal Engine 5.9. Press V to follow the gardener, N to take off the gloves, or 4 then R to select a shoot. Hold Alt and click to remove the gold section.</p>
<section>"""+''.join(films)+"""</section>
<h2>Beyond the fence</h2>
<section>
<figure><a href="Highlands.jpg"><img src="Highlands.jpg" alt="Mixed forest below the snowy summit"></a><figcaption>The highlands</figcaption></figure>
<figure><a href="Ridge.jpg"><img src="Ridge.jpg" alt="Conifers on a rocky shoulder above a wooded valley"></a><figcaption>Above the tree line</figcaption></figure>
</section>
<h2>One hundred new beds</h2>
<p>Each bed shows a young, developing and mature plant. These are garden interpretations using shared ProcThreeTree forms. Select any view to inspect it, or find the plant by name in the in-game journal.</p>
<nav><input id="query" aria-label="Find a plant" type="search" placeholder="Find a plant"><select id="group" aria-label="Category"><option value="">All categories</option>"""+options+"""</select><output id="total">100 beds</output></nav>
<section id="beds">"""+''.join(cards)+"""</section>
<script>
const q=document.querySelector('#query'),select=document.querySelector('#group');
function filter(){
 let n=0;
 for(const card of document.querySelectorAll('#beds figure')){
  card.hidden=(select.value && select.value!==card.dataset.group)||!card.textContent.toLowerCase().includes(q.value.trim().toLowerCase());
  if(!card.hidden)n++;
 }
 document.querySelector('#total').textContent=n+(n===1?' bed':' beds');
}
q.oninput=select.onchange=filter;
</script></html>
""")
