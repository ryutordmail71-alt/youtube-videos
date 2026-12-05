import json, subprocess, sys, numpy as np
sys.path.insert(0,'/home/claude/whl'); from nar import NAR
import render_h as R
SR=48000; N=int(R.TOTAL_H*SR)+SR
voice=np.zeros(N,np.float32); sfx=np.zeros(N,np.float32)
def rd(p):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-']); return np.frombuffer(raw,np.float32).copy()
def put(buf,t,x,g=1.0):
    a=int(t*SR); e=min(len(buf),a+len(x)); buf[a:e]+=x[:e-a]*g
def tone(f,L,g,dec):
    t=np.arange(int(L*SR))/SR; return (np.sin(2*np.pi*f*t)*np.exp(-t*dec)*np.minimum(1,t/0.005)*g).astype(np.float32)
def pop(g=0.25):
    t=np.arange(int(0.18*SR))/SR; f=900*np.exp(-t*12)+300
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*22)*g).astype(np.float32)
for k,_,_ in NAR: put(voice,R.T[k][0],rd(f'voice/{k}.wav'))
put(voice,R.END0+0.6,rd('voice/es.wav'))
put(sfx,0.0,tone(523.25,1.6,0.13,3.5))
for k in ('k2b','k3a','ans'): put(sfx,R.T[k][0]+0.02,pop(0.18))
for k in ('k1','k2','k3'): put(sfx,R.T[k][0],tone(880,0.35,0.06,9))
bgm=rd('/home/claude/bgm/Investigations.mp3'); bgm=np.tile(bgm,int(N/len(bgm))+1)[:N]
env=np.abs(voice); k=int(0.25*SR); env=np.convolve(env,np.ones(k)/k,'same')
duck=np.where(env>0.01,0.35,1.0).astype(np.float32); duck=np.convolve(duck,np.ones(k)/k,'same').astype(np.float32)
fade=np.ones(N,np.float32); f=int(1.5*SR); fade[-f:]=np.linspace(1,0,f)
((voice+sfx+bgm*0.20*duck)*fade).astype(np.float32).tofile('mix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','mix.f32','-i','video_h.mp4',
 '-filter_complex','[0:a]highpass=f=60,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,loudnorm=I=-10.3:TP=-1.5:LRA=9,alimiter=limit=0.78:level=false,volume=0.2dB[a]',
 '-map','1:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-shortest','-movflags','+faststart','whale_tb_main.mp4'],check=True)
print('ok')
