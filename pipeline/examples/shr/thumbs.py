import sys, random; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/shr')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw, ImageFont, ImageFilter
NB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
def FF(z): return ImageFont.truetype(NB,z)
def page(h=560):
    PW,PH=440,600
    p=Image.new('RGB',(PW,PH),(248,246,238)); d=ImageDraw.Draw(p)
    for y in range(100,PH-40,36): d.line((40,y,PW-40,y),fill=(205,215,230),width=2)
    d.text((PW//2,58),'秘密のメモ',font=FF(48),fill=(200,40,40),anchor='mm')
    for i,x in enumerate(['ニンジンの','隠し場所は','冷蔵庫の','2段目','博士には','内緒！']): d.text((50,150+i*72),x,font=FF(56),fill=(30,30,45),anchor='lm')
    s=h/PH; return p.resize((int(PW*s),h),Image.LANCZOS).convert('RGBA')
def strips_layer(pg,split=0.5,gap=14,seed=4):
    rr=random.Random(seed); n=12; sw=pg.width/n; out=Image.new('RGBA',(pg.width*3,pg.height+300),(0,0,0,0)); ox=40; oy=150
    for i in range(n):
        im=pg.crop((int(i*sw),0,int((i+1)*sw),pg.height))
        if i<n*split: x=ox+int(i*sw); y=oy; a=0
        else:
            k=(i-n*split+1); x=ox+int(i*sw)+int(k*gap*rr.uniform(2,3)); y=oy+int(rr.uniform(-110,110)); a=rr.uniform(-25,25)
        r=im.rotate(a,expand=True,resample=Image.BICUBIC)
        sh=Image.new('RGBA',r.size,(0,0,0,0)); sh.putalpha(r.split()[3].point(lambda v:int(v*0.5)))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)),(x+10,y+12)); out.alpha_composite(r,(x,y))
    return out
def base(spec,sat=1.2,br=.9):
    im=LC.get(spec,0,W,H)
    im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=360):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
v=sys.argv[1]
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0))
if v=='A':
    img=base(('scraps',6.0,.5,.55,1.0,1),br=.55,sat=.9); light(img,420,360,520,(40,150,255),110); light(img,1400,300,500,(255,60,60),90); img=vignette(img,.35)
    st=strips_layer(page(600),.5,gap=9); place(img,st,-10,40,shadow=False)
    t1=metal_text('AIなら',190,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('3分44秒',210,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(W-t1.width-60,40)); img.alpha_composite(t2,(W-t2.width-10,270)); horses(img,330)
elif v=='B':
    img=base(('blade',2.0,.5,.5,1.0,1),br=.6,sat=1.0); light(img,1450,300,560,(60,230,130),110); img=vignette(img,.35)
    st=strips_layer(page(620),.42,gap=9,seed=7); place(img,st,-20,20,shadow=False)
    t1=metal_text('切った紙が',150,CHROME,rims=((10,50,30),(60,240,140),(5,20,10)),rim_w=(5,9,14),glow=(60,240,140),depth=16,depth_col=(10,60,30),font=DELA)
    t2=metal_text('元どおり！？',170,EMERALD,rims=((0,50,20),(255,255,255),(5,20,10)),rim_w=(7,12,18),glow=(60,255,140),depth=24,depth_col=(0,70,30),font=DELA,seed=2)
    img.alpha_composite(t1,(W-t1.width-50,60)); img.alpha_composite(t2,(W-t2.width-20,280)); horses(img,330)
else:
    img=base(('shred1',1.0,.5,.4,1.0,1),br=.55,sat=1.0); light(img,1400,260,560,(255,50,60),120); light(img,400,600,420,(60,120,255),90); img=vignette(img,.35)
    st=strips_layer(page(600),.0,gap=6,seed=9); place(img,st,-40,40,shadow=False)
    t1=metal_text('シュレッダー',150,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('AIに勝てる？',165,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(W-t1.width-40,60)); img.alpha_composite(t2,(W-t2.width-10,280)); horses(img,330)
save(img,f'/home/claude/shr/thumb_{v}.jpg')
