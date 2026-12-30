"""Build the reader-facing list and count each original catalogue ID once."""
from pathlib import Path
import json, ast, sys

root = Path(__file__).resolve().parents[1]
source = (root.parent/'scripts/catalogue.gd').read_text()
rows = ast.literal_eval(source.split('const ROWS = ',1)[1].split('\nconst ',1)[0].strip())
plants = json.loads((root/'Content/Garden/interface.json').read_text())['plants']
growth = json.loads((root/'Content/Garden/growth.json').read_text())['plants']
groups = list(dict.fromkeys(r[1] for r in rows))
originals = {p['godot_id'] for p in plants if p['godot_id'] >= 0}
assert len(originals)==120 and len(rows)==302 and len(plants)==125
assert len({p['godot_id'] for p in plants[45:]})==80
text = """# Home garden plant register

The journal has 125 playable varieties and 375 growth forms. The 121 varieties with a Godot care profile represent 120 distinct entries from the 302-entry original catalogue. Both sunflowers use the same care profile. Four extra low ferns have their own portraits and care defaults.

The table counts catalogue matches. Some models are related garden varieties. The list below gives the actual ProcThreeTree source of each model so that a shared recipe or a substitute is visible. Pink oyster uses a recoloured, reshaped oyster cluster. Saffron milkcap uses a modified chanterelle cluster as an approximation. The thirteen planted tree species use individual proportions. Their mature crowns reach 4.2 to 11 metres high. See the [orchard and pond review](../Previews/Grove/index.html).

| Category | New | Represented | Original | Remaining |
| --- | ---: | ---: | ---: | ---: |
"""
for group in groups:
    total = sum(r[1]==group for r in rows)
    have = sum(rows[i][1]==group for i in originals)
    count = sum(p['category']==group for p in plants[45:])
    assert count==10
    text += f'| {group} | {count} | {have} | {total} | {total-have} |\n'
text += '| **Total** | **80** | **120** | **302** | **182** |\n'
for group in groups+['Ferns']:
    text += f'\n## {group}\n\n| Journal name | Original name | ProcThreeTree recipe | Added in this pass |\n| --- | --- | --- | --- |\n'
    for p,g in zip(plants,growth,strict=True):
        if p['category']!=group:
            continue
        assert p['key']==g['id']
        original = rows[p['godot_id']][0] if p['godot_id']>=0 else 'Extra'
        recipe = g['stages'][2]['recipe']['species']
        added = 'Yes' if p['id']>=45 else ''
        k = p['id']
        shot = f'Collection{k:02d}' if 25<=k<45 else f'HomeBed{k:03d}'
        text += f"| [{p['name']}](../Previews/Collection/{shot}.jpg) | {original} | {recipe} | {added} |\n"
    missing=[r[0] for i,r in enumerate(rows) if i not in originals and r[1]==group]
    if missing:
        text += '\n**Still to come**\n\n'+', '.join(missing)+'.\n'
target=root/'Docs/HomePlants.md'
if '--check' in sys.argv:
    assert target.read_text()==text, 'Run Tools/home_index.py'
else:
    target.write_text(text)
print('125 varieties matched to 120 of 302 original records. 80 new, 10 per category.')
