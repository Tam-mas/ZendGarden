"""Validate actual engine frames and the shared runtime growth transition."""
from pathlib import Path
import re
import sys
from hashlib import sha256
from check_captures import read_frame, PLANTS, check_engine

def check(directory):
    log=(directory/'engine.log').read_text()
    check_engine(log)
    rows=re.findall(r'In Season motion (\d+) \| growth ([\d.]+) \| weights ([\d.]+) ([\d.]+) ([\d.]+)',log)
    assert len(rows)==181, 'Expected 181 actual engine frames'
    name=re.search(r'In Season motion ready. Verified 181 frames for (\w+)',log)
    assert name and name[1] in PLANTS, 'Motion gameplay assertions failed'
    prior=.28
    previous_form=None
    blends=0
    hashes=set()
    for index,row in enumerate(rows):
        frame,g,*weights=map(float,row)
        assert int(frame)==index and prior-1e-6<=g<=1 and g-prior<.007
        assert abs(sum(weights)-1)<3e-6 and all(0<=w<=1 for w in weights)
        scales=[(lambda t:t*t*(3-2*t))(min(1.,2*w)) for w in weights]
        assert max(scales)>.9999, 'The original form vanished before the next one grew in'
        if previous_form is not None:
            assert max(abs(a-b) for a,b in zip(previous_form,scales))<.08, 'Abrupt form swap'
        previous_form=scales
        blends+=sum(w>.001 for w in weights)>1
        if index in (0,90,180):
            assert abs(g-(.28+.36*(index//90)))<1e-5
            assert weights[index//90]==1, 'Resting plant must have exactly one full form'
        dims,pixels=read_frame(directory/f'Motion{index:04}.png',verbose=False)
        assert dims==(1280,720)
        hashes.add(sha256(pixels).digest())
        prior=g
    assert blends>30 and len(hashes)==181, 'Expected visibly distinct intermediate samples'
    print(f'{name[1]}: 181 distinct 1280 × 720 frames; two six-second growth transitions; {blends} blended forms.')

if __name__=='__main__': check(Path(sys.argv[1]))
