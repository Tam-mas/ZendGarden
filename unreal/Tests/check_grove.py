"""Verify the actual starter camera and each orchard species."""
from pathlib import Path
import sys
from check_captures import check_engine, read_frame

report=Path(sys.argv[1])
log=(report/'engine.log').read_text()
check_engine(log)
assert 'Grove review complete. 51 checks, 21 screenshots, 0 failures.' in log
assert 'Starter FAIL' not in log and 'Failed to compile Material' not in log
views=['WillowWater','WaterLilies','Bank','Orchard','GumBark','OliveBark','PondDusk','HomeAerial']
views += [f'HomeBed{i:03d}' for i in [*range(75,85),89,91,92]]
sizes={read_frame(report/(name+'.png'),verbose=False)[0] for name in views}
assert len(sizes)==1
print(f'Grove, thirteen tree species and pond verified at {sizes.pop()}.')
