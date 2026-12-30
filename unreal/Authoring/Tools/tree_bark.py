"""Continuous tree surfaces in metres. Keep the original shoot attachment axes."""
import numpy as np
from numpy import sin,cos,pi,exp
from joinery import X,Y,Z,frame,unit

# Existing ProcThreeTree colour and normal pairs. Pigment tints are linear.
def palette(code,kind):
    if code==268:return 'CherryBark',(.88,.83,.69)
    if kind=='fern':return 'WillowBark',(.62,.48,.36)
    if kind in ('palm','fan','fishtail'):return 'MapleBark',(.76,.71,.54)
    if kind in ('banana','papaya'):return 'MapleBark',(.68,.92,.36)
    if code in (78,79):return 'WillowBark',(.98,.65,.52)
    if code in (82,269,271,276):return 'MapleBark',(.71,.71,.60)
    if code in (270,274,224,232):return 'OliveStem',(.77,.74,.61)
    if code in (222,226,231,275):return 'CherryBark',(.97,.92,.76)
    if code in (225,230,272,277):return 'WillowBark',(.94,.81,.72)
    return 'AppleStem',(.95,.95,.87)


def bole(height,r,lean,code,kind,stage):
    """Model root ridges in the trunk skin, with no intersecting root ends."""
    rng=np.random.default_rng(code+153)
    colour=np.array(palette(code,kind)[1])
    buttressed=code in (269,270,277)
    fern=kind=='fern'
    palm=kind in ('palm','fan','fishtail','banana','papaya')
    sides=(64,96,128)[stage] if buttressed else (24,32,48)[stage]
    if palm or fern:sides=(24,24,32)[stage]
    u=np.linspace(0,1,sides+1)[None,:,None]
    a=2*pi*u+code
    if palm or fern:
        # Uneven, slightly tilted leaf scars on a single continuous shaft.
        rings=(14,20,25)[stage]+code%4
        t=np.linspace(0,1,rings*5+1)[:,None,None]
        phase=t*rings+.17*sin(2*a+13*t)+.21*sin(t*29+code)
        scar=exp(-((phase-np.round(phase))/.16)**2)
        if fern:
            scales=cos(9*a+phase*pi)*cos(phase*pi)
            scar=.32*scar+.94*np.maximum(0,scales)**2
        radius=r*(1-.28*t+.28*exp(-t*24)+(.11 if fern else .042)*scar)
        colour=colour*(.97-.53*scar)
        if code==268:
            # The central stem narrows among the supporting roots.
            foot=np.clip(t/.19,0,1)
            radius*=.3+.7*foot**.74
            colour=colour*(.31+.69*foot)
        if palm:
            colour=colour*(1+np.clip((t-.72)*4,0,1)*[-.27,.06,-.51])
    else:
        # Dense sampling at the root collar, then widen the ring spacing.
        t=np.linspace(0,1,(26,34,44)[stage])[:,None,None]**1.75
        radius=r*(1-.61*t-.33*t**6+.23*exp(-t*33))
        ribs={269:7,270:5,277:6}.get(code,5+code%3)
        flare=np.zeros_like(a+t)
        for j in range(ribs):
            angle=(j+rng.uniform(-.21,.21))*2*pi/ribs
            length=rng.uniform(.78,1.09)*({269:2.16,270:2.26,277:1.85}.get(code,.32))
            rise=rng.uniform(.15,.31) if buttressed else rng.uniform(.036,.09)
            width=rng.uniform(.095,.18) if buttressed else rng.uniform(.15,.28)
            delta=a-angle-rng.uniform(-.4,.4)*sin(8*t)-.055*sin(39*t+j)
            rib=exp((cos(delta)-1)/(width+.08*exp(-t*18))**2)
            flare+=length*rib*np.maximum(0,1-(t/rise)**.73)**2
        radius=radius+r*flare
        colour=colour*(.97-.26*exp(-t*18)/(1+flare))
    # The centre follows the original lean. Subtle spiral ridges and ovality
    # break the silhouette without shifting the saved pruning coordinates.
    twist=a+.45*sin(4*t+code)+.062*sin(t*22)
    radius=radius*(1+.043*cos(3*twist)+.025*sin(7*twist+2)+.012*cos(13*twist+code))
    centre=t*height*Z+lean*t**1.5
    p=centre+radius*(cos(a)*X+sin(a)*Y)
    p[0,:,2]=-.025
    # Give the spreading roots more of the circumference than the valleys.
    # Interpolate towards angular spacing before the first branches.
    arc=np.linalg.norm(np.diff(p,axis=1),axis=-1,keepdims=True).cumsum(axis=1)
    arc=np.concatenate([np.zeros_like(arc[:,:1]),arc/arc[:,-1:]],axis=1)
    wraps=2 if r>.17 or buttressed else 1
    s=wraps*(.33*u+.67*arc)+.021*sin(10*t+code)
    v=4.5+(code%11)*.074+height*t/max(.48,2*pi*r/wraps)+.035*sin(a*2+7*t)
    stain=np.clip(1-t*14+.16*sin(a*5+t*17),0,1)
    pigment=colour*(1-stain*[.33,.21,.42])*(.91+.08*sin(4*a+6*t)+.04*cos(7*a-17*t))
    return p,pigment,np.concatenate([s,v],axis=-1)


