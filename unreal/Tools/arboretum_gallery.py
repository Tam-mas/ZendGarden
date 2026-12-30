"""Build the garden field guide from a film replay, then add the bed and ridge runs."""
from pathlib import Path
from html import escape
import json
import subprocess
import sys
from PIL import Image

root=Path(__file__).resolve().parents[1]
out=root/'Previews/Arboretum'
out.mkdir(parents=True,exist_ok=True)
film=Path(sys.argv[1])
plants=json.loads((root/'Content/Garden/interface.json').read_text())['plants']
assert len(plants)==307

def test(name,*args):
    subprocess.run([sys.executable,root/'Tests'/('check_'+name+'.py'),*args],check=True)

def still(frame,name,width):
    with Image.open(frame) as im:
        im.convert('RGB').resize((width,width*9//16),Image.Resampling.LANCZOS).save(out/(name+'.jpg'),quality=91)

test('tools',film)
movies=[]
for start,key,title,subjects in [
    (576,'Escarpments','Across the high country',['East ridge','West ridge']),
    (0,'Blossom','Flowers up close',[252,260,256,249]),
    (192,'Canopies','Under the canopy',[284,289,237,262]),
    (384,'Underfoot','The small garden',[303,302,278,277])]:
    names=[s if isinstance(s,str) else plants[s]['name'] for s in subjects]
    movie=out/(key+'.mp4')
    frame=lambda n:film/f'Study{n:03d}.png'
    if not movie.exists() or Path(__file__).stat().st_mtime>movie.stat().st_mtime or max(frame(i).stat().st_mtime for i in range(start,start+192))>movie.stat().st_mtime:
        subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number',str(start),'-i',
                        str(film/'Study%03d.png'),'-frames:v','192','-threads','8','-c:v','libx264',
                        '-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],check=True)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries',
        'stream=width,height,duration,nb_read_frames','-of','json',str(movie)]))['streams'][0]
    assert (int(meta['nb_read_frames']),float(meta['duration']),meta['width'],meta['height'])==(192,8.,1600,900)
    print(key,meta)
    still(frame(start+24),key,1280)
    chapters=''.join(f'<button data-seek="{i*8//len(names)}">{escape(name)}</button>' for i,name in enumerate(names))
    movies.append(f'<figure><video controls playsinline preload="none" poster="{key}.jpg" src="{key}.mp4"></video>'
                  f'<figcaption><b>{title}</b> <span>8 s</span></figcaption><div class="chapters">{chapters}</div></figure>')
if len(sys.argv)==2:sys.exit()
beds,old,new=map(Path,sys.argv[2:5])
fresh=Path(sys.argv[5]) if len(sys.argv)>5 else beds
if fresh!=beds:test('tools',fresh)
test('starter',beds)
test('botany',old,new,'--sanctuary')
compare=[]
for k in ('Highlands','Ridge'):
    still(old/(k+'.png'),k+'Before',1920)
    still(new/(k+'.png'),k,1920)
    compare.append(f'<figure><a href="{k}.jpg"><img src="{k}.jpg" alt="{k}" data-before="{k}Before.jpg"></a>'
                   f'<figcaption>{k} <button>Show earlier view</button></figcaption></figure>')
cards=[]
for p in plants[125:]:
    k=p['id']
    still((fresh if k>=225 else beds)/f'HomeBed{k:03d}.png',str(k),960)
    name,group=map(escape,(p['name'],p['category']))
    before=f' data-before="../Terraces/{k}.jpg"' if k<225 else ''
    toggle='<button>Earlier</button>' if k<225 else ''
    cards.append(f'<figure data-group="{group}" data-new="{int(k>=225)}"><a href="{k}.jpg">'
                 f'<img src="{k}.jpg" alt="{name}" loading="lazy"{before}></a>'
                 f'<figcaption>{name} {toggle}<span>{k+1:03d}</span></figcaption></figure>')
