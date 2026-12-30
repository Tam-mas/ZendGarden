"""Layer broken escarpments and instanced woodland over the existing valley."""
import json
import struct
import zlib
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from joinery import root,art,save,surface,rand,np,pi,sin,cos

path = root/'Content/Garden/scenery.json'
scene = json.loads(path.read_text())
scene['instances'] = [row for row in scene['instances'] if not row[0].startswith('Slope')]
# Bake four projections from the full ProcThreeTree stands. Keep the silhouettes
# of real twigs at the skyline without drawing thousands of near-field trees.


def vertices(k,part):
    raw = zlib.decompress((art/f'Distant{k}{part}.zmesh').read_bytes()[4:])
    n = struct.unpack_from('<I',raw)[0]
    return np.frombuffer(raw,'<f4',11*n,8).reshape(-1,11)[:,:3].astype(float)


side = 512
atlas = Image.new('RGBA',(side*2,side*2),(48,70,40,0))
for tile,kind in enumerate((1,1,0,2)):
    leaf = vertices(kind,'Leaf')
    bark = vertices(kind,'Bark')
    angle = [0,1.85,.73,.9][tile]
    leaf[:,:2] = leaf[:,:2]@np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])
    bark[:,:2] = bark[:,:2]@np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])
    extent = abs(leaf[:,0]).max()
    height = leaf[:,2].max()
    image = Image.new('RGBA',(side,side),(49,71,42,0))
    draw = ImageDraw.Draw(image)
    draw.line([(256,511),(256,148)],fill=(38,29,21,255),width=9)
    for cloud,woody in [(bark,True),(leaf,False)]:
        for x,y,z in cloud[np.argsort(-cloud[:,1])]:
            h = z/height
            u,v = 256+229*x/extent,493-468*h
            if woody:
                draw.ellipse((u-2,v-2,u+2,v+2),(39,32,21,255))
            else:
                c = np.array([(37,66,50),(39,65,40),(55,79,32),(67,82,32)][tile])
                light = (.59+.41*h-.23*y/extent+.14*sin(3.4*z+2*x+cos(y*5))
                         +.1*cos(5*x-y+sin(z*2))+.073*sin(14*z+8*x+5*y))*rand(.69,1.32)
                radius = rand(.8,4.1) if tile<2 else rand(.8,3.25)
                shade = tuple((c*light).astype(int))+(255,)
                dx = radius*(1 if x>0 else -1)
                draw.polygon([(u-radius,v),(u+dx*1.9,v-radius*1.6),
                              (u+radius,v),(u,v+radius)],fill=shade)
    # Increase alpha coverage for coarse mips and leave gutters around each view.
    pixel = np.array(image)
    pixel[:,:,-1] = np.clip(gaussian_filter(pixel[:,:,-1].astype(float),1.1)*1.73,0,255)
    pixel[:6,:,-1]=pixel[-6:,:,-1]=0
    atlas.paste(Image.fromarray(pixel),((tile%2)*side,(tile//2)*side))
atlas.save(art/'HillsideLeafColor.png')
Image.new('RGBA',atlas.size,(128,128,255,255)).save(art/'HillsideLeafNormal.png')

trees = []
for kind in range(5):
    tile = [0,1,1,2,3][kind]
    w = [6.34,5.31,7.21,10.32,8.12][kind]
    h = [13.32,12.61,11.21,9.91,11.21][kind]
    # Aim the broad sides into the playable valley. Offset understory
    # fans keep the edge soft when looking along a slope.
    for layer,a in enumerate((0,-.64,.64)):
        u,v = np.meshgrid(np.linspace(-.5,.5,5),np.linspace(0,1,5))
        radius = w*(1 if layer==0 else .71)
        depth = radius*(.44*u*u-.16)+layer*.43
        lateral = u*radius+(0 if layer==0 else (-.21 if layer==1 else .21))*w
        p = np.stack([lateral*cos(a)-depth*sin(a),lateral*sin(a)+depth*cos(a),
                      v*h*[1,.68,.51][layer]-1.14],-1)
        uv = np.stack([tile%2+.5+u*.989,tile//2+.994-v*.988],-1)*.5
        n = np.stack([u*.71+.14*sin(a),u*.19-.22,.51+v*.38],-1)
        n /= np.linalg.norm(n,axis=2,keepdims=True)
        surface('HillsideLeaf',p,(.163+.44*v[...,None])*rand(.58,1),uv,n)
    name = f'Slope{kind}Plumage'
    save(name,'',exact=True)
    scene['surfaces'][name] = 'HillsideLeaf'
    trees.append(name)

for ring,(start,width,height) in enumerate([(94,160,66),(214,273,137),(421,435,239)],1):
    n,m = 768,91
    a,t = np.meshgrid(np.linspace(0,2*pi,n+1),np.linspace(0,1,m))
    radius = start+width*t+ring*(11*sin(5*a+ring)+8*sin(9*a+t*2))
    x,y = radius*sin(a),radius*cos(a)
    ridge = a+.044*sin(t*9+sin(a*4)+ring)
    crest = .67+.16*sin(4*a+ring*2.1)+.106*cos(9*a-ring)+.035*sin(24*ridge)
    relief = .09*abs(sin(17*ridge+t*3))+.044*abs(cos(39*ridge-t*5))+.016*sin(86*ridge+t*19)
    saddle = .64+.36*np.minimum(1,abs(sin(2*a+ring*1.14))*2)
    z = -2+height*(crest-relief)*np.maximum(0,sin(t*pi))**.91*saddle
    p = np.stack([x,y,z],-1)
    u = np.gradient(p,axis=1)
    u[:,0] = u[:,-1] = p[:,1]-p[:,-2]
    normal = np.cross(u,np.gradient(p,axis=0))
    normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    band = sin(31*a+3*sin(7*a)+t*9)+.56*cos(x*.29)*sin(y*.16)
    mix = np.clip(2.713*(.765-normal[...,2])+.23*band+.17*(ring-1),0,1)[...,None]
    tint = (1-mix)*[.126,.231,.083]+mix*[.761,.713,.602]
    tint *= (.82+.106*band[...,None])
    surface('Ridge',p,tint,np.stack([x*.056,y*.056+z*.037],-1),normal)
    key = 'Valley'+str(ring)
    # Keep the original asset keys so existing transforms and caches still work.
    save(key,'',exact=True)
    for _ in range([0,5600,7350,4200][ring]):
        j,i = int(rand(6,56)),int(rand(0,n))
        if z[j,i]<4 or mix[j,i,0]>.47 or band[j,i]<-.81 or normal[j,i,2]<.696:
            continue
        scale = rand(.528,1.168)*(1+ring*.119)
        kind = int(rand(0,3)) if j>34 or ring>1 else int(rand(0,5))
        px,py,pz = p[j,i]
        scene['instances'].append([trees[kind],round(px,3),round(py,3),round(pz-.433,3),round(scale,3),round(-a[j,i]*180/pi+rand(-17,17),1)])
path.write_text(json.dumps(scene,separators=(',',':'))+'\n')
print('Slope instances',sum(row[0].startswith('Slope') for row in scene['instances']))
