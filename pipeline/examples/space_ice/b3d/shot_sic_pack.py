# 商品風：黒いパウチ（無地のイメージ）と、フリーズドライのアイスのかけら
import sys, math, random; sys.path.insert(0,'/home/claude/b3d'); import bpy; from sic_common import *
R=(270,480) if sys.argv[1]=='test' else (540,960)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 16)
hdri('blue_photo_studio', strength=0.3, bg_strength=0.0)
floor(mat('fl',(0.004,0.005,0.008),rough=0.25))
pk=rbox('pack',(0.13,0.016,0.19),(0.03,0.04,0.10),bevel=0.006,seg=3,m=mat('pk',(0.012,0.012,0.016),rough=0.3,metal=0.3,coat=0.6),sub=1)
pk.scale=(1,1,1)
seal=rbox('seal',(0.13,0.006,0.03),(0.03,0.04,0.205),bevel=0.002,m=mat('seal',(0.02,0.02,0.025),rough=0.5,metal=0.4))
bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.006,depth=0.03,location=(0.03,0.04,0.205),rotation=(math.pi/2,0,0)); hole=bpy.context.object; assign(hole,mat('hole',(0,0,0),rough=1))
lab=rbox('lab',(0.10,0.002,0.10),(0.03,0.0315,0.10),bevel=0.002,m=mat('lab',(0.06,0.22,0.6),rough=0.75))
band=rbox('band',(0.10,0.0025,0.022),(0.03,0.031,0.068),bevel=0.001,m=mat('band',(0.85,0.88,0.92),rough=0.4))
b1=block((-0.07,-0.05,0.018),(0.07,0.045,0.035)); b1.rotation_euler=(0,0,0.4)
b2=block((-0.015,-0.10,0.014),(0.045,0.035,0.028)); b2.rotation_euler=(0,0,-0.3)
random.seed(3); cm=cream_mat('crumb')
for i in range(10): 
    o=bead((random.uniform(-0.12,0.03),random.uniform(-0.14,-0.03),0.004),random.uniform(0.003,0.006),cm)
area((0.3,-0.3,0.35),10,0.3,(1,0.97,0.92),look=(0,0,0.08)); area((-0.35,0.3,0.25),30,0.4,(0.3,0.55,1.0),look=(0,0,0.08))
area((0.2,0.4,0.05),15,0.2,(1,1,1),look=(0,0,0.08))
cam,tgt=camera((0.1,-0.55,0.16),(-0.01,0,0.07),lens=45,dof=5.6)
key(cam,1,loc=(0.22,-0.52,0.15)); key(cam,150,loc=(-0.08,-0.56,0.17)); lin(cam)
sc.frame_start=1; sc.frame_end=150
if sys.argv[1]=='test':
    sc.frame_set(75); sc.render.filepath='/home/claude/b3d/t_pack.png'; bpy.ops.render.render(write_still=True)
else: render('/home/claude/b3d/out/sic_pack',1,149,step=4)
