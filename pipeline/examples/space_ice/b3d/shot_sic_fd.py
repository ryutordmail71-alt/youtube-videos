# フリーズドライ：ガラスの容器の中のアイス。氷のつぶが、水にならずに上へ消えていく
import sys, math, random; sys.path.insert(0,'/home/claude/b3d'); import bpy; from sic_common import *
R=(270,480) if sys.argv[1]=='test' else (540,960)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 16)
hdri('blue_photo_studio', strength=0.35, bg_strength=0.0)
floor(mat('fl',(0.01,0.012,0.016),rough=0.3))
base=rbox('base',(0.30,0.30,0.03),(0,0,0.015),bevel=0.008,m=mat('metal',(0.6,0.62,0.66),rough=0.25,metal=1.0))
tray=rbox('tray',(0.16,0.12,0.006),(0,0,0.033),bevel=0.002,m=mat('tr',(0.7,0.72,0.75),rough=0.2,metal=1.0))
blk=block((0,0,0.06),(0.09,0.06,0.045))
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=0.13,depth=0.26,location=(0,0,0.16)); jar=bpy.context.object
bpy.ops.object.shade_smooth(); sol=jar.modifiers.new('so','SOLIDIFY'); sol.thickness=0.004
assign(jar, mat('glass',(0.85,0.92,1.0),rough=0.05,alpha=0.05,coat=0.5))
random.seed(7); im=mat('ice',(0.7,0.85,1.0),rough=0.1,emit=((0.6,0.8,1.0),3.0))
for i in range(40):
    x,y=random.uniform(-0.04,0.04),random.uniform(-0.028,0.028); z0=0.085
    b=bead((x,y,z0),random.uniform(0.0015,0.003),im)
    f0=random.randint(1,120); f1=f0+random.randint(25,45)
    b.scale=(0.01,0.01,0.01); key(b,1,loc=(x,y,z0)); b.keyframe_insert('scale',frame=1)
    b.keyframe_insert('scale',frame=f0); key(b,f0,loc=(x,y,z0))
    b.scale=(1,1,1); b.keyframe_insert('scale',frame=f0+5)
    key(b,f1,loc=(x+random.uniform(-0.02,0.02),y,z0+random.uniform(0.10,0.15)))
    b.scale=(0.01,0.01,0.01); b.keyframe_insert('scale',frame=f1)
area((0.1,-0.2,0.6),18,0.3,(1,0.97,0.92),look=(0,0,0.08)); area((-0.4,0.4,0.25),25,0.4,(0.3,0.55,1.0),look=(0,0,0.08))
cam,tgt=camera((0.0,-0.95,0.30),(0,0,0.13),lens=50,dof=8)
key(cam,1,loc=(0.18,-0.92,0.30)); key(cam,150,loc=(-0.18,-0.92,0.27)); lin(cam)
sc.frame_start=1; sc.frame_end=150
if sys.argv[1]=='test':
    sc.frame_set(90); sc.render.filepath='/home/claude/b3d/t_fd.png'; bpy.ops.render.render(write_still=True)
else: render('/home/claude/b3d/out/sic_fd',1,149,step=4)
