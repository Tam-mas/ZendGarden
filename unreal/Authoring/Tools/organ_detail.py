"""Post-process ProcThreeTree exports in place after regenerating growth.json."""
import json
import struct
import zlib
from scipy.interpolate import CubicSpline
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation
from joinery import root,art,unit,np,rand

heads = {'Hydrangea':13,'Snowball':14,'Lilac':11,'Spirea':7}


def skins(v,ix):
    # ProcThreeTree packs skins, sepals, stalks and leaves in the same buffer.
    graph = coo_matrix((np.ones(ix.size),(ix.ravel(),np.roll(ix,1,1).ravel())),shape=(len(v),len(v)))
    _,lab = connected_components(graph,directed=False)
    lengths = np.bincount(lab)
    first = np.r_[0,lengths.cumsum()[:-1]]
    mask = np.isin(lengths,[150,551]) & (v[first,7]>.76)
    keep = ~mask[lab]
    mapping = np.cumsum(keep)-1
    verts = [v[keep]]
    faces = [mapping[ix[keep[ix[:,0]]]]]
    centres = []
    for count,rows,cols in [(150,10,15),(551,19,29)]:
        start = first[mask & (lengths==count)]
        if not len(start):
            continue
        raw = v[start[:,None]+np.arange(count)].reshape(-1,rows,cols,11).astype(float)
        assert np.allclose(raw[:,:,0,:3],raw[:,:,-1,:3])
        # Periodic cubic meridians, with a common tangent on the duplicated UV seam.
        raw[:,:,-1,8:] = raw[:,:,0,8:] = (raw[:,:,0,8:]+raw[:,:,-1,8:])*.5
        raw[:,:,-1,3:8] = raw[:,:,0,3:8]
        r,c = 19,29
        ring = CubicSpline(np.arange(cols),raw,axis=2,bc_type='periodic')
        smooth = CubicSpline(np.arange(rows),ring(np.linspace(0,cols-1,c)),axis=1)(np.linspace(0,rows-1,r))
        p = smooth[...,:3]
        angle = np.gradient(p,axis=2)
        angle[:,:,0] = angle[:,:,-1] = p[:,:,1]-p[:,:,-2]
        n = unit(np.cross(angle,np.gradient(p,axis=1)))
        # Smooth the pole even on apples with a recessed calyx.
        for row in (0,-1):
            n[:,row] = unit(raw[:,row,:,:][...,3:6].mean(1))[:,None]
        assert np.mean((n*smooth[...,3:6]).sum(-1))>.9
        smooth[...,3:6] = n
        smooth[...,6] = np.linspace(.764,.986,c)
        smooth[...,8:] = smooth[...,8:].clip(0,1)
        centres.extend(p.mean((1,2)))
        u = np.arange(len(start)*r*c).reshape(-1,r,c)[:,:-1,:-1].ravel()+sum(map(len,verts))
        faces.append((u[:,None]+[0,1,c+1,0,c+1,c]).reshape(-1,3))
        verts.append(smooth.reshape(-1,11))
    return np.concatenate(verts),np.concatenate(faces),np.array(centres)


def florets(key,v,ix):
    # First card in a head is the stalk. Deform around its tip, leaving shoot
    # attachment points untouched. Tilt individual sprays within each head.
    selected = v[:,7]>.5
    groups = v[selected].copy().reshape(-1,heads[key],9 if key=='Hydrangea' else 6,11)
    assert (groups[:,0,:,6]>.5).all() and (groups[:,1:,:,6].min(2)<.5).all()
    centres = []
    for head in groups:
        base = head[0,-3:,:3].mean(0)
        centres.append(base)
        axis = unit(base-head[0,:3,:3].mean(0))
        lean = Rotation.from_rotvec(rand(-.37,.37,3)).as_matrix()
        flatten = {'Spirea':.74,'Hydrangea':.59,'Snowball':.67,'Lilac':1.08}[key]
        tilt = np.eye(3)+(flatten-1)*np.outer(axis,axis)
        form = lean@tilt@np.diag(rand([.8,.84,.89],[1.24,1.15,1.08]))
        hue = rand([.83,.78,.84],[1.05,.97,1.07])
        for patch in head[1:]:
            p = patch[:,:3]
            centre = p.mean(0)
            scatter = np.ptp(p,0).max()*.11
            spin = Rotation.from_rotvec(rand(-.33,.33,3)).as_matrix()@lean
            p[:] = (p-centre)@spin.T*rand(.68,1.03)+base+form@(centre-base)*rand(.78,1.35)+rand(-scatter,scatter,3)
            patch[:,3:6] = patch[:,3:6]@spin.T
            patch[:,8:] = (patch[:,8:]*hue*rand(.66,1.1)).clip(0,1)
    v[selected] = groups.reshape(-1,11)
    return v,ix,np.array(centres)


def skin_tiles(key,stage):
    """Replace only the procedural peel tile. Keep the rest of each plant atlas."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    noise = np.random.default_rng({'Apple':61,'Pear':71,'Lemon':83}[key])
    for suffix in ('Color','Normal'):
        file = art/(stage['key']+suffix+'.png')
        atlas = np.array(Image.open(file))
        size = len(atlas)//4
        tile = atlas[-size:,-size:,:3]
        if suffix=='Color':
            grain = noise.normal(size=(size,size))
            freckles = noise.uniform(size=grain.shape)<.026
            value = 219+gaussian_filter(grain,4,mode='wrap')*109+grain*4
            value += freckles*(24 if key=='Apple' else -31)
            rgb = dict(Apple=[1,.54,.52],Pear=[.92,.98,.64],Lemon=[1,.96,.55])[key]
            tile[:] = np.clip(value[...,None]*rgb,0,255)
        else:
            peel = gaussian_filter(noise.normal(size=(size,size)),.58,mode='wrap')
            dy,dx = np.gradient(peel)
            strength = .187 if key=='Lemon' else .065
            normal = unit(np.stack([-dx*strength,-dy*strength,np.ones_like(dx)],-1))
            tile[:] = np.rint((normal+1)*127.5)
        Image.fromarray(atlas).save(file)



path = root/'Content/Garden/growth.json'
growth = json.loads(path.read_text())
for plant in growth['plants']:
    key = plant['id']
    if key not in heads and key not in ('Lemon','Apple','Pear'):
        continue
    for stage in plant['stages']:
        if key not in heads:
            skin_tiles(key,stage)
        if 'organDetail' in stage:
            continue
        file = art/(stage['key']+'.zmesh')
        data = zlib.decompress(file.read_bytes()[4:])
        n,_ = struct.unpack_from('<II',data)
        v = np.frombuffer(data,'<f4',11*n,8).reshape(-1,11).copy()
        ix = np.frombuffer(data,'<u4',offset=8+44*n).reshape(-1,3)
        v,ix,points = florets(key,v,ix) if key in heads else skins(v,ix)
        assert np.isfinite(v).all() and len(points)
        v = v.astype('<f4')
        raw = struct.pack('<II',len(v),ix.size)+v.tobytes()+ix.astype('<u4').tobytes()
        file.write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw))
        stage['triangles'] = ix.size//3
        stage['bounds'] = dict(min=v[:,:3].min(0).tolist(),max=v[:,:3].max(0).tolist())
        pt = points[np.argmin(points[:,1]-.28*points[:,2])]
        stage['organDetail'] = dict(count=len(points),focus=pt.tolist())
        print(stage['key'],len(points),pt.round(3))
path.write_text(json.dumps(growth,indent=2,ensure_ascii=False)+'\n')
