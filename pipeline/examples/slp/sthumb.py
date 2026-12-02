import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image
P='/home/claude/slp/ph/'
V = len(sys.argv) > 1   # 縦カバー
if V: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv=pro.background(P+'nt3.jpg', blur=22, dark=0.40, tint=(10,20,60), tint_a=0.6)
mk=pro.grade(pro.cutout(P+'yw1.jpg'),1.15,1.05,1.1)
ck=pro.grade(pro.cutout(P+'ck2.jpg'),1.2,1.0,1.1); ck=pro.rim(ck,(255,90,70),10,255,12)
def botfade(s,f0,f1):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; y=np.arange(h)/h; f=np.clip((f1-y)/(f1-f0),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
mk=botfade(mk,0.85,1.0)
def ell(s,cx,cy,rx,ry,soft=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h,w=a.shape; yy,xx=np.mgrid[0:h,0:w]
    r=np.sqrt(((xx/w-cx)/rx)**2+((yy/h-cy)/ry)**2); f=np.clip((1-r)/soft+0,0,1); s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
mk=ell(mk,0.52,0.6,0.5,0.62,0.3)
def topfade(s,f1):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; y=np.arange(h)/h; f=np.clip(y/f1,0,1)[:,None]**1.5; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
mk=topfade(mk,0.22); mk=pro.rim(mk,(140,190,255),6,140,14)
if not V:
    pro.light(cv, 1350, 470, 650, (70,120,255), 120); pro.light(cv, 420, 820, 380, (255,70,60), 90)
    pro.place(cv, mk, 1330, 560, h=1150)
    pro.place(cv, ck, 330, 820, h=430, rot=-8)
    pro.title(cv,(70,110),'人間は',120,anchor='lm',fill=(255,255,255),stroke=5)
    pro.title(cv,(60,300),'寝ないで',190,anchor='lm',fill=(255,255,255),stroke=6)
    pro.title(cv,(60,510),'何日？',230,anchor='lm',fill=(255,55,45),stroke=7)
    cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3); pro.save(cv,'/home/claude/slp/slp_thumb.jpg')
else:
    pro.light(cv, 540, 1100, 600, (70,120,255), 120); pro.light(cv, 760, 1600, 300, (255,70,60), 90)
    pro.place(cv, mk, 560, 1120, h=1100)
    pro.place(cv, ck, 820, 1600, h=380, rot=-8)
    pro.title(cv,(540,170),'人間は',120,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(540,340),'寝ないで',170,anchor='mm',fill=(255,255,255),stroke=6)
    pro.title(cv,(540,540),'何日？',210,anchor='mm',fill=(255,55,45),stroke=7)
    cv=pro.vignette(cv,0.5); cv.convert('RGB').save('/home/claude/slp/slp_cover.jpg',quality=92)
