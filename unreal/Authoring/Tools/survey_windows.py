"""Optional authoring step. Fetch only the required windows of USGS 3DEP tiles."""
from pathlib import Path
import argparse
import ctypes as c
from ctypes.util import find_library
import numpy as np

# Tile, upper left corner in degrees, width and height in samples.
WINDOWS = (
    ('n38w120',-119.73,37.826,2640,1480),
    ('n44w111',-110.976,43.905,3360,3080),
    ('n37w119',-118.418,36.72,2520,3240),
)


def fetch(target):
    # The Linux garden workstation has libgdal without Python bindings.
    # GDAL reads just the intersecting compressed blocks over HTTPS.
    path=find_library('gdal')
    if not path:
        raise RuntimeError('Install libgdal with GeoTIFF and HTTPS support')
    lib=c.CDLL(path)
    lib.GDALAllRegister()
    handle=c.c_void_p
    lib.GDALOpen.argtypes=[c.c_char_p,c.c_int]
    lib.GDALOpen.restype=handle
    lib.GDALGetGeoTransform.argtypes=[handle,c.POINTER(c.c_double)]
    lib.GDALGetRasterBand.argtypes=[handle,c.c_int]
    lib.GDALGetRasterBand.restype=handle
    lib.GDALRasterIO.argtypes=[handle]+[c.c_int]*5+[handle]+[c.c_int]*5
    lib.GDALClose.argtypes=[handle]
    lib.GDALClose.restype=None
    target.mkdir(parents=True,exist_ok=True)
    for key,west,north,w,h in WINDOWS:
        tile=f'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/{key}/USGS_13_{key}.tif'
        ds=lib.GDALOpen(('/vsicurl/'+tile).encode(),0)
        if not ds:
            raise OSError(tile)
        try:
            t=(c.c_double*6)()
            if lib.GDALGetGeoTransform(ds,t) or not np.allclose([t[1],t[2],t[4],t[5]],[1/10800,0,0,-1/10800]):
                raise ValueError('Unexpected survey grid for '+key)
            i,j=round((west-t[0])/t[1]),round((north-t[3])/t[5])
            buf=np.empty((h,w),dtype=np.float32)
            band=lib.GDALGetRasterBand(ds,1)
            # GF_Read = 0, GDT_Float32 = 6. Reject voids and out-of-range data.
            if not band or lib.GDALRasterIO(band,0,i,j,w,h,buf.ctypes.data,w,h,6,0,0):
                raise OSError('Could not read '+key)
            if not (0<buf.min()<buf.max()<5000):
                raise ValueError('Invalid elevations in '+key)
            np.savez_compressed(target/(key+'.npz'),z=buf,
                                lon=t[0]+(i+.5)*t[1],lat=t[3]+(j+.5)*t[5])
            print(key,w,h,flush=True)
        finally:
            lib.GDALClose(ds)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    fetch(parser.parse_args().cache)
