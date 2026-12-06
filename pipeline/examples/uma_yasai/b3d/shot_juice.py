# 紙パックの野菜ジュース（無地のイメージ）と、人参。ゆっくり回る
import sys, math, random; sys.path.insert(0,'/home/claude/b3d'); import bpy; from sic_common import *
R=(270,480) if sys.argv[1]=='test' else (540,960)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 16)
hdri('blue_photo_studio', strength=0.25, bg_strength=0.0)
floor(mat('fl',(0.25,0.2,0.16),rough=0.35))
green=mat('gr',(0.12,0.45,0.12),rough=0.5); orange=mat('or',(0.9,0.35,0.05),rough=0.5); white=mat('wh',(0.92,0.92,0.9),rough=0.6)
piv=bpy.data.objects.new('piv',None); bpy.context.collection.objects.link(piv)
# 紙パック（下半分オレンジ・上半分みどり・白い帯）
a=rbox('pk1',(0.053,0.032,0.06),(0,0,0.03),bevel=0.002,m=orange)
b=rbox('pk2',(0.053,0.032,0.05),(0,0,0.085),bevel=0.002,m=green)
c=rbox('band',(0.0535,0.0325,0.012),(0,0,0.062),bevel=0.001,m=white)
bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=0.0022,depth=0.05,location=(0.012,-0.006,0.13),rotation=(0.25,0,0)); st=bpy.context.object; assign(st,white)
for o in (a,b,c,st): o.parent=piv
key(piv,1,rot=(0,0,0.5)); key(piv,150,rot=(0,0,-0.4)); lin(piv)
area((0.15,-0.2,0.25),0.9,0.2,(1,0.97,0.92),look=(0,0,0.05)); area((-0.2,0.1,0.15),0.6,0.25,(0.9,0.95,1.0),look=(0,0,0.05))
cam,tgt=camera((0.0,-0.40,0.13),(0,0,0.065),lens=50,dof=5.6)
key(cam,1,loc=(0.06,-0.39,0.13)); key(cam,150,loc=(-0.06,-0.39,0.12)); lin(cam)
sc.frame_start=1; sc.frame_end=150
if sys.argv[1]=='test':
    sc.frame_set(75); sc.render.filepath='/home/claude/b3d/t_juice.png'; bpy.ops.render.render(write_still=True)
else: render('/home/claude/b3d/out/juice',1,149,step=4)
