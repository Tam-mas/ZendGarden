"""Small metre-based surface toolkit for the garden workshop."""
import struct
import zlib
from pathlib import Path

import numpy as np
from numpy import cos, sin, pi

root = Path(__file__).resolve().parents[2]
art = root/'Authoring/SourceArt'
rng = np.random.default_rng(867)
rand = rng.uniform
X,Y,Z = np.eye(3)
parts = {}
sides = (-1,1)


def unit(v):
    return v/np.maximum(1e-14,np.linalg.norm(v,axis=-1,keepdims=True))


def surface(m,p,c,uv=None,n=None,wrap=False):
    rows,cols,_ = p.shape
    if n is None:
        u = np.gradient(p,axis=1)
        if wrap:
            u[:,0] = u[:,-1] = p[:,1]-p[:,-2]
        n = unit(np.cross(u,np.gradient(p,axis=0)))
    if uv is None:
        uv = p[...,:2]+p[...,2:]*[.43,.69]
    rgb = np.clip(np.broadcast_to(c,p.shape),0,1)
    linear = np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    v = np.concatenate([p,n,uv,linear],-1).reshape(-1,11)
    group = parts.setdefault(m,[[],[],0])
    i = np.arange(rows*cols).reshape(rows,cols)[:-1,:-1].ravel()+group[2]
    group[0].append(v)
    group[1].append(i[:,None]+[0,1,cols,cols,1,cols+1])
    group[2] += len(v)


def save(key,prefix='Craft',exact=False):
    assert not exact or len(parts)==1
    result = {}
    for mat,(verts,indices,count) in parts.items():
        name = key if exact else prefix+key+mat
        v = np.concatenate(verts).astype('<f4')
        ix = np.concatenate(indices).astype('<u4').ravel()
        assert len(v)==count and np.isfinite(v).all() and np.linalg.norm(v[:,3:6],axis=1).min()>.99, name
        raw = struct.pack('<II',count,len(ix))+v.tobytes()+ix.tobytes()
        (art/(name+'.zmesh')).write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw))
        result[name] = mat
    parts.clear()
    return result


def frame(w):
    w = unit(w)
    u = unit(np.cross(Y if abs(w[1])<.95 else Z,w))
    return np.array([u,np.cross(w,u),w])


def box(m,at,size,c=1,r=.007,axes=None):
    # Evaluate all six faces of a rounded cuboid, including corner normals.
    h = np.array(size)/2
    r = min(r,h.min()*.82)
    inner = h-r
    coords = np.array([-1,-.94,0,0,.94,1])
    edge = np.sign(coords)*inner[:,None]+coords*r
    edge[:,2:4] = inner[:,None]*[-1,1]
    edge[:,1] = -h+r*.48
    edge[:,-2] = h-r*.48
    grain = h.argmax()
    tint = np.array(c)*rand(.76,1) if m in ('Cedar','Oak','Slate') else np.array(c)
    for k in range(3):
        i,j = (k+1)%3,(k+2)%3
        for sign in sides:
            p = np.empty((6,6,3))
            p[...,k] = h[k]*sign
            p[...,i] = edge[i]*sign
            p[...,j] = edge[j][:,None]
            q = p.clip(-inner,inner)
            n = unit(p-q)
            q += r*n
            uv = q[...,[j,i] if j==grain else [i,j]]*[1.05,2]+rand(0,1,2)
            if axes is not None:
                q,n = q@axes,n@axes
            surface(m,q+at,tint,uv,n)


def beam(m,a,b,w,d=None,c=1,r=.005):
    a,b = np.array(a),np.array(b)
    box(m,(a+b)/2,(w,d or w,np.linalg.norm(b-a)),c,r,frame(b-a))


def turn(m,at,profile,c=1,N=40,axis=Z,phase=0,flutes=0):
    """Sweep a radial section counter-clockwise from underside to lip to inside."""
    a = np.linspace(phase,phase+2*pi,N+1)[None,:]
    r,z = np.array(profile).T[:,:,None]
    r = np.maximum(.00008,r)
    if flutes:
        r = r*(1+.024*cos(a*flutes))
    p = np.stack(np.broadcast_arrays(r*cos(a),r*sin(a),z),-1)@frame(axis)+at
    t = np.cumsum(np.linalg.norm(np.diff(p[:,0],axis=0),axis=-1))
    uv = np.stack(np.broadcast_arrays(a*np.max(r),np.r_[0,t][:,None]),-1)*2
    surface(m,p,c,uv,wrap=True)


def rod(m,a,b,r,c=1,N=16):
    v = np.subtract(b,a)
    h = np.linalg.norm(v)
    e = min(.12*r,.24*h)
    turn(m,a,[(0,0),(r-e,0),(r,e),(r,h-e),(r-e,h),(0,h)],c,N,v)


def tube(m,path,r,c=1,N=12):
    path = np.array(path)
    tangent = unit(np.gradient(path,axis=0))
    u = [frame(tangent[0])[0]]
    for t in tangent[1:]:
        u.append(unit(u[-1]-t*(u[-1]@t)))
    a = np.linspace(0,2*pi,N+1)[None,:,None]
    n = cos(a)*np.array(u)[:,None]+sin(a)*np.cross(tangent,u)[:,None]
    surface(m,path[:,None]+r*n,c,n=n)


def bead(m,at,r,c=1,N=12):
    a = np.linspace(-1.56,1.56,9)[:,None]
    b = np.linspace(0,2*pi,N+1)[None,:]
    p = np.stack(np.broadcast_arrays(cos(a)*cos(b),cos(a)*sin(b),sin(a)),-1)
    surface(m,at+p*r,c,n=unit(p/r))
