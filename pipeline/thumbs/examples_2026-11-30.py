# 2026-11-30 プロ型サムネの作例（pro.py）。① シャチvsホホジロザメ（切り抜き2体の対決）② 震度7（揺れる部屋＋地震計の線）

## ① ---
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
P='/home/claude/youtube-videos/assets/photos/orca-vs-shark/'
cv=pro.background(P+'s2.jpg', blur=30, dark=0.35, tint=(5,20,45), tint_a=0.55)
pro.light(cv, 420, 420, 520, (40,140,255), 120)
pro.light(cv, 1500, 420, 520, (255,40,40), 110)
orca=pro.grade(pro.cutout(P+'o2.jpg'),1.2,1.0,1.05); orca=pro.rim(orca,(120,200,255),12,255,14)
shark=pro.cutout(P+'s2.jpg'); shark=shark.crop((0,0,shark.width,int(shark.height*0.80))); shark=pro.grade(shark,1.15,1.05,1.05)
import numpy as _np
from PIL import Image as _I
_a=_np.asarray(shark.getchannel('A')).astype(_np.float32); _h=_a.shape[0]; _f=_np.clip((_h-_np.arange(_h))/(_h*0.30),0,1)[:,None]; shark.putalpha(_I.fromarray((_a*_f).astype(_np.uint8))); shark=pro.rim(shark,(255,90,70),12,255,14)
pro.place(cv, orca, 520, 470, h=900, flip=True)
pro.place(cv, shark, 1490, 480, w=1000, flip=True)
import numpy as np
from PIL import Image
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-620)/330,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(960,470),'VS',230,anchor='mm',grad=((255,255,255),(255,200,60)),stroke=6,stroke_fill=(40,20,0))
f=pro.BLACK(150); import PIL.ImageDraw as D
parts=[('本当に',(255,255,255)),('強い',(255,60,50)),('のは？',(255,255,255))]
tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,960),t,150,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
pro.save(cv,'orca_v2.jpg')

## ② ---
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
P='/home/claude/youtube-videos/assets/photos/shindo-room/'
src=Image.open(P+'lr2.jpg').convert('RGB')
def frame(rot, dx, dy):
    im=src.rotate(rot, resample=Image.BICUBIC, expand=False)
    s=max(pro.W/im.width, pro.H/im.height)*1.28; im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    x=(im.width-pro.W)//2+dx+60; y=(im.height-pro.H)//2+dy
    return im.crop((x,y,x+pro.W,y+pro.H))
base=frame(-6,0,0)
ghost1=frame(-3,-40,-12); ghost2=frame(-9,40,14)
cv=Image.blend(Image.blend(base,ghost1,0.25),ghost2,0.16)
cv=cv.filter(ImageFilter.GaussianBlur(1.2))
cv=ImageEnhance.Brightness(cv).enhance(0.75); cv=ImageEnhance.Contrast(cv).enhance(1.15)
cv=Image.blend(cv, Image.new('RGB',cv.size,(70,8,0)), 0.28).convert('RGBA')
pro.light(cv, 1500, 300, 500, (255,80,30), 70)
# 左を暗く
g=np.zeros((1080,1920,4),np.uint8); a=np.clip(1-np.arange(1920)/1150,0,1)**1.2*225; g[...,3]=a[None,:].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
# 地震計の線（光る）
d=ImageDraw.Draw(cv); rng=np.random.default_rng(4); pts=[]
for i,x in enumerate(range(0,1921,6)):
    amp=5+ (x/1920)**2.5*150; pts.append((x, 960+rng.normal(0,1)*amp*np.sin(i*0.9)))
lay=Image.new('RGBA',cv.size,(0,0,0,0)); dl=ImageDraw.Draw(lay); dl.line(pts,fill=(255,70,40,255),width=6)
cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10))); cv.alpha_composite(lay)
pro.title(cv,(90,330),'震度7',330,anchor='ls',grad=((255,90,70),(200,0,0)),stroke=10,stroke_fill=(255,255,255))
pro.title(cv,(100,520),'あなたの部屋で',120,anchor='ls',fill=(255,255,255),stroke=4)
pro.title(cv,(100,680),'何が飛ぶ？',150,anchor='ls',fill=(255,210,80),stroke=5)
cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
pro.save(cv,'shindo_v2.jpg')
