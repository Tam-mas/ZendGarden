"""Run after the in-engine tool replay, in an isolated test save."""
from pathlib import Path
from hashlib import sha256
import re
import sys
from check_captures import read_frame, check_engine

folder=Path(sys.argv[1])
log=(folder/'engine.log').read_text()
check_engine(log)
assert not re.search('Starter FAIL|Fatal error|Ensure condition failed|Default Material will be used',log)
if 'Garden tour complete.' in log:
    assert re.search(r'Garden tour complete. (\d+) checks, 696 screenshots, 0 failures.',log)
    for name,number in [('Walk',120),('Harvest',192),('Branch',84),('Stream',120),('Terrace',180)]:
        frames=set()
        for i in range(number):
            path=folder/f'{name}{i:03d}.png'
            assert read_frame(path,verbose=False)[0]==(1600,900)
            frames.add(sha256(path.read_bytes()).digest())
        assert len(frames)>.9*number
    print('Garden tour passed with 696 rendered frames.')
    sys.exit()
if '-ZendCloseWork' in sys.argv:
    summary=re.search(r'Close work complete. (\d+) checks, 744 screenshots, 0 failures.',log)
    assert summary and int(summary[1])>=225*4
    for label,count in [('Catalogue selection',225),('Catalogue snip',225),
                        ('Do not pick the removed organ',225),('Portrait cut',6),
                        ('Held the intended tool',8),('Wrist stays in cuff',10)]:
        assert log.count('Starter PASS: '+label)==count,label
    for name,number in [('Gear',384),('Snip',360)]:
        hashes=set()
        for i in range(number):
            path=folder/f'{name}{i:03d}.png'
            assert read_frame(path,verbose=False)[0]==(1600,900)
            hashes.add(sha256(path.read_bytes()).digest())
        assert len(hashes)>.9*number,(name,len(hashes))
    print(f'Close work passed with {summary[1]} checks, 225 species and 744 frames.')
    sys.exit()
summary=re.search(r'Hand tools complete. (\d+) checks, 156 screenshots, 0 failures.',log)
assert summary and int(summary[1])>=25
for message in ('Aim selects intended stem','Saved crown shape','GPU receives the exact cut mask'):
    assert log.count('Starter PASS: '+message)==2
for subject in ('AcerBough','HydrangeaCane'):
    pictures=[read_frame(folder/f'{subject}{i}.png',verbose=False)[1] for i in range(3)]
    assert len({sha256(image).digest() for image in pictures})==3
frames=set()
for i in range(150):
    file=folder/f'Hands{i:03d}.png'
    assert read_frame(file,verbose=False)[0]==(1600,900)
    frames.add(sha256(file.read_bytes()).digest())
assert len(frames)>135, 'Tool animation stopped'
print(f'Hand tools passed with {summary[1]} checks and {len(frames)} distinct frames.')
