// Regenerate a second fork network from the same ProcThreeTree stage recipes.
// Branch count, light gaps and apical dominance differ by species. Both forms
// keep the authored root, bark atlas and available mature planting envelope.
import {readFileSync,writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {deflateSync} from 'node:zlib'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'

const checkout=resolve(process.argv[2])
const root=fileURLToPath(new URL('../../',import.meta.url))
const data=root+'Content/Garden/'
const growth=JSON.parse(readFileSync(data+'growth.json'))
const layout=JSON.parse(readFileSync(data+'layout.json'))
assert.equal(execFileSync('git',['-C',checkout,'rev-parse','HEAD'],{encoding:'utf8'}).trim(),growth.revision)
const {grow,rules}=await import(pathToFileURL(checkout+'/src/index.js'))
const habits={
  // Seed, spread, crown start, twist, primary branch multiplier, density
  SilverBirch:[3171,.239,.38,.32,.89,.79],
  Sakura:[711,.389,.28,.61,.93,.72],
  Magnolia:[2841,.306,.246,.38,.88,.84],
  Acer:[1709,.444,.26,.64,.9,.78],
  Boxwood:[713,.57,.076,.52,.82,.84],
  Gardenia:[829,.64,.125,.6,1.13,.77]
}
function exportPart(key,mesh,part){
  const {position:p,normal:n,color:c,uv}=mesh.attributes
  const raw=Buffer.alloc(8+p.count*44+mesh.index.count*4)
  raw.writeUInt32LE(p.count);raw.writeUInt32LE(mesh.index.count,4)
  const gain=part==='Leaf'?1.25:1
  for(let i=0;i<p.count;i++){
    const v=[p.getX(i),-p.getZ(i),p.getY(i),n.getX(i),-n.getZ(i),n.getY(i),
      uv.getX(i),uv.getY(i),...[c.getX(i),c.getY(i),c.getZ(i)].map(q=>Math.min(1,Math.max(0,q*gain)))]
    assert.ok(v.every(Number.isFinite))
    v.forEach((x,j)=>raw.writeFloatLE(x,8+i*44+j*4))
  }
  mesh.index.array.forEach((x,i)=>raw.writeUInt32LE(x,8+p.count*44+i*4))
  const h=Buffer.alloc(4);h.writeUInt32LE(raw.length)
  writeFileSync(root+'Authoring/SourceArt/'+key+'.zmesh',Buffer.concat([h,deflateSync(raw)]))
}
const crowns={}
for(const plant of growth.plants){
  if(!habits[plant.id])continue
  const [seed,spread,start,twist,branches,density]=habits[plant.id]
  const steps=crowns[plant.id]=[]
  for(const stage of plant.stages){
    const r=stage.recipe
    const recipe=rules({...r,seed,spread:r.spread*spread/plant.stages[2].recipe.spread,
      start,twist,irregularity:.59,branches:Math.round(r.branches*branches),
      density:r.density*density,leafSize:r.leafSize*1.055})
    const {wood,foliage}=grow(recipe)
    const key=stage.key.replace(/Leaf$/,'Crown')
    for(const [part,g] of [['Leaf',foliage],['Stem',wood]]){
      exportPart(key+part,g,part)
      layout.surfaces[key+part]=layout.surfaces[part==='Leaf'?stage.key:stage.stem_key]
    }
    steps.push({key,seed,leaves:foliage.index.count/3,wood:wood.index.count/3})
    console.log(key,foliage.index.count/3,wood.index.count/3)
  }
}
writeFileSync(data+'crowns.json',JSON.stringify(crowns,null,2)+'\n')
writeFileSync(data+'layout.json',JSON.stringify(layout))
