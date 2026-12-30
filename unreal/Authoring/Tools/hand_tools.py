"""First-person implements. Local +Y points away from the gardener. Dimensions in m."""
import json
from joinery import (root,np,sin,cos,pi,X,Y,Z,turn,tube,rod,bead,surface,save,unit,beam,box)

metal,oak='Metal','Oak'
gold=(.83,.54,.23)
edge=(.88,.91,.87)
steel=(.32,.38,.39)
gun=(.13,.16,.17)
jade=(.12,.38,.31)
oxblood=(.54,.129,.073)
tools={}


def finish(name):
    tools.update(save('Hand'+name))


def ring(at,r,t,c,axis=Z):
    turn(metal,at,[(r+t*cos(a),t*sin(a)) for a in np.linspace(0,2*pi,11)],c,48,axis)


# Enamel can. Rolled seams, inset well, riveted bail and drilled brass rose.
turn(metal,0,[(0,-.085),(.094,-.085),(.099,-.081),(.1,-.077),(.101,.056),(.10,.062),
             (.092,.069),(.073,.078),(.061,.08),(.057,.078),(.056,.074),(.056,.054),
             (.092,.049),(.094,-.079),(0,-.079)],jade,80)
for z in (-.078,-.062,.04,.055):ring(Z*z,.100,.0023,gold if z==-.078 else jade)
ring(.078*Z,.059,.0026,gold)
rod(metal,.027*Z,.029*Z,.092,(.034,.125,.132),64)
t=np.linspace(0,pi,41)
tube(metal,np.stack([0*t,.086*cos(t),.068+.103*sin(t)],-1),.006,gold)
tube(oak,np.stack([0*t,.086*cos(t),.068+.103*sin(t)],-1)[13:28],.011,.83,20)
for s in (-1,1):
    box(metal,(0,s*.091,.064),(.026,.01,.029),jade)
    bead(metal,(0,s*.097,.065),.004,gold)
tube(metal,np.stack([0*t,-.096-.057*sin(t),-.002+.055*cos(t)],-1),.008,jade)
for a in np.linspace(0,2*pi,32,endpoint=False):
    bead(metal,(.101*cos(a),.101*sin(a),.027),.0019,gold)
spout=np.array([0,.077,-.037])
axis=unit(np.array([0,.198,.149]))
turn(metal,spout,[(.031,0),(.03,.03),(.016,.19),(.013,.246),(.011,.25)],jade,44,axis)
at=spout+axis*.247
turn(metal,at,[(.015,-.01),(.016,0),(.021,.009),(.034,.021),(.035,.025),
               (.031,.027),(.016,.03),(0,.031)],gold,56,axis)
ring(at+axis*.024,.034,.002,edge,axis)
for count,r in [(1,0),(7,.009),(14,.017),(21,.026)]:
    for a in np.arange(count)*2*pi/count:
        bead(metal,at+axis*(.031-.004*(r/.029)**2)+r*(X*cos(a)+np.cross(axis,X)*sin(a)),.00135,gun,7)
finish('Can')

# Bypass secateurs. The steel leaves meet at a common hinge. One
# polished bevel runs along the inner edge of each forged blade.
for sign,name in [(-1,'Jaw'),(1,'Blade')]:
    path=np.linspace(0,1,32)
    bend=-.009*sin(path*pi)-.014*path
    a=sign*bend
    grip=np.stack([a,-.148*path,.003*sign+path*0],-1)
    tube(metal,grip,.009,steel,20)
    tube(metal,grip[7:],.012,oxblood,24)
    for j in (7,28,30):
        ring(grip[j],.0119,.0013,gold,grip[j]-grip[j-1])
    for j in (10,25):
        bead(metal,grip[j]+Z*.011,(.003,.003,.002),gold)
    q=path[:,None]
    y=.096*q
    z=.003*sign
    # Both cutting faces, spine and ground edge.
    center=sign*(.005+.012*sin(q*pi))-.022*q*q
    w=(.011+.009*sin(q*pi))*(1-q**1.8)+.00015
    for side in (-1,1):
        u=np.linspace(-1,1,9)[None,:]*side
        p=np.stack(np.broadcast_arrays(center+w*u,y,z+side*(.00035+.0024*(1-u*u))),-1)
        colour=np.where((sign*u<-.55)[...,None],edge,steel if sign<0 else (.61,.66,.65))
        surface(metal,p,colour)
    if sign<0:
        rod(metal,-Z*.009,Z*.009,.015,gun,36)
        rod(metal,Z*.009,Z*.012,.010,gold,6)
        rod(metal,Z*.012,Z*.013,.0065,steel)
        box(metal,Z*.013,(.009,.001,.0006),gun)
        phase=np.linspace(0,13*pi,105)
        tube(metal,np.stack([np.linspace(-.02,.02,105),-.069+.005*cos(phase),.005*sin(phase)],-1),.0015,edge,7)
    finish(name)

for name in ('Trowel','Rake','Hoe','Fork'):
    h=.18 if name in ('Trowel','Fork') else .39
    rod(oak,(0,-.165,0),(0,h,0),.014,.85,28)
    for y in (-.16,-.04,h-.022,h):
        ring((0,y,0),.014,.0016,gold,Y)
    rod(metal,(0,h-.02,0),(0,h+.022,0),.015,steel)
    if name=='Trowel':
        u,t=np.meshgrid(np.linspace(-1,1,17),np.linspace(0,1,26))
        w=(.018+.042*sin(t*pi)**.65)*(1-.97*t**6)
        blade=np.stack([u*w,h+.014+t*.16,w*.49*u*u-.014*sin(t*pi)],-1)
        surface(metal,blade,(.58,.61,.62))
        surface(metal,blade[:,::-1]-Z*.001,steel)
        for s in (-1,1):tube(metal,blade[:,0 if s<0 else -1],.001,edge)
    elif name=='Hoe':
        beam(metal,(0,h,0),(0,h+.062,-.04),.016,c=gun)
        box(metal,(0,h+.061,-.075),(.153,.006,.09),steel,r=.002)
        box(metal,(0,h+.061,-.12),(.153,.005,.006),edge)
    else:
        w=.115 if name=='Rake' else .04
        box(metal,(0,h+.02,0),(2*w+.013,.016,.014),gun)
        for x in np.linspace(-w,w,13 if name=='Rake' else 4):
            tube(metal,[(x,h+.02,0),(x,h+.042,-.006),(x,h+.064,-.025),(x,h+.082,-.063)],.0047,steel)
    finish(name)

# Willow gathering trug with alternating over-under canes.
a=np.linspace(0,2*pi,241)
for i in range(17):
    r=.088+.0028*i+.0024*cos(a*20+pi*i)
    tube(oak,np.stack([r*cos(a),r*sin(a)*1.28,a*0-.072+.006*i],-1),.0033,.76+.012*i,6)
for t in np.arange(40)*pi/20:
    rod(oak,(.085*cos(t),.109*sin(t),-.072),(.135*cos(t),.173*sin(t),.026),.003,.8,6)
rod(oak,-Z*.072,-Z*.067,.104,.69,36)
tube(oak,np.stack([.134*cos(a),.171*sin(a),a*0+.027],-1),.006,.9)
tube(oak,np.stack([.134*cos(a[:121]),a[:121]*0,.02+.165*sin(a[:121])],-1),.008)
finish('Trug')
from gauntlets import tailoring
from gardener import workshop
tools.update(tailoring())
tools.update(workshop())
(root/'Content/Garden/hand_tools.json').write_text(json.dumps(tools,indent=2)+'\n')
