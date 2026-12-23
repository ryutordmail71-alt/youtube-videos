import bpy, math, random, sys
from mathutils import Vector
OUT=sys.argv[-2]; MODE=sys.argv[-1]
Q='/tmp/claude-0/qpack/'
bpy.ops.wm.open_mainfile(filepath=Q+'u1/Animal Pack Vol.2 by @Quaternius/Blends/Eagle.blend')
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name not in ('Eagle','EagleArmature'): bpy.data.objects.remove(o)
eng=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else 'BLENDER_EEVEE'
import os
sc.render.resolution_x=int(os.environ.get('RX',1280)); sc.render.resolution_y=int(os.environ.get('RY',720)); sc.render.fps=30; sc.render.resolution_percentage=100
try: sc.eevee.taa_render_samples=8
except: pass
with bpy.data.libraries.load(Q+'u2/Animals Pack by Quaternius/Blends/Red Fox.blend') as (src,dst):
    dst.objects=[n for n in src.objects if n in ('Armature','Cylinder')]; dst.actions=[a for a in src.actions]
for o in dst.objects:
    if o is not None: sc.collection.objects.link(o)
E=bpy.data.objects['EagleArmature']; FA=bpy.data.objects['Armature']
def act(obj,name,speed=1.0,rep=12):
    obj.animation_data_create(); a=[x for x in bpy.data.actions if x.name.startswith(name)]
    tr=obj.animation_data.nla_tracks.new(); st=tr.strips.new(name,0,a[0]); st.repeat=rep; st.scale=1/speed
act(E,'Flying',1.0); act(FA,'ArmatureAction',1.3,rep=20)
def rooted(obj,name,s,off=(0,0,0),rot=(0,0,0)):
    r=bpy.data.objects.new(name,None); sc.collection.objects.link(r)
    obj.parent=r; obj.location=off; obj.rotation_euler=rot; r.scale=(s,s,s); return r
ER=rooted(E,'ER',0.45)
FR=rooted(FA,'FR',0.17,off=(0,0,1.77),rot=(0,0,math.radians(-90)))   # 頭を+Xへ
# 空
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
bgn=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Window'],sep.inputs[0]); nt.links.new(sep.outputs['Y'],ramp.inputs[0]); nt.links.new(ramp.outputs[0],bgn.inputs[0])
ramp.color_ramp.elements[0].position=0.3; ramp.color_ramp.elements[0].color=(1.0,0.72,0.42,1)
ramp.color_ramp.elements[1].position=0.85; ramp.color_ramp.elements[1].color=(0.18,0.32,0.62,1)
# 草原
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,0)); g=bpy.context.object
mg=bpy.data.materials.new('grass'); mg.use_nodes=True; n=mg.node_tree.nodes; b=n['Principled BSDF']
nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=0.6; cr=n.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color=(0.13,0.22,0.05,1); cr.color_ramp.elements[1].color=(0.42,0.45,0.12,1)
mg.node_tree.links.new(nz.outputs['Fac'],cr.inputs[0]); mg.node_tree.links.new(cr.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.9
g.data.materials.append(mg)
# 遠くの丘
for i,(x,y,s) in enumerate([(-40,70,30),(10,90,45),(60,75,28),(-90,60,35)]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=s,location=(x,y,-s*0.75),segments=32,ring_count=16); h=bpy.context.object
    mh=bpy.data.materials.new(f'h{i}'); mh.use_nodes=True; mh.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.10,0.16,0.10,1); h.data.materials.append(mh)
# 草の束（小さな円すい）
rnd=random.Random(3)
mgr=bpy.data.materials.new('gr'); mgr.use_nodes=True; mgr.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.25,0.35,0.08,1)
for k in range(260):
    x=rnd.uniform(-20,24); y=rnd.uniform(-6,25)
    bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=0.07,depth=rnd.uniform(0.2,0.45),location=(x,y,0.1)); c=bpy.context.object; c.data.materials.append(mgr)
