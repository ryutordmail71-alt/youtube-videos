# ヘッドのアップ：毛束のピラミッド形を横から見せ、ゆっくり回りこむ
import sys, math; sys.path.insert(0,'/home/claude/b3d'); import bpy; from lib3d import *
R=(480,270) if sys.argv[1]=='test' else (960,540)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 16)
hdri('blue_photo_studio', strength=0.12, bg_strength=0.0)
floor(mat('fl',(0.003,0.004,0.006),rough=0.25))
hm=mat('handle',(0.006,0.006,0.008),rough=0.05,trans=0.3,ior=1.5,coat=0.8)
tb=toothbrush(L=0.19, loc=(-0.068,0,0.05), rot=(0,0,0), handle_mat=hm)
area((0.15,-0.2,0.25),5,0.2,(0.9,0.95,1.0),look=(0,0,0.06))
area((-0.2,0.2,0.15),9,0.3,(0.3,0.55,1.0),look=(0,0,0.06))
area((0.2,0.15,0.04),3,0.15,(1,1,1),look=(0,0,0.06))
sc.frame_start=1; sc.frame_end=120
cam,tgt=camera((0.13,0,0.066),(0,0,0.062),lens=60,dof=16)
key(cam,1,loc=(0.12,-0.035,0.07)); key(cam,120,loc=(0.10,0.06,0.085))
if sys.argv[1]=='test':
    import time
    for f in (1,120):
        sc.frame_set(f); sc.render.filepath=f'/home/claude/b3d/testh_head_{f}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('sec',round(time.time()-t,1))
else:
    render('/home/claude/b3d/out/head_h',1,117,step=4)
