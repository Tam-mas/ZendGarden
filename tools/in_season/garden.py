"""Generate the shared In Season garden in metres. Run in a fresh bpy process."""
from pathlib import Path
import random
from math import sin, cos, pi
import bpy
from mathutils import Vector as V

root = Path(__file__).resolve().parents[2]
out = root / 'build/season'
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(74)
u = random.uniform
materials = {}
verts, faces, colors = [], [], []


def poly(points, color):
    i = len(verts)
    verts.extend(points)
    faces.append(tuple(range(i, len(verts))))
    colors.append(color)


def finish(name):
    mesh = bpy.data.meshes.new(name)
    if name == 'Ridges':
        indices = {}
        shared = [[indices.setdefault(tuple(verts[i]), len(indices)) for i in f] for f in faces]
        mesh.from_pydata(list(indices), [], shared)
        for face in mesh.polygons:
            face.use_smooth = True
    else:
        mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    palette = list(dict.fromkeys(colors))
    textures = {'566536':'Meadow_earth','885634':'Aged_chestnut','50362b':'Aged_chestnut',
                '908b78':'Weathered_limestone'}
    for code in ('6d716d','828581','777b76','949489'):
        textures[code] = 'beds/slate'
    if textures.keys() & set(palette):
        uv = mesh.uv_layers.new()
        mesh.update()
        for face in mesh.polygons:
            axis = max(range(3), key=lambda i: abs(face.normal[i]))
            for loop in face.loop_indices:
                v = mesh.vertices[mesh.loops[loop].vertex_index].co
                uv.data[loop].uv = V((v.y if axis==0 else v.x, v.y if axis==2 else v.z))/(12 if name=='Ridges' else 1.8)
    for hexcode in palette:
        if hexcode not in materials:
            mat = bpy.data.materials.new(hexcode)
            mat.diffuse_color = [float(int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4)] + [1]
            mat.roughness = .8
            shader = mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = .82
            if hexcode in textures:
                path = textures[hexcode]
                tree = mat.node_tree
                for suffix in ('','_normal'):
                    node = tree.nodes.new('ShaderNodeTexImage')
                    ext = '.webp' if path.startswith('beds/') else '.png'
                    node.image = bpy.data.images.load(str(root/'assets/textures'/(path+suffix+ext)),check_existing=True)
                    if suffix:
                        node.image.colorspace_settings.name = 'Non-Color'
                        normal = tree.nodes.new('ShaderNodeNormalMap')
                        tree.links.new(node.outputs[0],normal.inputs['Color'])
                        tree.links.new(normal.outputs[0],shader.inputs['Normal'])
                    else:
                        tree.links.new(node.outputs[0],shader.inputs['Base Color'])
            materials[hexcode] = mat
        mesh.materials.append(materials[hexcode])
    for p, c in zip(mesh.polygons, colors):
        p.material_index = palette.index(c)
    verts.clear()
    faces.clear()
    colors.clear()
    return obj


def rod(start, end, r, s, color, n=8):
    a, b = V(start), V(end)
    axis = (b-a).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    ring = [x*cos(i*2*pi/n)+y*sin(i*2*pi/n) for i in range(n)]
    for j, k in zip(ring, ring[1:]+ring[:1]):
        poly([a+j*r,a+k*r,b+k*s,b+j*s],color)
    poly([b+v*s for v in ring],color)
    poly([a+v*r for v in reversed(ring)],color)


