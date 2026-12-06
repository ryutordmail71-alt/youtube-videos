# コンシーラー風の小さな容器（無地のイメージ）と、塗る先（アプリケーター）。ゆっくり回る
import sys, math, random; sys.path.insert(0,'/home/claude/b3d'); import bpy; from sic_common import *
R=(270,480) if sys.argv[1]=='test' else (540,960)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 16)
hdri('blue_photo_studio', strength=0.12, bg_strength=0.0)
floor(mat('fl',(0.02,0.018,0.02),rough=0.2))
liq=mat('liq',(0.62,0.45,0.33),rough=0.3,sss=0.3)
glass=mat('gl',(0.95,0.95,0.97),rough=0.03,alpha=0.06,coat=1.0)
cap=mat('cap',(0.02,0.02,0.022),rough=0.15,metal=0.6,coat=0.8)
# 本体：まるい筒（ガラス＋中身）
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.011,depth=0.07,location=(0,0,0.035)); body=bpy.context.object; bpy.ops.object.shade_smooth(); assign(body,glass)
bv=body.modifiers.new('b','BEVEL'); bv.width=0.002; bv.segments=3
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.0095,depth=0.062,location=(0,0,0.034)); inner=bpy.context.object; bpy.ops.object.shade_smooth(); assign(inner,liq)
# ふた
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.0115,depth=0.045,location=(0,0,0.093)); c=bpy.context.object; bpy.ops.object.shade_smooth(); assign(c,cap)
bc=c.modifiers.new('b','BEVEL'); bc.width=0.002; bc.segments=3
grp=[body,inner,c]
piv=bpy.data.objects.new('piv',None); bpy.context.collection.objects.link(piv); piv.location=(0.004,0.012,0)
for o in grp: o.parent=piv; o.location=(o.location[0],o.location[1],o.location[2])
# 横にねかせたアプリケーター
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.0022,depth=0.07,location=(-0.03,-0.02,0.004),rotation=(0,math.pi/2,0.5)); st=bpy.context.object; assign(st,cap)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=0.004,location=(-0.062,-0.037,0.004)); tip=bpy.context.object; tip.scale=(1.8,0.9,0.9); tip.rotation_euler=(0,0,0.5); bpy.ops.object.shade_smooth(); assign(tip,liq)
# 塗った線（スウォッチ）
for i in range(5):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=0.006,location=(-0.035+i*0.009,-0.055,0.0004)); s=bpy.context.object; s.scale=(1.2,0.8,0.08); bpy.ops.object.shade_smooth(); assign(s,liq)
key(piv,1,rot=(0,0,-0.5)); key(piv,150,rot=(0,0,0.7)); lin(piv)
area((0.15,-0.15,0.2),1.0,0.15,(1,0.95,0.9),look=(0,0,0.04)); area((-0.2,0.15,0.12),1.8,0.2,(0.9,0.6,0.7),look=(0,0,0.04)); area((0.1,0.2,0.03),0.8,0.1,(1,1,1),look=(0,0,0.04))
cam,tgt=camera((0.0,-0.30,0.08),(-0.012,0,0.035),lens=60,dof=4)
key(cam,1,loc=(0.06,-0.29,0.09)); key(cam,150,loc=(-0.03,-0.29,0.08)); lin(cam)
sc.frame_start=1; sc.frame_end=150
if sys.argv[1]=='test':
    sc.frame_set(75); sc.render.filepath='/home/claude/b3d/t_conc.png'; bpy.ops.render.render(write_still=True)
else: render('/home/claude/b3d/out/conc',1,149,step=4)
