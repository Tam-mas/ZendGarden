import {createCanvas,ImageData,Canvas} from '@napi-rs/canvas/index.js'
globalThis.ImageData=ImageData
globalThis.HTMLCanvasElement=Canvas
globalThis.document={createElement:()=>createCanvas(1,1),createElementNS:()=>createCanvas(1,1)}
globalThis.FileReader=class {readAsArrayBuffer(blob){blob.arrayBuffer().then(b=>{this.result=b;this.onloadend()})}}

import {writeFileSync, mkdirSync} from 'node:fs'
const {createTree,createMeshLOD} = await import('./upstream/src/index.js')
const {glb} = await import('./upstream/editor/export.js')
const output = new URL('../../desktop/trees/',import.meta.url)
mkdirSync(output,{recursive:true})
const recipes = [
  ['birch','Silver Birch',7], ['maple','Japanese Maple',5],
  ['olive','Mediterranean Olive',4.5], ['willow','Weeping Willow',6],
  ['magnolia','Southern Magnolia',5], ['spruce','Blue Spruce',9],
  ['pine','Scots Pine',8], ['oak','English Oak',7]
]
for (const [i,[key,species,height]] of recipes.entries()) {
  for (let variant=0;variant<2;variant++) {
    const seed=7251+i*31+variant
    const tree=createTree({species,height,seed,resolution:256})
    if(tree.recipe.species !== species) throw Error('Unexpected species '+tree.recipe.species)
    const model=createMeshLOD(tree,i<5 ? .064 : .028)
    const data=await glb(model)
    const file=key+variant+'.glb'
    writeFileSync(new URL(file,output),new Uint8Array(data))
    console.log(file,seed,model.stats.triangles,data.byteLength)
    model.dispose()
    tree.dispose()
  }
}
