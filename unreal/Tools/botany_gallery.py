"""Publish camera-matched garden screenshots. Requires Pillow."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tests'))
from check_botany import compare, PORTRAITS, VIEWS

petals = '--petals' in sys.argv
args = [Path(a) for a in sys.argv[1:] if a!='--petals']
first,second = args[:2]
poses,before,after = compare(first,second,PORTRAITS if petals else VIEWS)
out = root/'Previews'/('Petals' if petals else 'Botany')
out.mkdir(parents=True,exist_ok=True)
subjects = {
    'Rose':('Garden rose','Follow the twist of the inner petals and the edges of the outer ones.'),
    'Lilac':('Lilac','Four small petals surround each centre along the tapered sprays.'),
    'Hydrangea':('Hydrangea','Look for the individual blue flowers on the lit side of the head.'),
    'Spirea':('Spirea','Shallow pink sprays on fine branching stems.'),
    'Snowball':('Snowball bush','Five petals per flower, with pale pollen at the throat.'),
    'Apple':('Apple','A waxy highlight, fine specks and streaks of colour on the skin.'),
    'Lemon':('Lemon','Look along the shaded side for texture in the rind.'),
    'Pear':('Pear','The pear has a matte surface and small russet freckles.'),
    'Tomato':('Tomato','Compare the gloss on the red fruit with the green leaves.'),
    'Sunflower':('Sunflower','Look at the light passing through the petals and broad leaves.'),
    'BostonFern':('Boston fern','Light and shade between overlapping fronds.'),
    'Lavender':('English lavender','Compare the colour of the buds and narrow stems.'),
    'RoseTrio':('Three roses','Three plants of the same age, each with its own bend and spread.'),
    'Lawn':('Meadow floor','Clover and plantain grow between the grass fans.'),
    'Valley':('Valley edge','A lighter version of the full trees takes over beyond 26 metres.'),
    'Highlands':('Highlands','Look along the skyline for the edges of tree crowns.'),
    'Entrance':('Front walk','A timed view from the starting position.'),
    'Willow':('Willow Water','A timed view across the pond.'),
    'OrchardWalk':('Orchard walk','A timed view along the row of fruit trees.'),
    'Borders':('Borders','A timed view across a planted border.')
}
font = ImageFont.truetype('DejaVuSans.ttf',19)
pairs = {'Rose','Lilac','Apple','Hydrangea','Pear','Spirea','Tomato'}
details = {}
if petals:
    # Source-pixel coordinates. Apply the exact same rectangle to both PNGs.
    details = {'Dahlia':(640,198), 'Peony':(640,210), 'Tulip':(282,485),
               'Houseleek':(628,265), 'Basil':(488,233), 'Lettuce':(610,253),
               'SnowballEcheveria':(573,286), 'Coneflower':(177,423)}
    subjects = {
        'Dahlia':('Garden dahlia','Follow the folds in the raspberry-coloured petals from the centre out to the tips.'),
        'Peony':('Peony','Look for deeper shadows and ripples where the pink petals overlap.'),
        'Cornflower':('Cornflower','The outer blue florets have a more irregular fringe.'),
        'Houseleek':('Hens and chicks','The outer leaves open at different angles and take on a red blush.'),
        'SnowballEcheveria':('Mexican snowball','Soft blue wax and a cooler shadow in the heart of the rosette.'),
        'Basil':('Basil','Raised ribs, puckered blades and small nicks along the edges.'),
        'Lettuce':('Lettuce','Look along the silhouette for the folds at the tips of the leaves.'),
        'Tulip':('Tulip','Light passes across a rolled rim. The leaves twist along their length.'),
        'Zinnia':('Zinnia','The narrow petals curl like shallow spoons.'),
        'Coneflower':('Purple coneflower','The violet rays fold and droop around the prickly centre.'),
        'BlackEyedSusan':('Black-eyed Susan','Compare the light on the yellow rays and the margins of the leaves.'),
        'Cosmos':('Garden cosmos','Scallops and fine lines run across the outer petals.'),
        'Daisy':('Oxeye daisy','The white rays curl around the central disc at different angles.'),
        'Poppy':('Poppy','Fine ripples catch the light on the thin golden petals.'),
        'Iris':('Iris','Look for warm markings in the folds of the hanging petals.'),
        'Cattleya':('Cattleya orchid','A pleated lip and warm throat surrounded by softer petals.'),
        'Sunflower':('Sunflower','A side view of the curled rays and toothed leaves.'),
        'SweetViolet':('Sweet violet','Shallow folds bring out the shapes of the tiny petals.'),
        'Daffodil':('Daffodil','The long leaves curve around the flowers.'),
        'Crocus':('Crocus','Fine lines and curved tips pick up light on the cups.'),
        'Strawberry':('Strawberry','Follow the sawtooth edges and raised centre of each leaflet.'),
        'Pepper':('Bell pepper','Look for twists and small blemishes on the leaves above the fruit.'),
        'AutumnFern':('Autumn fern','Finer bends and shadows separate the leaflets.'),
        'Aloe':('Aloe','Subtle spots break up the long fleshy leaves.'),
        'Jade':('Jade plant','A warmer edge catches the light on the waxy leaves.'),
        'Acer':('Japanese maple','Follow the new forks and gaps in the red canopy.'),
        'SilverBirch':('Silver birch','Look through the gaps between the new branches.'),
        'Magnolia':('Magnolia','Compare the arrangement of the limbs beneath the canopy.'),
        'Sakura':('Flowering cherry','An alternate branching pattern changes the gaps between sprays of blossom.'),
        'Boxwood':('Boxwood','An alternate network of short branches supports the leaves.'),
        'Gardenia':('Gardenia','Look at the placement of the flowers along the new branches.'),
        **{k:subjects[k] for k in PORTRAITS[:4]}
    }
    pairs = {'Dahlia','Peony','Cornflower','Houseleek','SnowballEcheveria','Basil','Lettuce',
             'Tulip','Acer','Gardenia','Coneflower','Iris','Strawberry','Cattleya'}
assert subjects.keys()==poses.keys()
for name,(title,caption) in subjects.items():
    pair = Image.new('RGB',(1448,454),'#182721')
    if name in details:
        detail = pair.copy()
    for i,(folder,label) in enumerate(((first,'Before'),(second,'After'))):
        im = Image.open(folder/(name+'.png')).convert('RGB')
        im.save(out/(name+label+'.jpg'),quality=95,subsampling=0)
        if name in pairs:
            pair.paste(im.resize((720,405),Image.Resampling.LANCZOS),(728*i,0))
            ImageDraw.Draw(pair).text((16+728*i,417),title+'   /   '+label,font=font,fill='#f8edd8')
        if name in details:
            x,y=details[name]
            detail.paste(im.crop((x,y,x+720,y+405)),(728*i,0))
            ImageDraw.Draw(detail).text((16+728*i,417),title+'   /   '+label,font=font,fill='#f8edd8')
    if name in details:
        detail.save(out/(name+'Detail.jpg'),quality=96,subsampling=0)
    if name in pairs:
        pair.save(out/(name+'Pair.jpg'),quality=94,subsampling=0)

metrics = dict(cameras=poses,mean_median_p95_ms=dict(before=before,after=after))
if details:
    metrics['detail_crops_xywh'] = {k:[x,y,720,405] for k,(x,y) in details.items()}
if len(args)>2:
    _,_,previous = compare(first,args[2],PORTRAITS if petals else VIEWS)
    metrics['interrupted_pass_excluded'] = dict(reason='Measurement spanned a second camera warm-up',mean_median_p95_ms=previous)
(out/'measurements.json').write_text(json.dumps(metrics,indent=2)+'\n')
rows = ''
for name,old in before.items():
    new = after[name]
    cells = ''.join(f'<td>{v:.2f}</td>' for v in old+new)
    rows += f'<tr><th>{subjects[name][0]}</th>{cells}<td>{100*(new[0]/old[0]-1):+.1f}%</td></tr>'
links = ''.join(f'<option value="{k}">{v[0]}</option>' for k,v in subjects.items())
page = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Plant studies · Zend Garden</title>
<style>
*{box-sizing:border-box}body{max-width:1360px;margin:auto;padding:2vw 4vw 4rem;background:#101b18;color:#f4eedf;font:16px/1.55 system-ui}
header,nav,.controls{display:flex;align-items:center;gap:12px;flex-wrap:wrap;justify-content:space-between}
small{color:#cdbd92;letter-spacing:.17em;text-transform:uppercase}h1,h2{font:normal clamp(2rem,4vw,3.5rem) Georgia;margin:8px 0}
h2{font-size:1.8rem;margin-top:2rem}a{color:#e6cf98}button,select{color:inherit;background:#203931;padding:10px 14px;font:inherit;border:1px solid #698172;border-radius:6px;cursor:pointer}
#pair{position:relative;aspect-ratio:16/9;overflow:hidden;margin-top:16px;background:#203831;--cut:50%}
img{width:100%;height:100%;position:absolute;inset:0}#old{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#bar{background:#fffdf0;position:absolute;inset:0 auto 0 var(--cut);width:2px;box-shadow:0 0 4px #151a13}
#bar:before{content:'↔';position:absolute;top:50%;transform:translate(-50%,-50%);border-radius:50%;color:#182721;background:#fffdf0;font-size:24px;padding:0 7px}
input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize;touch-action:pan-y}
#pair:focus-within{outline:2px solid #ffcf7c}.controls{padding:10px 0}p{color:#cad6ce;margin:0 0 12px;max-width:83ch}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
th,td{padding:.6em;border-bottom:1px solid #375044}th:first-child{text-align:left}thead{color:#e6cf98}
</style>
<header><div><small>Zend Garden · Unreal 5.9</small><h1 id="title">Garden rose</h1></div>
<nav><button id="prev" aria-label="Previous view">←</button><select aria-label="Subject" id="pick">OPTIONS</select>
<button id="next" aria-label="Next view">→</button></nav></header>
<p id="caption"></p>
<div id="pair"><img id="new" alt=""><img id="old" alt=""><div id="bar"></div>
<input id="wipe" type="range" min="0" max="100" value="50" aria-label="How much of the original to show"></div>
<div class="controls"><a id="a">Before ↗</a><span id="count"></span><a id="b">After ↗</a></div>
<p>Drag the divider or select it and use the arrow keys. Open either image for a full 1920 × 1080 view. Both captures use the same camera, garden layout and time of day, with wind held still.</p>
<p><a href="Rose.mp4">Watch a rose grow through two mornings</a></p>
<h2>Time per frame</h2>
<p>Lower is faster. Each camera ran for 180 frames after a warm-up of at least three seconds. Times are milliseconds between game ticks on an RTX 5070 Ti, Linux Vulkan, 100% screen percentage with VSync and the frame cap off. These fixed views exclude loading, travel and growth. See the <a href="../../Docs/Botany.md">test notes</a> for the timing correction and the limits of this comparison.</p>
<div style="overflow:auto"><table><thead><tr><th>View</th><th colspan="3">Before</th><th colspan="3">After</th><th>Mean</th></tr>
<tr><th></th><th>Mean</th><th>Median</th><th>95th</th><th>Mean</th><th>Median</th><th>95th</th><th>Change</th></tr></thead>
<tbody>ROWS</tbody></table></div>
<p><a href="measurements.json">Camera positions and measurements</a></p>
<script>
const data=DATA, keys=Object.keys(data), el=id=>document.getElementById(id), pick=el('pick');
function draw(){
  const k=pick.value, [name,caption]=data[k];
  el('title').textContent=name; el('caption').textContent=caption;
  el('count').textContent=(keys.indexOf(k)+1)+' / '+keys.length;
  el('new').src=el('b').href=k+'After.jpg'; el('new').alt=name+' after';
  el('old').src=el('a').href=k+'Before.jpg'; el('old').alt=name+' before';
}
function choose(i){pick.selectedIndex=(i+keys.length)%keys.length;draw();location.hash=pick.value}
pick.onchange=()=>choose(pick.selectedIndex);
el('prev').onclick=()=>choose(pick.selectedIndex-1);
el('next').onclick=()=>choose(pick.selectedIndex+1);
el('wipe').oninput=e=>el('pair').style.setProperty('--cut',e.target.value+'%');
function route(){pick.selectedIndex=Math.max(0,keys.indexOf(location.hash.slice(1)));draw()}
window.onhashchange=route;route();
</script></html>"""
if petals:
    controls = '<button id="mode" type="button" aria-pressed="false">Side by side</button>'
    layout = """
#pair.both{aspect-ratio:32/9}
#pair.both img{width:50%}
#pair.both #old{clip-path:none}
#pair.both #new{left:50%}
#pair.both #bar,#pair.both input{display:none}
@media(max-width:720px){
  #pair.both{aspect-ratio:8/9}
  #pair.both img{width:100%;height:50%}
  #pair.both #new{left:0;top:50%}
}
"""
    show_detail = """const detail=el('detail');
  detail.hidden=!CROPS.includes(k);
  if (!detail.hidden) detail.href=k+'Detail.jpg';""".replace('CROPS', json.dumps(list(details)))
    switch = """
el('mode').onclick=()=>{
  const both=el('pair').classList.toggle('both');
  el('mode').setAttribute('aria-pressed',String(both));
  el('mode').textContent=both?'Show slider':'Side by side';
}
"""
    page = (page.replace('Garden rose','Garden dahlia')
            .replace('</style>',layout+'</style>').replace('<nav>','<nav>'+controls)
            .replace('<span id="count">','<a hidden id="detail">1:1 detail ↗</a><span id="count">')
            .replace("el('title').textContent",show_detail+"\n  el('title').textContent")
            .replace('</script>',switch+'</script>')
            .replace('Drag the divider','The original comes first in side-by-side mode. In slider mode, drag the divider').replace('Rose.mp4','Dahlia.mp4')
            .replace('a rose grow','a dahlia grow').replace('Docs/Botany.md','Docs/Petals.md')
            .replace('the timing correction and ',''))
(out/'index.html').write_text(page.replace('OPTIONS',links).replace('ROWS',rows).replace('DATA',json.dumps(subjects)))
print(out)