sun=bpy.data.lights.new('sun','SUN'); sun.energy=4.0; sun.color=(1,0.85,0.7); so=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(55),0,math.radians(-30))
rimL=bpy.data.lights.new('rim','SUN'); rimL.energy=2.2; rimL.color=(0.55,0.7,1.0); ro=bpy.data.objects.new('rim',rimL); sc.collection.objects.link(ro); ro.rotation_euler=(math.radians(120),0,math.radians(150))
def emat(name,col,stren):
    m=bpy.data.materials.new(name); m.use_nodes=True; nn=m.node_tree.nodes; nn.clear()
    o=nn.new('ShaderNodeOutputMaterial'); e=nn.new('ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=stren
    m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m,e
T_DIVE=46; T_HIT=70; T_TOP=112; T_LAND=128
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def bez(p0,p1,p2,u): return p0*(1-u)**2+p1*2*u*(1-u)+p2*u*u
def fox_ground(f): return Vector((-6+0.09*min(f,T_HIT),0,0))   # 走る（約2.7m/s）
HIT=fox_ground(T_HIT)
def eagle_pos(f):
    if f<=T_DIVE: return bez(Vector((-20,14,14)),Vector((-12,8,15)),Vector((-8,5,12)),f/T_DIVE)
    if f<=T_HIT: u=((f-T_DIVE)/(T_HIT-T_DIVE))**1.5; return bez(Vector((-8,5,12)),Vector((-3,2,5)),HIT+Vector((0,0,1.8)),u)
    if f<=T_TOP: u=sm((f-T_HIT)/(T_TOP-T_HIT)); return bez(HIT+Vector((0,0,1.8)),HIT+Vector((2,0,3)),HIT+Vector((4,-1,6.6)),u)
    u=(f-T_TOP)/(149-T_TOP); return bez(HIT+Vector((4,-1,6.6)),HIT+Vector((8,-2,8)),HIT+Vector((16,-4,12)),u)
for f in range(150):
    p=eagle_pos(f); p2=eagle_pos(f+1) if f<149 else p+(p-eagle_pos(f-1))
    d=p2-p; d=d if d.length>1e-4 else Vector((1,0,0))
    if T_HIT<=f<=T_TOP+4: d=Vector((1,-0.25,0.9))   # 持ち上げ中は体を水平に
    ER.location=p; ER.rotation_mode='QUATERNION'; ER.rotation_quaternion=d.normalized().to_track_quat('Y','Z')
    ER.keyframe_insert('location',frame=f); ER.keyframe_insert('rotation_quaternion',frame=f)
# キツネ
def edir(f):
    if T_HIT<=f<=T_TOP+4: return Vector((1,-0.25,0.22)).normalized()
    p=eagle_pos(f); p2=eagle_pos(f+1) if f<149 else p+(p-eagle_pos(f-1)); return (p2-p).normalized()
for f in range(150):
    if f<=T_HIT: p=fox_ground(f); rot=(0,0,0)
    elif f<=T_TOP+4:
        uu=sm((f-T_HIT)/10); p=HIT.lerp(eagle_pos(f)+Vector((0.1,-0.55,-1.75)),uu); p.z=max(0,p.z); sw=math.sin((f-T_HIT)*0.35)*0.35; rot=(sw,math.radians(-15),0)
    elif f<=T_LAND:
        u=(f-T_TOP-4)/(T_LAND-T_TOP-4); top=eagle_pos(T_TOP+4)+Vector((0.1,-0.55,-1.75))
        p=Vector((top.x+1.2*u, top.y-0.2*u, max(0, top.z*(1-u*u)))); rot=(math.radians(25*u),math.radians(-15+15*u),0)
    else:
        u=(f-T_LAND)/20; p=Vector((eagle_pos(T_TOP+4).x+1.2+2.6*(f-T_LAND)/30,-0.2-1.5*(f-T_LAND)/30,0)); rot=(0,0,math.radians(-35*min(1,u)))
    FR.location=p; FR.rotation_euler=rot; FR.keyframe_insert('location',frame=f); FR.keyframe_insert('rotation_euler',frame=f)
# 光の尾
tm,te=emat('trail',(1.0,0.8,0.5,1),6); trail=[]
for k in range(30):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07*(1-k/36),segments=12,ring_count=6); o=bpy.context.object; o.data.materials.append(tm); trail.append(o)
for f in range(150):
    on=T_DIVE-4<=f<=T_HIT+2
    for k,o in enumerate(trail):
        o.location=eagle_pos(max(0,f-k*0.35)) if on else Vector((0,0,-50)); o.keyframe_insert('location',frame=f)
