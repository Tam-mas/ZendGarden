"""Check all six journal pages, props and matched camera sweeps."""
import sys
from pathlib import Path
from check_captures import read_frame, check_engine

report = Path(sys.argv[1])
log = (report/'engine.log').read_text()
check_engine(log)
assert "Journal review complete. 32 screenshots, 0 failures." in log
assert log.count("Starter PASS: Starter camera switches the spatial visibility pass")==2
views = [f"Page{i}" for i in range(6)]+["Workbench","Pond"]+[f"Sweep{i:02d}" for i in range(24)]
sizes = {read_frame(report/(name+".png"),verbose=False)[0] for name in views}
assert len(sizes)==1
print(f"Six pages, tools, pond and two 12-frame pans passed at {sizes.pop()}.")
