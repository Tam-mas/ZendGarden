"""Compare isolated dark pixels on matching native camera pans, before resizing."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image

report=Path(sys.argv[1])
def measure(index):
    # Exclude the outer pixel. A pepper speck must be sharply darker than
    # every direct neighbour. This intentionally excludes ordinary dark edges.
    with Image.open(report/f'Sweep{index:02d}.png') as im:
        frame=np.array(im.convert('L'),dtype=np.int16)
    core=frame[1:-1,1:-1]
    surround=np.minimum.reduce((frame[:-2,1:-1],frame[2:,1:-1],frame[1:-1,:-2],frame[1:-1,2:]))
    return int(((core<95)&(surround-core>=24)).sum())
a=[measure(i) for i in range(12)]
b=[measure(i+12) for i in range(12)]
print(json.dumps(dict(previous=a,spatial=b,previous_total=sum(a),spatial_total=sum(b),
                      percentage_reduction=round(100*(1-sum(b)/max(1,sum(a))),2)),indent=2))
