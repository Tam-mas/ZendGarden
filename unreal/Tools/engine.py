"""Resolve a Linux Unreal install without changing any project associations."""
import configparser
import json
import os
from pathlib import Path
import shutil
import sys


def version(root):
    try:
        data = json.loads((root/'Engine/Build/Build.version').read_text(encoding='utf-8-sig'))
        return tuple(int(data[k]) for k in ('MajorVersion', 'MinorVersion', 'PatchVersion'))
    except (OSError, ValueError, KeyError, TypeError):
        return (0, 0, 0)


def usable(root):
    editor = root/'Engine/Binaries/Linux/UnrealEditor'
    return (editor.is_file() and os.access(editor, os.X_OK)
            and (root/'Engine/Build/BatchFiles/Linux/Build.sh').is_file())


def registered(config):
    """Read Unreal's Linux installation registry, including engines on other drives."""
    registry = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        registry.read(config, encoding='utf-8-sig')
        return [Path(value).expanduser() for _, value in registry.items('Installations') if value.strip()]
    except (OSError, configparser.Error):
        return []


def candidates():
    exe = shutil.which('UnrealEditor')
    if exe:
        yield Path(exe).resolve().parents[3]
    home = Path.home()
    yield from registered(home/'.config/Epic/UnrealEngine/Install.ini')
    for parent in (home, home/'Games', home/'Applications', home/'Unreal', home/'UnrealEngine',
                   Path('/opt'), Path('/opt/UnrealEngine'), Path('/usr/local')):
        for pattern in ('UE_5*', 'UE5*', 'UnrealEngine*', 'Linux_Unreal_Engine*'):
            yield from parent.glob(pattern)


def select(override, roots, target):
    if override:
        path = Path(override).expanduser().resolve()
        if path.name == 'Engine' and usable(path.parent):
            path = path.parent
        if not usable(path):
            raise ValueError(f'Invalid UE_ROOT {path}. Expected Engine/Binaries/Linux/UnrealEditor and the Linux build script.')
        return path
    installs = {root.resolve(): version(root) for root in roots if usable(root)}
    matches = [path for path, ver in installs.items() if ver[:2] == target]
    if matches:
        return max(matches, key=lambda p: (installs[p], str(p)))
    found = ', '.join(f'{p} ({".".join(map(str,v))})' for p,v in installs.items()) or 'none'
    raise ValueError(f'Unreal {target[0]}.{target[1]} not found. Detected installations: {found}. '
                     'Set UE_ROOT to choose an installation explicitly.')


if __name__ == '__main__':
    project = Path(__file__).resolve().parents[1]/'ZendGarden.uproject'
    target = tuple(map(int, json.loads(project.read_text())['EngineAssociation'].split('.')[:2]))
    try:
        chosen = select(os.getenv('UE_ROOT'), candidates(), target)
    except ValueError as exc:
        sys.exit(str(exc))
    ver = version(chosen)
    if ver[:2] != target:
        print('Explicit UE_ROOT differs from the project version or has no version metadata.', file=sys.stderr)
    print('Engine', '.'.join(map(str, ver)), chosen, file=sys.stderr)
    print(chosen)
