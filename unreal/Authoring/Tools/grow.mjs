// Run with the pinned TreeGen Studio checkout as the first argument.
// The skeleton lets us separate each major bough with all of its child shoots.
import {writeFileSync, mkdirSync} from 'node:fs'
import {resolve} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const {grow,rules,generateMaps} = await import(pathToFileURL(resolve(process.argv[2],'src/index.js')))
const dir=fileURLToPath(new URL('../Work/',import.meta.url))
mkdirSync(dir,{recursive:true})
const speciesList={Maple:'Japanese Maple',Cherry:'Cherry Bloom',Willow:'Weeping Willow',
 Daisy:'Oxeye Daisy',Cosmos:'Garden Cosmos',Grass:'Japanese Forest Grass',Fern:'Japanese Painted Fern',Lavender:'English Lavender'}
for(const [id,species] of Object.entries(speciesList)){
 const tree=['Cherry','Maple','Willow'].includes(id)
 const p=rules({species,detail:tree?'balanced':'closeup',resolution:tree?1024:512})
 assert.equal(p.species,species)
 const {wood,foliage,leaves}=grow(p)
 const roots=[], perches=[], out=[]
 function save(g,part,groups){
  const {position,normal,uv,color}=g.attributes
  const name=id+part
  const buf=[position.array,normal.array,uv.array,color.array,new Uint32Array(g.index.array),groups]
  assert.equal(color.itemSize,3)
  writeFileSync(dir+name+'.bin',Buffer.concat(buf.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength))))
  const {albedo,normal:map}=generateMaps(p,part==='Bark'?'bark':'leaf')
  for(const [suffix,t] of [['Color',albedo],['Normal',map]]){
   const {width,height,data}=t.image
   assert.equal(data.length,4*width*height)
   writeFileSync(dir+name+suffix+'.rgba',data)
  }
  out.push({name,n:position.count,count:g.index.count,width:albedo.image.width,height:albedo.image.height})
 }
 const blades=new Uint16Array(foliage.attributes.position.count)
 if(tree){
  const {lodGrids:grid,rigLinks:links,attributes:{position:pos}}=wood
  const branches=new Uint16Array(pos.count)
  let v=0
  for(let i=0;i<grid.length;i+=3){
   const parent=links[i], rows=grid[i], sides=grid[i+1], end=v+(rows+1)*(sides+1)
   let group=0
   if(parent===0 && i>0 && grid[i+2]===1){
    group=perches.length+1
    const ring=(k)=>[0,1,2].map(axis=>{
     let sum=0
     for(let j=0;j<sides;j++)sum+=pos.array[3*(v+k*(sides+1)+j)+axis]
     return sum/sides
    })
    perches.push({group,base:ring(0),tip:ring(Math.round((rows-links[i+2])*.69))})
   } else if(parent>0)group=roots[parent]
   roots.push(group);branches.fill(group,v,end);v=end
  }
  assert.equal(v,pos.count)
  const stride=blades.length/leaves
  assert.ok(Number.isInteger(stride)&&leaves*2===foliage.rigLinks.length)
  for(let j=0;j<leaves;j++)blades.fill(roots[foliage.rigLinks[j*2]],j*stride,(j+1)*stride)
  save(wood,'Bark',branches)
 }
 save(foliage,'Leaf',blades)
 console.log(id,perches.length,'boughs',foliage.index.count/3,'foliage triangles')
 writeFileSync(dir+id+'.json',JSON.stringify({recipe:p,out,perches}))
}
