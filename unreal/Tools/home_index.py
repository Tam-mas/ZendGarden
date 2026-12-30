"""Build the reader-facing list and count each original catalogue ID once."""
from pathlib import Path
from terraces import cultivars
import json, ast, sys

root = Path(__file__).resolve().parents[1]
source = (root.parent/'scripts/catalogue.gd').read_text()
rows = ast.literal_eval(source.split('const ROWS = ',1)[1].split('\nconst ',1)[0].strip())
plants = json.loads((root/'Content/Garden/interface.json').read_text())['plants']
growth = json.loads((root/'Content/Garden/growth.json').read_text())['plants']
groups = list(dict.fromkeys(r[1] for r in rows))
originals = {p['godot_id'] for p in plants if p['godot_id'] >= 0}
assert len(originals)==220 and len(rows)==302 and len(plants)==225
assert len({p['godot_id'] for p in plants[45:]})==180
text = """# Home garden plant register

The journal has 225 playable varieties with three stages each. The 221 varieties with a Godot care profile represent 220 distinct entries from the 302-entry original catalogue. Both sunflowers use the same care profile. Four extra low ferns have their own portraits and care defaults.

Beds 126–225 use related ProcThreeTree forms with new proportions and pigments. They are approximations, especially for closely related orchids, orchard fruit and fungi. The table counts catalogue matches. Some models are related garden varieties. The list below gives the actual ProcThreeTree source of each model so that a shared recipe or a substitute is visible. Pink oyster uses a recoloured, reshaped oyster cluster. Saffron milkcap uses a modified chanterelle cluster as an approximation. The first thirteen planted tree species use individual proportions. Their mature crowns reach 4.2 to 11 metres high. See the [orchard and pond review](../Previews/Grove/index.html).

| Category | New | Represented | Original | Remaining |
| --- | ---: | ---: | ---: | ---: |
"""
for group in groups:
    total = sum(r[1]==group for r in rows)
    have = sum(rows[i][1]==group for i in originals)
    count = sum(p['category']==group for p in plants[125:])
    assert count>0
    text += f'| {group} | {count} | {have} | {total} | {total-have} |\n'
text += '| **Total** | **100** | **220** | **302** | **82** |\n'
for group in groups+['Ferns']:
    text += f'\n## {group}\n\n| Journal name | Original name | ProcThreeTree recipe | Added in this pass |\n| --- | --- | --- | --- |\n'
    for p in plants:
        k=p['id']
        g=growth[k if k<125 else cultivars[k-125][1]]
        if p['category']!=group:
            continue
        assert k>=125 or p['key']==g['id']
        original = rows[p['godot_id']][0] if p['godot_id']>=0 else 'Extra'
        recipe = g['stages'][2]['recipe']['species']
        added = 'Yes' if p['id']>=125 else ''
        shot = f'Collection{k:02d}' if 25<=k<45 else f'HomeBed{k:03d}'
        if k>=125:
            text+=f"| [{p['name']}](../Previews/Terraces/{k}.jpg) | {original} | {recipe} via {g['id']} (variant) | Yes |\n"
            continue
        text += f"| [{p['name']}](../Previews/Collection/{shot}.jpg) | {original} | {recipe} | {added} |\n"
    missing=[r[0] for i,r in enumerate(rows) if i not in originals and r[1]==group]
    if missing:
        text += '\n**Still to come**\n\n'+', '.join(missing)+'.\n'
target=root/'Docs/HomePlants.md'
if '--check' in sys.argv:
    assert target.read_text()==text, 'Run Tools/home_index.py'
else:
    target.write_text(text)
print('225 varieties matched to 220 of 302 original records. 100 new across eight categories.')
