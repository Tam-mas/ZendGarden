// Distant trees and ground maps from the same pinned ProcThreeTree source as the plants.
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {deflateSync} from 'node:zlib';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
const revision='514ea2f9926d839d377fef7f5620336e8c9c1f63';
assert.equal(execFileSync('git',['-C',resolve(process.argv[2]),'rev-parse','HEAD'],{encoding:'utf8'}).trim(),revision);
const {grow,rules,generateMaps,generateGroundMaps}=await import(pathToFileURL(resolve(process.argv[2],'src/index.js')));
const root=fileURLToPath(new URL('../../',import.meta.url)),out=root+'Authoring/SourceArt/';
function png({width,height,data}){
 const crc=data=>{let c=0xffffffff;for(const b of data){c^=b;for(let k=0;k<8;k++)c=(c>>>1)^((c&1)?0xedb88320:0)}return(c^0xffffffff)>>>0};
 const chunk=(name,data)=>{const type=Buffer.from(name),n=Buffer.alloc(4),c=Buffer.alloc(4);n.writeUInt32BE(data.length);c.writeUInt32BE(crc(Buffer.concat([type,data])));return Buffer.concat([n,type,data,c])};
 const h=Buffer.alloc(13),scan=Buffer.alloc(height*(width*4+1));h.writeUInt32BE(width);h.writeUInt32BE(height,4);h[8]=8;h[9]=6;
 for(let y=0;y<height;y++)Buffer.from(data.buffer,data.byteOffset+y*width*4,width*4).copy(scan,y*(width*4+1)+1);
 return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',h),chunk('IDAT',deflateSync(scan)),chunk('IEND',Buffer.alloc(0))]);
}
const metadata={generator:'ProcThreeTree',revision,trees:[],ground:[]};
for(const [index,species] of ['Scots Pine','Norway Spruce','Silver Birch'].entries()){
 const recipe=rules({species,seed:820+index,detail:'balanced',height:[8,10,9][index],branches:[22,32,20][index],forks:7,density:1.5,leafSize:[.34,.29,.16][index],curveRes:.35,ringRes:.35,resolution:512});assert.equal(recipe.species,species);
 const grown=grow(recipe),parts=[];
 for(const [part,g] of [['Bark',grown.wood],['Leaf',grown.foliage]]){
  const key='Distant'+index+part,{position:p,normal:n,uv,color:c}=g.attributes,v=new Float32Array(p.count*11);
  for(let i=0;i<p.count;i++)v.set([p.getX(i),-p.getZ(i),p.getY(i),n.getX(i),-n.getZ(i),n.getY(i),uv.getX(i),uv.getY(i),c.getX(i),c.getY(i),c.getZ(i)],i*11);
  const ix=new Uint32Array(g.index.array),h=Buffer.alloc(8);h.writeUInt32LE(p.count);h.writeUInt32LE(ix.length,4);const raw=Buffer.concat([h,Buffer.from(v.buffer),Buffer.from(ix.buffer)]),size=Buffer.alloc(4);size.writeUInt32LE(raw.length);writeFileSync(out+key+'.zmesh',Buffer.concat([size,deflateSync(raw)]));
  const maps=generateMaps(recipe,part==='Bark'?'bark':'leaf');for(const [s,t] of [['Color',maps.albedo],['Normal',maps.normal]])writeFileSync(out+key+s+'.png',png(t.image));
  parts.push({key,triangles:ix.length/3});console.log(key,ix.length/3,'triangles');
 }
 metadata.trees.push({species,recipe,parts});
}
for(const [key,p] of Object.entries({Ground:{preset:'woodland',soil:'litter',density:88,size:3,patchiness:.48,seed:820,green:'#637344'},Forest:{preset:'woodland',soil:'litter',density:95,size:3,patchiness:.6,seed:821,green:'#456437'},Soil:{preset:'dirt',soil:'loam',density:0,size:2,seed:822},Gravel:{preset:'alpine',soil:'gravel',density:7,size:2,seed:823}})){
 const maps=generateGroundMaps(p,1024);
 for(const [s,t] of [['Color',maps.albedo],['Normal',maps.normal],['ORM',maps.orm]]){assert.ok(t?.image);writeFileSync(out+key+s+'.png',png(t.image))}
 metadata.ground.push({key,recipe:p});console.log(key,'ground maps');
}
writeFileSync(root+'Content/Garden/scenery_botany.json',JSON.stringify(metadata,null,2)+'\n');
