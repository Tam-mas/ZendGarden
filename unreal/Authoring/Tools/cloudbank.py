"""Bake seamless optical depth and two sun directions for a drifting cumulus layer."""
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from joinery import art

rng=np.random.default_rng(87)
side=2048
y,x=np.mgrid[:side,:side].astype(np.float32)/side


def field(nx,ny):
    a=rng.standard_normal((ny,nx)).astype(np.float32)
    return map_coordinates(a,[ny*y,nx*x],order=3,mode='grid-wrap')


def saturate(f):
    return np.clip(f,0,1)


# Distinct scales for weather, billows and eroded edges.
broad=.49*field(6,7)+.35*field(13,15)+.18*field(29,28)
fine=.17*field(56,53)+.089*field(109,129)+.051*field(225,249)+.023*field(480,512)
height=saturate(.36+broad*.53+fine*.42)
density=np.zeros_like(height)
day=density.copy()
evening=density.copy()
sun=density.copy()
sunset=density.copy()
for i in range(32):
    # Integrate from the tops down. A ground observer sees the lower layers
    # last in this composite. Advect extinction separately for each sun.
    h=1-i/32
    weather=np.roll(broad,(i//2,i),axis=(0,1))
    fray=np.roll(fine,(i,i//2),axis=(0,1))
    shape=weather+.71*fray+.54*fine-.17+.46*(height-h)
    rho=saturate(3.45*shape)*saturate(15*(height-h))*.16
    sun=np.roll(sun,(-2,1),axis=(0,1))+rho*.47
    sunset=np.roll(sunset,(6,3),axis=(0,1))+rho*.91
    day=day*(1-rho)+rho*(.16+.85*np.exp(-sun))
    evening=evening*(1-rho)+rho*(.1+.93*np.exp(-sunset))
    density=1-(1-density)*(1-rho)
veil=saturate(.48+.38*broad+.19*field(24,92)+.09*field(80,241))
data=np.stack([density,day/np.maximum(.001,density),evening/np.maximum(.001,density),veil],-1)
Image.fromarray((255*saturate(data)).astype(np.uint8)).save(art/'CloudLight.png')
print('Cloud coverage',np.mean(density>.2))
