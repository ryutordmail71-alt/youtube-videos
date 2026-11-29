# 2026-11-29 他チャンネル調査を反映したサムネ（インパクト型）
# ① 深海の超巨大生物（大きさの棒で比べる） ② ゾンビ（ISSの夜の日本＋感染の赤）
# 写真: assets/photos/shinkai-kyodai/pr1.jpg, NASA iss040e081462

## ① ---
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs')
from thumbkit import *
import thumbkit as tk
from PIL import Image, ImageDraw, ImageFilter
P='/home/claude/youtube-videos/assets/photos/shinkai-kyodai/'
im=cover(Image.open(P+'pr1.jpg'), cx=0.42, cy=0.5, zoom=1.05)
im=grade(im, contrast=1.25, sat=1.25, bright=1.05)
im=left_shade(im, strength=0.9, end=0.55); im=vignette(im, 0.6)
im=glow(im, 1450, 330, 260, (40,160,255), 60)
impact_lines(im, [[('クジラより',150,'w')],[('長い',300,'r')],[('深海生物',150,'w'),('がいる',90,'w')]], x=70, y0=70, gap=10, max_w=880)
# scale bars
d=ImageDraw.Draw(im); X0=80; L50=1400; L30=int(L50*30/50)
f=SANS(56)
for y,L,col,lab in [(890,L30,(235,235,235),'シロナガスクジラ 30m'),(990,L50,(255,210,80),'？？？ 50m')]:
    g=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(g).rounded_rectangle((X0,y-12,X0+L,y+12),12,fill=col+(255,)); 
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)) if col[0]==255 and col[2]==80 else Image.new('RGBA',im.size,(0,0,0,0)))
    ImageDraw.Draw(im).rounded_rectangle((X0,y-15,X0+L,y+15),15,fill=col+(255,))
    tk._shadow_text(im,(X0+L+20,y+15),lab,f,col); ImageDraw.Draw(im).text((X0+L+20,y+15),lab,font=f,fill=col,anchor='ls')
save(im,'thumb_new.jpg')

## ② ---
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs')
from thumbkit import *
import thumbkit as tk, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src=Image.open('jp.jpg').convert('RGB')
im=cover(src, cx=0.5, cy=1.0, zoom=1.0)
tx,ty=tk.MAP(1232,1040)
a=np.asarray(im.convert('RGB')).astype(np.float32)
lum=a.mean(-1,keepdims=True)/255
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt((xx-tx)**2+((yy-ty)*1.2)**2)
inf=np.clip(1-(r-200)/700,0,1)[...,None]**1.2
red=np.concatenate([np.clip(lum*2.2,0,1)*255, lum*40, lum*35],-1)
out=a*(1-inf)+red*inf
im=Image.fromarray(np.clip(out*1.15,0,255).astype(np.uint8)).convert('RGBA')
im=glow(im,int(tx),int(ty),330,(255,20,20),95)
im=glow(im,int(tx),int(ty),140,(255,60,40),120)
im=left_shade(im,strength=0.85,end=0.6); im=vignette(im,0.5)
y=impact_lines(im,[[('ゾンビ',150,'w'),('1',170,'y'),('人で',150,'w')],[('日本',150,'w'),('は',90,'w'),('何日',150,'y'),('で',90,'w')],[('全滅？',270,'r')]],x=70,y0=60,gap=14,max_w=1000)
# badge
d=ImageDraw.Draw(im); f=SANS(52); t='1億2600万人シミュレーション'
w=f.getlength(t); bx,by=80,y+30
d.rounded_rectangle((bx,by,bx+w+60,by+90),14,fill=(200,20,28,255))
d.text((bx+30,by+66),t,font=f,fill=(255,255,255),anchor='ls')
f2=SANS(40); dd=ImageDraw.Draw(im); dd.ellipse((tx-12,ty-12,tx+12,ty+12),fill=(255,255,255),outline=(0,0,0),width=3); dd.text((int(tx)+28,int(ty)+15),'渋谷',font=SANS(52),fill=(255,255,255),anchor='ls',stroke_width=5,stroke_fill=(0,0,0))
save(im,'zombie_thumb.jpg')
Image.open('zombie_thumb.jpg').resize((360,203)).save('zsmall.png')
