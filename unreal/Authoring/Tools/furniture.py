"""Hand-built shop catalogue. Dimensions in metres, faces towards -Y."""
import json
import re
from joinery import (np,root,rng,rand,pi,sin,cos,X,Y,Z,sides,
                     box,beam,bead,turn,rod,tube,surface,save)

wood,oak,stone,clay,soil,metal,plain = 'Cedar','Oak','Granite','Terracotta','Loam','Metal','Plumage'
brass = (.58,.286,.057)
iron = (.065,.076,.073)
sage = (.031,.101,.076)
ivory = (.86,.76,.55)
steel = (.46,.51,.49)
moss = (.41,.54,.29)
catalogue = {k:(name,int(price)) for name,price,k in re.findall(
    r'"name":"([^"]+)",\s*"price":(\d+),\s*"kind":"([^"]+)"',(root.parent/'scripts/catalogue.gd').read_text())}
source = root/'Source/ZendGarden'
specs = (source/'StarterState.h').read_text().split('ObjectSpec Objects[]={')[1].split('};')[0]
old = re.findall(r'\{"([^"]+)","([^"]+)"',specs)
ids = 'pot chair bath stone bench lantern hive bird_feeder rain_barrel compost_bays insect_hotel mulch_bin trellis_screen worm_farm fountain pond'.split()
assert len(old)==len(ids)
# X depth radius, Y width radius, height in Unreal centimetres.
sizes = dict(arbor=(42,112,254),pergola=(195,172,274),greenhouse=(148,177,287),
    sign=(17,69,149),potting_bench=(36,83,160),raised_bed=(55,109,35),gazebo=(190,190,359),
    arched_bridge=(74,186,126),garden_swing=(85,136,224),shade_canopy=(146,177,256),
    cold_frame=(49,85,75),wide_bowl=(41,41,30),large_planter=(51,51,73),herb_trough=(32,76,85),
    hanging_basket=(38,43,199),vertical_planter=(34,69,186),harvest_table=(48,94,103),
    nursery_shelf=(34,83,164),wind_chime=(34,49,193),tiered_planter=(71,87,104),
    path_lantern=(17,17,55),garden_lamppost=(25,25,251),garden_floodlight=(28,40,139),
    reserve_tank=(64,64,166),planter_drip=(37,48,58),soaker_controller=(25,32,106))
assert catalogue.keys()==(set(ids)-{'chair'})|sizes.keys()
keys = dict(zip(ids,[k for _,k in old]))
keys.update({k:'Kit'+k.title().replace('_','') for k in sizes})
keys['pergola']='Pergola'
keys['potting_bench']='PottingBench'
groups = {'PondBank':list(json.loads((root/'Content/Garden/pond.json').read_text()))}
materials = {}


def finish(k):
    key = keys.get(k,k)
    part = save(key)
    groups[key] = list(part)
    materials.update(part)


def ring(m,at,r,t,c=1,axis=Z):
    turn(m,at,[(r+t*cos(a),t*sin(a)) for a in np.linspace(0,2*pi,11)],c,52,axis)


def pin(p,r=.009):
    bead(metal,p,(r,r*.52,r),brass)


def pot(x,y,z,r,h,mat=clay,c=1,style=0):
    profile = [(0,0),(.56,0),(.62,.02),(.64,.06),(.61,.09),(.67,.12),
               (.85,.64),(.9,.76),(.91,.79),(.98,.8),(1,.84),(1,.965),(.97,1),
               (.91,1),(.88,.97),(.87,.81),(.54,.13),(0,.13)]
    turn(mat,(x,y,z),[(r*a,h*b) for a,b in profile],c,64,flutes=16 if style else 0)
    for w,l in [(.795,.907),(.74,.89),(.935,1)]:
        ring(mat,(x,y,z+h*w),r*l,r*.023,c)
    rod(soil,(x,y,z+.81*h),(x,y,z+.89*h),r*.867,.81,48)
    for _ in range(36):
        a,d = rand(0,6.28),r*rand(.22,.83)
        bead(stone,(x+d*cos(a),y+d*sin(a),z+.89*h),r*rand(.012,.046),rand(.12,.62),6)


def rosette(x,y,z,r):
    for i in range(21):
        a = i*2.4
        t = i/21
        d = r*(1-t*.74)
        u,v = np.meshgrid(np.linspace(-1,1,6),np.linspace(0,1,8))
        w = r*(.26-.13*t)*(.01+sin(pi*v)**.74)*u
        p = np.stack([x+v*d*cos(a)-w*sin(a),y+v*d*sin(a)+w*cos(a),
                      z+r*(v*(.25+.97*t)+.12*u*u*sin(v*pi)+.07*sin(v*4))],-1)
        color = (.46+.54*v[...,None])*rng.choice([[.14,.34,.22],[.21,.38,.24],[.19,.33,.31]])
        color[-1] = [.56,.21,.135]
        surface(plain,p,color)
        surface(plain,p[::-1],color[::-1]*.66)


pot(0,0,0,.245,.43)
# Pressed leaf frieze below a double rolled rim.
for a in np.arange(32)*pi/16:
    bead(clay,(.202*cos(a),.202*sin(a),.273),(.011,.011,.027),.88)
finish('pot')
turn(clay,(0,0,0),[(0,0),(.18,0),(.19,.035),(.2,.042),(.28,.083),(.355,.154),
                    (.393,.226),(.397,.27),(.409,.281),(.403,.299),(.38,.3),(.37,.26),(.15,.05),(0,.05)],N=80)
for z,r in [(.223,.391),(.207,.384),(.27,.395)]:
    ring(clay,(0,0,z),r,.007,.67)
