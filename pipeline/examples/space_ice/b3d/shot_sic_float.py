# 無重力でうかぶアイスと、とびちるしずく（背景は透明→写真に重ねる）
import sys, math, random; sys.path.insert(0,'/home/claude/b3d'); import bpy; from sic_common import *
R=(270,480) if sys.argv[1]=='test' else (540,960)
sc=reset(R,samples=int(sys.argv[2]) if len(sys.argv)>2 else 16)
sc.render.film_transparent=True
hdri('blue_photo_studio', strength=0.3, bg_strength=0.0)
s=scoop((0,0,0),0.06)
key(s,1,rot=(0.2,0.1,0)); key(s,150,rot=(0.5,0.9,0.6)); key(s,1,loc=(0,0,0)); key(s,150,loc=(0.005,0,0.01)); lin(s)
random.seed(4); dm=mat('drop',(0.82,0.7,0.5),rough=0.3,sss=0.2)
for i in range(26):
    th=random.uniform(0,2*math.pi); ph=random.uniform(-1,1); r0=random.uniform(0.065,0.08)
    d=(math.cos(th)*math.sqrt(1-ph*ph), random.uniform(-0.3,0.3), math.sin(th)*math.sqrt(1-ph*ph)+ph*0.3)
    b=bead((d[0]*r0,d[1]*r0,d[2]*r0), random.uniform(0.002,0.005), dm)
    sp=random.uniform(0.06,0.14); f0=random.randint(1,60)
    key(b,1,loc=(d[0]*r0,d[1]*r0,d[2]*r0)); key(b,f0,loc=(d[0]*r0,d[1]*r0,d[2]*r0))
    key(b,150,loc=(d[0]*(r0+sp),d[1]*(r0+sp),d[2]*(r0+sp))); lin(b)
area((0.3,-0.3,0.3),8,0.3,(1,0.97,0.9),look=(0,0,0)); area((-0.35,0.1,-0.1),14,0.4,(0.3,0.55,1.0),look=(0,0,0))
cam,tgt=camera((0,-0.42,0.02),(0,0,0),lens=45,dof=8)
sc.frame_start=1; sc.frame_end=150
if sys.argv[1]=='test':
    sc.frame_set(110); sc.render.filepath='/home/claude/b3d/t_float.png'; bpy.ops.render.render(write_still=True)
else: render('/home/claude/b3d/out/sic_float',1,149,step=4)
