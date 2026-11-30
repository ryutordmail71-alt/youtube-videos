import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P='/home/claude/wnt/ph/'
def make(Wd,Hd,out,vertical=False):
    pro.W,pro.H=Wd,Hd
    cv=pro.background(P+'iss073e0842595.jpg', blur=0, dark=1.15, tint=(5,15,40), tint_a=0.12, cx=0.62 if not vertical else 0.6, cy=0.3, zoom=1.15 if not vertical else 1.0)
    if not vertical:
        sh=np.zeros((Hd,Wd,4),np.uint8); a=np.clip((1050-np.arange(Wd))/850,0,1)**1.3*200; sh[...,3]=a[None,:].astype(np.uint8); cv.alpha_composite(Image.fromarray(sh,'RGBA'))
    cx,cy,R=(1520,560,330) if not vertical else (540,1050,380)
    pro.light(cv, cx, cy, int(R*1.5), (40,120,255), 90)
    # レンズの中：点の群衆（1つだけ赤）
    L=Image.new('RGBA',(2*R,2*R),(6,10,22,255)); d=D.Draw(L); sp=34
    for y in range(-sp,2*R+sp,sp):
        for x in range(-sp,2*R+sp,sp): d.ellipse((x-9,y-9,x+9,y+9),fill=(150,180,220,255))
    rx,ry=R+sp*1-0, R+0
    rx=(R//sp)*sp; ry=(R//sp)*sp
    gl=Image.new('RGBA',L.size,(0,0,0,0)); D.Draw(gl).ellipse((rx-60,ry-60,rx+60,ry+60),fill=(255,50,40,200)); L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    D.Draw(L).ellipse((rx-13,ry-13,rx+13,ry+13),fill=(255,60,50,255)); D.Draw(L).ellipse((rx-40,ry-40,rx+40,ry+40),outline=(255,70,60,255),width=7)
    m=Image.new('L',L.size,0); D.Draw(m).ellipse((0,0,2*R-1,2*R-1),fill=255); L.putalpha(m)
    sh2=Image.new('RGBA',cv.size,(0,0,0,0)); D.Draw(sh2).ellipse((cx-R+20,cy-R+30,cx+R+20,cy+R+30),fill=(0,0,0,200)); cv.alpha_composite(sh2.filter(ImageFilter.GaussianBlur(30)))
    cv.alpha_composite(L,(cx-R,cy-R))
    d=D.Draw(cv); d.ellipse((cx-R-14,cy-R-14,cx+R+14,cy+R+14),outline=(225,232,245,255),width=22); d.ellipse((cx-R-14,cy-R-14,cx+R+14,cy+R+14),outline=(120,140,170,255),width=4)
    # 取っ手
    import math
    a=math.radians(45); x0,y0=cx+(R+20)*math.cos(a),cy+(R+20)*math.sin(a); x1,y1=cx+(R+230)*math.cos(a),cy+(R+230)*math.sin(a)
    d.line((x0,y0,x1,y1),fill=(40,44,56,255),width=70); d.line((x0,y0,x1,y1),fill=(90,96,112,255),width=50)
    hl=Image.new('RGBA',cv.size,(0,0,0,0)); D.Draw(hl).arc((cx-R+30,cy-R+30,cx+R-30,cy+R-30),200,250,fill=(255,255,255,120),width=18); cv.alpha_composite(hl.filter(ImageFilter.GaussianBlur(6)))
    if not vertical:
        pro.title(cv,(80,300),'指名手配 約660人',118,anchor='lm',fill=(255,255,255),stroke=5)
        x=80
        for t,c in [('なぜ',(255,255,255)),('見つからない',(255,55,45)),('？',(255,255,255))]:
            pro.title(cv,(x,520),t,138,anchor='lm',fill=c,stroke=6); x+=D.Draw(cv).textlength(t,font=pro.BLACK(138))
    else:
        pro.title(cv,(540,300),'指名手配 約660人',110,anchor='mm',fill=(255,255,255),stroke=5)
        pro.title(cv,(540,500),'19万人に1人',120,anchor='mm',fill=(255,255,255),stroke=5)
        pro.title(cv,(540,1580),'なぜ',150,anchor='mm',fill=(255,255,255),stroke=6)
        pro.title(cv,(540,1760),'見つからない？',140,anchor='mm',fill=(255,55,45),stroke=6)
    cv=pro.vignette(cv,0.45); cv=pro.grain(cv,3)
    if vertical: cv.convert('RGB').save(out,quality=92)
    else: pro.save(cv,out)
make(1920,1080,'/home/claude/wnt/out/wnt_thumb.jpg')
make(1080,1920,'/home/claude/wnt/out/wnt_cover.jpg',True)
