"""Fitted gardening gloves. Centimetres, with +Y along the tool shaft."""
from scipy.interpolate import PchipInterpolator
from joinery import np, sin, cos, pi, X, Y, Z, unit, surface, tube, bead, parts, save

suede=np.array([.58,.338,.163])
honey=np.array([.72,.456,.223])
welt=np.array([.39,.219,.115])
thread=np.array([.96,.825,.55])
twill=np.array([.141,.284,.222])
fabric='Canvas'


def path(ctrl,steps):
    return PchipInterpolator(np.linspace(0,1,len(ctrl)),ctrl)(np.linspace(0,1,steps))


def stitches(points,color=thread,r=.037):
    for i in range(0,len(points)-1,2):
        tube(fabric,points[i:i+2],r,color,5)


def export(name,wide=False,sleeve=False):
    for v in parts[fabric][0]:
        x,y,z=v[:,:3].T.copy()
        # The glove stretches over the two open bows. Store transverse
        # compression and finger curl separately from the painted seams.
        reach=np.clip((y+6.2)/3.8,0,1)
        pad=np.tanh(x/1.56)
        if wide:
            v[:,0]+=reach*pad*(1.9-.12*y)
        v[:,6]=0 if sleeve else -pad*reach*(1-.081*y if wide else .22)
        v[:,7]=0 if sleeve else np.clip((-x+.9)*.35,0,1)*np.clip((1.5-z)*.55,0,1)
        if not sleeve:
            # Darken the leather where it meets the handle and the seam
            # between the fingers. These shadows move with the grip.
            occlusion=1-.54*np.exp(-((np.hypot(x,z)-1.42)/.71)**2)
            crease=np.exp(-((y[:,None]-np.array([-2.1,-.13,1.94]))/.22)**2).max(1)
            v[:,8:11]*=(occlusion*(1-.32*crease*np.clip(1-z,0,1)))[:,None]
        v[:,:3]*=.01
    return save('Wear'+name)


skin=np.array([.83,.564,.415])


def digit(ctrl,thumb=False,bare=False):
    # Sweep an elliptical section along the three phalanges. Transport
    # its transverse axis so the stitched gusset stays on one side.
    p=path(ctrl,49)
    axis=unit(np.gradient(p[:,:3],axis=0))
    v=unit(np.cross(axis,Z if thumb else Y))
    w=np.cross(axis,v)
    angle=np.linspace(0,2*pi,21)[None,:,None]
    t=np.linspace(0,1,len(p))[:,None,None]
    fold=sum(np.exp(-((t-i)/.018)**2) for i in ([.43,.715] if thumb else [.345,.638]))
    radius=p[:,None,3:4]*(1-.049*fold)
    rad=cos(angle)*v[:,None]+sin(angle)*w[:,None]*.93
    xyz=p[:,None,:3]+rad*radius
    color=(honey if thumb else suede)*(1-.15*fold+.042*cos(angle*2))
    color=color*(.84+.16*np.clip((xyz[:,:,2:]+2.5)/4,0,1))
    if bare:
        # Narrow fingertips, warm flexion lines and a convex nail plate.
        xyz=p[:,None,:3]+rad*radius*.915
        tint=skin*(1-.137*fold+.04*cos(2*angle))
        tint=tint*(.92+.08*np.clip((xyz[:,:,2:]+1.6)/3,0,1))
        tint[:,:,0]+=.057*t[:,:,0]
        surface(fabric,xyz,tint,wrap=True)
        j=37 if thumb else 39
        nail=p[j,:3]-X*radius[j,0,0]*.89
        bead(fabric,nail,[.104,.61,.56],[.93,.696,.606],18)
        return
    surface(fabric,xyz,color,wrap=True)
    side=0 if thumb else 5
    edge=xyz[4:-3,side]
    tube(fabric,edge,.061,welt,7)
    stitches(edge+.059*rad[4:-3,side])


