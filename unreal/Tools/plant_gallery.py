"""Make a labelled gallery from verified Unreal captures. Requires Pillow; no retouching."""
import argparse
from html import escape
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('report',type=Path)
parser.add_argument('--catalogue',action='store_true')
parser.add_argument('--objects',action='store_true',help='Report also includes object views')
args=parser.parse_args()
subprocess.run([sys.executable,str(root/'Tests/check_captures.py'),str(args.report),'--catalogue' if args.catalogue else '--plants']+(['--objects'] if args.objects else []),check=True)
out=root/'Previews/Plants'
out.mkdir(parents=True,exist_ok=True)
plants=json.loads((root/'Content/Garden/growth.json').read_text())['plants']
if not args.catalogue: plants=plants[:5]
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=ImageFont.truetype(fontpath,19)
titlefont=ImageFont.truetype(fontpath,26)
smallfont=ImageFont.truetype(fontpath,16)
sections=[]
for plant in plants:
    strip=Image.new('RGB',(1944,462),'#142822')
    draw=ImageDraw.Draw(strip)
    draw.text((16,10),plant['name'],font=titlefont,fill='#edf1d5')
    draw.text((16,47),'Actual Unreal captures · camera refocuses at each stage · watered between mornings',font=smallfont,fill='#c4d0b6')
    cells=[]
    for index,stage in enumerate(plant['stages']):
        key=plant['id']+stage['stage']
        with Image.open(args.report/(key+'.png')) as original:
            frame=original.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS)
        frame.save(out/(key+'.jpg'),quality=93)
        growth=.28+.36*index
        height=100*growth*(stage['bounds']['max'][2]-stage['bounds']['min'][2])
        label=f"{stage['stage']} · day {index+1} · {growth:.0%} · {height:.0f} cm"
        x=12+index*644
        strip.paste(frame.resize((632,356),Image.Resampling.LANCZOS),(x,76))
        draw.text((x+4,438),label,font=font,fill='#edf1d5')
        cells.append(f'<figure data-stage="{index}"><a href="{key}.jpg"><img src="{key}.jpg" alt="{escape(plant["name"])} — {label}" loading="lazy" width="1280" height="720"></a><figcaption>{label}</figcaption></figure>')
    strip.save(out/(plant['id']+'Stages.jpg'),quality=94)
    sections.append('<section><h2>'+escape(plant['name'])+'</h2><div class="stages">'+''.join(cells)+'</div></section>')
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>In Season · Growing close up</title>
<style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#11231e;color:#edf1d5}body{max-width:1500px;margin:auto;padding:30px 24px 70px}h1{font-size:clamp(30px,4vw,54px);font-weight:500;margin-bottom:12px}p{max-width:850px;line-height:1.6;color:#c4d0b6}.eyebrow{letter-spacing:.13em;font-size:12px}nav{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0}button{font:inherit;background:#213d32;color:inherit;border:1px solid #64836c;border-radius:24px;padding:10px 17px;cursor:pointer}button[aria-pressed="true"]{background:#d4e5bc;color:#11231e}button:focus-visible,a:focus-visible{outline:3px solid #f7d68b;outline-offset:4px}h2{font-size:24px;font-weight:500;margin:32px 0 14px}.stages{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}figure{margin:0}img{width:100%;height:auto;border-radius:10px;background:#1d3028}figcaption{padding:10px 2px;color:#d0dcbf;font-size:14px}a{color:#d4e5bc}body.single .stages{grid-template-columns:minmax(0,1fr);max-width:1000px}figure[hidden]{display:none}@media(max-width:700px){body{padding:20px 12px}.stages{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){#play{display:none}}
</style><header><p class="eyebrow">ZEND GARDEN · IN SEASON</p><h1>Growing close up</h1><p>Twenty-five plants, three mornings. Each sequence begins with planting, then watering and inviting the next morning twice. These are actual Unreal Engine captures of the ProcThreeTree forms used in the game.</p><p>The camera refocuses for each stage to reveal detail; compare the labelled heights for size. Days use the game’s accelerated growth clock. Click a frame to open the larger image.</p><p><a href="../Growth/index.html">Watch growth between stages</a> · <a href="../Objects/index.html">Garden object studies</a></p></header>
<nav aria-label="Growth stage"><button data-show="all" aria-pressed="true">All stages</button><button data-show="0" aria-pressed="false">Young · day 1</button><button data-show="1" aria-pressed="false">Developing · day 2</button><button data-show="2" aria-pressed="false">Mature · day 3</button><button id="play" aria-pressed="false">Play mornings</button></nav>
'''+''.join(sections)+'''
<p>In the garden: hold left Ctrl to kneel. Use [ / ] to choose a plant, left mouse to plant, 6 to water, G for the next morning and Z to undo. Aim near your plant to see its growth and next-morning forecast.</p><p><a href="../Plants.md">Study notes and timings</a></p>
<script>
let timer=null,current=0;const play=document.querySelector('#play');
function show(value){document.body.classList.toggle('single',value!=='all');document.querySelectorAll('figure').forEach(f=>f.hidden=value!=='all'&&f.dataset.stage!==value);document.querySelectorAll('[data-show]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.show===value)));}
function stop(){clearInterval(timer);timer=null;play.textContent='Play mornings';play.setAttribute('aria-pressed','false');}
document.querySelectorAll('[data-show]').forEach(b=>b.addEventListener('click',()=>{stop();show(b.dataset.show)}));
play.addEventListener('click',()=>{if(timer){stop();return;}current=0;show('0');play.textContent='Pause mornings';play.setAttribute('aria-pressed','true');timer=setInterval(()=>{current=(current+1)%3;show(String(current))},2200)});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
</script></html>'''
if not args.catalogue: page=page.replace('Twenty-five plants','Five plants')
(out/'index.html').write_text(page)
if args.catalogue:
    sheet=Image.new('RGB',(1920,5*324+80),'#142822')
    draw=ImageDraw.Draw(sheet)
    draw.text((20,16),'Twenty new plants · actual Unreal Engine captures',font=titlefont,fill='#edf1d5')
    for i,plant in enumerate(plants[5:]):
        x=(i%4)*480; y=80+(i//4)*324
        with Image.open(out/(plant['id']+'Mature.jpg')) as im: sheet.paste(im.resize((472,266),Image.Resampling.LANCZOS),(x+4,y))
        draw.text((x+9,y+274),plant['name'],font=font,fill='#edf1d5')
    sheet.save(out/'NewPlants.jpg',quality=94)
print('Wrote growth gallery to',out)
