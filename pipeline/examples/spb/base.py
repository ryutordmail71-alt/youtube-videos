import sys, math, random, subprocess, wave, json, numpy as np, cv2
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1920,1080,30
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FB,s)
    return _f[s]
GREEN=(140,240,122); BLUE=(170,205,255); RED=(255,90,90)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.8): x=max(0,min(1,x)); x-=1; return x*x*((s+1)*x+s)+1
def txt(d,xy,s,sz,fill='white',st=10,anchor='mm'):
    if sz<8: return
    d.text(xy,s,font=F(sz),fill=fill,stroke_width=st,stroke_fill=(0,0,0),anchor=anchor)
sys.path.insert(0,'/home/claude/sp')
import lib_clip as LC
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d
def C(n,st=0,cx=.5,cy=.5,z=1.0,sp=1.0): return (n,st,cx,cy,z,sp)
# AIの発見候補の回の図：ふるい（funnel）・大きな数字（num）
def draw_custom(fr,Ln,lt,k):
    fx=Ln['fx']
    if fx=='funnel':
        fr.alpha_composite(Image.new('RGBA',(W,H),(8,12,24,int(185*k)))); d=ImageDraw.Draw(fr)
        n=Ln.get('fk',0); txt(d,(W//2,150),'230万件 → 4件 のふるい',52,st=8)
        for i,(num,lab) in enumerate(FUN):
            if i>=max(1,n): break
            u=1 if i<n-1 else ease((lt-0.1)/0.4)
            if n==0: u=ease((lt-0.1)/0.4)*0.35
            y=230+i*92; wd=int(1300-i*190); x0=W//2-wd//2
            col=(40,60,110) if i<n-1 else (200,40,55)
            if i==5: col=(200,40,55)
            d.rounded_rectangle((x0,y,x0+int(wd*max(u,.05)),y+76),18,fill=col+(int(235*max(u,.3)),),outline=(255,255,255,int(200*u)),width=3)
            if u>0.3:
                txt(d,(W//2-60,y+38),num,52,fill='white',st=7,anchor='rm'); txt(d,(W//2-30,y+38),lab,40,fill=(255,230,170),st=6,anchor='lm')
        if n==0:
            for i,(num,lab) in enumerate(FUN):
                y=230+i*92; wd=int(1300-i*190); x0=W//2-wd//2; u=ease((lt-0.1-i*0.12)/0.3)
                if u<=0: continue
                d.rounded_rectangle((x0,y,x0+wd,y+76),18,outline=(255,255,255,int(150*u)),width=3)
                txt(d,(W//2,y+38),'？' if i>0 else num,48,fill=(220,220,230),st=6)
    if fx=='num':
        fr.alpha_composite(Image.new('RGBA',(W,H),(8,12,24,int(150*k)))); d=ImageDraw.Draw(fr)
        big,lab=Ln['num']; s=back((lt-0.05)/0.35)
        txt(d,(W//2,400),big,int(190*min(1.08,s)),fill=RED,st=14); txt(d,(W//2,580),lab,56,st=8)
STEPS=[('半まばたき','まぶたが半分だけ動く'),('目を細める','細めたまま止まる'),('目を閉じる','ゆっくり閉じることも')]
def draw_steps(fr,Ln,lt,k):
    fr.alpha_composite(Image.new('RGBA',(W,H),(8,12,24,int(170*k)))); d=ImageDraw.Draw(fr)
    txt(d,(W//2,170),Ln.get('stitle','猫の「ゆっくりまばたき」'),56,st=8)
    for i,(a,b) in enumerate(Ln.get('steps',STEPS)):
        u=ease((lt-0.1-i*0.45)/0.35) if not Ln.get('allin') else 1
        if u<=0: continue
        cx=W//2-560+i*560; y=420
        d.rounded_rectangle((cx-240,y-120,cx+240,y+150),26,fill=(30,40,80,int(230*u)),outline=(255,255,255,int(230*u)),width=4)
        txt(d,(cx,y-60),str(i+1),70,fill=RED,st=8); txt(d,(cx,y+20),a,58,st=8); txt(d,(cx,y+100),b,34,fill=(220,225,240),st=5)
        if i<2: txt(d,(cx+280,y),'→',60,st=6)
_dc=draw_custom
def draw_custom(fr,Ln,lt,k):
    if Ln['fx']=='steps': return draw_steps(fr,Ln,lt,k)
    return _dc(fr,Ln,lt,k)
