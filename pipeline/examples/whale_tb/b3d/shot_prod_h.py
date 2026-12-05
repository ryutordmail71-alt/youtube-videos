# 商品風の場面：クリアブラックの歯ブラシがゆっくり回る（暗いスタジオ）
import sys, math; sys.path.insert(0,'/home/claude/b3d'); import bpy; from lib3d import *
R=(480,270) if sys.argv[1]=='test' else (960,540)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 24)
hdri('blue_photo_studio', strength=0.25, bg_strength=0.0)
fl=floor(mat('fl',(0.003,0.004,0.006),rough=0.25))
hm=mat('handle',(0.006,0.006,0.008),rough=0.05,trans=0.3,ior=1.5,coat=0.8)
tb=toothbrush(L=0.19, loc=(0,0,0.14), rot=(0,0,0), handle_mat=hm)
area((0.3,-0.25,0.35),30,0.25,(0.9,0.95,1.0),look=(0,0,0.14))
area((-0.35,0.3,0.2),60,0.4,(0.3,0.55,1.0),look=(0,0,0.14))
area((0.25,0.35,0.05),25,0.2,(1,1,1),look=(0,0,0.14))
cam,tgt=camera((0.0,-0.42,0.15),(0.0,0,0.135),lens=40,dof=5.6)
sc.frame_start=1; sc.frame_end=150
key(tb,1,rot=(math.radians(-15),math.radians(-62),math.radians(-35))); key(tb,150,rot=(math.radians(-15),math.radians(-62),math.radians(25)))
for fc in tb.animation_data.action.fcurves if hasattr(tb.animation_data.action,'fcurves') else []:
    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
mode=sys.argv[1]
if mode=='test':
    import time; sc.frame_set(75); sc.render.filepath='/home/claude/b3d/testh_prod.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('sec',round(time.time()-t,1))
else:
    render('/home/claude/b3d/out/prod_h',1,149,step=4)
