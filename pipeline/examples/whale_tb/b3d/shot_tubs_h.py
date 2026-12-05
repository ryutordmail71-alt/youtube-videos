# お風呂1100杯：浴そうが並ぶ床を、カメラが1つのアップから上へ引いて全体を見せる
import sys, math; sys.path.insert(0,'/home/claude/b3d'); import bpy; from lib3d import *
R=(480,270) if sys.argv[1]=='test' else (960,540)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 12)
hdri('brown_photostudio_02', strength=1.0)
floor(mat('fl',(0.35,0.36,0.38),rough=0.6), size=400)
src=bathtub(loc=(0,0,0))
water=src.children[0]
cols,rows=44,25
for r in range(rows):
    for c in range(cols):
        if r==0 and c==0: continue
        o=src.copy(); o.data=src.data; sc.collection.objects.link(o)
        w=water.copy(); w.data=water.data; sc.collection.objects.link(w); w.parent=o
        o.location=(c*2.0, r*1.2, 0)
area((40,-20,60),60000,30,(1,0.97,0.92),look=(40,15,0))
sc.frame_start=1; sc.frame_end=150
cam,tgt=camera((0,-2.2,1.4),(0,0,0.3),lens=28)
key(cam,1,loc=(-0.6,-2.3,1.3)); key(tgt,1,loc=(0.1,0,0.3))
key(cam,150,loc=(43,-22,55)); key(tgt,150,loc=(43,14,0))
if sys.argv[1]=='test':
    import time
    for f in (1,150):
        sc.frame_set(f); sc.render.filepath=f'/home/claude/b3d/testh_tubs_{f}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('sec',round(time.time()-t,1))
else:
    render('/home/claude/b3d/out/tubs_h',1,149,step=5)
