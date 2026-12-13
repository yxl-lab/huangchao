"""Mux a 15 Hz real-time viewport readback and the game's own stereo mix.
Use timestamps from the app. Gaps hold the preceding frame, never interpolate.
"""
import os,csv,math,subprocess,wave,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
clip=root/'tmp/motion/walk'
data=list(csv.DictReader(open(clip.with_suffix('.csv'))))
duration=float(data[-1]['elapsed_s'])
imgs=sorted(clip.parent.glob('walk_*.jpg'))
assert len(imgs)>0
ff=os.environ.get('FF') or 'ffmpeg'
dest=root/'qa/皇朝录像厅_实机漫游.mp4'
nd=round(duration*15)
getkey=lambda x:int(x.stem.split('_')[-1])
cache={getkey(path):path for path in imgs}
wav=clip.with_suffix('.wav')
with wave.open(str(wav)) as w:
 rate=w.getframerate();ch=w.getnchannels();n=w.getnframes()
 assert w.getsampwidth()==2
 pcm=np.frombuffer(w.readframes(n),dtype='<i2').astype(float)/32768
 audiodur=n/rate
 print('Audio %.3f s'%audiodur,rate,ch,'peak',np.max(abs(pcm)))
 assert np.max(abs(pcm))>.001, 'Empty app mix'
# Correct small clock offsets only. Preserve elapsed wall time and output speed.
assert 60<=duration<=91 and .85<audiodur/duration<1.15
flags=['-f','image2pipe','-framerate','15','-c:v','mjpeg','-i','-','-i',str(wav),'-af','atempo=%.7f,apad'%(audiodur/duration),'-t',str(duration),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(dest)]
p=subprocess.Popen([ff,'-v','error','-y',*flags],stdin=subprocess.PIPE)
last=imgs[0]
for i in range(nd):
 last=cache.get(i,last)
 p.stdin.write(last.read_bytes())
p.stdin.close()
assert p.wait()==0
(root/'qa/capture.csv').write_bytes(clip.with_suffix('.csv').read_bytes())
(root/'qa/recording.txt').write_text('引擎视口连续读回，1280×720，15 fps。游戏总线实录。\n%.3f s，取到 %d 幅独立帧，输出 %d 帧。缺帧沿用前一帧，不生成中间画面。\n原始声音 %.3f s，%d Hz，%d 声道。以 %.7f 倍对齐时钟。音频峰值 %.1f dBFS。\n'%(duration,len(imgs),nd,audiodur,rate,ch,audiodur/duration,20*np.log10(np.max(abs(pcm)))))
subprocess.run([ff,'-v','error','-i',str(dest),'-f','null','-'],check=True)
print(dest,dest.stat().st_size)
