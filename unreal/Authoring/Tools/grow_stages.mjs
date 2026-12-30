// Generate nursery growth forms with the pinned ProcThreeTree checkout.
// Run AFTER garden.py / wildlife.py. Adult geometry and the established layout are preserved.
import {readFileSync,writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {deflateSync} from 'node:zlib'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'
import {smoothBuds} from './smooth_buds.mjs'
const revision='514ea2f9926d839d377fef7f5620336e8c9c1f63'
assert.equal(execFileSync('git',['-C',resolve(process.argv[2]),'rev-parse','HEAD'],{encoding:'utf8'}).trim(),revision,'Use the pinned ProcThreeTree revision')
const {grow,rules,generateMaps,plantKind}=await import(pathToFileURL(resolve(process.argv[2],'src/index.js')))
const root=fileURLToPath(new URL('../../',import.meta.url))
const layout=JSON.parse(readFileSync(root+'Content/Garden/layout.json'))
const species=Object.fromEntries(JSON.parse(readFileSync(root+'Content/Garden/plants.json')))
function png(image){
 const crc=data=>{let c=0xffffffff;for(const b of data){c^=b;for(let k=0;k<8;k++)c=(c>>>1)^((c&1)?0xedb88320:0)}return (c^0xffffffff)>>>0}
 const chunk=(kind,data)=>{const type=Buffer.from(kind),size=Buffer.alloc(4),sum=Buffer.alloc(4);size.writeUInt32BE(data.length);sum.writeUInt32BE(crc(Buffer.concat([type,data])));return Buffer.concat([size,type,data,sum])}
 const {width,height,data}=image,header=Buffer.alloc(13),scan=Buffer.alloc(height*(width*4+1))
 header.writeUInt32BE(width,0);header.writeUInt32BE(height,4);header[8]=8;header[9]=6
 for(let y=0;y<height;y++)Buffer.from(data.buffer,data.byteOffset+y*width*4,width*4).copy(scan,y*(width*4+1)+1)
 return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',header),chunk('IDAT',deflateSync(scan)),chunk('IEND',Buffer.alloc(0))])
}
const additions=new Map(JSON.parse(readFileSync(root+'Content/Garden/home_species.json')).map(([gid,id,source,options])=>[id,{gid,source,options}]))
const refine=process.argv.includes('--refine-cards')
// At garden scale the bole, root flare and lateral shoots must grow with
// the tree. The source radius is an absolute measurement in metres.
const treesOnly=process.argv.includes('--trees-only')
// height, basal radius, lateral reach, first branch fraction, curvature, leaf size
const grove={
 Sakura:[6.2,.133,.365,.32,.29,.157],
 SilverBirch:[10.2,.148,.236,.32,.15,.098],
 Acer:[5.15,.105,.406,.29,.40,.202],
 Olive:[5.35,.151,.418,.33,.41,.18],
 WeepingWillow:[8.1,.189,.326,.42,.26,.159],
 Magnolia:[7.55,.16,.29,.285,.19,.189],
 Lemon:[4.4,.086,.415,.31,.32,.177],
 Apple:[4.95,.116,.42,.345,.34,.184],
 Ginkgo:[9.4,.16,.245,.30,.16,.15],
 Pear:[6.1,.116,.338,.31,.24,.166],
 LillyPilly:[6.65,.122,.288,.275,.18,.168],
 RiverGum:[10.6,.213,.275,.405,.32,.177],
 SnowGum:[6.85,.157,.349,.35,.44,.183]
}
const cache=treesOnly||refine||process.argv.includes('--home-only')?JSON.parse(readFileSync(root+'Content/Garden/growth.json')).plants:[]
const prior=cache.slice(0,45)
const stemKinds=new Set(prior.filter(p=>p.stages[2].stem_key).map(p=>p.id));
const catalogue={generator:'ProcThreeTree',revision,thresholds:[.5,.85],plants:[...prior]}
for(const [id,name] of Object.entries(species)){
 const extra=additions.get(id)
 if(prior.length && !extra)continue
 const source=extra?.source??name, kind=plantKind[source]
 const old=cache.find(p=>p.id===id)
 if((treesOnly&&!grove[id])||(refine&&old?.stages.every(s=>s.triangles>6))){
  if(old.stages[2].stem_key)stemKinds.add(id)
  catalogue.plants.push(old)
  continue
 }
 // Balanced non-woody species can be just three crossed planes.
 const organs=['grass','crop','flower'].includes(kind)
 const base=rules({species:source,detail:extra&&!organs?'balanced':'closeup',resolution:extra&&!organs?256:512})
 assert.equal(base.species,source,'Unknown species must not fall back to a tree')
 // Orchard stock and clipped hedging retain species-specific branching at garden scale.
 const woody=kind==='tree'||kind==='shrub'
 const tree=kind==='tree'&&Boolean(extra)
 if(tree)assert.ok(grove[id],id+' needs orchard dimensions')
 const [height,radius,spread,start,bend,leafSize]=grove[id]??[]
 const form=tree?{height,radius,spread,start,bend,leafSize,flare:.235,twist:Math.min(.55,base.twist),
  branches:Math.max(19,base.branches),forks:Math.min(base.forks,8),curveRes:1,ringRes:1,
  detail:'closeup',resolution:512,irregularity:.38}:
  kind==='shrub'?{height:Math.min(base.height,1.8),branches:Math.min(base.branches,22),forks:6,curveRes:.4,ringRes:.45}:
   kind==='cactus'?{height:Math.min(base.height,2.2)}:{}
 const adult=extra?rules({...base,...form,...extra.options}):base
 const existing=['Daisy','Cosmos','Grass','Fern','Lavender'].includes(id)
 const stages=[]
 for(const [index,stage] of ['Young','Developing','Mature'].entries()){
  const variant=index===2?(kind==='crop'?'ripe':'natural'):
   adult.asset==='nature'||kind==='shrub'?'compact':kind==='fern'?(index===0?'unfurling':'natural'):
   kind==='grass'?(index===0?'short':'natural'):kind==='crop'?'young':'buds'
  const recipe=rules({...adult,density:[.36,.72,1][index],variant,
   ...(adult.asset==='nature' && index<2?{spread:index===0?.68:.86}:{}),
   ...(tree?{radius:radius*[.54,.79,1][index],spread:spread*[.63,.83,1][index],
    branches:Math.round(adult.branches*[.57,.82,1][index]),
    flare:[.095,.17,.235][index],density:[.65,1.08,1.46][index]}:{}),
   ...(id==='Lavender' && index<2?{tips:'#8d9d68'}:{})})
  const {foliage:g,wood:stem}=grow(recipe)
  assert.ok(g.index.count>18,'Planar placeholder: '+name)
  const refinedBuds=index<2 && ['Daisy','Cosmos'].includes(id)?smoothBuds(g):0
  if(index<2 && ['Daisy','Cosmos'].includes(id))assert.ok(refinedBuds>0,'Expected closed buds to refine')
  let stemKey=null;
  if(woody&&adult.asset!=='nature'&&stem?.index?.count){
   stemKinds.add(id);stemKey=id+(index===2?'':stage)+'Stem';
   const {position:p,normal:n,uv,color:c}=stem.attributes,verts=new Float32Array(p.count*11);
   for(let i=0;i<p.count;i++)verts.set([p.getX(i),-p.getZ(i),p.getY(i),n.getX(i),-n.getZ(i),n.getY(i),uv.getX(i),uv.getY(i),c.getX(i),c.getY(i),c.getZ(i)],i*11);
   const indices=new Uint32Array(stem.index.array),h=Buffer.alloc(8);h.writeUInt32LE(p.count);h.writeUInt32LE(indices.length,4);const raw=Buffer.concat([h,Buffer.from(verts.buffer),Buffer.from(indices.buffer)]),sz=Buffer.alloc(4);sz.writeUInt32LE(raw.length);
   writeFileSync(root+'Authoring/SourceArt/'+stemKey+'.zmesh',Buffer.concat([sz,deflateSync(raw)]));
   if(index===2){const maps=generateMaps(recipe,'bark');for(const [suffix,map] of [['Color',maps.albedo],['Normal',maps.normal]])writeFileSync(root+'Authoring/SourceArt/'+id+'Stem'+suffix+'.png',png(map.image));}
   layout.surfaces[stemKey]=id+'Stem';
  }
  const {position:p,normal:n,uv,color:c}=g.attributes
  // The lavender recipe has no juvenile variant: retain its low leafy crown before bolting.
  if(id==='Lavender' && index===0){
   const parents=Int32Array.from({length:p.count},(_,i)=>i)
   const find=i=>{while(parents[i]!==i){parents[i]=parents[parents[i]];i=parents[i]}return i}
   for(let j=0;j<g.index.count;j+=3)
    for(let k=1;k<3;k++)parents[find(g.index.array[j+k])]=find(g.index.array[j])
   const height=new Map()
   for(const i of new Set(g.index.array)){const group=find(i);height.set(group,Math.max(height.get(group)??-Infinity,p.getY(i)))}
   const faces=[]
   // Keep whole leaf organs, so the crown never has sliced-off blade tips.
   for(let j=0;j<g.index.count;j+=3)
    if(height.get(find(g.index.array[j]))<=recipe.height*.4)faces.push(...g.index.array.slice(j,j+3))
   assert.ok(faces.length>0);g.setIndex(faces)
  }
  const order=[...new Set(g.index.array)].sort((a,b)=>a-b)
  const remap=new Map(order.map((value,index)=>[value,index]))
  const key=id+(index===2?'':stage)+'Leaf'
  const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity]
  // Same right/forward/up conversion, normal and colour convention as garden.py.
  const vertices=new Float32Array(order.length*11)
  for(let j=0;j<order.length;j++){
   const i=order[j]
   const at=[p.getX(i),-p.getZ(i),p.getY(i)]
   for(let axis=0;axis<3;axis++){lo[axis]=Math.min(lo[axis],at[axis]);hi[axis]=Math.max(hi[axis],at[axis])}
   vertices.set([...at,n.getX(i),-n.getZ(i),n.getY(i),uv.getX(i),uv.getY(i),
    ...[c.getX(i),c.getY(i),c.getZ(i)].map(v=>Math.max(0,Math.min(1,v*1.25)))],j*11)
  }
  assert.ok(vertices.every(Number.isFinite))
  if(index<2 || !existing){
   const triangles=new Uint32Array(Array.from(g.index.array,i=>remap.get(i))),header=Buffer.alloc(8)
   header.writeUInt32LE(order.length,0);header.writeUInt32LE(triangles.length,4)
   const raw=Buffer.concat([header,Buffer.from(vertices.buffer),Buffer.from(triangles.buffer)])
   const size=Buffer.alloc(4);size.writeUInt32LE(raw.length)
   writeFileSync(root+'Authoring/SourceArt/'+key+'.zmesh',Buffer.concat([size,deflateSync(raw,{level:6})]))
   const maps=generateMaps(recipe,'leaf')
   for(const [suffix,map] of [['Color',maps.albedo],['Normal',maps.normal]])
    writeFileSync(root+'Authoring/SourceArt/'+key+suffix+'.png',png(map.image))
   layout.surfaces[key]=key
  }
  stages.push({stage,key,stem_key:stemKey,recipe,refinedBuds,...(id==='Lavender'&&index===0?{crownHeightFraction:.4}:{}),triangles:g.index.count/3,bounds:{min:lo,max:hi}})
  console.log(key,order.length,'vertices',g.index.count/3,'triangles')
 }
 catalogue.plants.push({id,name,stages})
}
const header='// Generated from Content/Garden/plants.json. Append IDs; never reorder.\n#pragma once\nnamespace Zend {\ninline constexpr int PlantCount='+Object.keys(species).length+';\ninline constexpr const char* PlantKeys[]={'+Object.keys(species).map(k=>JSON.stringify(k)).join(',')+'};\ninline constexpr const char* PlantNames[]={'+Object.values(species).map(k=>JSON.stringify(k)).join(',')+'};\ninline constexpr bool PlantHasStem[]={'+Object.keys(species).map(k=>stemKinds.has(k)?'true':'false').join(',')+'};\n}\n'
writeFileSync(root+'Source/ZendGarden/PlantCatalogue.h',header)
writeFileSync(root+'Content/Garden/layout.json',JSON.stringify(layout))
writeFileSync(root+'Content/Garden/growth.json',JSON.stringify(catalogue,null,2)+'\n')
