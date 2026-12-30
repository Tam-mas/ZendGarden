"""Export the matched Unreal viewpoints and the four-part 24 fps mountain film."""
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
before,after,tour=map(Path,sys.argv[1:4])
lookouts=Path(sys.argv[4]) if len(sys.argv)>4 else tour
out=root/'Previews/Summits'
out.mkdir(parents=True,exist_ok=True)


def run(*args):
    subprocess.run(args,check=True)


def still(path,key):
    run('ffmpeg','-v','error','-y','-i',path,'-q:v','2','-frames:v','1',out/(key+'.jpg'))


run(sys.executable,root/'Tests/check_botany.py',before,after,'--sanctuary')
run(sys.executable,root/'Tests/check_tools.py',tour)
if lookouts!=tour:run(sys.executable,root/'Tests/check_tools.py',lookouts)
for key in ('Highlands','Ridge','Borders','West'):
    still(before/(key+'.png'),key+'Before')
    still(after/(key+'.png'),key)
for i in range(4):
    still(lookouts/f'Lookout{i}.png',f'Lookout{i}')
    still(tour/f'Summit{36+72*i:03}.png',f'Peak{i}')
movie=out/'Summits.mp4'
run('ffmpeg','-v','error','-y','-framerate','24','-start_number','0','-i',tour/'Summit%03d.png',
    '-frames:v','288','-threads','8','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',movie)
run('ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-')
print(out)
