"""Check the botany replay, with optional exact before/after camera matching."""
import hashlib
from pathlib import Path
import re
import sys
from check_captures import check_engine, read_frame

VIEWS = ('Entrance Willow OrchardWalk Borders Valley Highlands Lawn '
         'Hydrangea Lilac Snowball Spirea Lemon Apple Pear Rose BostonFern '
         'Sunflower Lavender Tomato RoseTrio').split()


def review(path):
    log = (path/'engine.log').read_text()
    check_engine(log)
    assert 'Botany review complete. 20 screenshots, 0 failures.' in log
    assert not re.search('Starter FAIL|Fatal error:|Ensure condition failed|Default Material will be used',log)
    cameras = re.findall(r'Botany camera (\w+) \| (.*)',log)
    assert [name for name,_ in cameras] == VIEWS
    samples = re.findall(r'Botany timing (\d) \| 180 frames \| ([\d.]+) mean \| ([\d.]+) median \| ([\d.]+) p95',log)
    assert [int(v[0]) for v in samples] == [1,2,3,4]
    timing = {}
    for name,(_,avg,median,p95) in zip(VIEWS,samples):
        assert 0 < float(median) <= float(p95) and float(avg)>0
        timing[name] = [float(avg),float(median),float(p95)]
    seen = set()
    for name in VIEWS:
        size,pixels = read_frame(path/(name+'.png'),False)
        assert size==(1920,1080),name
        digest = hashlib.sha256(pixels).digest()
        assert digest not in seen,name
        seen.add(digest)
    return dict(cameras),timing


def compare(first,second):
    before,a = review(first)
    after,b = review(second)
    assert before==after,[(k,before[k],after[k]) for k in before if before[k]!=after[k]]
    return before,a,b


if __name__=='__main__':
    paths = list(map(Path,sys.argv[1:]))
    if len(paths)==1:
        print('Verified 20 distinct frames and 720 timed frames.',review(paths[0])[1])
    else:
        _,a,b = compare(*paths)
        print('Verified 20 matched pairs and 1,440 timed frames.',a,b)