# ためる光
gm,ge=emat('charge',(1.0,0.88,0.6,1),18); orbs=[]
for k in range(14):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11,segments=10,ring_count=5); o=bpy.context.object; o.data.materials.append(gm); orbs.append(o)
for f in range(150):
    for k,o in enumerate(orbs):
        if 24<=f<=T_DIVE:
            u=(f-24)/(T_DIVE-24); ang=k*0.45+f*0.25; r=3.0*(1-u)+0.3
            o.location=eagle_pos(f)+Vector((math.cos(ang)*r,math.sin(ang)*r,math.sin(ang*1.3)*r*0.4))
        else: o.location=Vector((0,0,-50))
        o.keyframe_insert('location',frame=f)
# つかんだ瞬間の光の輪、着地の土けむり
def ring_at(name,loc,col,t0,dur,maxs,stren,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=0.04,location=loc,rotation=rot); r=bpy.context.object
    m,e=emat(name,col,stren); r.data.materials.append(m)
    for f in range(150):
        u=(f-t0)/dur
        if u<0 or u>0.55: r.scale=(0.001,0.001,0.001); e.inputs[1].default_value=0
        else: s=0.2+maxs*sm(u); r.scale=(s,s,1); e.inputs[1].default_value=stren*(1-u)
        r.keyframe_insert('scale',frame=f); e.inputs[1].keyframe_insert('default_value',frame=f)
    return r
ring_at('hit',HIT+Vector((0,0,0.6)),(1,0.95,0.8,1),T_HIT,14,2.5,14,rot=(math.radians(90),0,math.radians(-20)))
LAND=Vector((eagle_pos(T_TOP+4).x+1.2,-0.2,0.05))
ring_at('land',LAND,(0.75,0.62,0.45,1),T_LAND,12,1.6,3)
dm=bpy.data.materials.new('dust'); dm.use_nodes=True; db=dm.node_tree.nodes['Principled BSDF']; db.inputs['Base Color'].default_value=(0.55,0.45,0.32,1); db.inputs['Roughness'].default_value=1
puffs=[]
for k in range(26):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.08,0.2),subdivisions=2); o=bpy.context.object; o.data.materials.append(dm)
    puffs.append((o,rnd.uniform(0,6.28),rnd.uniform(0.6,2.0),rnd.uniform(0.6,1.6)))
for f in range(150):
    st=(f-T_LAND)/30
    for o,a,vh,vz in puffs:
        if st<0 or st>0.7: o.location=(0,0,-50)
        else: o.location=(LAND.x+math.cos(a)*vh*st, LAND.y+math.sin(a)*vh*st, max(0.05,vz*st-2*st*st))
        o.keyframe_insert('location',frame=f)
# カメラ
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=30
tgt=bpy.data.objects.new('tgt',None); sc.collection.objects.link(tgt)
con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
C0=lambda f: Vector((fox_ground(f).x+1.0,-7.5,1.3))
C1=HIT+Vector((3.2,-7.5,1.0)); C2=HIT+Vector((3.0,-14.5,2.0)); C3=HIT+Vector((4.2,-13.0,1.8))
for f in range(150):
    sc.frame_set(f); fp=FR.matrix_world.translation.copy()
    if f<T_DIVE:
        cp=C0(f); tp=Vector((fox_ground(f).x+0.8,0,1.1+0.9*f/T_DIVE))
    elif f<T_HIT:
        u=sm((f-T_DIVE)/(T_HIT-T_DIVE)); cp=C0(T_DIVE).lerp(C1,u); tp=Vector((fox_ground(T_DIVE).x+0.8,0,2.0)).lerp(HIT+Vector((0,0,0.5)),u)
    elif f<T_TOP:
        u=sm((f-T_HIT)/(T_TOP-T_HIT)); cp=C1.lerp(C2,u); tp=(HIT+Vector((0,0,0.8))).lerp(Vector((fp.x,fp.y,fp.z+0.9)),min(1,u*2))
    else:
        u=sm((f-T_TOP)/(149-T_TOP)); cp=C2.lerp(C3,u); tp=Vector((fp.x,fp.y,fp.z*0.8+0.7))
    cam.location=cp; tgt.location=tp; cam.keyframe_insert('location',frame=f); tgt.keyframe_insert('location',frame=f)
sc.render.image_settings.file_format='PNG'
if MODE=='all': frames=range(150)
elif MODE.startswith('mod'): k,m=MODE[3:].split('/'); frames=[f for f in range(150) if f%int(m)==int(k)]
else: frames=[int(x) for x in MODE.split(',')]
for f in frames:
    sc.frame_set(f); sc.render.filepath=f'{OUT}/f_{f:04d}.png'; bpy.ops.render.render(write_still=True)
