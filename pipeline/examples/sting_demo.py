import sys, subprocess, wave
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as S
FPS = 30
def write(path, frames, W, H):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
def wav(path, y, sr=48000):
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
n = int(S.DUR * FPS)
# 1) 単体（空の背景）横・縦
for tag, W, H in (('h', 1920, 1080), ('v', 1080, 1920)):
    write(f'/home/claude/sting/sky_{tag}.mp4', [S.sting(i / FPS, None, W, H) for i in range(n)], W, H)
# 2) UVB 本編の場面の上に（フックの最後→合図→次の場面）
src = '/home/claude/uvb/uvb_main_f.mp4'; T0 = 22.2; T1 = 25.7   # フックの終わり〜次の場面の始まり
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(T1 - 0.05), '-i', src, '-frames:v', '1', '/home/claude/sting/bg.png'])
bg = Image.open('/home/claude/sting/bg.png')
write('/home/claude/sting/mid.mp4', [S.sting(i / FPS, bg) for i in range(n)], 1920, 1080)
wav('/home/claude/sting/mid.wav', S.sound())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/home/claude/sting/mid.mp4', '-i', '/home/claude/sting/mid.wav', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '160k', '/home/claude/sting/mid_a.mp4'])
for tag in ('h', 'v'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/home/claude/sting/sky_{tag}.mp4', '-i', '/home/claude/sting/mid.wav', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '160k', f'/home/claude/sting/sky_{tag}_a.mp4'])
# つなぐ：本編 T0〜T1 ＋ 合図 ＋ 本編 T1〜T1+5
for nm, a, b in (('pre', T0, T1), ('post', T1, T1 + 5)):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', src, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '160k', f'/home/claude/sting/{nm}.mp4'])
open('/home/claude/sting/l.txt', 'w').write("file 'pre.mp4'\nfile 'mid_a.mp4'\nfile 'post.mp4'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', '/home/claude/sting/l.txt', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '/home/claude/sting/demo_uvb.mp4'])
print('ok')
