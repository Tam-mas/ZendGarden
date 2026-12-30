"""Verify placement, assets and distinct full-size frames from the game."""
import hashlib
import json
from pathlib import Path
import re
import sys
from check_captures import check_engine,read_frame

root=Path(__file__).resolve().parents[1]
report=Path(sys.argv[1])
log=(report/'engine.log').read_text()
check_engine(log)
catalogue=json.loads((root/'Content/Garden/furniture.json').read_text())
views=[f'Shop{i:02d}' for i in range(len(catalogue['items']))]
views+='Workbench Tools1 Tools2 Tools3 StoneTrough Shallows RockBank Valley Hills Apple Lemon Pear Hydrangea Snowball Spirea Lilac'.split()
assert 'Starter FAIL' not in log
summary=re.search(r'Furniture review complete. (\d+) checks, (\d+) screenshots, 0 failures.',log)
if '--details' in sys.argv:
    views='Shore Basin Jets Reeds ChairArm ToolShelf Spigot Evening Glow StillWater'.split()
    summary=re.search(r'Detail review complete. 10 screenshots, 0 failures.',log)
    assert summary
else:
    assert summary and int(summary[1])>=280 and int(summary[2])==len(views)
seen=set()
for name in views:
    size,pixels=read_frame(report/(name+'.png'),False)
    assert size==(1920,1080),name
    digest=hashlib.sha256(pixels).digest()
    assert digest not in seen,name
    seen.add(digest)
print(summary[0])
