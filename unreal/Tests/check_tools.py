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
if 'Home walk complete.' in log:
    count=int(re.search(r'Home walk complete\. (\d+) checks, 11 screenshots, 0 failures\.',log)[1])
    assert count>=26 and "Starter PASS: Travel home keeps both saves" in log
    assert "Starter PASS: 4 equips single branch mode" in log
    seen=set()
    for name in ('Arrival','Water','FirstFlower','ForJun','Freeform','HomeOverview','LilyPond','BranchTips','SingleCut','AfterCut','Shorten'):
        size,pixels=read_frame(folder/(name+'.png'),False)
        assert size==(1600,900)
        seen.add(sha256(pixels).digest())
    assert len(seen)==11
    print(f"Home walk passed with {log.count('Starter PASS:')} checks and eleven distinct views.")
    sys.exit()
if 'Trunk studies complete.' in log:
    count=int(re.search(r'Trunk studies complete\. (\d+) screenshots, 0 failures\.',log)[1])
    assert count in (9,225)
    seen=set()
    for i in range(9):
        size,pixels=read_frame(folder/f'Trunk{i}.png',False)
        assert size==(1600,900)
        seen.add(sha256(pixels).digest())
    assert len(seen)==9
    for start in range(0,count-9,72):
        frames=set()
        for j in range(start,start+72):
            size,pixels=read_frame(folder/f'BarkFilm{j:03d}.png',False)
            assert size==(1600,900)
            frames.add(sha256(pixels).digest())
        assert len(frames)>=70
    print(f'Trunk review passed with {count} frames.')
    sys.exit()
if 'Summit tour complete.' in log or 'Summit lookouts complete.' in log:
    stills='Summit lookouts complete.' in log
    expected='lookouts complete. 4' if stills else 'tour complete. 292'
    assert f'Summit {expected} screenshots, 0 failures.' in log
    for i in range(4):
        assert read_frame(folder/f'Lookout{i}.png',False)[0]==(1600,900)
        if stills:continue
        frames=set()
        for j in range(72*i,72*(i+1)):
            size,pixels=read_frame(folder/f'Summit{j:03d}.png',False)
            assert size==(1600,900)
            frames.add(sha256(pixels).digest())
        assert len(frames)>=70
    print('Four garden views passed.' if stills else 'Four garden views and 288 frames of the mountains passed.')
    sys.exit()
if 'Arboretum beds complete.' in log:
    assert 'Arboretum beds complete. 82 screenshots, 0 failures.' in log
    assert log.count('Starter PASS: Young, developing and mature specimens in the right bed')==82
    for k in range(225,307):
        assert read_frame(folder/f'HomeBed{k:03d}.png',verbose=False)[0]==(1600,900)
    print('Verified three stages in all 82 new beds.')
    sys.exit()
if 'Arboretum tour complete.' in log:
    assert 'Arboretum tour complete. 768 screenshots, 0 failures.' in log
    for start in range(0,768,48):
        frames=set()
        for i in range(start,start+48):
            path=folder/f'Study{i:03d}.png'
            assert read_frame(path,verbose=False)[0]==(1600,900)
            frames.add(sha256(path.read_bytes()).digest())
        assert len(frames)>=46
    print('Arboretum tour passed with 768 rendered frames.')
    sys.exit()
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
    assert summary and int(summary[1])>=307*4
    for label,count in [('Catalogue selection',307),('Catalogue snip',307),
                        ('Do not pick the removed organ',307),('Portrait cut',6),
                        ('Held the intended tool',8),('Wrist stays in cuff',10)]:
        assert log.count('Starter PASS: '+label)==count,label
    for name,number in [('Gear',384),('Snip',360)]:
        hashes=set()
        for i in range(number):
            path=folder/f'{name}{i:03d}.png'
            assert read_frame(path,verbose=False)[0]==(1600,900)
            hashes.add(sha256(path.read_bytes()).digest())
        assert len(hashes)>.9*number,(name,len(hashes))
    print(f'Close work passed with {summary[1]} checks, 307 species and 744 frames.')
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
