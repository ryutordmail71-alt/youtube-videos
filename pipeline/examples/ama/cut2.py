import cv2,numpy as np
from PIL import Image
# ピラニア：指を消す
a=np.array(Image.open('c_pira.png')); h,w=a.shape[:2]
L=np.interp(np.arange(w),[0,215,330,576,700,864,1125],[1262,1262,1225,1118,1082,1040,968]); yy=np.arange(h)[:,None]
k=np.clip((L[None]-yy)/6+.5,0,1); a[...,3]=(a[...,3]*k).astype(np.uint8); a[a[...,3]<40]=0
Image.fromarray(a).crop((0,200,1125,1270)).save('k_pira.png')
def gc(src,out,poly,mx,box=None,er=14):
    im=Image.open(src).convert('RGB')
    if box: im=im.crop(box)
    im.thumbnail((mx,mx)); r=np.array(im); h,w=r.shape[:2]
    P=(np.array(poly)*[w,h]).astype(np.int32); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[P],1)
    K=np.ones((3,3),np.uint8); g=np.where(cv2.erode(m,K,iterations=er*2)>0,1,np.where(m>0,3,np.where(cv2.dilate(m,K,iterations=er)>0,2,0))).astype(np.uint8)
    cv2.grabCut(cv2.cvtColor(r,cv2.COLOR_RGB2BGR),g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    q=((g==1)|(g==3)).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,K,iterations=2)
    n,lb,st,_=cv2.connectedComponentsWithStats(q); q=(lb==1+np.argmax(st[1:,4])).astype(np.uint8)
    A=cv2.GaussianBlur(cv2.erode(q,K)*255,(5,5),0); Image.fromarray(np.dstack([r,A])).save(out); print(out,r.shape)
# エイ（尾を上げている）：1/480 の目で取った輪かく
P=[(68,25),(58,60),(48,100),(45,130),(58,160),(85,180),(103,186),(80,215),(78,250),(100,280),(150,300),(230,312),(320,318),(345,300),(385,306),(412,285),(415,262),(440,215),(436,200),(395,165),(355,135),(300,108),(220,98),(160,108),(118,140),(105,160),(75,155),(58,130),(62,90),(70,45)]
gc('p/L00.jpg','k_ray0.png',[(x/480,y/321) for x,y in P],1500,er=6)
# 足（つま先が下）
im=Image.open('f_1.2.png'); print(im.size); im.crop((480,0,900,900)).save('/tmp/foot.png')