rod(soil,(0,0,.199),(0,0,.256),.373,.81,64)
for x,y,r in [(-.16,-.03,.186),(.17,.06,.155),(.04,-.195,.106),(-.055,.218,.083)]:
    rosette(x,y,.255,r)
finish('wide_bowl')


def seat(width,z=0,swing=False):
    # Cupped seat and fan of individually raked back splats.
    for i,y in enumerate(np.linspace(-.232,.2,7)):
        box(wood,(0,y,z+.434+.021*((y-.023)*4)**2),(width-.04,.066,.043),r=.009)
    for s in sides:
        x = s*(width*.5-.052)
        if not swing:
            beam(oak,(x,-.225,z),(x,-.197,z+.632),.068)
            beam(oak,(x,.272,z),(x,.18,z+.414),.068)
            for y in [-.22,.265]:
                box(metal,(x,y,z+.023),(.073,.079,.046),iron)
        else:
            beam(oak,(x,-.206,z+.368),(x,-.197,z+.632),.06)
        beam(oak,(x,.17,z+.36),(x,.272,z+.97),.07)
        box(oak,(x,0,z+.386),(.074,.54,.071))
        box(wood,(x,-.023,z+.646),(.101,.574,.049),r=.016)
        beam(wood,(x,-.177,z+.491),(x,-.04,z+.634),.039)
        for h in [.39,.58]:
            pin((x,-.27 if h<.5 else -.235,z+h),.012)
    box(oak,(0,-.2,z+.377),(width-.1,.068,.082))
    box(oak,(0,.167,z+.38),(width-.1,.07,.08))
    box(wood,(0,.18,z+.513),(width-.106,.044,.063))
    n = round((width-.2)/.087)
    for i,x in enumerate(np.linspace(-1,1,n)):
        a = x*(width-.244)/2
        beam(wood,(a,.182,z+.514),(a,.252,z+.912),.068,.034)
        pin((a,.16,z+.519),.006)
    box(wood,(0,.247,z+.903),(width-.024,.084,.105),r=.017)
    for x in [-1,1]:
        pin((x*(width/2-.05),.204,z+.903),.013)
    box(metal,(0,.203,z+.901),(.152,.007,.047),brass)
    for i in sides:
        pin((.065*i,.198,z+.901),.004)


seat(.632)
finish('chair')
seat(1.96)
finish('bench')
seat(1.613,-.021,True)
for s in sides:
    x = s*1.096
    for d in sides:
        beam(oak,(x,d*.75,0),(x,0,2.116),.108,.11)
        beam(wood,(x,d*.215,1.55),(x*.7,0,2.11),.076)
        rod(metal,(s*.77,d*.212,.61),(s*.84,0,2.072),.009,iron)
        ring(metal,(s*.77,d*.212,.65),.036,.007,brass,Y)
    box(wood,(x,0,.626),(.134,1.202,.084))
    box(metal,(x,0,2.126),(.194,.168,.171),iron)
box(wood,(0,0,2.13),(2.63,.151,.165),r=.014)
finish('garden_swing')


def pedestal(h):
    turn(stone,(0,0,0),[(r,z*h) for r,z in [(0,0),(.265,0),(.275,.015),(.275,.068),
        (.233,.102),(.228,.15),(.153,.19),(.165,.224),(.126,.258),(.088,.59),
        (.091,.72),(.118,.756),(.124,.806),(.16,.83),(.16,.925),(.207,1),(0,1)]],.78,96,flutes=12)
    for z,r in [(.22,.158),(.255,.131),(.75,.12),(.84,.165)]:
        ring(stone,(0,0,z*h),r,.013,.8)


def bowl(r,z,d):
    turn(stone,(0,0,z),[(a*r,b*d) for a,b in [(0,0),(.34,0),(.42,.085),(.69,.218),(.86,.462),
        (.947,.678),(.956,.778),(.99,.81),(1,.9),(.991,.96),(.968,1),(.918,.992),
        (.902,.93),(.881,.805),(.83,.64),(.716,.492),(.498,.34),(.1,.307),(0,.307)]],.97,100)
    ring(stone,(0,0,z+d*.74),r*.949,.011,.61)
    turn('PondWater',(0,0,z+d*.829),[(.9*r,0),(0,0)],(.3,.59,.12),100)


pedestal(.744)
bowl(.493,.737,.26)
finish('bath')
bowl(.918,0,.339)
pedestal(.718)
bowl(.458,.695,.212)
turn(metal,(0,0,.78),[(0,0),(.079,0),(.05,.14),(.022,.178),(.03,.19),(.021,.2)],brass)
for i in range(24):
    a = i*pi/12
    t = np.linspace(0,1,15)
    r = .392+.214*t
    tube('PondWater',np.stack([r*cos(a),r*sin(a),.855+.134*t-.71*t*t],-1),rand(.006,.015),(.42,.8,.1))
    ring('PondWater',(r[-1]*cos(a),r[-1]*sin(a),.282),rand(.029,.079),.003,(.8,.5,.2))
    if i%3==0:
        tube('PondWater',np.stack([.209*t*cos(a),.209*t*sin(a),.949+.444*t-.527*t*t],-1),.007,(.5,.9,.1))
finish('fountain')
for j in range(3):
    start = -.602
    for end in list(np.sort(rand(-.42,.38,1 if j!=1 else 2)))+[.602]:
        box('Slate',((start+end)/2,(j-1)*.401,.028), (end-start-.009,.393,rand(.05,.061)),rng.choice([[.68,.8,.9],[1,.87,.77],[.72,.75,.78]]),.019)
        start = end
finish('stone')

