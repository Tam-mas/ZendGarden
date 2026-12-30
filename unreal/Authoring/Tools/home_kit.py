"""Convert Zend Garden's original static GLBs into single-batch Unreal furnishings."""
from pathlib import Path
import hashlib,io,json,math,struct,sys,zlib
from PIL import Image
import numpy as np
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[2]
assets=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'assets'
art=root/'Authoring/SourceArt'
shop=['hive','bird_feeder','rain_barrel','compost_bays','insect_hotel','mulch_bin','trellis_screen','worm_farm','fountain','pond']
tools=['can','trowel','shears','hoe','rake','torch']
out={'surfaces':{},'items':[]}
atlas=[Image.new('RGB',(2048,2048),c) for c in ['white',(128,128,255)]]
tiles={}
def tile_colour(index):
    # UE StaticMeshBuilder packs linear vertex attributes using ToFColor(true).
    # The shader uses normalized bytes as discrete coordinates, so undo sRGB here.
    t=np.array([index%8/7,index//8/7,1.])
    return np.where(t<=.04045,t/12.92,((t+.055)/1.055)**2.4)
def convert(path,key):
    b=(assets/path).read_bytes()
    expected=(root.parent/'assets'/path).read_bytes()
    assert b[:4]==b'glTF' and (b==expected or hashlib.sha256(b).hexdigest().encode() in expected),path
    size=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+size])
    def view(i):
        v=doc['bufferViews'][i];start=28+size+v.get('byteOffset',0)
        assert 'byteStride' not in v
        return b[start:start+v['byteLength']]
    def array(i):
        a=doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    def image(texture,normal=False):
        if texture:
            source=doc['textures'][texture['index']]['source']
            return Image.open(io.BytesIO(view(doc['images'][source]['bufferView']))).convert('RGB').resize((252,252),Image.Resampling.LANCZOS)
        return Image.new('RGB',(252,252),(128,128,255) if normal else (255,255,255))
    verts=[];indices=[]
    def read(i,origin,rot):
        n=doc['nodes'][i]
        assert 'scale' not in n and 'matrix' not in n
        pos=origin+rot.apply(n.get('translation',[0,0,0]))
        r=rot*Rotation.from_quat(n.get('rotation',[0,0,0,1]))
        for child in n.get('children',[]):read(child,pos,r)
        if 'mesh' not in n:return
        for p in doc['meshes'][n['mesh']]['primitives']:
            mat=doc['materials'][p['material']]
            pbr=mat.get('pbrMetallicRoughness',{})
            col=image(pbr.get('baseColorTexture'))
            factor=pbr.get('baseColorFactor',[1,1,1,1])
            col=Image.fromarray((np.array(col)*np.power(factor[:3],1/2.2)).astype('uint8'))
            norm=image(mat.get('normalTexture'),True)
            pair=col.tobytes()+norm.tobytes()
            if pair not in tiles:
                idx=len(tiles);assert idx<64
                tiles[pair]=idx
                for a,t in zip(atlas,[col,norm]):
                    a.paste(Image.fromarray(np.pad(np.asarray(t),((2,2),(2,2),(0,0)),mode='wrap')),((idx%8)*256,(idx//8)*256))
            idx=tiles[pair]
            a=p['attributes']
            xyz=pos+r.apply(array(a['POSITION']));normal=r.apply(array(a['NORMAL']))
            uv=array(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(xyz),2))
            faces=array(p['indices']).astype('uint32').reshape(-1,3)
            if key=='KitPond' and ('water' in mat['name'] or 'lily leaf' in mat['name']):
                # The double-sided Godot planes face down. Keep only the top face
                # of the water sheet, which has coincident underside triangles.
                if 'water' in mat['name']:
                    xyz=np.round(xyz,6)
                    tri=xyz[faces]
                    faces=faces[np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1]<-1e-9]
                faces=faces[:,::-1]
                normal=-normal
            indices.append(faces.ravel()+sum(map(len,verts)))
            # Right, forward, up. The importer exchanges the first two axes.
            verts.append(np.column_stack([xyz[:,0],-xyz[:,2],xyz[:,1],normal[:,0],-normal[:,2],normal[:,1],uv,np.tile(tile_colour(idx),(len(xyz),1))]))
    for i in doc['scenes'][doc.get('scene',0)]['nodes']:read(i,np.zeros(3),Rotation.identity())
    v=np.concatenate(verts).astype('<f4');ix=np.concatenate(indices).astype('<u4')
    low=v[:,:3].min(0);high=v[:,:3].max(0)
    v[:,:2]-=(low[:2]+high[:2])/2;v[:,2]-=low[2]
    raw=struct.pack('<II',len(v),len(ix))+v.tobytes()+ix.tobytes()
    (art/(key+'.zmesh')).write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw))
    out['surfaces'][key]='HomeKit'
    dims=[math.ceil(float(n)*100) for n in (high-low)[[1,0,2]]]
    out['items'].append(dict(mesh=key,asset=path,size_cm=dims))
    print(key,dims)
for group,items in [('shop',shop),('tools',tools)]:
    for name in items:convert(group+'/'+name+'.glb','Kit'+name.title().replace('_',''))
for tex,suffix in zip(atlas,['Color','Normal']):tex.save(art/('HomeKit'+suffix+'.png'))
(root/'Content/Garden/home_kit.json').write_text(json.dumps(out,indent=2)+'\n')
