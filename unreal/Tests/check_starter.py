"""Validate a disposable starter run and its actual GPU screenshots."""
import json
import sys
from pathlib import Path
from check_captures import read_frame, check_engine

def main():
    report = Path(sys.argv[1])
    if '--resume' in sys.argv:
        results = json.loads((report / 'starter-resume.json').read_text())
        assert results['checks'] >= 7 and results['failures'] == 0 and results['screenshots'] == 1, results
        assert 'Starter restart ready.' in (report / 'resume.log').read_text()
        read_frame(report / 'StarterResume.png')
        print(f"Starter restart passed: {results['checks']} checks. {report}")
        return
    results = json.loads((report / 'starter-results.json').read_text())
    assert results['checks'] >= 700 and results['failures'] == 0, results
    assert results['screenshots'] == 306, results
    log = (report / 'engine.log').read_text()
    check_engine(log)
    assert 'Starter ready.' in log and 'Starter FAIL' not in log
    assert 'Starter missing' not in log and 'Fatal error' not in log
    for name in ('Young', 'Growing', 'Mature', 'Shop', 'Terrain', 'Rain', 'Dusk', 'Guide'):
        read_frame(report / f'Starter{name}.png')
    for name in ['CollectionOverview','CollectionWalk']+[f'Collection{k:02d}' for k in range(25,45)]+[f'Interface{k}' for k in range(5)]+[f'WindFrame{k:03d}' for k in range(129)]+['HalfGrown','Petals','PathStudy','FruitStudy','WrenFlight']:
        read_frame(report / f'{name}.png',verbose=False)
    for name in ['HomeAerial','WillowWater','WorkTable','FernHollow','Layout0','Layout1','Layout2','FungiJournal']+[f'HomeBed{k:03d}' for k in [*range(25),*range(45,125)]]+[f'Sweep{i:02d}' for i in range(24)]:
        read_frame(report / f'{name}.png',verbose=False)
    print(f"Starter runtime passed: {results['checks']} checks and 306 GPU screenshots. {report}")

if __name__ == '__main__':
    main()
