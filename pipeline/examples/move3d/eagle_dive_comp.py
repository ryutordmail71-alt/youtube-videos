import math, subprocess, wave, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1920,1080,30
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
_f={}
def F(s):
    s=max(8,int(s)); 
    if s not in _f: _f[s]=ImageFont.truetype(FB,s)
    return _f[s]
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((170,170))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((170,170))
GREEN=(140,240,122); BLUE=(170,205,255)
T_DIVE,T_HIT=52,74
def back(x,s=2.0): x=max(0,min(1,x)); x-=1; return x*x*((s+1)*x+s)+1
SUBS=[(0,30,'K','空の上から、狙ってる'),(30,52,'Z','なんか、光ってる…！'),(52,74,'K','急降下！'),(74,110,'Z','うわ、一瞬でつかんだ！'),(110,150,'K','この速さで、水に飛びこむ')]
def frame(f):
    im=cv2.imread(f'/tmp/claude-0/e3d/all/f_{f:04d}.png')
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    # 光のにじみ（明るい所だけ）
    br=np.clip(im-200,0,255); bl=cv2.GaussianBlur(br,(0,0),18)+cv2.GaussianBlur(br,(0,0),45)
    im=np.clip(im+bl*0.9,0,255)
    # 周辺を少し暗く
    yy,xx=np.mgrid[0:H,0:W]; v=1-0.35*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
    im=im*np.clip(v,0.55,1)[...,None]
    fr=Image.fromarray(cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2RGB)).convert('RGBA'); d=ImageDraw.Draw(fr)
    # 数字（ダミー）：1文字ずつ落ちて弾む
    s='時速○○km'
    for i,ch in enumerate(s):
        u=(f-(T_HIT+6)-i*2)/9
        if u<0: continue
        y=300-220*(1-back(u)); x=1180+i*105
        for k in range(9,0,-1): d.text((x+k*1.4,y+k*1.8),ch,font=F(130),fill=(70,25,5),anchor='mm')
        d.text((x,y),ch,font=F(130),fill=(255,190,120),anchor='mm',stroke_width=6,stroke_fill=(20,5,0))
    if f>T_HIT+6:
        a=min(1,(f-T_HIT-6)/8); d.text((1530,170),'ワシの急降下',font=F(54*a+1),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
    for i,(im2,w) in enumerate(((HZ,'Z'),(HK,'K'))):
        dy=0
        if w=='Z' and 0<f-(T_HIT+3)<18: dy=-int(math.sin(math.pi*(f-T_HIT-3)/18)*70)
        if w=='K' and 52<=f<60: dy=-int(math.sin(math.pi*(f-52)/8)*30)
        fr.alpha_composite(im2,(40+i*185,1060-im2.height+dy))
    d.text((40+HZ.width//2,1062),'ちゃるめら',font=F(22),fill=GREEN,anchor='mt'); d.text((225+HK.width//2,1062),'博士',font=F(22),fill=BLUE,anchor='mt')
    for a,b,w,t in SUBS:
        if a<=f<b: d.text((W//2+150,1000),t,font=F(58),fill=GREEN if w=='Z' else BLUE,anchor='mm',stroke_width=8,stroke_fill='black')
    d.text((W-30,30),'※3DCGのイメージ・見本（数字はダミー）',font=F(24),fill=(235,235,240),anchor='rt',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
sr=48000; TOT=150/FPS; buf=np.zeros(int((TOT+1)*sr),np.float32)
def tone(t0,fq,a=0.12,dur=0.3,dec=14):
    x=np.arange(int(dur*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*dec)*np.minimum(1,x/0.004)*a; i=int(t0*sr); buf[i:i+len(s)]+=s
for k in range(7): tone((30+k*3)/FPS,440+k*40,0.05,0.15,25)
tone(T_DIVE/FPS,659,0.08,0.3,12)
tone(T_HIT/FPS,196,0.24,0.7,6); tone(T_HIT/FPS,392,0.12,0.4,10)
tone((T_HIT+6)/FPS,523,0.1); tone((T_HIT+10)/FPS,784,0.1)
a=(np.clip(buf,-1,1)*32767).astype(np.int16)
with wave.open('/tmp/claude-0/e3d/sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/claude-0/e3d/sfx.wav','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-shortest','/home/claude/mock/move_3d.mp4'],stdin=subprocess.PIPE)
for f in range(150): p.stdin.write(frame(f).tobytes())
p.stdin.close(); p.wait(); print('ok')
