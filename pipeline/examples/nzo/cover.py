import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/nzo')
import neon
from neon import *
import lib_clip as LC
from PIL import Image, ImageEnhance
CW,CH=1080,1920
im=LC.get(('dogyawn2',8.8,.5,.5,1.0,1),0,CW,CH)
im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.1).convert('RGBA')
t1=metal_text('あくびの理由',150,CHROME,rims=((40,0,60),(220,140,255),(15,0,25)),rim_w=(5,9,14),glow=(200,120,255),depth=14,depth_col=(40,10,70),font=DELA)
t2=metal_text('まだ不明',220,GOLD,rims=((90,50,0),(255,255,255),(30,15,0)),rim_w=(7,12,18),glow=(255,190,60),depth=22,depth_col=(110,60,0),font=DELA,seed=2)
im.alpha_composite(t1,(max(0,CW//2-t1.width//2),180)); im.alpha_composite(t2,(max(0,CW//2-t2.width//2),400))
L=horse('charumera',360); R=horse('hakase',360)
im.alpha_composite(L,(0,CH-L.height+20)); im.alpha_composite(R,(CW-R.width,CH-R.height+20))
im.convert('RGB').save('/home/claude/nzo/cover_vertical.jpg',quality=92)
