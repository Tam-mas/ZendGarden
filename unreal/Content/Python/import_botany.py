"""Shared two-sided leaf, petal, stem and species-specific peel materials."""
import hashlib
import json
from pathlib import Path
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
target = '/Game/InSeason'
art = root/'Authoring/SourceArt'
editor = u.EditorAssetLibrary
graph = u.MaterialEditingLibrary
wind = editor.load_asset(target+'/GardenWind')
catalogue = json.loads((root/'Content/Garden/botany.json').read_text())
grove = json.loads((root/'Content/Garden/arboretum.json').read_text())
catalogue.update({mesh:'Grove'+record.get('bark','') for record in grove for mesh in record['meshes']})
cache = root/'Saved/botany-cache.json'
last = json.loads(cache.read_text()) if cache.exists() else {}
built = {}


def surface(key,default=None):
    name = 'M_'+key
    path = target+'/'+name
    if editor.does_asset_exist(path):
        mat = editor.load_asset(path)
        graph.delete_all_material_expressions(mat)
    else:
        mat = u.AssetToolsHelpers.get_asset_tools().create_asset(name,target,u.Material,u.MaterialFactoryNew())
    graph.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES,True)
    leaf = key=='LivingLeaf'
    flower = key in ('Silk','Grove','GroveTree')
    fruit = key.endswith('Skin')
    mat.set_editor_property('two_sided',leaf or flower)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    if leaf or flower:
        mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)

    def node(kind,x,y,**options):
        expr = graph.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
        for k,v in options.items():
            expr.set_editor_property(k,v)
        return expr

    def output(expr,prop,channel=''):
        assert graph.connect_material_property(expr,channel,getattr(u.MaterialProperty,'MP_'+prop)),prop

    def code(y,text,values,scalar=False):
        inputs = []
        for k in values:
            pin = u.CustomInput()
            pin.set_editor_property('input_name',k)
            inputs.append(pin)
        kind = u.CustomMaterialOutputType
        expr = node('Custom',-460,y,code=text,inputs=inputs,output_type=kind.CMOT_FLOAT1 if scalar else kind.CMOT_FLOAT3)
        for k,v in values.items():
            source,pin = v if isinstance(v,tuple) else (v,'')
            assert graph.connect_material_expressions(source,pin,expr,k),k
        return expr

    vc = node('VertexColor',-1700,-400)
    uv = node('TextureCoordinate',-1600,-730)
    local = node('PreSkinnedPosition',-1190,910)
    pos = node('WorldPosition',-1200,620)
    clock = node('CollectionParameter',-1200,1220,collection=wind,parameter_name='Clock')
    enabled = node('CollectionParameter',-1200,1370,collection=wind,parameter_name='Enabled')
    seed = node('PerInstanceCustomData',-1200,1530,data_index=0)
    size = node('PerInstanceCustomData',-1200,1620,data_index=1)
    strength = node('ScalarParameter',-1250,1680,parameter_name='Motion',default_value=12.)
    flutter = node('ScalarParameter',-1250,1800,parameter_name='Flutter',default_value=.23 if leaf else 0.)
    # A stable habit per plant, shared by the wood, foliage, blossom and peel.
    # The broad displacement is smooth across a branch junction. Leaves have
    # a second short-period vibration which tapers out at the stem end.
    # All organ layers bend by the same amount at each branch junction.
    rise=node('PerInstanceCustomData',-1200,1950,data_index=18)
    length=node('PerInstanceCustomData',-1200,2050,data_index=19)
    output(code(880,"""
float h = max(0,L.z);
float r = length(L.xy);
float angle = Id*6.283185;
float2 dir = float2(cos(angle),sin(angle));
float envelope = saturate(h*.047)*saturate(r*.048);
float arc = dot(dir,L.xy)*.029 + h*.023 + angle;
float2 habit = dir*(sin(arc)*.035*h+.051*r*cos(arc*.69));
float3 offset = float3(habit,.075*r*sin(arc+1.04))*envelope;
offset *= min(1.,5.5/max(.001,length(offset)))*step(.00001,Id)*saturate(Strength);
offset.z+=Rise*r*saturate(h*.052);
"""+("offset.z-=Stretch*saturate((UV.y-.764)/.222);" if fruit else "")+"""
float scale = Id>0?saturate(Size):1.;
[branch] if (Enabled*Pin<=0. || (Strength<=0. && Flutter<=0.)) return scale*offset;
float t = fmod(max(0,Clock-dot(P.xy,float2(.0014,.0006))),29);
float gust = smoothstep(7,8.65,t)*(1-smoothstep(11.1,14.4,t));
float surge = .62+.32*cos((t-9)*3.06)+.06*sin(t*8+dot(P.xy,float2(.02,-.01)));
float lean = (gust*surge-.19*smoothstep(12,13,t)*(1-smoothstep(13,15,t)))*Enabled*Pin;
float ripple = Flutter*Enabled*Pin*(.27+gust)*sin(Clock*8.4+L.y*.12+angle+L.z*.08)*saturate(UV.y*2.);
return scale*(offset + float3(.3*ripple,ripple,.82*ripple) + Strength*float3(lean,(.35+.16*sin(t*2+P.x*.003))*lean,-.18*lean*lean));
""",dict(L=local,P=pos,Clock=clock,Enabled=enabled,Id=seed,Size=size,Pin=(vc,'A'),Strength=strength,Flutter=flutter,UV=uv,Rise=rise,Stretch=length)),'WORLD_POSITION_OFFSET')

    # Three 8-bit distances fit exactly in one 32-bit instance float.
    # Carry signed distances to the pixel shader so a long triangle can
    # be cut between its endpoints without retessellating the plant.
    data=lambda i:node('PerInstanceCustomData',-1670,1880+i*110,data_index=i)
    packed={f'Word{i}':data(i+5) for i in range(10)}
    shoot=code(2110,"""
int id=(int)round(Tag.x);
if(id<1 || id>28) return float3(1.,-1.,0.);
int word=(int)round(id<=14?Low:High);
if((word & (1 << ((id-1)%14))) != 0) return float3(-1.,-1.,0.);
int block=(id-1)/3;
float bits=0.;
"""+''.join(f'if(block=={i}) bits=Word{i};\n' for i in range(10))+"""
int stop=((int)round(bits) >> (((id-1)%3)*8)) & 255;
int choice=(int)round(Aim);
float keep=stop>0 ? stop/255.-Tag.y : 1.;
float glow=(choice&31)==id ? (choice<32 ? 1. : Tag.y-(choice>>5)/255.) : -1.;
return float3(keep,glow,0.);
""",dict(Tag=node('TextureCoordinate',-1380,2020,coordinate_index=1),
         Low=data(2),High=data(3),Aim=data(4),**packed))
    flag=node('VertexInterpolator',-140,2140)
    assert graph.connect_material_expressions(shoot,'',flag,'')
    output(code(2340,'return step(0.,Mark.y)*float3(.26,.122,.018);',dict(Mark=flag)),'EMISSIVE_COLOR')
    if not default:
        output(code(2480,'return step(0.,Mark.x);',dict(Mark=flag),True),'OPACITY_MASK')

    def variety(base,foliage=False):
        pigment=code(3730,'return float3(R,G,B);',dict(R=data(15),G=data(16),B=data(17)))
        dye=node('VertexInterpolator',-135,3700)
        assert graph.connect_material_expressions(pigment,'',dye,'')
        apply="""
if(Dye.r==0.) return Base;
float v=max(Base.r,max(Base.g,Base.b));
float green=saturate(18.*(Base.g-max(Base.r,Base.b)*.96));
float3 tint=abs(Dye)*(.035+.91*v);
""" + ("""
// Retain the existing midrib, shaded petal folds and pale tips.
float veins=saturate(5.*abs(Base.g-Base.r));
float3 colour=lerp(Base,tint,Dye.r<0.?(.55+.19*veins):(1.-green)*.87);
float cool=saturate(abs(Dye.b)-abs(Dye.r));
return colour*lerp(float3(1.065,1.,.91),float3(.86,1.02,1.16),cool);
""" if foliage else """return lerp(Base,tint,.92);""")
        return code(-305,apply,dict(Base=base,Dye=dye))
    if default or key=='GroveTree':
        def texture(suffix,sampler,y):
            return node('TextureSampleParameter2D',-1610,y,parameter_name=suffix,
                        texture=editor.load_asset(target+'/'+(default or 'MapleBark')+suffix),sampler_type=sampler)
        albedo = texture('Color',u.MaterialSamplerType.SAMPLERTYPE_COLOR,-130)
        bump = texture('Normal',u.MaterialSamplerType.SAMPLERTYPE_NORMAL,230)
    if default:
        if leaf:
            broad = node('ScalarParameter',-1150,-1410,parameter_name='Broad',default_value=0.)
            tiles = node('ScalarParameter',-1140,-1980,parameter_name='Tiles',default_value=0.)
            wax = node('ScalarParameter',-1140,-2130,parameter_name='Wax',default_value=0.)
            tomato = node('ScalarParameter',-1150,-1860,parameter_name='Tomato',default_value=0.)
            heads = node('ScalarParameter',-1150,-1540,parameter_name='Heads',default_value=0.)
            # Atlas quadrants contain a single broad blade only on woody species.
            # Preserve narrow grasses, fruit, flower sprites and fern silhouettes.
            anatomy = code(-1030,"""
float2 q = frac(UV*max(2.,Tiles));
float x = abs(q.x-.5);
float y = q.y+.027*sin(6.283*q.y);
float rib = exp(-x*149.);
float s = (y-1.11*x+.48*x*x)*9.;
float side = exp(-abs(frac(s)-.5)*22.)*saturate(1.2-x*2.4);
float minor = exp(-abs(frac(s*3.+.24*x)-.5)*16.)*.29;
float focus = saturate(2.-max(fwidth(q).x,fwidth(q).y)*60.);
float blade = smoothstep(.0,.056,Paint.g-Paint.r*.96);
float mask = lerp(Broad*(1-step(.5,UV.y)),blade*(1.-Wax),step(1.,Tiles))*focus;
float radial = (q.x-.5)*(14.+3.*q.y)+.25*sin(10.*q.y+q.x);
float threads = exp(-abs(frac(radial)-.5)*14.)*focus*(1.-blade)*step(1.,Tiles)*(1.-Wax);
// Bifurcating capillaries and fine folded silk, anchored in petal UVs.
float tissue=focus*(1.-blade)*step(1.,Tiles)*(1.-Wax);
float spine=(q.x-.5)*(8.+2.1*q.y)+.115*sin(8.*q.y+9.*q.x);
float split=smoothstep(.32,.88,q.y)*.39;
float pulse=min(abs(frac(spine+split)-.5),abs(frac(spine-split)-.5));
float ribs=exp(-19.*pulse)*tissue;
float silk=sin(119.*q.x+1.2*sin(q.y*13.+spine))*tissue;
threads+=ribs+.18*silk;

return float3(mask*(rib+.69*side+minor)+threads*.43,mask*(q.x-.5)+.132*silk,mask);
""",dict(UV=uv,Broad=broad,Tiles=tiles,Wax=wax,Paint=vc))
            # A few dry margins, irregular pigment and clusters of tiny, soft
            # flecks. Fade these features before they become subpixel noise.
            patina = code(-1280,"""
float2 q=frac(UV*max(2.,Tiles));
float2 g=q*float2(29,41);
float2 cell=floor(g);
float3 h=frac(float3(cell.xyx)*float3(.1031,.1030,.0973));
h+=dot(h,h.yzx+33.33);
float random=frac((h.x+h.y)*h.z);
float2 f=frac(g)-.5;
float dotMask=smoothstep(.963,.997,random)*(1.-smoothstep(0.,.11,dot(f,f)));
float edge=smoothstep(.38,.49,abs(q.x-.5));
float wave=sin(q.x*46.+q.y*9.+sin(q.y*21.))*cos(q.y*28.-q.x*9.);
float wear=smoothstep(.56,.96,wave)*edge*q.y;
float focus=saturate(1.5-length(fwidth(g))*1.25)*step(1.,Tiles);
return float3(dotMask,wear,wave)*focus;
""",dict(UV=uv,Tiles=tiles))
            output(code(-740,"""

float factor = Heads*(1-step(.5,UV.x))*step(.5,UV.y);
return step(0.,Mark.x)*Cut*(1.-factor*(1.-smoothstep(620.,845.,Range)));
""",dict(Mark=flag,Cut=(albedo,'A'),UV=uv,Heads=heads,Range=node('PixelDepth',-1150,-1700)),True),'OPACITY_MASK')
            out = code(-390,"""
float3 c = max(.0001,Paint*LeafMap);
float green = saturate(8.*(c.g-max(c.r,c.b)*.86));
float3 blade = pow(c,1.24)*float3(.62,.74,.54);
blade *= .92+.16*Noise;
blade += Vein.r*float3(.041,.054,.009);
float3 petal = pow(c,1.29)*float3(.76,.698,.782);
float skin = Tomato*step(.75,UV.x)*step(.75,UV.y)*saturate(10.*(Paint.r-Paint.g));
float3 fruit = pow(max(Paint,.001),1.41)*float3(.357,.211,.124);
fruit *= .84+.16*sin(UV.y*19.+2.)+.023*cos(UV.x*297.);
float3 colour = lerp(petal,blade,green);
// Low frequency pigment changes within a plant, consistent across views.
float3 tint=colour*lerp(.56,1.,Broad);
float tone=sin(dot(SurfacePos,float3(.137,.095,.063))+Noise*6.28);
tint*=1.+tone*lerp(float3(.061,.039,.055),float3(.098,.064,.027),green);
tint*=1.+.064*Age.z+.038*Vein.r;
float3 dry=float3(.17,.081,.016);
tint=lerp(tint,dry,green*(.32*Age.x+.21*Age.y));
tint+=Age.x*.024*(1.-green);
tint*=1.+(1.-green)*(.24*Vein.r+.052*Age.z);
tint=lerp(tint,tint*float3(1.17,1.08,.89),Age.y*(1.-green));
return lerp(tint,fruit,skin);
""",dict(Paint=vc,LeafMap=albedo,Vein=anatomy,Age=patina,SurfacePos=pos,UV=uv,Tomato=tomato,Broad=broad,Noise=node('PerInstanceRandom',-1140,-835)))
            dyed=variety(out,True)
            output(dyed,'BASE_COLOR')
            output(code(38,"""
float3 n = float3(Bump.xy*lerp(.43,.74,Vein.b),1.);
n.x += Vein.g*.29+sign(Vein.g)*Vein.r*.104;
n.y += Vein.r*.101;
return normalize(n);
""",dict(Bump=bump,Vein=anatomy)),'NORMAL')
            output(code(252,"""
// Petal and blade transmission share the actual pigment. Veins, dense
// succulent skins and tomato flesh transmit less than thin laminae.
float leaf = smoothstep(.0,.052,Paint.g-Paint.r);
float thickness = saturate(.82+.13*Age.z-.39*Vein.r-.56*Wax);
float3 transmitted=BaseRGB*lerp(float3(.96,.74,.72),float3(.49,.75,.34),leaf);
return transmitted*thickness*(1.-.98*Tomato*step(.75,UV.x)*step(.75,UV.y));
""",dict(BaseRGB=dyed,Paint=vc,Age=patina,Vein=anatomy,Tomato=tomato,UV=uv,Wax=wax)),'SUBSURFACE_COLOR')
            output(code(437,"return .573+.21*Vein.r+.13*(1.-Vein.b)-.356*Tomato*step(.75,UV.x)*step(.75,UV.y)-.23*Wax+.07*Age.z;",dict(Vein=anatomy,Tomato=tomato,UV=uv,Wax=wax,Age=patina),True),'ROUGHNESS')
        else:
            output(code(-90,"return Paint*Bark;",dict(Paint=vc,Bark=albedo)),'BASE_COLOR')
            output(code(420,'return Cut*step(0.,Mark.x);',dict(Mark=flag,Cut=(albedo,'A')),True),'OPACITY_MASK')
            output(bump,'NORMAL')
            output(node('Constant',-350,225,r=.78),'ROUGHNESS')
    elif key in ('Grove','GroveTree'):
        # V 0–1 is leaf tissue, 2–3 fruit and soft stems. Bark starts
        # above 4 and wraps continuously up the trunk, independent of UV1.
        paint=code(-120,"""
float u=abs(UV.x-.5)*2.;
float t=frac(UV.y);
float veinMask=exp(-u*48.)+.36*pow(abs(cos(26.*t-6.*u)),14.);
float fade=1.-smoothstep(.012,.095,fwidth(UV.y));
float fiber=sin(84.*UV.x+2.8*sin(UV.y*6.));
float green=smoothstep(.008,.12,Pigment.g-max(Pigment.b,Pigment.r)*.86);
float fine=cos(163.*UV.y+5.*sin(48.*UV.x)+4.*sin(61.*UV.y));
float blotch=sin(23.*t+sin(19.*u))*sin(17.*UV.x+6.*t);
float relief=UV.y<1.5 ? .24*veinMask+.045*fiber+.031*fine : .116*fiber;
float3 blade=pow(max(.0001,Pigment),1.32)*float3(.43,.49,.32);
float3 tissue=pow(max(.0001,Pigment),1.16)*float3(.68,.57,.62);
float3 tone=lerp(tissue,blade,green);
tone*=lerp(float3(1.1,.82,.77),float3(.95,1.,1.04),saturate(1.-u*.54+.18*blotch));
return tone*(.64+.32*t+(relief+.062*blotch)*fade);
""",dict(Pigment=vc,UV=uv))
        if key=='GroveTree':
            paint=code(-370,'return UV.y>3.5 ? Tint*Bark : Tissue;',
                       dict(Tint=vc,Bark=albedo,Tissue=paint,UV=uv))
            output(code(370,'return UV.y>3.5 ? normalize(float3(Bump.xy*.88,Bump.z)) : float3(0,0,1);',
                        dict(Bump=bump,UV=uv)),'NORMAL')
        output(paint,'BASE_COLOR')
        output(code(100,'return Colour*(UV.y<1.5?.21:(UV.y>3.5?0.:.023));',dict(Colour=paint,UV=uv)),'SUBSURFACE_COLOR')
        output(code(190,'return UV.y<1.5?.56:(UV.y>3.5?.82:.69);',dict(UV=uv),True),'ROUGHNESS')
    elif flower:
        out = code(-140,"""
float vein = abs(sin((UV.x-.5)*21.+1.3*sin(UV.y*3.14)));
float blue = saturate((Petal.b-Petal.r)*4.);
float3 pigment = lerp(Petal,Petal*float3(.51,.72,1.22),blue);
float fluting=sin(UV.x*87.+sin(13.*UV.y))*saturate(1.-34.*fwidth(UV.x));
return pigment*(.26+.22*UV.y+.062*vein+.013*fluting);
""",dict(Petal=vc,UV=uv))
        output(variety(out),'BASE_COLOR')
        output(code(120,"return Petal*.34;",dict(Petal=out)),'SUBSURFACE_COLOR')
        output(node('Constant',-380,310,r=.47),'ROUGHNESS')
    elif fruit:
        # UV wraps exactly once. Periodic peel noise has no meridian seam.
        skin = {'Apple':(.295,.19,(.72,.19,.138)),'Lemon':(.492,.55,(.96,.76,.156)),
                'Pear':(.601,.285,(.59,.66,.225))}[key[:-4]]
        rough,pits,rgb = skin
        texture_data = code(-580,"""
float2 p=(UV-.764)/.222;
float a=6.2831853*p.x;
float2 g=float2(p.x*117.,p.y*63.);
float2 cell=floor(g);
cell.x=fmod(cell.x+117.,117.);
float n=frac(sin(dot(cell,float2(42.13,17.72)))*5364.);
float2 f=frac(g)-.5;
float pore=exp(-dot(f,f)*19.)*n;
float spot=smoothstep(.941,.988,n)*(1.-smoothstep(.01,.76,length(f)));
float blush=.5+.26*sin(a*3.+p.y*3.)+.11*sin(a*11.+p.y*5.)+.064*sin(a*35.);
return float3(blush,pore,spot);
""",dict(UV=uv))
        pigment = node('Constant3Vector',-1150,-285,constant=u.LinearColor(*rgb,1))
        weight = node('Constant',-1205,440,r=pits)
        base = """float3 c = pow(max(.0001,Paint),1.18)*Tone*(.94+.23*N.x-.15*N.y);
"""
        if key=='AppleSkin':
            base += 'return lerp(c,float3(.66,.35,.077),.103*N.z+.126*smoothstep(.761,.935,N.x));'
        elif key=='PearSkin':
            base += 'return lerp(c,float3(.16,.06,.009),.69*N.z+.31*smoothstep(.78,.995,N.x));'
        else:
            base += 'return c*(1.-.23*N.y)+.032*N.z;'
        output(variety(code(-196,base,dict(Paint=vc,Tone=pigment,N=texture_data))),'BASE_COLOR')
        output(code(55,'return normalize(float3((frac((UV-.764)/.222*float2(117,63))-.5)*N.y*Depth*2.,1.));',
                    dict(UV=uv,N=texture_data,Depth=weight)),'NORMAL')
        output(code(347,'return R+.109*N.y+.13*N.z;',dict(R=node('Constant',-1145,250,r=rough),N=texture_data),True),'ROUGHNESS')
    graph.recompile_material(mat)
    assert editor.save_loaded_asset(mat,False)
    return mat


