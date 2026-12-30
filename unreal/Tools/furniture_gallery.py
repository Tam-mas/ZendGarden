"""Publish unretouched game captures as the workshop gallery and Slate portraits."""
import argparse
import html
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('run',type=Path)
parser.add_argument('--details',type=Path)
parser.add_argument('--portraits',action='store_true')
args = parser.parse_args()
out = root/'Previews/Furniture'
photos = root/'Authoring/Shop'
out.mkdir(exist_ok=True,parents=True)
photos.mkdir(exist_ok=True,parents=True)
items = json.loads((root/'Content/Garden/furniture.json').read_text())['items']
groups = {
    'Water & wildlife':[2,14,15,7,6,10],
    'Furniture & structures':[1,4,24,22,23,17,16,18,25,12,19,3],
    'Planting':[0,27,29,30,31,35,33,28,21,26,20,32],
    'Lighting & sound':[5,36,37,38,34],
    'Care & irrigation':[8,39,40,41,9,11,13],
    'Workshop':[('Workbench','Eastern workbench'),('Tools1','Watering can and trowel'),
                ('Tools2','Pruners and hand rake'),('Tools3','Hoe and torch'),('StoneTrough','Carved stone trough')],
    'Orchard & flowers':[('Apple','Apple'),('Lemon','Lemon'),('Pear','Pear'),('Hydrangea','Hydrangea'),
                         ('Snowball','Snowball bush'),('Lilac','Lilac'),('Spirea','Spirea')],
    'Landscape':[('RockBank','Lantern on the bank'),('Shallows','Lily shallows'),('Valley','Eastern fence'),('Hills','Wooded ridges')]
}
assert sorted(i for g in groups.values() for i in g if isinstance(i,int))==list(range(len(items)))
if args.details:
    groups['In the garden'] = [('Shore','Stone beach'),('Basin','Birdbath rim'),('Jets','Fountain jets'),
        ('Reeds','Solitary bee tubes'),('ChairArm','Chair joinery'),('ToolShelf','Potting shelf'),
        ('Spigot','Brass tap'),('Evening','Bench at dusk'),('Glow','Stone lantern'),('StillWater','Last light')]
sections = []
for title,group in groups.items():
    cards = []
    for i in group:
        shop = isinstance(i,int)
        key,label = (f'Shop{i:02d}',items[i]['name']) if shop else i
        folder = args.details if title=='In the garden' else args.run
        frame = Image.open(folder/(key+'.png')).convert('RGB')
        assert frame.size==(1920,1080)
        if shop and args.portraits:
            frame.resize((384,216),Image.Resampling.LANCZOS).save(photos/(key+'.png'))
        frame.save(out/(key+'.jpg'),quality=92,subsampling=0,optimize=True)
        label = html.escape(label)
        cards.append(f'<a href="{key}.jpg"><img width="1920" height="1080" loading="lazy" alt="{label}" src="{key}.jpg"><span>{label}</span></a>')
    sections.append(f'<section><h2>{html.escape(title)}</h2><div>{"".join(cards)}</div></section>')

(out/'index.html').write_text("""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Garden workshop · Zend Garden</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1560px;padding:4vw;background:#f4f2e8;color:#223f32;font:16px system-ui}
header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}small{letter-spacing:.18em;font-weight:bold;color:#716039}
h1,h2{font-family:Georgia,serif;font-weight:normal}h1{font-size:clamp(40px,5vw,78px);margin:.1em 0}
h2{font-size:32px;margin:1.35em 0 .55em}p{line-height:1.55;margin:.4em 0}input,button{font:inherit;border:1px solid #bcb9a7;border-radius:32px;padding:.65em 1.2em;background:#fffdf7;color:#223f32}
div{display:grid;gap:24px 18px;grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr))}
a{display:block;text-decoration:none;color:inherit}a:hover{text-decoration:underline}img{display:block;width:100%;height:auto;border-radius:9px;margin-bottom:.6em}a:hover img{outline:3px solid #b58948}
dialog{background:#16251e;color:#f4f2e8;border:none;border-radius:12px;width:min(96vw,1920px);padding:12px}dialog img{max-height:79vh;object-fit:contain}dialog::backdrop{background:#08150df2}
footer{display:flex;align-items:center;gap:8px;flex-wrap:wrap}strong{margin-right:auto}button{cursor:pointer}button:hover{background:#ded2b6}
[hidden]{display:none}
</style>
<header><article><small>IN SEASON &nbsp; / &nbsp; UNREAL 5.9</small><h1>Garden workshop</h1>
<p>42 shop pieces · """+str(sum(map(len,groups.values()))-len(items))+""" detail views · 1920 × 1080</p></article>
<input type="search" aria-label="Find a piece" placeholder="Find a piece"></header>
<p>Open a picture and use the arrow keys to browse. Plantings on display furniture are decorative.</p>
<main>"""+'\n'.join(sections)+"""</main>
<p id="empty" hidden>No matching pieces. Try a different name.</p>
<dialog aria-label="Full-size garden photograph"><img id="frame" alt=""><footer><strong></strong><button id="back">Previous</button><button id="next">Next</button><button id="close">Close</button></footer></dialog>
<script>
const one=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s));
const photos=all('a'),modal=one('dialog');let visible=photos,current;
one('input').oninput=e=>{
 const term=e.target.value.trim().toLowerCase();
 photos.forEach(a=>a.hidden=!(a.textContent+' '+a.closest('section').querySelector('h2').textContent).toLowerCase().includes(term));
 visible=photos.filter(a=>!a.hidden);
 all('section').forEach(s=>s.hidden=!s.querySelector('a:not([hidden])'));
 one('#empty').hidden=visible.length>0;
};
function show(i){
 current=(i+visible.length)%visible.length;
 const a=visible[current];one('#frame').src=a.href;one('#frame').alt=a.textContent;
 one('strong').textContent=(current+1)+' / '+visible.length+'   ·   '+a.textContent;
 if(!modal.open)modal.showModal();
}
photos.forEach(a=>a.onclick=e=>{if(!e.ctrlKey&&!e.metaKey){e.preventDefault();show(visible.indexOf(a))}});
one('#back').onclick=()=>show(current-1);one('#next').onclick=()=>show(current+1);one('#close').onclick=()=>modal.close();
modal.onkeydown=e=>{if(e.key==='ArrowLeft')show(current-1);if(e.key==='ArrowRight')show(current+1)};
</script></html>""")

# Two printable inventory sheets for readers who open the gallery outside a browser.
font=ImageFont.truetype('DejaVuSans.ttf',23)
for page in range(2):
    poster=Image.new('RGB',(1656,7*355+112),'#f4f2e8')
    pen=ImageDraw.Draw(poster)
    pen.text((26,26),f'Garden workshop    /    {page+1} of 2     ·     Unreal 5.9',font=ImageFont.truetype('DejaVuSerif.ttf',38),fill='#223f32')
    for j in range(21):
        i=page*21+j
        x,y=25+542*(j%3),96+355*(j//3)
        poster.paste(Image.open(out/f'Shop{i:02d}.jpg').resize((522,294),Image.Resampling.LANCZOS),(x,y))
        pen.text((x,y+303),items[i]['name'],font=font,fill='#223f32')
    poster.save(out/f'Catalogue{page+1}.jpg',quality=92)
