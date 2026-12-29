import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/sp')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw
def base(spec,sat=1.15,br=.7):
    im=LC.get(spec,0,W,H); im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=330):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0)); GOLD_R=((60,30,0),(255,250,220),(25,10,0))
def crop(t):
    a=t.split()[-1].point(lambda v:255 if v>90 else 0); return t.crop(a.getbbox())
def fit(t,w,h):
    k=min(w/t.width,h/t.height); return t.resize((int(t.width*k),int(t.height*k)),Image.LANCZOS)
def mt(s,sz,st,rim,glow,dc,seed=1): return crop(metal_text(s,sz,st,rims=rim,rim_w=(6,10,16),glow=glow,depth=18,depth_col=dc,font=DELA,seed=seed))
v=sys.argv[1]
if v=='A':
    img=base(('iss',3.0,.62,.5,1.15,1),br=.85); img=vignette(img,.3); light(img,1400,350,500,(60,170,255),110)
    t1=fit(mt('宇宙に半年',170,CHROME,BLUE_R,(60,170,255),(10,30,70)),980,230)
    t2=fit(mt('骨は',220,CHROME,BLUE_R,(60,170,255),(10,30,70),2),560,250)
    t3=fit(mt('何%へる？',260,RED,RED_R,(255,60,40),(100,15,0),3),1120,330)
    img.alpha_composite(t1,(50,40)); img.alpha_composite(t2,(60,60+t1.height)); img.alpha_composite(t3,(50,80+t1.height+t2.height)); horses(img)
elif v=='B':
    img=base(('icy',6.0,.55,.6,1.1,1),br=.75,sat=.8); img=vignette(img,.35); light(img,960,300,600,(60,170,255),90)
    t1=fit(mt('宇宙から帰ると',170,CHROME,BLUE_R,(60,170,255),(10,30,70)),1100,170)
    t2=fit(mt('歩けない？',300,GOLD,GOLD_R,(255,170,40),(110,60,0),2),1300,300)
    img.alpha_composite(t1,((W-t1.width)//2,40)); img.alpha_composite(t2,((W-t2.width)//2,70+t1.height)); horses(img,300)
else:
    img=base(('night',12.0,.5,.5,1.0,1),br=.9); img=vignette(img,.3); light(img,1300,600,500,(255,60,40),90)
    t1=fit(mt('宇宙の1か月で',170,CHROME,BLUE_R,(60,170,255),(10,30,70)),900,170)
    t2=fit(mt('お年寄りの',200,EMERALD,BLUE_R,(60,220,160),(10,50,40),2),700,190)
    t3=fit(mt('1年分以上',260,RED,RED_R,(255,60,40),(100,15,0),3),900,250)
    t4=fit(mt('骨がへる',200,GOLD,GOLD_R,(255,170,40),(110,60,0),4),600,180)
    y=30
    for t in (t1,t2,t3,t4): img.alpha_composite(t,(50,y)); y+=t.height+14
    horses(img,300)
save(img,f'/home/claude/sp/thumb_{v}.jpg')
