"""Export the fixed-camera Unreal comparison and the optional 24 fps orbit."""
from pathlib import Path
import json
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
before,after,*beds=map(Path,sys.argv[1:])
out=root/'Previews/Trunks'
for run,prefix in [(before,'Before'),(after,'')]:
    subprocess.run([sys.executable,root/'Tests/check_tools.py',run],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',run/'Trunk%d.png','-frames:v','9',
                    '-start_number','0','-q:v','2',out/(prefix+'Trunk%d.jpg')],check=True)
assert 'Trunk studies complete. 225 screenshots' in (after/'engine.log').read_text()
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',after/'BarkFilm%03d.png',
                '-frames:v','216','-threads','8','-c:v','libx264','-crf','17',
                '-pix_fmt','yuv420p','-movflags','+faststart',out/'Roots.mp4'],check=True)
if beds:
    run,=beds
    subprocess.run([sys.executable,root/'Tests/check_tools.py',run],check=True)
    grove=json.loads((root/'Content/Garden/arboretum.json').read_text())
    for i,plant in enumerate(grove,225):
        if 'bark' not in plant:continue
        subprocess.run(['ffmpeg','-v','error','-y','-i',run/f'HomeBed{i:03d}.png',
                        '-vf','scale=960:540:flags=lanczos','-q:v','2',
                        root/'Previews/Arboretum'/f'{i}.jpg'],check=True)
