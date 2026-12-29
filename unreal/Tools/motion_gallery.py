"""Encode actual 15 fps engine samples as silent video and a labelled growth strip."""
import argparse,json,subprocess,sys,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('report',type=Path);a=p.parse_args()
subprocess.run([sys.executable,str(root/'Tests/check_motion.py'),str(a.report)],check=True)
key=re.search(r'Verified 181 frames for (\w+)',(a.report/'engine.log').read_text())[1]
name=next(p[1] for p in json.loads((root/'Content/Garden/plants.json').read_text()) if p[0]==key)
out=root/'Previews/Growth';out.mkdir(exist_ok=True)
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','15','-i',str(a.report/'Motion%04d.png'),'-an','-c:v','libx264','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',str(out/(key+'.mp4'))],check=True)
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(out/(key+'.mp4')),'-filter_complex','[0:v]fps=10,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff:max_colors=128[p];[b][p]paletteuse=dither=bayer','-loop','0',str(out/(key+'.gif'))],check=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
sheet=Image.new('RGB',(1920,810),'#142822');draw=ImageDraw.Draw(sheet)
draw.text((18,15),name+' · real growth between mornings · fixed camera',font=font,fill='#edf1d5')
rows=re.findall(r'In Season motion (\d+) \| growth ([\d.]+)',(a.report/'engine.log').read_text())
for i,frame in enumerate((0,45,90,120,145,180)):
    x=(i%3)*640;y=60+(i//3)*375
    with Image.open(a.report/f'Motion{frame:04}.png') as im: sheet.paste(im.convert('RGB').resize((632,356),Image.Resampling.LANCZOS),(x+4,y))
    draw.text((x+10,y+342),f'{frame/15:.1f} s · {float(rows[frame][1]):.1%} growth',font=font,fill='#ffffff',stroke_width=2,stroke_fill='#142822')
sheet.save(out/(key+'Between.jpg'),quality=94)
clips=[]
for f in sorted(out.glob('*.mp4')):
    label=next(p[1] for p in json.loads((root/'Content/Garden/plants.json').read_text()) if p[0]==f.stem)
    clips.append(f'<section><h2>{label}</h2><video controls playsinline loop preload="metadata" poster="{f.stem}Between.jpg"><source src="{f.name}" type="video/mp4"></video><p><a href="{f.stem}Between.jpg">Compare six intermediate moments</a></p></section>')
(out/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>In Season · Continuous growth</title><style>body{background:#142822;color:#edf1d5;font:18px system-ui;max-width:1200px;margin:auto;padding:30px}p{max-width:900px;line-height:1.6}video{width:100%;border-radius:12px}a{color:#d4e5bc}section{margin:35px 0}</style><h1>Growing between the stages</h1><p>Two watered mornings, each growing over six seconds. The camera stays fixed while the plant grows from 28% through 64% to 100%. These silent clips use 181 actual Unreal frames at 15 frames per second, with no generated or interpolated video frames. The runtime eases size and blends coverage between the young, developing and mature meshes; it is not a vertex-matched biological simulation.</p><p><a href="../Plants/index.html">All twenty-five plants</a> · <a href="../Objects/index.html">Garden objects</a></p>'''+''.join(clips)+'</html>')
print('Wrote growth sequence for',name)
