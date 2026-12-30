"""Check the botany replay, with optional exact before/after camera matching."""
import hashlib
from pathlib import Path
import re
import sys
from check_captures import check_engine, read_frame

VIEWS = ('Entrance Willow OrchardWalk Borders Valley Highlands Lawn '
         'Hydrangea Lilac Snowball Spirea Lemon Apple Pear Rose BostonFern '
         'Sunflower Lavender Tomato RoseTrio').split()


PORTRAITS = VIEWS[:4] + ('Dahlia Peony Zinnia Coneflower BlackEyedSusan Cornflower Cosmos Daisy Poppy '
    'Tulip Iris Cattleya Sunflower SweetViolet Daffodil Crocus Basil '
    'Lettuce Strawberry Pepper AutumnFern Aloe Houseleek '
    'SnowballEcheveria Jade Boxwood Gardenia Acer SilverBirch Magnolia Sakura').split()


SANCTUARY = VIEWS[:7] + (
    'Clouds Ridge Pond Rain Afterglow West '
    'Dahlia Peony Tulip Crocus Poppy Zinnia Cosmos Daisy Coneflower Cattleya Iris Daffodil '
    'Lupine Bluebell WoodlandSunflower Pea LilyOfTheValley Foxglove SweetPea Campion '
    'Yarrow Flannel ChocolateLily Snowdrop Snapdragon Columbine Chamomile').split()


def review(path,views=VIEWS):
    log = (path/'engine.log').read_text()
    check_engine(log)
    name = 'Sanctuary' if views==SANCTUARY else 'Petal' if views==PORTRAITS else 'Botany'
    assert f'{name} review complete. {len(views)} screenshots, 0 failures.' in log
    if views in (PORTRAITS,SANCTUARY):
        assert log.count('Starter PASS: One mature specimen in the nursery')==len(views)-(13 if views==SANCTUARY else 4)
    assert not re.search('Starter FAIL|Fatal error:|Ensure condition failed|Default Material will be used',log)
    cameras = re.findall(r'Botany camera (\w+) \| (.*)',log)
    assert [name for name,_ in cameras] == views
    samples = re.findall(r'Botany timing (\d) \| 180 frames \| ([\d.]+) mean \| ([\d.]+) median \| ([\d.]+) p95',log)
    assert [int(v[0]) for v in samples] == [1,2,3,4]
    timing = {}
    for name,(_,avg,median,p95) in zip(views,samples):
        assert 0 < float(median) <= float(p95) and float(avg)>0
        timing[name] = [float(avg),float(median),float(p95)]
    seen = set()
    for name in views:
        size,pixels = read_frame(path/(name+'.png'),False)
        assert size==(1920,1080),name
        digest = hashlib.sha256(pixels).digest()
        assert digest not in seen,name
        seen.add(digest)
    return dict(cameras),timing


def compare(first,second,views=VIEWS):
    before,a = review(first,views)
    after,b = review(second,views)
    assert before==after,[(k,before[k],after[k]) for k in before if before[k]!=after[k]]
    return before,a,b


if __name__=='__main__':
    views = SANCTUARY if '--sanctuary' in sys.argv else PORTRAITS if '--petals' in sys.argv else VIEWS
    paths = [Path(p) for p in sys.argv[1:] if p not in ('--petals','--sanctuary')]
    if len(paths)==1:
        print(f'Verified {len(views)} distinct frames and 720 timed frames.',review(paths[0],views)[1])
    else:
        _,a,b = compare(*paths,views=views)
        print(f'Verified {len(views)} matched pairs and 1,440 timed frames.',a,b)
