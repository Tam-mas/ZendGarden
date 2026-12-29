"""Label verified Unreal object captures without retouching."""
import argparse,json,subprocess,sys
from pathlib import Path
from html import escape
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('report',type=Path);p.add_argument('--objects-only',action='store_true');a=p.parse_args()
subprocess.run([sys.executable,str(root/'Tests/check_captures.py'),str(a.report),'--objects']+([] if a.objects_only else ['--catalogue']),check=True)
items=json.loads((root/'Content/Garden/objects.json').read_text());out=root/'Previews/Objects';out.mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
sheet=Image.new('RGB',(1920,3*410+70),'#142822');draw=ImageDraw.Draw(sheet)
draw.text((20,18),'Garden objects · actual Unreal Engine captures',font=font,fill='#edf1d5')
sections=[]
for i,item in enumerate(items):
    with Image.open(a.report/(item['id']+'.png')) as original: frame=original.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS)
    frame.save(out/(item['id']+'.jpg'),quality=94)
    x=(i%3)*640;y=70+(i//3)*410
    sheet.paste(frame.resize((632,356),Image.Resampling.LANCZOS),(x+4,y))
    draw.text((x+8,y+367),item['name'],font=font,fill='#edf1d5')
    sections.append(f'<figure><a href="{item["id"]}.jpg"><img src="{item["id"]}.jpg" alt="{escape(item["name"])}" loading="lazy"></a><figcaption>{escape(item["name"])}</figcaption></figure>')
sheet.save(out/'Objects.jpg',quality=94)
(out/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>In Season · Object studies</title><style>body{background:#142822;color:#edf1d5;font:18px system-ui;max-width:1400px;margin:auto;padding:30px}main{display:grid;grid-template-columns:repeat(2,1fr);gap:24px}figure{margin:0}img{width:100%;border-radius:12px}p{max-width:900px;line-height:1.6}figcaption{padding:12px 0}a{color:#d4e5bc}@media(max-width:700px){main{grid-template-columns:1fr}}</style><h1>Places to tend and linger</h1><p>Nine object studies rendered in Unreal Engine. Smooth carved stone, bevelled timber, wheel-marked terracotta and softened slate edges. Six of these objects can now be purchased and placed in the Unreal starter garden, with collision, rotation and refunds. The terracotta pot accepts a living plant. The potting bench is a starter fixture; the trough and raised-bed studies remain review assets.</p><p><a href="../Plants/index.html">Plant collection</a> · <a href="../Growth/index.html">Growing between stages</a></p><main>'''+''.join(sections)+'</main></html>')
print('Wrote object gallery to',out)
