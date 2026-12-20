"""Make a self-contained project for a desktop with Godot 4.7.2 installed."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[2]
folder = root / "tools/in_season"
with ZipFile(root / "build/season/InSeason.zip", "w", ZIP_DEFLATED) as bundle:
    for path in ("LICENSE", "LICENSING.md", "assets/wildlife/songbird.glb",
                 "assets/audio/rain.wav", "assets/audio/waterside.wav", "build/season/Lake-Sun.png", "build/season/Garden.glb", "build/season/Garden.blend",
                 "build/season/bench.png", "build/season/Autumn-Mist.png"):
        bundle.write(root / path, path)
    for pattern in ("*.gdshader", "*.gd", "*.py", "*.md", "Unreal/**/*.ini", "Unreal/*.uproject",
                    "Unreal/*.py", "Unreal/Content/.gitkeep"):
        for path in folder.glob(pattern):
            bundle.write(path, path.relative_to(root))
    bundle.writestr("project.godot", """config_version=5
[application]
config/name="Zend Garden In Season"
[rendering]
renderer/rendering_method="gl_compatibility"
""")
    bundle.writestr("Play.cmd", '@echo off\r\ncd /d "%~dp0"\r\ngodot --script tools/in_season/play.gd\r\nif errorlevel 1 pause\r\n')
    bundle.writestr("README.md", (folder/"README.md").read_text())
