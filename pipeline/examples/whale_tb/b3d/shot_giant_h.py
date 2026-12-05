# 長さ3.4mの歯ブラシが、スタジオの床にいすや植木と並んで置いてある（カメラが横に動く）
import sys, math; sys.path.insert(0,'/home/claude/b3d'); import bpy; from lib3d import *
R=(480,270) if sys.argv[1]=='test' else (960,540)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 16)
hdri('brown_photostudio_02', strength=0.9)
floor(mat('fl',(0.42,0.40,0.38),rough=0.55))
# 背景の壁（ホリゾント風）
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,6,0), rotation=(math.radians(90),0,0)); assign(bpy.context.object, mat('wall',(0.5,0.47,0.44),rough=0.8))
hm=mat('handle',(0.006,0.006,0.008),rough=0.05,trans=0.3,ior=1.5,coat=0.8)
tb=toothbrush(L=3.4, loc=(0,0,0.0), rot=(0,0,0), handle_mat=hm)
# 柄の下面を床にのせる
tb.location.z = 0.006*3.4/0.19 + 0.003
import_gltf(f'{A}/dining_chair_02/dining_chair_02_1k.gltf', loc=(-0.6,1.0,0), rotz=math.radians(200))
import_gltf(f'{A}/potted_plant_01/potted_plant_01_1k.gltf', loc=(1.9,1.1,0), rotz=0.3)
area((1.5,-3,4),900,3,(1,0.97,0.92),look=(0,0,0.3))
sc.frame_start=1; sc.frame_end=150
cam,tgt=camera((1.9,-2.6,0.7),(1.0,0.3,0.42),lens=24,dof=8)
key(cam,1,loc=(1.75,-1.25,0.32)); key(tgt,1,loc=(1.05,0.1,0.30))
key(cam,150,loc=(-1.3,-3.3,1.0)); key(tgt,150,loc=(0.1,0.3,0.30))
if sys.argv[1]=='test':
    import time
    for f in (1,150):
        sc.frame_set(f); sc.render.filepath=f'/home/claude/b3d/testh_giant_{f}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('sec',round(time.time()-t,1))
else:
    render('/home/claude/b3d/out/giant_h',1,149,step=4)