materials = {k:surface(k) for k in ['Grove','Silk','LemonSkin','AppleSkin','PearSkin']}
# Share one tree shader across all three ages and all bark finishes.
tree=surface('GroveTree')
for bark in sorted({record['bark'] for record in grove if 'bark' in record}):
    name='M_Grove'+bark
    path=target+'/'+name
    if editor.does_asset_exist(path):
        instance=editor.load_asset(path)
    else:
        instance=u.AssetToolsHelpers.get_asset_tools().create_asset(
            name,target,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    graph.set_material_instance_parent(instance,tree)
    for suffix in ('Color','Normal'):
        texture=editor.load_asset(target+'/'+bark+suffix)
        assert texture and graph.set_material_instance_texture_parameter_value(instance,suffix,texture),name
    graph.update_material_instance(instance)
    assert editor.save_loaded_asset(instance,False)
    materials['Grove'+bark]=instance
surface('LivingLeaf','HydrangeaLeaf')
surface('LivingWood','AppleStem')
builder = (root/'Source/ZendGarden/ZendAssets.cpp').read_bytes()+(root/'Source/ZendGarden/Shoots.h').read_bytes()
grove_axes=(root/'Source/ZendGarden/GroveShoots.h').read_bytes()
for key,material in catalogue.items():
    tags=root/'Authoring/Shoots'/(key+'.shoot')
    digest = hashlib.sha256((tags.read_bytes() if tags.exists() else b'')+(art/(key+'.zmesh')).read_bytes()+material.encode()+builder+(grove_axes if material.startswith('Grove') else b'')).hexdigest()
    built[key] = digest
    if last.get(key)==digest and editor.does_asset_exist(target+'/SM_'+key):
        continue
    mesh = u.ZendAssets.import_garden_mesh(key,materials[material])
    assert mesh and editor.save_loaded_asset(mesh,False),key
cache.write_text(json.dumps(built))
u.log('Living botany imported')
