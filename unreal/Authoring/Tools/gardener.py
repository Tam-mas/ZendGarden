"""Garden clothing, leather boots and patterned pond carp. Centimetres."""
from joinery import np, X, Y, Z, sin, cos, pi, surface, bead, tube, box, turn, parts, save
from gauntlets import twill, skin, path

cloth='Canvas'
denim=np.array([.165,.231,.263])
bark=np.array([.285,.141,.083])
leather=np.array([.48,.252,.108])
straw=np.array([.834,.666,.416])
gold=[.95,.745,.39]
ink=[.084,.047,.034]


def finish(name,fish=False):
    for v in parts[cloth][0]:
        v[:,6:8]=0
        if fish:
            # Tail wave has two quadrature weights. Its amplitude falls
            # smoothly to zero behind the gill covers.
            d=np.clip((5-v[:,1])/24,0,1)
            v[:,6]=d*d*sin(4*d)
            v[:,7]=d*d*cos(4*d)
        v[:,:3]*=.01
    return save(name)


def garment(profile,color,fold=.27):
    z,w,d=path(profile,37).T[:,:,None]
    a=np.linspace(0,2*pi,41)[None,:]
    wrinkle=fold*(.57*cos(7*a+.11*z)+.34*sin(4*a+.97*z)+sin(2*a+z*.37))
    p=np.stack([(w+wrinkle)*cos(a),(d+wrinkle)*sin(a),z+.2*wrinkle],-1)
    surface(cloth,p,color*(1+.205*wrinkle)[...,None],wrap=True)


def head():
    # Flared straw hat with tracery around its bound brim, folded ribbon,
    # low bun, a few locks at the nape and an ochre scarf.
    bead(cloth,[0,0,1],[5.5,5,8],skin,20)
    bead(cloth,[0,0,13],[8.16,9.84,11.77],skin,32)
    bead(cloth,[0,-2.14,15],[8.84,9.61,11.22],bark*.69,28)
    bead(cloth,[0,-10.5,9],[5.7,5.1,5.1],bark*.59,24)
    for i in range(-5,6):
        tube(cloth,[[i*1.56,-2,20],[i*1.6,-6,15],[i*1.29,-9.36,10],
                    [i*.81,-10.64,7.77]],.52,bark*(.7+.022*i),8)
    for s in [-1,1]:
        bead(cloth,[s*7.8,-.3,11],[1.44,1.2,2.6],skin*.93)
        bead(cloth,[s*3.35,8.85,13.2],[1.36,.36,.46],ink)
        tube(cloth,[[s*1.75,9.64,14.45],[s*3.6,8.94,14.92],[s*5.29,7.51,14.7]],.21,bark,8)
    bead(cloth,[0,9.21,11.61],[1.37,1.72,2.18],skin*.95)
    tube(cloth,[[-2.13,8.65,8.39],[0,8.9,8.08],[2.13,8.65,8.39]],.235,[.57,.23,.18])
    turn(cloth,[0,0,0],[(0,17),(9,17),(19,16),(21,15.51),(21,16.1),(10,17.94),
                        (9.81,23.6),(8.75,26.37),(5,26.84),(0,26.8)],straw,72)
    for i in range(16):
        r=10+i*.72
        z=17.95-(r-10)*.167
        turn(cloth,[0,0,0],[(r-.17,z-.08),(r,z+.135),(r+.16,z-.06)],straw*(.81+i%2*.14),72)
    turn(cloth,[0,0,0],[(9.97,18.13),(10.22,18.3),(10,21.6),(9.64,21.8)],twill,60)
    turn(cloth,[0,0,0],[(20.9,15.36),(21.23,15.4),(21.22,16.13),(20.94,16.19)],leather,72)
    bead(cloth,[-10,-2,19.4],[1.27,2.62,1.5],leather)
    return finish('Portrait')


