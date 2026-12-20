import {PNG} from "pngjs"
import {createCanvas,ImageData,Canvas} from '@napi-rs/canvas/index.js'
globalThis.ImageData=ImageData
globalThis.HTMLCanvasElement=Canvas
// Three treats any .data property as a raw pixel array. Hide the native data() method.
function canvas(){return Object.defineProperty(createCanvas(1,1),'data',{value:undefined})}
globalThis.document={createElement:canvas,createElementNS:canvas}
globalThis.FileReader=class {readAsArrayBuffer(blob){blob.arrayBuffer().then(b=>{this.result=b;this.onloadend()})}}

import {writeFileSync, mkdirSync} from 'node:fs'
const {createTree,createMeshLOD} = await import('./upstream/src/index.js')
const {glb} = await import('./upstream/editor/export.js')
const output = new URL('../../desktop/trees/',import.meta.url)
mkdirSync(output,{recursive:true})
async function verify(data) {
  const length=new DataView(data).getUint32(12,true)
  const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,length)))
  for (const material of doc.materials) {
    const tex=material.pbrMetallicRoughness.baseColorTexture.index
    const image=doc.images[doc.textures[tex].source]
    const view=doc.bufferViews[image.bufferView]
    const png=Buffer.from(data,28+length+(view.byteOffset||0),view.byteLength)
    const {data:rgba}=PNG.sync.read(png.subarray(0,png.lastIndexOf("IEND")+8))
    let covered=0
    for(let i=0;i<rgba.length;i+=4) if(rgba[i+3]>128 && rgba[i+1]>0) covered++
    if(!covered) throw Error('Empty texture '+material.name)
  }
}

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
    await verify(data)
    const file=key+variant+'.glb'
    writeFileSync(new URL(file,output),new Uint8Array(data))
    console.log(file,seed,model.stats.triangles,data.byteLength)
    model.dispose()
    tree.dispose()
  }
}