def glove(name,wide=False,bare=False):
    # Dorsum and the thenar pad taper into the cuff behind the little finger.
    p=path([[-7.1,3.85,1.85,2.49,2.28],[-5,3.05,1.94,3.13,2.35],
            [-2.7,2.11,2.06,2.83,2.17],[.3,1.76,2.38,2.66,1.85],
            [2.85,1.67,2.57,2.38,1.59],[3.93,1.94,2.65,1.53,1.02],
            [4.36,2.1,2.56,.025,.024]],48)
    y,x,z,r,h=p.T[:,:,None]
    a=np.linspace(0,2*pi,49)[None,:]
    # Cross sections in XZ, winding toward +Y.
    creases=.065*sin(8*y+sin(a*5))*np.exp(-((y+4)/1.3)**2)
    off=.13*np.cos((y-.5)*3.)*np.exp(-((a-5.32)/.8)**2)
    grid=np.stack([x+(r+creases)*cos(a),y+0*a,z-(h+creases+off)*sin(a)-.68*cos(a)],-1)
    shade=(.93+.07*np.cos(a*2)+.04*sin(7*y+3*a))[...,None]
    if bare:
        grid[:,:,2]-=.19
        shade=(.96+.037*cos(3*a)+.028*sin(3*y+4*a))[...,None]
    surface(fabric,grid,(skin if bare else honey)*shade,wrap=True)
    for i in (() if bare else (29,43)):
        seam=grid[2:43,i]
        tube(fabric,seam,.086,welt,7)
        stitches(seam+.078*Z)
    for i,(y,r,lenpad) in enumerate([(2.98,1.07,.15),(.89,1.108,.33),(-1.17,1.04,.12),(-3.03,.925,-.4)]):
        dy=.11*(i-1.4)
        digit([[2.12,y,2.83,.84*r],[3.12,y,1.83,1.08*r],[3.13,y,.25,r],
               [2.62,y,-1.15,1.03*r],[1.64,y,-2.04,.925*r],[.28,y+dy,-2.41,.93*r],
               [-1.02,y+dy,-2.09,.88*r],[-1.87,y+dy,-1.23,.89*r],
               [-2.13,y+dy,-.34+lenpad,.79*r],[-2.09,y+dy,.13+lenpad,.57*r],
               [-2.01,y+dy,.37+lenpad,.018]],bare=bare)
    digit([[2.72,-4.94,2.36,1.28],[1.11,-3.57,2.82,1.58],[-.24,-2.12,2.98,1.48],
           [-1.52,-.58,2.48,1.32],[-2.17,1,1.85,1.26],[-2.42,2.13,1.04,1.11],
           [-2.46,2.66,.64,.82],[-2.44,2.96,.45,.023]],True,bare)
    # The wrist turns inside an enclosed cuff. A second layer of suede
    # protects the thumb crotch where it rubs against the shaft.
    if bare:
        bead(fabric,[3.42,-5.82,1.93],[2.78,3.08,2.32],skin,24)
        for i in range(3):
            section=grid[7:27,32+i*2]
            tube(fabric,section,.083,skin*1.025,8)
        return export(name,wide)
    bead(fabric,[3.42,-5.82,1.93],[2.93,3.16,2.46],suede,24)
    overlay=grid[7:39,30:43].copy()
    overlay[:,:,2]+=.056
    surface(fabric,overlay,suede)
    for seam in (overlay[0],overlay[-1],overlay[:,0],overlay[:,-1]):
        tube(fabric,seam,.054,welt,6)
        stitches(seam+.055*Z)
    return export(name,wide)


def sleeve(bare=False):
    # +Y runs from the wrist towards the elbow. The leather cuff overlaps
    # both the glove and the gathered canvas to hide the articulated joint.
    def roll(profile,c,folds=0):
        q=path(profile,len(profile)*5)
        a=np.linspace(0,2*pi,53)[None,:]
        y,r=q.T[:,:,None]
        wrinkle=folds*(.15*sin(7*a+.48*y)+.11*cos(12*a-.24*y)+
                       .21*sin(2.4*y+2*cos(3*a+y*.19)))
        ring=r+wrinkle
        pos=np.stack([ring*cos(a),y+folds*.32*cos(3*a+1.21*y),-ring*.87*sin(a)],-1)
        surface(fabric,pos,c*(1+wrinkle*.32)[...,None],wrap=True)
    if bare:
        roll([[-2,.5],[-.9,2.69],[2,2.77],[4.4,2.94],[6,3.4],[11,4.12],
              [17,4.56],[22,4.63]],skin)
        roll([[15,4.53],[15.6,5.5],[17.6,5.62],[18.2,5.26],[19,5.87],
              [20.8,5.82],[21.6,5.44],[23,6],[28,6.1]],twill*1.22,.67)
        return export('BareSleeve',sleeve=True)
    roll([[1,2.73],[4,3.3],[5.8,4],[6.8,4.65],[7.4,4.09],[9,4.91],[10.3,4.45],
          [12,5.07],[12.7,4.84],[15,5.09],[18,5.17],[22,5.75],[25,5.84],[28,5.89]],twill,1)
    roll([[-1.8,.13],[-1.5,2.38],[-1,3.35],[-.5,3.55],[1,3.65],[3.6,4.02],[4.1,4.06],[4.3,3.73]],suede)
    for y,r in [(-.64,3.56),(3.79,4.06)]:
        roll([[y-.16,r-.08],[y,r+.06],[y+.16,r-.02]],welt)
        a=np.linspace(0,2*pi,65)[:,None]
        stitches((r+.073)*(cos(a)*X-.87*sin(a)*Z)+y*Y)
    roll([[1.38,3.71],[1.49,3.89],[2.74,4.08],[2.81,3.95]],twill*.86)
    for a in np.arange(0,2*pi,pi/2):
        bead(fabric,2.15*Y+3.97*(cos(a)*X-.87*sin(a)*Z),.274,[.8,.59,.32])
    return export('Sleeve',sleeve=True)


def tailoring():
    return {**glove('Grip'),**glove('Shears',True),**sleeve(),
            **glove('BareGrip',bare=True),**glove('BareShears',True,True),**sleeve(True)}
