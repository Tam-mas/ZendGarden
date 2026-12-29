"""Validate a disposable starter run and its actual GPU screenshots."""
import json
import sys
from pathlib import Path
from check_captures import read_frame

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
    assert results['checks'] >= 60 and results['failures'] == 0, results
    assert results['screenshots'] == 8, results
    log = (report / 'engine.log').read_text()
    assert 'Starter ready.' in log and 'Starter FAIL' not in log
    assert 'Starter missing' not in log and 'Fatal error' not in log
    for name in ('Young', 'Growing', 'Mature', 'Shop', 'Terrain', 'Rain', 'Dusk', 'Guide'):
        read_frame(report / f'Starter{name}.png')
    print(f"Starter runtime passed: {results['checks']} checks and eight GPU screenshots. {report}")

if __name__ == '__main__':
    main()
