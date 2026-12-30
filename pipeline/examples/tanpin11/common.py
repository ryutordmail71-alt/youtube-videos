import sys; sys.path.insert(0,'/home/claude')
import short
from short import *
import cv2
def ph(f,w): im=Image.open(f).convert('RGB'); return np.array(im.resize((w,int(im.height*w/im.width)),Image.LANCZOS))
def cut(a,cx,cy=.5,z=1.):
    h,w=a.shape[:2]; ch=h/z; cw=min(w,ch*W/H); ch=cw*H/W; x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch))
    return cv2.resize(a[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_LINEAR)
dim=lambda a,k: cv2.convertScaleAbs(a,alpha=k)
def sub2(L,lt):
    if L.get('sub2'):
        L.setdefault('s0',L['sub']); L['sub']=L['sub2'][1] if lt>=L['sub2'][0] else L['s0']
def count(d,L,lt):
    n=lt-(L['t1']-L['t0'])
    if n>0: big(d,(W/2,860),str(max(1,3-int(n/.45))),int(260*(1+.15*max(0,1-(n%.45)/.15))))
def hazure(d,lt,y=520): big(d,(W/2,y),'ハズレ',int(190*back(lt/.2)),(70,130,255))
def stamp(fr,s,lt,y=470,sz=190):
    k=back(lt/.2); w0=int(F(sz,FD).getlength(s))+110; st=Image.new('RGBA',(w0,330),(0,0,0,0)); q=ImageDraw.Draw(st); q.rounded_rectangle((12,12,w0-12,318),30,outline=RED+(255,),width=18,fill=(255,255,255,235)); q.text((w0/2,165),s,font=F(sz,FD),fill=RED,anchor='mm')
    st=st.rotate(-8,expand=True,resample=Image.BICUBIC); w=max(1,int(st.width*(1.5-.5*min(1,k)))); w=min(w,W); st=st.resize((w,int(st.height*w/st.width))); fr.alpha_composite(st,(max(0,W//2-st.width//2),y))
def cover(d,t): pass