def tailor():
    kit=head()
    garment([[-9,1,1],[-7,16,11],[0,18,12],[18,15.6,10.2],[33,18,12.47],
             [42,20.7,11.6],[49,19,9.3],[53,8,6],[54,1,1]],twill,.43)
    garment([[-10,2,2],[-9,19,13],[1,18.9,12.6],[11,17.6,11.52]],denim,.19)
    garment([[8,17.8,11.8],[9,18.1,12.3],[13,17,11.68],[14,16.7,11.54]],leather,.065)
    garment([[49,7,6],[50,9.82,9.71],[53,9.22,9.11],[55.4,7.27,7.18]],np.array([.76,.31,.133]),.25)
    # Cross-back suspenders and tool apron.
    box(cloth,[0,11,24],[23,3.92,28],denim,1.45)
    box(cloth,[0,13,28],[16,1.3,10],denim*1.26,.5)
    for s in [-1,1]:
        tube(cloth,[[12*s,-8.61,12],[0,-12.6,34],[-11.6*s,-9.4,47],[-12*s,0,52],
                    [-11*s,8.02,47],[-9*s,12,36]],1.57,denim*1.21)
        bead(cloth,[9*s,13,36],.81,gold)
        box(cloth,[s*16,-6,5],[7.85,9.25,14.1],leather,1.8)
        box(cloth,[s*16,-10.21,9],[7.9,2.2,6],leather*1.24,.97)
        bead(cloth,[s*16,-11.44,8.2],.61,gold)
    kit.update(finish('Apron'))
    # Joint origins at the proximal end. Local down follows the limb.
    for name,r,colour in [('Thigh',9.2,denim),('Calf',7.42,denim),('Arm',7.4,twill)]:
        garment([[-42,.52,.5],[-40,r*.66,r*.69],[-34,r*.79,r*.88],
                 [-23,r*.91,r*.96],[-5,r,r*1.08],[0,r*.94,r*.94],
                 [4,r*.7,r*.72],[6,.3,.3]],colour,.33)
        if name=='Calf':
            garment([[-39,5,5],[-35,6.6,6.6],[-24,7.81,8.11],[-22,7.9,8.29]],bark,.17)
            garment([[-24,8,8.32],[-23,8.52,8.61],[-21,8.12,8.52]],leather,.04)
        kit.update(finish(name))
    box(cloth,[0,5,-8.3],[13,26,3.2],ink,1.3)
    bead(cloth,[0,5,-4.4],[6.62,13.52,5.13],bark,24)
    bead(cloth,[0,0,0],[6.92,7.52,7.2],bark,22)
    for i in range(4):
        tube(cloth,[[-4,5+i,-i],[0,6.8+i,-i+.79],[4,5+i,-i]],.32,leather)
    kit.update(finish('Boot'))
    return kit


def koi(index):
    ivory=np.array([1.,.975,.845])
    red=np.array([1.,.269,.057]) if index!=1 else np.array([1.,.742,.125])
    y,r=path([[-18,.13],[-13,.83],[-9,1.17],[-3,2.78],[3,3.32],[8,3.01],[12,1.77],[13,.37]],67).T[:,:,None]
    a=np.linspace(0,2*pi,39)[None,:]
    x=r*cos(a)
    z=-1.04*r*sin(a)
    field=cos(.63*y+index*5)+sin(.7*x-.3*y)+.56*cos(z*1.81+x)
    colour=np.where(field[...,None]>.14-index*.43,red,ivory)
    if index==2:colour=np.where((field<-.93)[...,None],[.085,.13,.21],colour)
    scales=.062*cos(y*5.6+cos(11*a))+.037*sin(23*a)
    surface(cloth,np.stack([x,y+x*0,z],-1),colour*(.98+scales+.041*z)[...,None],wrap=True)
    for side in [-1,1]:
        bead(cloth,[side*2.26,10.43,.84],[.54,.65,.57],ivory)
        bead(cloth,[side*2.5,10.52,1.04],.48,ink)
        tube(cloth,[[1.2*side,12.23,-.4],[1.69*side,12,-.8],[2.33*side,11.42,-1.1]],.088,ivory,6)
        for i in range(12):
            t=i/11
            c=ivory*(.83+.17*(i%2))
            tube(cloth,[[0,-12,0],[0,-15,side*(.2+1.52*t)],
                 [0,-17-3*t,side*(.25+3.46*t)]],.23,c,5)
            tube(cloth,[[2.35*side,5,-.81],[side*(3.86+t*1.97),1.44+t*2.6,-1.11],
                 [side*(4.35+t*2.33),-1.37+3.98*t,-.89]],.31,c,5)
    return finish('Koi'+str(index),True)


def workshop():
    return {**tailor(),**koi(0),**koi(1),**koi(2)}