options=''.join(f'<option>{escape(c)}</option>' for c in sorted({p['category'] for p in plants[125:]}))
(out/'index.html').write_text("""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cedar Walk and Palm Walk · Zend Garden</title>
<style>
*{box-sizing:border-box}body{background:#112520;color:#f9f1df;margin:auto;max-width:1550px;padding:4vw;font:16px/1.5 system-ui}
h1,h2{font:400 clamp(36px,5vw,68px)/1.12 Georgia;margin:.34em 0}h2{font-size:clamp(28px,4vw,44px);margin-top:1.25em}
p{color:#c2d3ca;max-width:75ch}header,span,output{font-size:14px;color:#e2c289;letter-spacing:.09em}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:24px}
#beds{grid-template-columns:repeat(auto-fill,minmax(min(100%,324px),1fr))}
figure{margin:0}img,video{width:100%;aspect-ratio:16/9;background:#162f26;border-radius:5px;display:block}
figcaption,nav{display:flex;align-items:center;flex-wrap:wrap;gap:12px;margin:.65em 0}
.chapters{display:flex;flex-wrap:wrap;gap:6px}
.chapters button{font-size:13px}.chapters button[aria-current=true]{background:#e2c289;color:#112520}
figcaption span,figcaption button{margin-left:auto}figure p{margin:0;color:#b0c6bb;font-size:14px}
nav{margin:1.5em 0}button,select,input{background:#20392f;color:inherit;border:1px solid #617f71;padding:.48em .75em;border-radius:5px;font:inherit}
button,select{cursor:pointer}button:hover,select:hover{background:#365a48}button{font-size:14px}
</style>
<header>ZEND GARDEN &nbsp; / &nbsp; IN SEASON</header>
<h1>Cedar Walk &amp; Palm Walk</h1>
<p>Explore the final 82 beds in the original collection. Four silent camera studies from Unreal Engine 5.9 show the cliffs and twelve mature plants. Choose a name below a film to jump to that shot.</p>
<section>"""+''.join(movies)+"""</section>
<h2>Above the valley</h2>
<p>Switch between the earlier and current mountain views from the same two cameras. Select a photo to see it at full resolution.</p>
<section>"""+''.join(compare)+"""</section>
<h2>Bed by bed</h2>
<p>Each sign identifies a young, developing and mature specimen. In the game, open Seeds and choose Details, then Guide me to this bed. Switch to the earlier terraces below to compare the hundred varieties sharing parent models.</p>
<nav><select id="which" aria-label="Walk"><option value="1">New walks</option><option value="0">Earlier terraces</option><option value="">Both</option></select>
<input type="search" aria-label="Plant name" aria-label="Search by name or bed number" placeholder="Plant or bed number">
<select id="group" aria-label="Category"><option value="">All categories</option>"""+options+"""</select><output></output></nav>
<section id="beds">"""+''.join(cards)+"""</section>
<script>
const q=document.querySelector('input'),group=document.querySelector('#group'),which=document.querySelector('#which');
const grid=document.querySelector('#beds');
function filter(){
 let n=0;
 for(const card of grid.children){
  card.hidden=(which.value!=='' && which.value!==card.dataset.new) ||
   (group.value && group.value!==card.dataset.group) ||
   !card.querySelector('figcaption').textContent.toLowerCase().includes(q.value.trim().toLowerCase());
  if(!card.hidden)n++;
 }
 document.querySelector('output').textContent=n+(n===1?' bed':' beds');
}
q.oninput=group.onchange=which.onchange=filter;
filter();
for(const player of document.querySelectorAll('video')){
 const chapters=player.closest('figure').querySelectorAll('[data-seek]');
 for(const btn of chapters)btn.onclick=()=>{
  player.currentTime=Number(btn.dataset.seek);
  player.play();
 };
 player.onplay=()=>{
  for(const other of document.querySelectorAll('video'))if(other!==player)other.pause();
 };
 player.ontimeupdate=()=>{
  const shot=Math.min(chapters.length-1,Math.floor(player.currentTime*chapters.length/8));
  chapters.forEach((btn,i)=>btn.setAttribute('aria-current',String(i===shot)));
 };
}
for(const btn of document.querySelectorAll('figcaption button')){
 const pic=btn.closest('figure').querySelector('img'), now=pic.getAttribute('src'), label=btn.textContent;
 btn.onclick=()=>{
  const earlier=pic.getAttribute('src')===now;
  pic.parentElement.href=pic.src=earlier?pic.dataset.before:now;
  btn.textContent=earlier?'Show current':label;
 };
}
</script></html>
""")
