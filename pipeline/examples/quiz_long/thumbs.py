import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
from PIL import ImageEnhance
import cv2
def fr(f,t):
    c=cv2.VideoCapture(f); c.set(1,int(t*c.get(5))); return Image.fromarray(cv2.cvtColor(c.read()[1],cv2.COLOR_BGR2RGB))
def cover(im,cx=.5,cy=.5,z=1.,w=W,h=H):
    iw,ih=im.size; cw=min(iw,ih*w/h)/z; ch=cw*h/w; x=min(max(cx*iw-cw/2,0),iw-cw); y=min(max(cy*ih-ch/2,0),ih-ch); return im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((w,h),Image.LANCZOS)
def grade(im,b,c,s): return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(b)).enhance(c)).enhance(s).convert('RGBA')
def shade(img,y0,a=190):
    g=np.zeros((H,W,4),np.uint8); yy=np.arange(H); g[...,3]=(np.clip((yy-y0)/(H-y0),0,1)*a)[:,None]; img.alpha_composite(Image.fromarray(g,'RGBA'))
def horses(img,h=430,rl=(255,200,120),rr=(140,200,255)):
    L=horse('charumera',h,rim_col=rl,tint=rl,tint_a=.04); R=horse('hakase',h,rim_col=rr,tint=rr,tint_a=.04); place(img,L,-20,H-h+30); place(img,R,W-R.width+20,H-h+30)
def ctr(img,t,y,x=None): img.alpha_composite(t,((W-t.width)//2 if x is None else x,y))
BK=(12,6,8)
O='/home/claude/out/'
li=fr('/home/claude/v/li2.mov',1); vi=Image.open('/home/claude/hebi/v/viper.jpg').convert('RGB'); av=Image.open('/home/claude/v/av1.jpg').convert('RGB'); ev=fr('/home/claude/v/ev3.mov',6)
# 案1：ライオン＋生き残れる？
img=grade(cover(li,.30,.42,1.22),1.05,1.2,1.25); light(img,350,250,420,(255,70,20),110); shade(img,430,215); img=vignette(img,.3); horses(img)
ctr(img,metal_text('あなたは',190,CHROME,rims=((40,10,10),(235,35,35),BK),rim_w=(5,9,15),glow=(255,60,40),depth=16,depth_col=(70,10,10),font=DELA),-20,-20)
ctr(img,metal_text('生き残れる？',236,RED,rims=((80,10,10),(255,255,255),BK),rim_w=(7,11,18),glow=(255,60,40),depth=22,depth_col=(90,10,0),seed=3,font=DELA),640)
save(img,O+'サムネ1_ライオン.jpg')
# 案2：毒ヘビ＋噛まれた！どうする？
img=grade(cover(vi,.55,.36,1.0),1.1,1.15,1.2); light(img,1650,200,420,(20,230,120),120); light(img,200,900,400,(20,120,90),110); shade(img,480,200); img=vignette(img,.25); horses(img,rl=(120,255,170))
ctr(img,metal_text('噛まれた！',230,CHROME,rims=((10,40,20),(40,235,110),BK),rim_w=(5,10,16),glow=(40,255,120),depth=18,depth_col=(10,60,30),font=DELA),-25,-25)
ctr(img,metal_text('どうする？',272,RED,rims=((80,10,10),(255,255,255),BK),rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(90,10,0),seed=3,font=DELA),605)
save(img,O+'サムネ2_毒ヘビ.jpg')
# 案3：3つのピンチ＋全10問
img=Image.new('RGBA',(W,H),(0,0,0,255)); P=[(vi,.55,.36,1.1),(li,.5,.4,1.05),(av,.4,.5,1.)]
for i,(im,cx,cy,z) in enumerate(P):
    pw=W//3+150; a=grade(cover(im,cx,cy,z,pw,H),1.08,1.18,1.25); m=Image.new('L',(pw,H),0); ImageDraw.Draw(m).polygon([(140 if i else 0,0),(pw,0),(pw-140 if i<2 else pw,H),(0,H)],fill=255); img.paste(a,(i*(W//3)-(70 if i else 0),0),m)
d=ImageDraw.Draw(img)
for i in (1,2): d.line((i*(W//3)+70,0,i*(W//3)-70,H),fill='white',width=16)
shade(img,420,220); img=vignette(img,.15); horses(img,rl=(255,200,120))
ctr(img,metal_text('命のピンチ 全10問',150,CHROME,rims=((20,20,40),(40,150,255),BK),rim_w=(5,9,15),glow=(60,140,255),depth=14,depth_col=(10,30,80),font=DELA),-15)
ctr(img,metal_text('生き残れ！',285,RED,rims=((80,10,10),(255,255,255),BK),rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(90,10,0),seed=3,font=DELA),595)
save(img,O+'サムネ3_3つのピンチ.jpg')
from glob import glob
S=Image.new('RGB',(1920,360+130))
for i,f in enumerate(sorted(glob(O+'サムネ?_*.jpg'))): im=Image.open(f); S.paste(im.resize((640,360)),(i*640,0)); S.paste(im.resize((220,124)),(i*640,364))
S.save('/tmp/t.jpg')
