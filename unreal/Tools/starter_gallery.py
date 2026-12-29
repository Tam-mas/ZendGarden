"""Publish unretouched review thumbnails from a verified Unreal starter run."""
import argparse
import json
import subprocess
import sys
from html import escape
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('report', type=Path)
args = parser.parse_args()
for extra in ([], ['--resume']):
    subprocess.run([sys.executable, str(root/'Tests/check_starter.py'), str(args.report), *extra], check=True)
out = root/'Previews/Starter'
out.mkdir(exist_ok=True)
items = [('Young', 'Freshly planted and watered'), ('Growing', 'During the first morning growth transition'),
         ('Mature', 'Two mature cosmos, ready to gather'), ('Shop', 'Shop and tool upgrades'),
         ('Terrain', 'The bounded earth practice patch'), ('Rain', 'Rain across the starter beds'),
         ('Dusk', 'A quiet evening by the birdbath'), ('Guide', 'The playable controls'),
         ('Resume', 'Garden restored in a second Unreal process')]
figures = []
for key, title in items:
    with Image.open(args.report/f'Starter{key}.png') as image:
        image.convert('RGB').resize((1280,720), Image.Resampling.LANCZOS).save(out/f'{key}.jpg',quality=94)
    figures.append(f'<figure><a href="{key}.jpg"><img src="{key}.jpg" alt="{escape(title)}" loading="lazy"></a><figcaption>{escape(title)}</figcaption></figure>')
results = json.loads((args.report/'starter-results.json').read_text())
resume = json.loads((args.report/'starter-resume.json').read_text())
(out/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>In Season · Starter garden</title><style>body{background:#142822;color:#edf1d5;font:18px system-ui;max-width:1400px;margin:auto;padding:30px}main{display:grid;grid-template-columns:repeat(2,1fr);gap:24px}figure{margin:0}img{width:100%;border-radius:10px}p{max-width:1000px;line-height:1.6}figcaption{padding:12px 0}a{color:#d4e5bc}@media(max-width:700px){main{grid-template-columns:1fr}}</style><h1>A small garden to make your own</h1><p>Actual Unreal Engine 5.9 gameplay captures on the RTX 5070 Ti. These images are resized from 1600 × 900, without retouching. The first three use the same camera; the middle view catches the first morning transition, while the mature view follows several days of care.</p>'''+f'<p>{results["checks"]} gameplay/input checks and {resume["checks"]} restart checks passed. Human movement feel, audio and longer play sessions still need review.</p><p><a href="../Starter.md">Test report</a> · <a href="../Plants/index.html">Plant collection</a> · <a href="../Objects/index.html">Object studies</a></p><main>'+''.join(figures)+'</main></html>')
(out/'results.json').write_text(json.dumps({'runtime':results,'restart':resume,'run':args.report.name},indent=2)+'\n')
print('Published', out)