def limb(points,radii,colour,sides,phase):
    """Sweep a tapered branch, transporting its section around bends."""
    axis=unit(np.gradient(points,axis=0))
    x=frame(axis[0])[0]
    basis=[]
    for z in axis:
        y=unit(np.cross(z,x))
        x=np.cross(y,z)
        basis.append((x,y))
    x,y=np.array(basis).transpose(1,0,2)[:, :,None,:]
    u=np.linspace(0,1,sides+1)[None,:,None]
    a=2*pi*u+phase
    t=np.linspace(0,1,len(points))[:,None,None]
    rad=radii[:,None,None]*(1+.053*sin(3*a+4*t)+.026*cos(5*a-5*t))
    p=points[:,None,:]+rad*(cos(a)*x+sin(a)*y)
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    v=4.3+phase%1+length[:,None,None]/max(.28,4.1*radii[0])
    return p,colour*(.62+.36*np.minimum(1,t*4)),np.concatenate(np.broadcast_arrays(u,v),axis=-1)


def bough(a,mid,b,r,colour,stage,phase):
    # Pass exactly through mid and b where the outer twigs attach.
    t=np.linspace(0,1,(7,9,13)[stage])
    side=unit(np.cross(b-a,Z))
    offset=side*(.65*r*sin(2*pi*t)*cos(phase))[:,None]+Z*(.37*r*sin(4*pi*t+phase)*sin(2*pi*t))[:,None]
    points=a+(b-a)*t[:,None]+4*(mid-(a+b)/2)*(t*(1-t))[:,None]+offset
    radii=r*(1-.87*t+.19*exp(-t*14))*(1+.065*sin(11*t+phase))
    return points,limb(points,radii,colour,(8,10,12)[stage],phase)


def stilts(path,height,colour,stage):
    # Walking palms have exposed prop roots, unlike the blade-like kapok.
    rng=np.random.default_rng(268)
    for j in range(11):
        a=j*2*pi/11+rng.uniform(-.16,.16)
        base=path(rng.uniform(.11,.31))
        reach=height*rng.uniform(.043,.082)
        t=np.linspace(0,1,15)
        angle=a+.17*sin(5*t+j)+.036*cos(11*t+j)
        outward=cos(angle[:,None])*X+sin(angle[:,None])*Y
        power=rng.uniform(1.1,2.15)
        points=base*(1-t[:,None]**1.27)+outward*(reach*(1-(1-t)**power))[:,None]
        points[-1,2]=-.064
        radii=height*rng.uniform(.004,.008)*(1-.62*t+.34*exp(-t*12)+.075*sin(13*t+j))
        pigment=colour*(.86-.56*t[:,None,None]**2)
        yield limb(points,radii,pigment,7+stage,j)
        for i in (8,11):
            # Fork some roots just above the soil, with a darker contact area.
            if rng.random()<.32:continue
            direction=a+rng.choice([-1,1])*rng.uniform(.66,1.61)
            fork=cos(direction)*X+sin(direction)*Y
            tip=points[-1]+fork*rng.uniform(.07,.15)
            f=np.linspace(0,1,7)
            arc=points[i]+(tip-points[i])*f[:,None]+(Z+fork)*(.17*f*(1-f))[:,None]
            yield limb(arc,radii[i]*(.68-.51*f),colour*.35,6,direction)
