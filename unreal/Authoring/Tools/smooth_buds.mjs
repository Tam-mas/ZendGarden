// Refine the generator's coarse closed-bud ellipsoids for close inspection.
// Match topology AND polar geometry; leave stems, leaves and open petals untouched.
export function smoothBuds(g){
 const {position:p,normal:n,uv,color}=g.attributes
 const parent=Int32Array.from({length:p.count},(_,i)=>i)
 const root=i=>{while(parent[i]!==i){parent[i]=parent[parent[i]];i=parent[i]}return i}
 const indices=Array.from(g.index.array)
 for(let k=0;k<indices.length;k+=3)for(let j=1;j<3;j++)parent[root(indices[k+j])]=root(indices[k])
 const groups=new Map()
 for(const i of new Set(indices)){const r=root(i);if(!groups.has(r))groups.set(r,[]);groups.get(r).push(i)}
 const positions=Array.from(p.array),normals=Array.from(n.array),uvs=Array.from(uv.array),colours=Array.from(color.array)
 const added=[],replaced=new Set()
 const at=i=>[p.getX(i),p.getY(i),p.getZ(i)]
 const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,t)=>a.map(v=>v*t)
 const dot=(a,b)=>a.reduce((sum,v,i)=>sum+v*b[i],0),length=a=>Math.hypot(...a),unit=a=>mul(a,1/length(a))
 const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
 let count=0
 for(const [group,vertices] of groups){
  if(vertices.length!==40)continue
  vertices.sort((a,b)=>a-b)
  if(vertices.some((v,i)=>v!==vertices[0]+i))continue
  const ring=row=>mul(vertices.slice(row*8,row*8+7).reduce((sum,i)=>add(sum,at(i)),[0,0,0]),1/7)
  const bottom=ring(0),top=ring(4),centre=mul(add(bottom,top),.5),axis=unit(sub(top,bottom))
  const radius=length(sub(at(vertices[16]),ring(2)))
  const extent=length(sub(top,bottom))*.5
  if(radius<1e-6 || extent<1e-6 || length(sub(ring(2),centre))>radius*.02)continue
  if([0,4].some(row=>length(sub(at(vertices[row*8]),ring(row)))>radius*.03))continue
  // Preserve the original poles and principal radius, while using rounder silhouettes.
  const x=unit(sub(at(vertices[16]),centre)),y=unit(cross(axis,x))
  if(dot(y,sub(at(vertices[17]),centre))<0)for(let j=0;j<3;j++)y[j]*=-1
  const half=extent/Math.sin(Math.PI*((4+.016)/(4+.032)-.5))
  const sides=20,rows=12,offset=positions.length/3
  for(let row=0;row<=rows;row++){
   const t=row/rows,a=Math.PI*((4*t+.016)/(4+.032)-.5),s=Math.sin(a),c=Math.cos(a)
   const lower=Math.min(3,Math.floor(t*4)),blend=t*4-lower
   for(let side=0;side<=sides;side++){
    const u=side/sides,q=2*Math.PI*u,radial=add(mul(x,Math.cos(q)),mul(y,Math.sin(q)))
    positions.push(...add(add(centre,mul(axis,s*half)),mul(radial,c*radius)))
    normals.push(...unit(add(mul(axis,s/half),mul(radial,c/radius))))
    uvs.push(uv.getX(vertices[0])+(uv.getX(vertices[7])-uv.getX(vertices[0]))*u,
      uv.getY(vertices[0])+(uv.getY(vertices[32])-uv.getY(vertices[0]))*t)
    for(let j=0;j<3;j++)colours.push(color.array[vertices[lower*8]*3+j]*(1-blend)+color.array[vertices[(lower+1)*8]*3+j]*blend)
    if(row && side){const d=offset+row*(sides+1)+side,a=d-(sides+1)-1,b=a+1,c=d-1;added.push(a,b,d,a,d,c)}
   }
  }
  replaced.add(group);count++
 }
 if(count){
  const keep=[]
  for(let k=0;k<indices.length;k+=3)if(!replaced.has(root(indices[k])))keep.push(...indices.slice(k,k+3))
  g.setIndex(keep.concat(added))
  for(const [key,data,size] of [['position',positions,3],['normal',normals,3],['uv',uvs,2],['color',colours,3]])
   g.setAttribute(key,new g.attributes[key].constructor(new Float32Array(data),size))
 }
 return count
}
