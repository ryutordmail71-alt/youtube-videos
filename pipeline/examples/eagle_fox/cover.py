import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
import neon
neon.W,neon.H=1080,1920
from neon import *
W,H=1080,1920; OUT='/home/claude/w147/'
exec(open('/home/claude/w147/thumbs.py').read().split('# A')[0].split("OUT='/home/claude/w147/'")[1].replace('from neon import *',''))
img=sky(1)
e=cut(E0,1150,(255,210,140)); f=fade_bottom(cut(F0,620,(255,170,90)),0.3)
place(img,f,330,1000); place(img,e,10,620)
Lh=horse('charumera',440,rim_col=(255,190,120),tint=(255,170,100),tint_a=0.06); Rh=horse('hakase',440,rim_col=(140,170,255),tint=(160,150,255),tint_a=0.06)
place(img,Lh,-20,H-Lh.height+20); place(img,Rh,W-Rh.width+20,H-Rh.height+20)
img=vignette(img,0.25)
t1=metal_text('キツネごと',190,CHROME,rims=((20,20,40),(120,160,255),(5,5,15)),rim_w=(5,9,14),glow=(120,150,255),depth=16,depth_col=(30,30,70),seed=1,font=DELA)
t2=metal_text('空へ!?',300,RED,rims=((80,10,10),(255,220,120),(20,5,0)),rim_w=(6,12,18),glow=(255,80,40),depth=22,depth_col=(100,20,0),seed=2,font=DELA,tilt=-0.05)
img.alpha_composite(t1,((W-t1.width)//2,150)); img.alpha_composite(t2,((W-t2.width)//2,380))
img.convert('RGB').save('/home/claude/w147/cover.jpg',quality=92)
img.convert('RGB').resize((270,480)).save('/tmp/claude-0/cover_s.jpg')