def lamp(z,r,m):
    # Faceted housing, pierced grille and swept eaves.
    turn(m,(0,0,z),[(r*a,r*b) for a,b in [(0,-1),(.65,-1),(1,-.77),(1,-.61),(.79,-.55),
         (.8,.59),(1.27,.59),(1.28,.69),(1.17,.7),(.66,.94),(.34,1.24),(.17,1.36),(0,1.4)]],
         iron if m==metal else .71,8,phase=pi/8)
    turn('Glow',(0,0,z),[(.827*r,-.55*r),(.827*r,.588*r)],ivory,8,phase=pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        x,y = .815*r*cos(a),.815*r*sin(a)
        rod(m,(x,y,z-.61*r),(x,y,z+.63*r),r*.093,iron if m==metal else .62)
        rod(metal,(x*.997,y*.997,z-r*.18),(y*-.705+x*.705,x*.705+y*.705,z+r*.34),r*.028,brass)
    for h in [-.475,.48]:
        ring(metal,(0,0,z+h*r),r*.826,r*.031,brass)
    bead(metal,(0,0,z+1.42*r),r*.148,brass)


turn(stone,(0,0,0),[(0,0),(.188,0),(.195,.064),(.109,.118),(.133,.159),(.092,.204),
                     (.078,.457),(.098,.488),(.103,.535),(.146,.58),(0,.62)],.81,8,phase=pi/8)
lamp(.73,.154,stone)
finish('lantern')
for k,h,r in [('path_lantern',.359,.121),('garden_lamppost',2.202,.19)]:
    turn(metal,(0,0,0),[(0,0),(.135,0),(.132,.056),(.087,.094),(.083,h*.49),
         (.051,h*.56),(.043,h-r),(.071,h-r*.92),(0,h-r*.92)],sage,48,flutes=12)
    for z,w in [(.068,.121),(h*.49,.084),(h-r,.063)]:
        ring(metal,(0,0,z),w,.008,brass)
    lamp(h,r,metal)
    finish(k)
rod(metal,(0,0,0),(0,0,1.069),.034,sage)
rod(metal,(0,0,0),(0,0,.062),.189,iron)
for s in sides:
    x = s*.182
    beam(metal,(0,0,.867),(x,0,1.12),.057,c=iron)
    turn(metal,(x,.12,1.176),[(0,0),(.087,0),(.104,.023),(.148,.19),(.152,.241),(.141,.261),(.126,.26),(.11,.19)],sage,48,-Y+.48*Z)
    rod('Glow',(x,-.052,1.259),(x,-.07,1.268),.117)
    for h in [.024,.05,.076,.102]:
        ring(metal,(x,.12-h,1.176+h*.48),.106+h*.26,.008,iron,-Y+.48*Z)
finish('garden_floodlight')


def gable(x,y,z,w,d,h,m='Slate'):
    for s in sides:
        a = np.array([s*w/2,0,-h])
        axes = np.array([a/np.linalg.norm(a),Y*s,np.cross(a/np.linalg.norm(a),Y*s)])
        box(m,(x+s*w/4,y,z+h/2),(np.linalg.norm(a)+.018,d,.036),axes=axes)
        for side in sides:
            beam(wood,(x,y+side*d/2,z+h),(x+s*w/2,y+side*d/2,z),.056,.043)
        for i in range(1,6):
            v = .5-i/6
            beam(metal,(x,y+v*d,z+h+.026),(x+s*w/2,y+v*d,z+.025),.013,c=iron)
    rod(metal,(x,y-d/2-.028,z+h+.015),(x,y+d/2+.028,z+h+.015),.028,sage)


def planks(x,y,z,w,d,n,t=.044,m=wood):
    for yy in np.linspace(-.5,.5,n)*(d-d/n):
        box(m,(x,y+yy,z-t/2),(w,d/n-.005,t))


def binbox(x,y,z,w,d,h,n,fill=True):
    for s in sides:
        for l in range(n):
            mid = z+h*(l+.5)/n
            box(wood,(x,y+s*(d/2-.022),mid),(w-.054,.044,h/n-.006))
            box(wood,(x+s*(w/2-.022),y,mid),(.044,d-.06,h/n-.006))
        for j in sides:
            xx = x+j*(w/2-.032)
            box(oak,(xx,y+s*(d/2-.031),z+h/2),(.078,.077,h+.015))
            if s==-1:
                for k in [.045,h-.045]:
                    pin((xx,y-d/2-.009,z+k))
        box(wood,(x,y+s*(d/2-.022),z+h),(w+.039,.081,.043))
        box(wood,(x+s*(w/2-.023),y,z+h),(.083,d-.13,.044))
    if fill:
        box(soil,(x,y,z+h-.087),(w-.073,d-.074,.081),.8)
        for _ in range(int(w*d*100)):
            bead(stone,(x+rand(-1,1)*(w/2-.069),y+rand(-1,1)*(d/2-.069),z+h-.047),
                 rand(.005,.02),rand(.13,.52),6)


binbox(0,0,0,2.11,1,.32,3)
finish('raised_bed')
binbox(0,0,0,.956,.956,.69,6)
for z in [.093,.555]:
    for s in sides:
        box(metal,(0,s*.493,z),(.99,.018,.046),iron)
        box(metal,(s*.492,0,z),(.018,.989,.046),iron)
        pin((s*.434,-.508,z),.015)
finish('large_planter')
for i in range(3):
    x = (i-1)*1.116
    binbox(x,0,0,1.073,1.106,.925,7,i!=1)
    box(metal,(x,-.578,.779),(.26,.022,.092),iron)
    for j in range(i+1):
        box(metal,(x+.041*(j-i/2),-.594,.78),(.012,.008,.056),brass)
    if i==1:
        planks(x,0,.97,1.077,1.185,8)
        box(metal,(x,-.491,1.012),(.26,.027,.08),sage)
finish('compost_bays')
binbox(0,0,0,.974,.79,.82,7)
for i in range(258):
    x,y = rand(-.418,.418),rand(-.31,.31)
    bead(wood,(x,y,.78+rand(0,.055)),(.038,.018,.008),rng.choice([.45,.82,1]),6)
finish('mulch_bin')
for s in sides:
    for j in sides:
        box(oak,(j*.338,s*.343,.151),(.071,.073,.302))
for i in range(3):
    z = .242+i*.187
    box(metal,(0,0,z),(.793,.761,.166),sage,.036)
    box(metal,(0,0,z+.068),(.827,.783,.046),iron,.019)
    box(wood,(0,-.404,z),(.418,.045,.044))
    for x in sides:
        pin((x*.158,-.428,z))
planks(0,0,.851,.906,.808,7,.065)
rod(metal,(0,-.375,.215),(0,-.457,.215),.026,brass)
finish('worm_farm')
for s in sides:
    box(oak,(s*.246,0,.125),(.081,.644,.25))
for i in range(3):
    z = .306+i*.171
    box(wood,(0,0,z),(.633,.594,.16))
    box(metal,(0,0,z-.071),(.638,.601,.021),sage)
    for s in sides:
        box(metal,(s*.273,-.308,z),(.044,.021,.16),brass)
        pin((s*.273,-.317,z+.044))
    box(oak,(0,-.314,z),(.205,.056,.032))
box(wood,(0,-.317,.229),(.72,.16,.038))
box(metal,(0,-.302,.263),(.298,.024,.036),iron)
for i in range(4):
    box(wood,(0,0,.746+i*.039),(.614-.151*i,.593,.041))
gable(0,0,.733,.732,.719,.18)
finish('hive')
box(oak,(0,0,.663),(.105,.105,1.326))
for s in sides:
    beam(wood,(0,0,.974),(s*.311,0,1.236),.061)
    for j in sides:
        box(wood,(s*.29,j*.26,1.352),(.039,.039,.364))
    box(wood,(0,s*.318,1.266),(.714,.034,.065))
planks(0,0,1.246,.732,.677,6)
gable(0,0,1.495,.86,.788,.17)
for i in range(389):
    x,y = rand(-.265,.265),rand(-.212,.212)
    bead(plain,(x,y,1.249+.013*rand(0,1)),(.01,.006,.005),rng.choice([ivory,brass,iron]),6)
finish('bird_feeder')
for s in sides:
    box(oak,(s*.464,0,.777),(.082,.345,1.554))
    box(metal,(s*.464,0,.122),(.09,.354,.244),sage)
box(oak,(0,.124,1.025),(.93,.062,.966))
for i in range(5):
    box(wood,(0,0,.532+i*.247),(.908,.389,.036))
    if i==4:
        break
    for j in range(17):
        for u in range(4):
            x = (j-8)*.049+u%2*.017
            y = -.178+rand(-.029,.013)
            z = .578+.052*u+i*.247
            r = rand(.017,.026)
            turn(wood if (j//6+i)%2 else oak,(x,y,z),[(r*.56,.065),(r*.56,0),(r,0),(r,.236)],rand(.66,1),10,Y)
            rod(plain,(x,y+.018,z),(x,y+.023,z),.58*r,.023,8)
    for s in sides:
        box(wood,(s*.149,0,.656+i*.247),(.022,.398,.24))
gable(0,0,1.524,1.104,.491,.297)
finish('insect_hotel')

def lattice(x,y,z,w,h):
    for s in sides:
        for a in np.arange(-w/2-h*.52,w/2+h*.52,.24):
            lo,hi = max(-h/2,-w/2-a),min(h/2,w/2-a)
            if hi-lo>.06:
                beam(wood,(x+s*(a+lo),y+.013*s,z+lo),(x+s*(a+hi),y+.013*s,z+hi),.031,.021)
        box(oak,(x+w/2*s,y,z),(.072,.086,h+.072))
        box(oak,(x,y,z+h/2*s),(w,.086,.072))


for i in [-1,0,1]:
    lattice(i*.805,0,1.035,.78,1.623)
    x = .4+i*.805
    box(wood,(x,0,.944),(.083,.114,1.888))
    box(metal,(x,0,1.911),(.119,.132,.072),sage)
box(wood,(-1.205,0,.944),(.083,.114,1.888))
box(metal,(-1.205,0,1.911),(.119,.132,.072),sage)
finish('trellis_screen')
for s in sides:
    for y in sides:
        beam(wood,(.754*s,0,1.824),(.925*s,y*.286,1.824),.072)
        beam(wood,(.754*s,0,.212),(.925*s,y*.286,.212),.072)
    lattice(.77*s,0,1.04,.344,1.735)
    for j in sides:
        box(oak,(s*.925,j*.29,.942),(.099,.104,1.884))
        box(metal,(s*.925,j*.29,.116),(.106,.111,.232),sage)
        for r in [.85,.969]:
            tube(wood,[(r*cos(a),s*.29,1.822+r*.659*sin(a)) for a in np.linspace(0,pi,65)],.046)
for a in np.linspace(0,pi,15):
    rod(wood,(.924*cos(a),-.41,1.826+.6*sin(a)),(.924*cos(a),.41,1.826+.6*sin(a)),.033)
finish('arbor')
for s in sides:
    for j in sides:
        x,y = s*1.28,j*1.62
        box(oak,(x,y,1.227),(.149,.149,2.454))
        box(stone,(x,y,.152),(.241,.241,.304))
        box(metal,(x,y,.32),(.176,.176,.086),sage)
        for dx,dy in [(-s*.58,0),(0,-j*.58)]:
            beam(wood,(x,y,1.803),(x+dx,y+dy,2.389),.102)
    for j in sides:
        box(wood,(0,1.62*s+j*.113,2.383),(3.406,.071,.209))
for x in np.linspace(-1.53,1.53,9):
    box(wood,(x,0,2.549),(.089,3.89,.157))
    for j in sides:
        beam(wood,(x,j*1.69,2.437),(x,j*1.892,2.507),.076)
for y in np.linspace(-1.8,1.8,13):
    box(wood,(0,y,2.668),(3.354,.061,.08))
finish('pergola')
for a in np.arange(6)*pi/3+pi/6:
    u,v = np.array([cos(a),sin(a),0]),np.array([-sin(a),cos(a),0])
    axes = np.array([u,v,Z])
    for i in sides:
        p = 1.422*u+i*.82*v
        if i==1:
            box(oak,p+Z*1.162,(.132,.132,2.324),axes=axes)
            box(stone,p+Z*.172,(.212,.212,.344),axes=axes)
            beam(wood,p+Z*2.326,Z*3.233,.129)
        beam(wood,p+Z*1.878,p-i*.435*v+Z*2.281,.093)
    for h in ([2.29] if abs(u[1])>.8 else [.27,.91,2.29]):
        box(wood,1.422*u+Z*h,(.131,1.666,.094),axes=axes)
    if abs(u[1])<.8:
        for l in np.linspace(-.708,.708,11):
            box(wood,1.422*u+l*v+Z*.591,(.048,.048,.591),axes=axes)
turn(wood,(0,0,0),[(0,0),(1.736,0),(1.736,.12),(0,.12)],1,6)
for i in range(12):
    t = i/12
    z,r = 2.323+.956*t,1.892*(1-t)
    turn('Slate',(0,0,0),[(r*.85,z),(r,z),(r,z+.045),(max(.001,r-.19),z+.137)],.52+i%3*.07,6)
turn(metal,(0,0,3.237),[(.19,0),(.107,.066),(.038,.182),(.063,.231),(.011,.327)],brass)
finish('gazebo')


def deck(x):
    return .36*(1-(x/1.84)**2)


for x in np.linspace(-1.766,1.766,27):
    beam(wood,(x,-.681,deck(x)),(x,.681,deck(x)),.128,.071)
for s in sides:
    for x in np.linspace(-1.661,1.661,9):
        box(oak,(x,s*.639,deck(x)+.419),(.094,.092,.876))
        box(metal,(x,s*.639,deck(x)+.866),(.121,.12,.064),sage)
        pin((x,s*.687,deck(x)+.735),.013)
    for h in [-.052,.326,.776]:
        tube(wood,[(x,s*.64,deck(x)+h) for x in np.linspace(-1.846,1.846,54)],.046)
finish('arched_bridge')
for i in sides:
    for j in sides:
        x,y = i*1.694,j*1.372
        rod(metal,(x,y,0),(x,y,2.312+.21*i*j),.052,sage)
        bead(metal,(x,y,2.313+.21*i*j),.061,brass)
u,v = np.meshgrid(np.linspace(-1,1,51),np.linspace(-1,1,41))
sail = np.stack([u*(1.694-.147*(1-v*v)),v*(1.372-.105*(1-u*u)),
                 2.273+.21*u*v-.177*(2-u*u-v*v)+.009*sin(u*44)*v*v],-1)
for a in [sail,sail[::-1]]:
    surface(stone,a,ivory)
    tube(metal,a[0],.016,brass)
    tube(metal,a[:,0],.016,brass)
finish('shade_canopy')
for s in sides:
    for x in np.linspace(-1.6,1.6,7):
        box(metal,(x,s*1.307,1.029),(.047,.062,2.058),sage)
        beam(metal,(x,0,2.776),(x,s*1.41,1.999),.058,c=sage)
    for y in np.linspace(-1.302,1.302,7):
        h = 2.772-abs(y)*.55
        box(metal,(s*1.604,y,h/2),(.057,.042,h),sage)
    box('Glass',(s*1.604,0,1.027),(.012,2.619,2.054))
    for j in range(16):
        box('Glass',(s*1.604,0,2.076+.044*j),(.012,2.563-.162*j,.044))
    box('Glass',(0,s*1.308,1.027),(3.228,.014,2.05))
    for z in [.337,1.178,2.027]:
        box(metal,(0,s*1.308,z),(3.283,.081,.064),sage)
        box(metal,(s*1.604,0,z),(.081,2.62,.064),sage)
    if s==1:
        box(stone,(0,1.313,.157),(3.32,.137,.314))
    for j in sides:
        if s==-1:
            box(stone,(j*1.086,-1.313,.157),(1.114,.137,.314))
        if j==1:
            continue
        for z in [.506,1.762]:
            box(metal,(s*.514,-1.391,z),(.143,.033,.048),brass)
        for z in [.615,1.497]:
            beam(metal,(s*.51,-1.343,z),(s*1.061,-1.343,z+.427),.024,c=sage)
    box(stone,(s*1.603,0,.157),(.129,2.6,.314))
    beam(metal,(s*.522,-1.353,.391),(s*.522,-1.353,2.049),.061,c=sage)
    beam('Glass',(0,0,2.77),(0,s*1.361,2.015),3.233,.012)
    beam(metal,(0,-1.333,2.032),(s*.522,-1.333,2.032),.058,c=sage)
    rod(metal,(s*.097,-1.39,.914),(s*.097,-1.39,1.107),.017,brass)
    for x in [-1,0,1]:
        pot(x*.995,.755,0,.268,.494)
        rosette(x*.995,.755,.453,.436)
rod(metal,(-1.722,0,2.79),(1.722,0,2.79),.054,sage)
finish('greenhouse')
binbox(0,0,0,1.594,.889,.35,3)
box(wood,(0,.428,.492),(1.6,.05,.297))
for x in np.linspace(-.787,.787,5):
    beam(wood,(x,-.46,.388),(x,.45,.684),.042)
for s in sides:
    beam('Glass',(s*.393,-.458,.389),(s*.393,.445,.678),.76,.012)
    box(wood,(0,s*.453,.538+s*.148),(1.638,.049,.058))
    box(metal,(s*.399,-.47,.404),(.183,.061,.027),brass)
for x in np.linspace(-.596,.596,5):
    rosette(x,.071,.291,.171)
finish('cold_frame')
for s in sides:
    box(oak,(s*.42,0,.65),(.083,.092,1.3))
box(wood,(0,0,1.035),(1.244,.119,.432),r=.036)
box(metal,(0,-.063,1.035),(1.179,.017,.368),sage,.02)
for s in sides:
    for j in sides:
        pin((s*.538,-.073,1.035+j*.129),.014)
for s in sides:
    for i in range(3):
        tube(metal,[(s*(.02+.382*t),-.077,.934+.051*i+.051*sin(t*pi*2)) for t in np.linspace(0,1,26)],.007,brass)
ring(metal,(0,-.082,1.125),.055,.009,brass,Y)
gable(0,0,1.286,1.323,.264,.155)
finish('sign')

def table(w,d,z,shelves):
    for s in sides:
        for j in sides:
            x,y = s*(w/2-.106),j*(d/2-.083)
            box(oak,(x,y,z/2),(.08,.08,z))
            box(metal,(x,y,.039),(.088,.088,.078),sage)
            beam(wood,(x,y,z-.339),(x-.237*s,y,z-.078),.051)
        for h in shelves:
            box(oak,(0,s*(d/2-.082),h-.086),(w-.096,.056,.089))
            box(wood,(s*(w/2-.103),0,h-.086),(.08,d-.063,.089))
            for j in sides:
                pin((j*(w/2-.098),-d/2+.052,h-.089),.012)
    for h in shelves:
        planks(0,0,h,w,d,round(d/.108))


def sprig(x,y,z,r,drape=False):
    # Paired, cupped leaves along individual shoots. Hanging stems turn down
    # outside the rim, so there is no foliage inside the solid pot wall.
    for j in range(13):
        a = j*2.4
        out = X*cos(a)+Y*sin(a)
        side = Y*cos(a)-X*sin(a)
        w = rand(.38,1.08)
        h = rand(.57,1.39)
        def point(t):
            if drape:
                return [x,y,z]+out*r*(1.24*sin(t*1.86)+.13*t)+Z*r*(.44*sin(t*4)-1.17*h*t**3+.234*t)
            return [x,y,z]+r*(out*w*t+Z*h*t*(1.36-.49*t))
        tube(plain,[point(t) for t in np.linspace(0,1,11)],r*.009,(.057,.106,.02),5)
        for t in np.linspace(.15,.98,7):
            for s in sides:
                u,v = np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,6))
                length = (.33-.13*t)*r
                end = s*side+out*.46+Z*(.37 if not drape else -.49)
                p = point(t)+length*(v[...,None]*end+(u*(.016+sin(pi*v))*.387)[...,None]*out+
                                   (.315*sin(v*pi)+u**2*.092*sin(pi*v))[...,None]*Z)
                shade = np.array([.067,.151,.023])*(.64+t*.63)*rand(.66,1.19)
                tint = shade*(.65+.49*v[...,None]+.23*(u==0)[...,None])
                surface(plain,p,tint)
                surface(plain,p[::-1],tint[::-1]*.68)
        if j%3==1:
            tip = point(1)
            for i in range(5):
                bead(plain,tip+r*.054*(X*cos(i*1.257)+Y*sin(i*1.257)),r*.055,(.83,.67,.91),7)
            bead(plain,tip+Z*.026*r,.032*r,brass,7)


# Chiselled stone trough from the earlier furniture studies.
for s in sides:
    box(stone,(s*.397,0,.049),(.169,.506,.1),.56,.022)
    box(stone,(s*.611,0,.285),(.094,.523,.425),.81,.019)
    box(stone,(0,s*.312,.285),(1.325,.106,.425),.81,.021)
    box(stone,(0,s*.31,.474),(1.352,.134,.059),1,.018)
    box(stone,(s*.613,0,.474),(.13,.51,.059),1,.016)
    for i in range(5):
        box(stone,((i-2)*.235,s*.367,.294),(.185,.019,.18),.56,.009)
box(soil,(0,0,.356),(1.157,.547,.111),.76)
for i in [-1,0,1]:
    sprig(.371*i,0,.41,.221)
finish('StoneTrough')


table(1.418,.591,.586,[.206,.586])
binbox(0,0,.582,1.438,.56,.232,2)
for x in [-.467,-.14,.152,.457]:
    sprig(x,0,.766,.196)
finish('herb_trough')
for i in range(3):
    y,h = (i-1)*.449,.109+i*.316
    binbox(0,y,h,1.658,.416,.245,2)
    for x in [-.61,-.202,.205,.61]:
        rosette(x,y,h+.193,.152)
    for s in sides:
        box(oak,(s*.729,y,h/2),(.085,.233,h))
for s in sides:
    beam(wood,(s*.734,-.601,.036),(s*.734,.623,.822),.096)
finish('tiered_planter')
for s in sides:
    box(oak,(s*.598,.16,.914),(.078,.079,1.828))
    box(wood,(s*.598,0,.039),(.112,.644,.078))
    beam(wood,(s*.598,-.266,.06),(s*.598,.16,.518),.043)
for i in range(5):
    z = .365+i*.339
    box(wood,(0,.158,z),(1.322,.049,.188))
    for j in range(4):
        x = (j-1.5)*.301
        pot(x,-.017,z-.136,.138,.237)
        if (i+j)%3!=0:
            sprig(x,-.017,z+.074,.097)
        ring(metal,(x,-.017,z+.04),.127,.011,sage)
finish('vertical_planter')
for k in ['hanging_basket','wind_chime']:
    x = -.307
    rod(stone,(0,0,0),(0,0,.084),.31,.75,48)
    rod(metal,(x,0,0),(x,0,1.598),.039,sage)
    tube(metal,[(x+.2-.2*cos(a),0,1.578+.297*sin(a)) for a in np.linspace(0,pi,42)],.038,sage)
    bead(metal,(.093,0,1.572),.051,brass)
    for z in [.119,.167,1.465]:
        ring(metal,(x,0,z),.042,.009,brass)
    if k=='hanging_basket':
        pot(.093,0,.787,.282,.354,clay,.87,1)
        sprig(.093,0,1.101,.291,True)
        sprig(.093,0,1.097,.175)
        for a in np.arange(3)*pi/1.5:
            rod(metal,(.093+.277*cos(a),.277*sin(a),1.105),(.093,0,1.572),.006,brass)
        for z,r in [(.857,.202),(1.068,.276)]:
            ring(metal,(.093,0,z),r,.011,sage)
    else:
        rod(wood,(.093,0,1.435),(.093,0,1.49),.216,1,48)
        for i in range(8):
            a = pi*i/4
            p = np.array([.093+.175*cos(a),.175*sin(a),1.278])
            rod(metal,p,(.093,0,1.575),.003,iron)
            h = .473+i*.049
            turn(metal,p,[(.021,-h+.12),(.021,-h),(.026,-h),(.026,0),(0,0)],brass,28)
        rod(metal,(.093,0,.297),(.093,0,1.478),.004,iron)
        rod(wood,(.093,0,.875),(.093,0,.926),.156)
        bead(wood,(.093,0,.311),(.072,.022,.136))
    finish(k)


def can(x,y,z):
    p = np.array([x,y,z])
    turn(metal,p,[(0,0),(.112,0),(.12,.006),(.115,.023),(.115,.197),(.12,.203),(.112,.216),
                  (.062,.233),(.062,.22),(.108,.197),(.108,.01),(0,.01)],sage,64)
    for h in [.024,.18,.21]:
        ring(metal,p+Z*h,.115,.004,brass)
    tube(metal,[p+[.112*cos(a),0,.199+.134*sin(a)] for a in np.linspace(0,pi,30)],.013,sage)
    tube(metal,[p+[-.104-.085*sin(a),0,.111+.074*cos(a)] for a in np.linspace(0,pi,30)],.012,sage)
    turn(metal,p+.074*X+.045*Z,[(.034,0),(.012,.285),(.018,.294),(.042,.322),(.044,.332),(0,.332)],sage,32,X+.722*Z)
    rod(metal,p+[.331,0,.231],p+[.344,0,.24],.042,brass,30)


table(1.633,.696,.85,[.192,.85])
for s in sides:
    box(oak,(s*.708,.269,1.166),(.076,.076,.758))
    box(wood,(s*.36,-.284,.756),(.67,.082,.098))
    pin((s*.36,-.331,.758),.024)
for i in range(5):
    box(wood,(0,.292,.93+.122*i),(1.461,.044,.11))
box(wood,(0,.214,1.464),(1.619,.246,.054))
for x in np.linspace(-.558,.54,6):
    pot(x,.17,1.491,.073,.105)
for x in [-.561,-.256]:
    pot(x,0,.85,.135,.212)
can(.318,-.02,.85)
binbox(.128,0,.193,.73,.471,.25,3,False)
finish('potting_bench')
table(1.811,.886,.822,[.214,.822])
for s in sides:
    x = s*.416
    binbox(x,0,.819,.693,.581,.18,2,False)
    for j in sides:
        box(metal,(x,j*.304,.95),(.178,.018,.041),iron)
    for i in range(6):
        for j in range(5):
            p = np.array([x+(i-2.5)*.094,(j-2)*.094,.98+rand(-.023,.018)])
            bead(plain,p,(.052,.053,.051),rng.choice([[.51,.042,.017],[.71,.214,.031],[.314,.471,.062]]))
            rod(oak,p+.043*Z,p+[.009,0,.071],.002)
finish('harvest_table')
table(1.612,.625,1.396,[.209,.603,.997,1.396])
for j in range(4):
    for i in range(6):
        x,y,z = (i-2.5)*.242,(-1)**i*.118,[.209,.603,.997,1.396][j]
        pot(x,y,z,.109,.139)
        if j%2 or i in [0,4]:
            rosette(x,y,z+.124,.108)
finish('nursery_shelf')
for k in ['rain_barrel','reserve_tank']:
    big = k=='reserve_tank'
    r,h = (.603,1.58) if big else (.406,1.031)
    if big:
        profile = [(0,0),(r*.92,0),(r,.054)]
        for z in np.linspace(.106,h-.198,12):
            profile += [(r,z),(.943*r,z+.029),(.943*r,z+.065),(r,z+.083)]
        profile += [(.952*r,h-.066),(.43*r,h),(0,h)]
        turn(metal,(0,0,0),profile,sage,72)
        rod(metal,(0,0,h),(0,0,h+.055),.231,iron,48)
    else:
        # Individually bowed staves and riveted hoops.
        for i in range(28):
            a,t = np.meshgrid((i+np.linspace(.013,.987,6))*pi/14,np.linspace(0,1,15))
            rad = r*(.847+.153*sin(t*pi))
            surface(wood,np.stack([rad*cos(a),rad*sin(a),h*t],-1),rand(.52,1),np.stack([t,a],-1))
        for z in [.057,.24,.742,.949]:
            rad = r*(.85+.153*sin(z*pi))
            turn(metal,(0,0,h*z),[(rad-.021,-.027),(rad+.01,-.027),(rad+.01,.027),(rad-.021,.027)],iron,80)
            for a in np.arange(14)*pi/7:
                bead(metal,((rad+.01)*cos(a),(rad+.01)*sin(a),h*z),.008,brass)
        rod(wood,(0,0,h-.053),(0,0,h+.003),r*.858,1,64)
    rod(metal,(0,-r+.12,.312),(0,-r-.122,.312),.026,brass)
    rod(metal,(0,-r-.113,.312),(0,-r-.113,.226),.023,brass)
    rod(metal,(0,-r-.066,.326),(0,-r-.066,.401),.012,brass)
    ring(metal,(0,-r-.066,.404),.057,.009,sage)
    finish(k)
for k in ['planter_drip','soaker_controller']:
    drip = k=='planter_drip'
    h = .416 if drip else .838
    rod(metal,(0,0,0),(0,0,h),.035,sage)
    box(metal,(0,0,h),(.409,.154,.278),sage,.029)
    box(metal,(0,-.083,h+.023),(.371,.024,.182),iron)
    box(metal,(-.072,-.098,h+.03),(.166,.018,.085),(.33,.483,.36))
    for i in range(5):
        rod(metal,(-.134+.03*i,-.115,h+.029),(-.134+.03*i,-.103,h+.029),.007,iron)
    rod(metal,(.092,-.092,h+.021),(.092,-.13,h+.021),.069,brass,36)
    box(metal,(.092,-.131,h+.021),(.016,.024,.102),iron)
    for s in sides:
        x = .122*s
        rod(metal,(x,0,h-.221),(x,0,h-.121),.031,brass)
        tube(metal,[(x,0,h-.213),(x,0,.109),(x,-.039,.033),(x,-.149,.017)],.013,iron)
    if drip:
        for i in range(6):
            ring(metal,(0,0,.014+.026*i),.323,.014,iron)
        for s in sides:
            for i in range(4):
                rod(metal,(s*.414,-.206+i*.105,.013),(s*.414,-.206+i*.105,.218),.009,iron)
                bead(metal,(s*.414,-.206+i*.105,.22),.022,brass)
    else:
        box(stone,(0,0,.048),(.577,.454,.096))
    finish(k)

table(2.288,.89,.88,[.201,.88])
can(-.918,-.046,.881)
for i,x in enumerate([-.432,-.104,.209,.573,.939]):
    z = .913
    if i==1:
        for s in sides:
            tube(metal,[(x+s*.081,-.264,z),(x+s*.079,-.168,z),(x+s*.014,-.047,z)],.019,sage)
            tube(metal,[(x+s*.014,-.047,z),(x,0,z),(x-s*.043,.084,z),
                        (x-s*.039,.133,z),(x-s*.019,.181,z)],.012,steel)
            bead(metal,(x+s*.081,-.265,z),.018,sage)
        rod(metal,(x,0,z-.014),(x,0,z+.024),.017,brass)
    elif i==4:
        turn(metal,(x,-.176,z+.028),[(0,0),(.032,0),(.032,.173),(.056,.214),(.056,.251),(.047,.25),(0,.237)],iron,32,Y)
        for a in [.02,.031,.042,.174]:
            ring(metal,(x,-.176+a,z+.028),.033,.004,brass,Y)
        rod('Glass',(x,.069,z+.028),(x,.074,z+.028),.047)
    else:
        turn(wood,(x,-.336,z),[(0,0),(.024,0),(.028,.018),(.02,.124),(.025,.158),(.026,.182),(.016,.19),
              (.016,.464 if i else .224),(0,.464 if i else .224)],1,28,Y)
        rod(metal,(x,-.15,z),(x,-.108,z),.023,brass)
        rod(metal,(x,-.109,z),(x,.211,z),.009,steel)
        if i==2:
            box(metal,(x,.21,z),(.269,.031,.033),iron)
            for a in np.linspace(-.121,.121,9):
                beam(metal,(x+a,.21,z),(x+a,.294,z+.04),.009,c=steel)
        elif i==3:
            beam(metal,(x,.205,z),(x,.3,z+.068),.162,.012,steel)
        else:
            u,v = np.meshgrid(np.linspace(-1,1,18),np.linspace(0,1,23))
            p = np.stack([x+.074*u*(.05+sin(v*pi)**.66)*(1.21-.55*v),-.091+.354*v,
                          z+.036*(u*u-.62)*sin(v*pi)+.033*v*v],-1)
            surface(metal,p,steel)
            surface(metal,p[::-1]-.002*Z,steel)
finish('Workbench')

# Append-only save IDs. Generate both runtime lookup and photography manifest.
extra = ['// Generated by furniture.py. Preserve order for existing saves.']
items = []
for k,key in keys.items():
    if k in sizes:
        name,price = catalogue[k]
        x,y,h = sizes[k]
        extra.append(f'    {{"{name}","{key}",{price},{x},{y},{h},false}},')
    else:
        name = old[ids.index(k)][0]
    items.append(dict(name=name,key=key,id=k))
(source/'ExtraObjects.inl').write_text('\n'.join(extra)+'\n')
groups['RaisedBed'] = groups['KitRaisedBed']
header = ['// Generated by furniture.py','#pragma once','#include "CoreMinimal.h"',
          'inline TArray<FString> GardenParts(const FString& Key) {']
for key,parts in groups.items():
    names = ','.join(f'TEXT("{p}")' for p in parts)
    header.append('    if(Key==TEXT("'+key+'"))return {'+names+'};')
header += ['    return {Key};','}']
(source/'Furniture.h').write_text('\n'.join(header)+'\n')
(root/'Content/Garden/furniture.json').write_text(json.dumps(dict(items=items,groups=groups,surfaces=materials),indent=2)+'\n')