def box(x,y,z,w,d,h,c):
    a = V((x,y,z))
    ring = [V((i*w,j*d,0))*.5 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    top = [a+p+V((0,0,h)) for p in ring]
    low = [a+p for p in ring]
    poly(top,c)
    poly(low[::-1],c)
    for i in range(4):
        poly([low[i-1],low[i],top[i],top[i-1]],c)


wood, bark, stone = '885634','50362b','908b78'
box(0,0,-.5,20,20,.5,'566536')
# Slate follows the tangent of the path. A narrow bevel catches low sunlight.
for i in range(32):
    y = -9.6+i*.615
    x = 1.5*sin(y*.45)
    tangent = V((.675*cos(y*.45),1,0)).normalized()
    across = V((tangent.y,-tangent.x,0))
    for side in (-1,1):
        a = V((x,y,0))+side*.405*across
        h = u(.024,.049)
        c = random.choice(['6d716d','828581','777b76','949489'])
        ring = [across*dx*u(.355,.397)+tangent*dy*u(.29,.35) for dx,dy in
                [(-.82,-1),(.76,-1),(1,-.76),(1,.83),(.78,1),(-.87,1),(-1,.7),(-1,-.8)]]
        top = [a+v*.95+V((0,0,h)) for v in ring]
        poly(top,c)
        for j in range(8):
            poly([a+ring[j-1],a+ring[j],top[j],top[j-1]],c)
finish('Paving')

# Tapered, arched grass clumps. The edges of the path are shorter.
for _ in range(5700):
    y = u(-9.8,9.8)
    distance = u(.96,8.15)
    x = 1.5*sin(y*.45)+random.choice([-1,1])*distance
    patch = .5+.25*sin(x*2.8+y*.83)+.25*cos(y*3.7-x*.58)
    height = u(.084,.186)*min(1,distance-.51)*(.62+1.21*patch)
    for j in range(8):
        angle = u(0,2*pi)
        a = V((x+u(-.05,.05),y+u(-.05,.05),0))
        v = V((cos(angle),sin(angle),0))
        w = V((-v.y,v.x,0))*u(.0035,.011)
        h = height*u(.5,1.4)
        b = a+v*h*.17+V((0,0,h*.72))
        c = random.choice(['536336','738548','3d542f','98a955'])
        poly([a-w,a+w,b+w*.5,b-w*.5],c)
        poly([b-w*.5,b+w*.5,a+v*h*.67+V((0,0,h))],c)
finish('Meadow')
# Loose groups of arching seed heads and daisies in the longer grass.
saved = random.getstate()
random.seed(493)
for group in range(94):
    y = u(-9.2,9.2)
    x = 1.5*sin(y*.45)+random.choice([-1,1])*u(1.4,4.7)
    for _ in range(13):
        a = V((x+u(-.41,.41),y+u(-.29,.29),0))
        angle = u(0,2*pi)
        v = V((cos(angle),sin(angle),0))
        w = V((-v.y,v.x,0))
        top = a+v*.065+V((0,0,u(.21,.43)))
        for d in (v*.002,w*.002):
            poly([a-d,a+d,top+d,top-d],'80904e')
        tip = top+v*.056+V((0,0,.09))
        for d in (w*.009,v*.009):
            poly([top,top.lerp(tip,.43)-d,tip,top.lerp(tip,.43)+d],'d4be78')
finish('Seedheads')
for group in range(42):
    y = u(-8,8)
    x = 1.5*sin(y*.45)+random.choice([-1,1])*u(1.28,3.2)
    for _ in range(10):
        a = V((x+u(-.29,.29),y+u(-.28,.28),0))
        center = a+V((u(-.05,.05),u(-.04,.04),u(.13,.26)))
        rod(a,center,.002,.001,'607233',4)
        rod(center,center+V((0,0,.009)),.011,.008,'f7ae2d',7)
        for k in range(10):
            t = k*pi/5
            v = V((cos(t),sin(t),u(-.25,.36)))*u(.025,.033)
            w = V((-v.y,v.x,0))*.22
            poly([center,center+v*.73-w,center+v,center+v*.73+w],'fff9e6')
finish('Daisies')
random.setstate(saved)
# Scattered fallen leaves under the maple and along the slate.
for _ in range(520):
    x,y = u(-4,2.2),u(-5,3)
    on_path = abs(x-1.5*sin(y*.45)) < .78
    a = V((x,y,.053 if on_path else .012))
    t = u(0,6.28)
    v = V((cos(t),sin(t),0))*u(.04,.114)
    w = V((-v.y,v.x,.018))*.31
    c = random.choice(['ac5526','bd7828','993f1e','995722'])
    poly([a,a+v*.53-w,a+v,a+v*.53+w],c)
finish('Litter')
for x in (-5.1,-2.1):
    for y in (-6,-3):
        box(x,y,0,.17,.17,2.65,wood)
        box(x,y,0,.32,.32,.28,stone)
    box(x,-4.5,2.51,.15,4,.22,wood)
for i in range(10):
    box(-3.6,-6.35+i*.41,2.72,4,.1,.17,wood)
for x in (-.76,.76):
    for y in (-7.2,-6.8):
        box(x,y,0,.09,.09,.46,wood)
    box(x,-7.26,.32,.08,.09,.7,wood)
for i in range(5):
    box(0,-7.24+i*.12,.45,1.96,.11,.055,wood)
    box(0,-7.26,.59+.1*i,1.96,.05,.083,wood)
for x,y in [(3.65,-4),(-1.6,1),(2.9,4),(-2,7)]:
    box(x,y,0,.11,.11,.58,bark)
    box(x,y,.58,.23,.23,.32,'ffce72')
    rod((x,y,.9),(x,y,1.06),.29,.045,bark,4)
    for i in (-.12,.12):
        for j in (-.12,.12):
            box(x+i,y+j,.58,.02,.02,.33,bark)
for z,h,r,s in [(0,.12,.38,.25),(.12,.73,.18,.1),(.73,.9,.14,.52),(.9,.96,.52,.53)]:
    rod((2.3,-1,z),(2.3,-1,h),r,s,stone,32)
finish('Courtyard')
rod((2.3,-1,.96),(2.3,-1,.966),.47,.47,'699998',32)
finish('BathWater')
box(0,48,-.38,210,100,.35,'508688')
finish('Lake')
# The end of the winding path meets the lake at x = -1.45 m.
state = random.getstate()
random.seed(110)
for j in range(21):
    box(-1.45,10.04+j*.18,.035,1.76+u(-.025,.025),.17,.085,wood)
    for x in (-2.12,-.78):
        y = 10.04+j*.18
        rod((x,y,.12),(x,y,.123),.011,.011,'483f36')
for x in (-2.26,-.64):
    for y in (10.18,11.85,13.5):
        rod((x,y,-.5),(x,y,.46),.095,.09,bark,14)
        for k in range(5):
            rod((x,y,.285+k*.019),(x,y,.303+k*.019),.102,.102,'b6986a',14)
finish('Jetty')

# Rounded shoreline stones with separate irregular profiles.
for i in range(240):
    x = u(-10,10)
    if abs(x+1.45)<1.03:
        continue
    y = 10+u(-.21,.49)+.22*cos(2*x)
    r = u(.075,.42)
    prev = None
    for z,width in [(-.56,.75),(0,1),(.36,.79),(.55,.39),(.59,.01)]:
        ring = [V((x+cos(j*pi/5)*r*width*u(.88,1.15),y+sin(j*pi/5)*r*width*.82,
                   -.03+r*(z+u(-.048,.048)))) for j in range(10)]
        if prev:
            for j in range(10):
                poly([prev[j-1],prev[j],ring[j],ring[j-1]],stone)
        prev = ring
finish('Shore')
for _ in range(84):
    x = u(-10,10)
    if abs(x+1.45)<1.8 or abs(x)<.7:
        continue
    y = u(10,11.08)+.23*sin(x*3)
    h = u(.25,.85)
    for j in range(23):
        a = V((x+u(-.1,.1),y+u(-.1,.1),-.12))
        t = u(0,2*pi)
        v = V((cos(t),sin(t),0))
        w = V((-v.y,v.x,0))*.014
        top = a+V((0,0,h*u(.78,1.25)))
        if j==0:
            rod(a,top,.009,.005,'718244',5)
            rod(top,top+V((0,0,.13)),.021,.015,'632e19')
        else:
            mid = a.lerp(top,.62)+v*.047
            c = random.choice(['687833','94a753','58672e'])
            poly([a-w,a+w,mid+w,mid-w],c)
            poly([mid-w,mid+w,top+v*u(.12,.35)],c)
finish('Rushes')

for cx,cy in [(-3.6,13),(.65,11.9),(1.4,14.2),(4.65,12),(-6,14.4)]:
    for j in range(25):
        a = V((cx+u(-.94,.94),cy+u(-.73,.73),u(-.022,-.008)))
        r,t = u(.075,.22),u(0,6.28)
        c = random.choice(['466c38','657d35','33573f'])
        for i in range(17):
            v = t+i*pi/9
            poly([a,a+r*V((cos(v),sin(v),.028)),a+r*V((cos(v+pi/9),sin(v+pi/9),.028))],c)
        if j%6==0:
            for k in range(22):
                v = k*2.4
                d = V((cos(v),sin(v),0))
                w = V((-d.y,d.x,0))*.022
                tip = a+d*(.104-k*.0038)+V((0,0,.04+k*.003))
                mid = a.lerp(tip,.54)-V((0,0,.013))
                poly([a,mid-w,tip,mid+w],'fff1db' if k<14 else 'f5b3b6')
            rod(a,a+V((0,0,.079)),.024,.018,'efb74e')
finish('WaterLilies')
random.setstate(state)
rng = random.Random(85)
for layer in range(4):
    prev = None
    for i in range(501):
        x = (i-250)*.55
        y = 36+layer*17+4*sin(.1*x+layer)
        height = (2+layer*4.4+(.55+layer*.32)*(4*sin(.09*x+layer*1.8)
                  +2.6*cos(.175*x-1)+.65*sin(.69*x))+rng.uniform(-.2,.2))
        height = max(1.2,height)
        line = [(x,y+j*.86+1.8*sin(x*.59+j*.125)+.4*sin(x*2.3-j*.45),
                 -.65+height*(j/16)**.91+rng.uniform(-.19,.19)) for j in range(17)]
        if prev:
            for j in range(16):
                col = ['28473d','334e53','495a69','627287'][layer]
                poly([prev[j],line[j],line[j+1]],col)
                poly([prev[j],line[j+1],prev[j+1]],col)
        prev = line
finish('Ridges')

plant_state = random.getstate()
# Layered shore of spruces with an irregular silhouette.
for i in range(830):
    x = u(-85,85)
    y = 35+4*sin(.1*x)+u(0,7)
    base = u(-.24,-.02)
    h = u(1.3,4.7)*(.8+.29*cos(x*.45))
    c = random.choice(['17352f','284339','2e493a','1c3638'])
    for j in range(9):
        z = base+h*j*.106
        w = h*(.227-.021*j)
        apex = (x,y,z+h*.22)
        # Varied whorls avoid a straight cone profile from across the lake.
        ring = []
        for k in range(14):
            angle = pi*k/7+j*1.61
            r = w*rng.uniform(.84,1.21) if k%2 else w*.4
            ring.append((x+r*cos(angle),y+r*sin(angle),z+rng.uniform(-.04,.04)*h))
        for k in range(14):
            poly([apex,ring[k-1],ring[k]],c)
finish('Forest')
random.setstate(plant_state)
# Separate branch wood and leaves keep winter silhouettes and individual cuts.
base = V((-2,0,0))
fork = V((-1.85,0,1.55))
rod(base,fork,.21,.135,bark,13)
finish('Maple')
for i in range(6):
    tip = fork+V((2.15,-.1,.03) if i==0 else (2*cos(i*1.047),2*sin(i*1.047),u(1.1,2.4)))
    elbow = fork.lerp(tip,.49)+V((u(-.24,.24),u(-.23,.23),.25))
    rod(fork,elbow,.113,.068,bark)
    rod(elbow,tip,.073,.034,bark)
    points = []
    for j in range(32):
        a = elbow.lerp(tip,u(0,1))
        b = tip+V((u(-1.23,1.23),u(-1.19,1.19),u(-.46,.73)))
        rod(a,b,.021,.005,bark,5)
        points.append(b)
    finish('Limb'+str(i))
    for b in points:
        for _ in range(68):
            a = b+V((u(-.33,.33),u(-.33,.33),u(-.28,.28)))
            t = u(0,6.28)
            col = random.choice(['922e23','cf5026','652a22','b6391e'])
            for k in range(-2,3):
                angle = t+k*.59
                v = V((cos(angle),sin(angle),u(-.85,.1)))*(.13-.021*abs(k))
                w = V((-v.y,v.x,.02))*.26
                poly([a,a+v*.55-w,a+v,a+v*.55+w],col)
    finish('Leaves'+str(i))

def cherry_sprays(group):
    """Use the authored bud locations as anchors for sprays of smaller flowers."""
    original = next(o for o in group if o.name.startswith('BloomFlower'))
    anchors = {}
    for face in original.data.polygons:
        if 'bud green' not in original.data.materials[face.material_index].name:
            continue
        point = original.matrix_world @ face.center
        key = tuple(round(x*4) for x in point)
        anchors.setdefault(key, []).append(point)
    assert anchors
    saved = random.getstate()
    random.seed(839)
    for points in anchors.values():
        anchor = sum(points,V((0,0,0))) / len(points)
        for _ in range(6):
            tip = anchor+V((u(-.24,.24),u(-.24,.24),u(-.15,.21)))
            rod(anchor,tip,.005,.002,'703b32',4)
            for _ in range(9):
                center = anchor.lerp(tip,u(.4,1.1))+V((u(-.06,.06),u(-.06,.06),u(-.064,.064)))
                axis = V((u(-1,1),u(-1,1),u(-1,1))).normalized()
                x = axis.orthogonal().normalized()
                y = axis.cross(x)
                radius = u(.025,.054)
                color = random.choice(['f8c1cc','fce1de','fff0e7','e794ae'])
                for k in range(5):
                    a = k*2*pi/5
                    d = (x*cos(a)+y*sin(a))*radius
                    w = axis.cross(d)*.43
                    p = center+d+axis*radius*.27
                    poly([center,center+d*.61-w,p-w*.51,p+w*.51,center+d*.61+w],color)
                poly([center+axis*.006+x*.012,center+axis*.006+y*.012,
                      center+axis*.006-x*.012,center+axis*.006-y*.012],'bc5466')
    spray = finish('BloomFlowerCherry')
    group.add(spray)
    group.remove(original)
    bpy.data.objects.remove(original,do_unlink=True)
    random.setstate(saved)
    bpy.context.view_layer.update()


# x, depth and height in metres. Leave the centre of the lake view open.
grove = {
    'Birch': [(-6.9,3,7.2),(-5.85,3.5,6.1),(-6.3,4.6,5.4),
              (6.7,-1.4,6.7),(7.6,-.65,5.9),(7.4,1.2,7.5),(-7.8,-6.5,6.2)],
    'Cherry': [(5.22,.9,4.38),(-4.55,6.35,4.1),(5.3,-7.45,4.25)],
    'Willow': [(7.1,8.1,5.7),(-8.15,8.3,6.1)]
}
for index, height, name in [(1,.67,'Lavender'),(5,1.2,'Hydrangea'),(8,.75,'Iris'),
                            (23,1.55,'Camellia'),(60,.84,'Jasmine'),(173,.44,'Daffodil'),(263,1.4,'Fern'),
                            (28,1,'Cherry'),(29,1,'Birch'),(32,1,'Willow')]:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(root/f'assets/plants/plant_{index:02d}.glb'))
    group = set(bpy.data.objects)-before
    if name=='Cherry':
        cherry_sprays(group)
    parent = bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(parent)
    bounds = [o.matrix_world @ V(p) for o in group if o.type=='MESH' for p in o.bound_box]
    scale = height/(max(p.z for p in bounds)-min(p.z for p in bounds))
    for o in group:
        if not o.parent:
            o.parent = parent
    parent.scale = (scale,)*3
    drift = {'Lavender':(-.12,-4.32),'Hydrangea':(3.25,-3.4),'Daffodil':(1.45,-4.25),
             'Iris':(1.85,-2.35),'Fern':(-2.7,-1.4)}
    count = len(grove[name]) if name in grove else (5 if name in ('Jasmine','Fern') else 12)
    for j in range(count):
        plant = parent if j==0 else parent.copy()
        if j:
            bpy.context.collection.objects.link(plant)
            for o in group:
                if o.type=='MESH':
                    clone = o.copy()
                    bpy.context.collection.objects.link(clone)
                    clone.parent = plant
                    clone.matrix_basis = parent.matrix_world.inverted() @ o.matrix_world
        if name in grove:
            x,y,h = grove[name][j]
            plant.location = (x,y,0)
            plant.scale = (scale*h,)*3
            plant.rotation_euler.z = u(0,2*pi)
            plant.name = name+str(j)
        elif name=='Jasmine':
            plant.location = (-2.16,-3,j*.54)
            plant.name = 'Vine'+str(j)
        else:
            y = u(-6,9)
            x = random.choice([-1,1])*u(4.8,8) if name=='Fern' else 1.5*sin(y*.45)+random.choice([-1,1])*u(2.2,5)
            if abs(x)<2.9 or (x>0 and x<4.4 and y<1):
                x = (1 if x>0 else -1)*u(4.45,7.5)
            if name in drift and 0<j<6:
                a,b = drift[name]
                x,y = a+u(-.42,.42),b+u(-.62,.62)
                plant.scale *= u(.52,.78)
            if name=='Lavender' and j in (6,7,8,9):
                x,y = u(-3.6,-3.0),u(-5.1,-3.4)
            if name=='Daffodil' and j in (6,7,8,9):
                x,y = u(-1.88,-1.24),u(-2.1,-1.2)
            plant.location = (x,y,0)
            plant.rotation_euler.z = u(0,6.28)
        if j==0:
            bpy.context.view_layer.update()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Garden.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'Garden.glb'),export_animations=False,export_yup=True)
