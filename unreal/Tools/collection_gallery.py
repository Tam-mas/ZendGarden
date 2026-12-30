"""Publish verified Unreal specimen beds, the garden journal and native wind frames."""
import json,subprocess,sys
from html import escape
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
root=Path(__file__).resolve().parents[1];report=Path(sys.argv[1]);out=root/'Previews/Collection';out.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,str(root/'Tests/check_starter.py'),str(report)],check=True)
plants=json.loads((root/'Content/Garden/plants.json').read_text());items=[('CollectionOverview','Inner collection from the west'),('CollectionWalk','Walking beside the collection beds')]+[(f'Collection{i:02d}',plants[i][1]+' · three living growth stages') for i in range(25,45)]+[(f'Interface{i}',name) for i,name in enumerate(['Garden journal and plant portraits','Searching for hydrangea','Favourite plants','Plant details','Orders and basket'])]
items=[('Petals','Cosmos at 84% maturity'),('HalfGrown','Half-grown cosmos and cedar frame'),('PathStudy','Split stone and lawn'),('FruitStudy','Pumpkin vines and fruit'),('WrenFlight','Wren in flight')]+items
home=[('HomeAerial','All four walks'),('WillowWater','Willow Water and its lily pond'),('WorkTable','Tools by the water'),('FernHollow','Fern Hollow'),('Layout0','Field journal'),('Layout1','Compact'),('Layout2','Focus'),('FungiJournal','Mushrooms in the seed book')]
items=home+items+[(f'HomeBed{i:03d}',plants[i][1]) for i in [*range(45,125),*range(25)]]
categories={p['name']:p['category'] for p in json.loads((root/'Content/Garden/interface.json').read_text())['plants']}
assert len(categories)==125
figures=[]
for key,name in items:
 with Image.open(report/(key+'.png')) as im:im.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS).save(out/(key+'.jpg'),quality=94)
 group=categories.get(name,'')
 if key.startswith('Collection') and key[-1].isdigit():group=categories[plants[int(key[10:])][1]]
 figures.append(f'<figure data-group="{escape(group)}"><a href="{key}.jpg"><img src="{key}.jpg" loading="lazy" alt="{escape(name)}"></a><figcaption>{escape(name)}</figcaption></figure>')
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
template = (root/'Tools/collection.html').read_text()
(out/'index.html').write_text(template.replace('<!-- cards -->','\n'.join(figures)))
(out/'results.json').write_text(json.dumps({'run':report.name,'runtime':json.loads((report/'starter-results.json').read_text()),'new_species':80,'specimens':375,'varieties':125,'wind_frames':129},indent=2)+'\n')
print(out)
