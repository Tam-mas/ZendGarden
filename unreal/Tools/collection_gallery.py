"""Publish verified Unreal specimen beds, the restored interface and native wind frames."""
import json,subprocess,sys
from html import escape
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
root=Path(__file__).resolve().parents[1];report=Path(sys.argv[1]);out=root/'Previews/Collection';out.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,str(root/'Tests/check_starter.py'),str(report)],check=True)
plants=json.loads((root/'Content/Garden/plants.json').read_text());items=[('CollectionOverview','The expanded 40 × 32 metre starter garden'),('CollectionWalk','Walking beside the collection beds')]+[(f'Collection{i:02d}',plants[i][1]+' · three living growth stages') for i in range(25,45)]+[(f'Interface{i}',name) for i,name in enumerate(['Original plant-photo sidebar','Searching for hydrangea','Favourite plants','Plant details','Orders and basket'])]
items=[('Petals','Cosmos at 84% maturity'),('HalfGrown','Half-grown cosmos and cedar frame'),('PathStudy','Split stone and lawn'),('FruitStudy','Pumpkin vines and fruit'),('WrenFlight','Wren in flight')]+items
figures=[]
for key,name in items:
 with Image.open(report/(key+'.png')) as im:im.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS).save(out/(key+'.jpg'),quality=94)
 figures.append(f'<figure><a href="{key}.jpg"><img src="{key}.jpg" loading="lazy" alt="{escape(name)}"></a><figcaption>{escape(name)}</figcaption></figure>')
sheet=Image.new('RGB',(1280,816),'#172820');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
for cell,k in enumerate([26,36,38,42]):
 x=(cell%2)*640;y=(cell//2)*408
 with Image.open(report/f'Collection{k:02d}.png') as im:sheet.paste(im.convert('RGB').resize((640,360),Image.Resampling.LANCZOS),(x,y))
 draw.text((x+12,y+368),plants[k][1]+' · 40%, 72%, 100% maturity',font=font,fill='#f7ecd2')
sheet.save(out/'Specimens.jpg',quality=94)
# Use the fixed close-up only. Moving seed heads should change far more
# than the sign and settle near their original position by the last frame.
def sample(index):
    with Image.open(report/f'WindFrame{index:03d}.png') as source:
        return source.convert('L')
start=sample(0)
def change(frame,region):
    return ImageStat.Stat(ImageChops.difference(start,sample(frame)).crop(region)).mean[0]
tips=(633,267,996,438)
sign=(971,380,1030,452)
if start.size==(1600,900):
    for peak in (32,64):
        assert change(peak,tips)>max(14,change(peak,sign)*2,change(128,tips)*3), 'Inspect the rendered gust and recovery'
subprocess.run(['ffmpeg','-y','-framerate','16','-i',str(report/'WindFrame%03d.png'),'-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-an',str(out/'PassingWind.mp4')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
# This is a preview of actual sampled engine frames, with no generated intermediate frames.
with Image.open(report/'WindFrame000.png') as im:im.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS).save(out/'WindPoster.jpg',quality=94)
(out/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>In Season · Expanded collection</title><style>body{background:#172820;color:#f7ecd2;font:18px Georgia,serif;max-width:1440px;margin:auto;padding:28px}p{line-height:1.6;max-width:1000px}main{display:grid;grid-template-columns:repeat(2,1fr);gap:25px}figure{margin:0}img,video{width:100%;border-radius:8px}figcaption{padding:12px 0}a{color:#e7ca85}@media(max-width:800px){main{grid-template-columns:1fr}}</style><h1>A larger garden to explore</h1><p>20 more varieties from the original catalogue, each planted three times at 40%, 72% and 100% maturity. These are normal living specimens: water, gather, prune or move them. ProcThreeTree provides their young, developing and mature forms, which grow from the same root.</p><p>Actual Unreal Engine 5.9 captures on the RTX 5070 Ti, resized from 1600 × 900 without retouching. The original wood, parchment, tool images and catalogue portraits are reused in the restored desktop sidebar. Four fern portraits were rendered from their exact botanical models.</p><h2>A two-part gust</h2><p>A fixed camera and sampled wind clock show one eight-second front crossing the fountain grass. The game leaves longer quiet intervals between fronts. The silent recording samples 16 frames per second.</p><video controls loop muted playsinline preload="metadata" poster="WindPoster.jpg" src="PassingWind.mp4"></video><h2>Collection beds and interface</h2><main>'''+''.join(figures)+'</main></html>')
(out/'results.json').write_text(json.dumps({'run':report.name,'runtime':json.loads((report/'starter-results.json').read_text()),'new_species':20,'specimens':60,'wind_frames':129},indent=2)+'\n')
print(out)
