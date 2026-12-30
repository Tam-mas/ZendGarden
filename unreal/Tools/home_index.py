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
assert originals==set(range(302)) and len(rows)==302 and len(plants)==307
assert len({p['godot_id'] for p in plants[45:]})==262
text = """# Home garden plant register

The journal has 307 playable varieties with three stages each. All 302 original plants have their Godot care profiles. Both sunflowers use the same care profile. Four extra low ferns have their own portraits and care defaults.

Beds 226–307 have separate meshes for each stage. Broadleaf trees take their bough directions from ProcThreeTree trees. The other new plants use specialised surface generators. Beds 126–225 use related ProcThreeTree forms with new proportions and pigments. They are approximations, especially for closely related orchids, orchard fruit and fungi. The table counts distinct original catalogue IDs. Each entry lists its construction method or the ProcThreeTree model used as a starting point. Pink oyster uses a recoloured, reshaped oyster cluster. Saffron milkcap uses a modified chanterelle cluster as an approximation. The first thirteen planted tree species use individual proportions. Their mature crowns reach 4.2 to 11 metres high. See the [orchard and pond review](../Previews/Grove/index.html).

| Category | New | Represented | Original | Remaining |
| --- | ---: | ---: | ---: | ---: |
"""
for group in groups:
    total = sum(r[1]==group for r in rows)
    have = sum(rows[i][1]==group for i in originals)
    count = sum(p['category']==group for p in plants[225:])
    assert count>0
    text += f'| {group} | {count} | {have} | {total} | {total-have} |\n'
text += '| **Total** | **82** | **302** | **302** | **0** |\n'
grove=json.loads((root/"Content/Garden/arboretum.json").read_text())
for group in groups+['Ferns']:
    text += f'\n## {group}\n\n| Journal name | Original name | Model source | Added in this pass |\n| --- | --- | --- | --- |\n'
    for p in plants:
        k=p['id']
        if k>=225:
            if p['category']==group:
                r=grove[k-225]
                origin=r['habit']+(' via '+r['source'] if r['source'] else ' surfaces')
                text+=f"| [{p['name']}](../Previews/Arboretum/{k}.jpg) | {p['name']} | {origin} | Yes |\n"
            continue
        g=growth[k if k<125 else cultivars[k-125][1]]
        if p['category']!=group:
            continue
        assert k>=125 or p['key']==g['id']
        original = rows[p['godot_id']][0] if p['godot_id']>=0 else 'Extra'
        recipe = g['stages'][2]['recipe']['species']
        added = 'Yes' if p['id']>=125 else ''
        shot = f'Collection{k:02d}' if 25<=k<45 else f'HomeBed{k:03d}'
        if k>=125:
            text+=f"| [{p['name']}](../Previews/Arboretum/{k}.jpg) | {original} | {recipe} via {g['id']} (variant) |  |\n"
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
print('307 varieties matched to 302 of 302 original records. 82 new across eight categories.')
