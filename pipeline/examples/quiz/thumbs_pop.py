import sys, numpy as np
sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import horse, place, W, H
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
RF='/home/claude/youtube-videos/assets/fonts/MPLUSRounded1c-ExtraBold.ttf'
def pop(text,size,top,bot,outline=(255,255,255),edge=(70,35,25),ow=16,ew=16):
    f=ImageFont.truetype(RF,size); bb=f.getbbox(text); w=bb[2]-bb[0]+2*(ow+ew)+40; h=bb[3]-bb[1]+2*(ow+ew)+40
    off=(ow+ew+20-bb[0],ow+ew+20-bb[1])
    def m(sw):
        M=Image.new('L',(w,h),0); ImageDraw.Draw(M).text(off,text,font=f,fill=255,stroke_width=sw,stroke_fill=255); return M
    core=m(0); o1=m(ow); o2=m(ow+ew)
    L=Image.new('RGBA',(w,h),(0,0,0,0))
    sh=Image.new('RGBA',(w,h),(0,0,0,0)); sh.putalpha(o2.point(lambda v:int(v*0.45))); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)),(6,10))
    e=Image.new('RGBA',(w,h),edge+(255,)); e.putalpha(o2); L.alpha_composite(e)
    o=Image.new('RGBA',(w,h),outline+(255,)); o.putalpha(o1); L.alpha_composite(o)
    g=np.zeros((h,w,4),np.uint8); t=np.linspace(0,1,h)[:,None]
    for c in range(3): g[...,c]=(top[c]*(1-t)+bot[c]*t).astype(np.uint8)
    g[...,3]=np.asarray(core); G=Image.fromarray(g,'RGBA')
    # 上のつや
    gl=np.zeros((h,w,4),np.uint8); gl[...,:3]=255; gl[...,3]=(np.asarray(core)*(np.clip(1-np.linspace(0,1,h)*2.2,0,1)[:,None])*0.45).astype(np.uint8)
    G.alpha_composite(Image.fromarray(gl,'RGBA')); L.alpha_composite(G)
    return L
def bg(path,flip=False,shift=0,sat=1.35,br=1.08):
    im=Image.open(path).convert('RGB')
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.resize((W,H)); im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Brightness(im).enhance(br); im=ImageEnhance.Contrast(im).enhance(1.1)
    c=Image.new('RGB',(W,H)); c.paste(im,(shift,0)); 
    if shift>0: c.paste(im.crop((0,0,shift,H)).transpose(Image.FLIP_LEFT_RIGHT),(0,0))
    img=c.convert('RGBA')
    g=np.zeros((H,W,4),np.uint8); g[...,:3]=(255,255,255); g[...,3]=(np.clip(1-np.arange(W)/1000,0,1)**1.6*90)[None,:].astype(np.uint8); img.alpha_composite(Image.fromarray(g,'RGBA'))
    return img
def accent(img,x,y,col,ang=-30,n=3):
    d=ImageDraw.Draw(img)
    import math
    for i in range(n):
        a=math.radians(ang+i*28); x2=x+math.cos(a)*70; y2=y+math.sin(a)*70
        d.line((x+math.cos(a)*20,y+math.sin(a)*20,x2,y2),fill=col,width=16)
WHITE=((255,255,255),(232,236,242)); YEL=((255,238,80),(255,176,0)); RED=((255,110,120),(232,40,70)); BLUE=((120,220,255),(20,140,230))

v=sys.argv[1]; out=f'/home/claude/quiz/th/thumb_{v}.jpg'
def collage(names):
    img=Image.new('RGBA',(W,H))
    cw=W//2; chh=H//2
    for i,n in enumerate(names):
        im=Image.open(f'/home/claude/quiz/th/{n}.jpg').convert('RGB'); im=ImageEnhance.Color(im).enhance(1.3).resize((cw,chh)); img.paste(im,((i%2)*cw,(i//2)*chh))
    return img
if v=='A':
    img=collage(['owl','polar','octopus','camel'])
    g=np.zeros((H,W,4),np.uint8); g[...,3]=70; img.alpha_composite(Image.fromarray(g,'RGBA'))
    t1=pop('全部当てたら',150,*WHITE); t2=pop('動物博士',260,*YEL); t3=pop('30問クイズ',170,*RED)
    img.alpha_composite(t1,((W-t1.width)//2,60)); img.alpha_composite(t2,((W-t2.width)//2,290)); img.alpha_composite(t3,((W-t3.width)//2,640))
elif v=='B':
    img=bg('/home/claude/quiz/th/polar.jpg',flip=True)
    t1=pop('ホッキョクグマの',140,*WHITE); t2=pop('皮ふは何色？',190,*BLUE); t3=pop('答えは本編',150,*RED)
    img.alpha_composite(t1,(30,40)); img.alpha_composite(t2,(10,260)); img.alpha_composite(t3,(30,560))
else:
    img=collage(['panda','kangaroo','owl','camel'])
    g=np.zeros((H,W,4),np.uint8); g[...,3]=60; img.alpha_composite(Image.fromarray(g,'RGBA'))
    t1=pop('ちゃるめらと勝負',140,*WHITE); t2=pop('動物クイズ',230,*YEL); t3=pop('30問',230,*RED)
    img.alpha_composite(t1,((W-t1.width)//2,40)); img.alpha_composite(t2,((W-t2.width)//2,250)); img.alpha_composite(t3,((W-t3.width)//2,560))
    Lh=horse('charumera',380); Rh=horse('hakase',380); place(img,Lh,-10,H-Lh.height+10); place(img,Rh,W-Rh.width+10,H-Rh.height+10)
rgb=img.convert('RGB'); rgb.resize((1280,720),Image.LANCZOS).save(out,quality=93); rgb.resize((360,203),Image.LANCZOS).save(out.replace('.jpg','_small.png')); print(out)
