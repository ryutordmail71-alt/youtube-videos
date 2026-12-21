import bpy, math, random, sys
from mathutils import Vector, Quaternion, Euler
OUT=sys.argv[-2]; MODE=sys.argv[-1]   # MODE: still frames list "a,b,c" or "all"
Q='/tmp/claude-0/qpack/u1/Animal Pack Vol.2 by @Quaternius/Blends/'
bpy.ops.wm.open_mainfile(filepath=Q+'Eagle.blend')
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name not in ('Eagle','EagleArmature'): bpy.data.objects.remove(o)
eng=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else ('BLENDER_EEVEE' if 'BLENDER_EEVEE' in eng else 'CYCLES')
sc.render.resolution_x=1280; sc.render.resolution_y=720; sc.render.fps=30
sc.frame_start=0; sc.frame_end=149
try: sc.eevee.taa_render_samples=8
except: pass
# ピラニアを追加
with bpy.data.libraries.load(Q+'Piranha.blend') as (src,dst): dst.objects=[n for n in src.objects]; dst.actions=[a for a in src.actions]
for o in dst.objects:
    if o is not None: sc.collection.objects.link(o)
E=bpy.data.objects['EagleArmature']; FA=bpy.data.objects['PiranhaArmature']
def act(obj,name,speed=1.0):
    obj.animation_data_create(); a=[x for x in bpy.data.actions if x.name.startswith(name)]
    tr=obj.animation_data.nla_tracks.new(); st=tr.strips.new(name,0,a[0]); st.repeat=8; st.scale=1/speed
act(E,'Flying',1.0); act(FA,'Swimming',1.0)
def rooted(obj,name,sc_):
    r=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(r)
    obj.parent=r; obj.location=(0,0,0); r.scale=(sc_,sc_,sc_); return r
ER=rooted(E,'ER',0.45); FR=rooted(FA,'FR',0.17)
# 世界：空のグラデーション
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
bgn=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Window'],sep.inputs[0]); nt.links.new(sep.outputs['Y'],ramp.inputs[0]); nt.links.new(ramp.outputs[0],bgn.inputs[0])
ramp.color_ramp.elements[0].position=0.35; ramp.color_ramp.elements[0].color=(0.95,0.55,0.30,1)
ramp.color_ramp.elements[1].position=0.75; ramp.color_ramp.elements[1].color=(0.10,0.18,0.42,1)
bgn.inputs[1].default_value=1.0
# 水面
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,0)); water=bpy.context.object
mod=water.modifiers.new('sub','SUBSURF'); mod.subdivision_type='SIMPLE'; mod.levels=7; mod.render_levels=7
wv=water.modifiers.new('wave','WAVE'); wv.height=0.12; wv.width=2.2; wv.speed=0.06; wv.narrowness=1.5
mw=bpy.data.materials.new('water'); mw.use_nodes=True; b=mw.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.02,0.12,0.22,1); b.inputs['Roughness'].default_value=0.08; b.inputs['Metallic'].default_value=0.2
water.data.materials.append(mw)
# 光
sun=bpy.data.lights.new('sun','SUN'); sun.energy=4.0; sun.color=(1,0.85,0.7); so=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(60),0,math.radians(-40))
rimL=bpy.data.lights.new('rim','SUN'); rimL.energy=2.5; rimL.color=(0.5,0.7,1.0); ro=bpy.data.objects.new('rim',rimL); sc.collection.objects.link(ro); ro.rotation_euler=(math.radians(120),0,math.radians(140))
def emat(name,col,stren):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear()
    o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=stren
    m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m,e
# ---- 動きの道すじ ----
IMP=Vector((0,0,0.2)); T_DIVE=52; T_HIT=74
def bez(p0,p1,p2,u): return p0*(1-u)**2+p1*2*u*(1-u)+p2*u*u
def eagle_pos(f):
    if f<=T_DIVE:
        u=f/T_DIVE; return bez(Vector((-22,10,9)),Vector((-12,4,11)),Vector((-7,2,10.5)),u)
    if f<=T_HIT:
        u=(f-T_DIVE)/(T_HIT-T_DIVE); u=u**1.6; return bez(Vector((-7,2,10.5)),Vector((-2,1,6)),IMP+Vector((0,0,1.0)),u)
    u=(f-T_HIT)/(149-T_HIT); return bez(IMP+Vector((0,0,1.0)),Vector((5,-1,1.2)),Vector((18,-6,9)),min(1,u*1.3))
prev=None
for f in range(0,150):
    p=eagle_pos(f); p2=eagle_pos(min(149,f+1)) if f<149 else p+(p-eagle_pos(f-1))
    d=(p2-p); d=d if d.length>1e-4 else Vector((1,0,0))
    q=d.normalized().to_track_quat('Y','Z')
    ER.location=p; ER.rotation_mode='QUATERNION'; ER.rotation_quaternion=q
    ER.keyframe_insert('location',frame=f); ER.keyframe_insert('rotation_quaternion',frame=f)
# 魚：水の下→跳ねる→ワシにつかまれる
for f in range(0,150):
    if f<T_HIT-10: p=Vector((0.3,0,-1.0)); rot=(0,0,math.radians(90))
    elif f<=T_HIT:
        u=(f-(T_HIT-10))/10; p=Vector((0.3,0,-1.0+1.6*math.sin(u*math.pi/2))); rot=(math.radians(-50*u),0,math.radians(90))
    else:
        p=eagle_pos(f)+Vector((0,0,-0.55)); rot=(math.radians(-20),0,math.radians(90))
    FR.location=p; FR.rotation_euler=rot; FR.keyframe_insert('location',frame=f); FR.keyframe_insert('rotation_euler',frame=f)
# 急降下の光の尾（ワシの後ろに並ぶ光の粒）
tm,te=emat('trail',(1.0,0.75,0.45,1),12)
trail=[]
for k in range(18):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18*(1-k/22),segments=12,ring_count=6); o=bpy.context.object; o.data.materials.append(tm); trail.append(o)
for f in range(0,150):
    on=T_DIVE-4<=f<=T_HIT+6
    for k,o in enumerate(trail):
        o.location=eagle_pos(max(0,f-k*0.6)) if on else Vector((0,0,-50))
        o.keyframe_insert('location',frame=f)
# ためる光（ワシのまわりを回って吸い込まれる）
gm,ge=emat('charge',(1.0,0.85,0.6,1),18)
orbs=[]
for k in range(14):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12,segments=10,ring_count=5); o=bpy.context.object; o.data.materials.append(gm); orbs.append(o)
for f in range(0,150):
    for k,o in enumerate(orbs):
        if 30<=f<=T_DIVE:
            u=(f-30)/(T_DIVE-30); ang=k*0.45+f*0.25; r=3.2*(1-u)+0.3
            o.location=eagle_pos(f)+Vector((math.cos(ang)*r,math.sin(ang)*r,math.sin(ang*1.3)*r*0.4))
        else: o.location=Vector((0,0,-50))
        o.keyframe_insert('location',frame=f)
# しぶき：放物線（スローモーションの時間で）
rnd=random.Random(4)
sm=bpy.data.materials.new('spl'); sm.use_nodes=True; sb=sm.node_tree.nodes['Principled BSDF']; sb.inputs['Base Color'].default_value=(0.85,0.95,1,1); sb.inputs['Roughness'].default_value=0.05
try: sb.inputs['Emission Color'].default_value=(0.6,0.8,1,1); sb.inputs['Emission Strength'].default_value=0.6
except: pass
drops=[]
for k in range(110):
    r=rnd.uniform(0.06,0.22); bpy.ops.mesh.primitive_ico_sphere_add(radius=r,subdivisions=2); o=bpy.context.object; o.data.materials.append(sm)
    ang=rnd.uniform(0,6.28); vh=rnd.uniform(1.5,7); vz=rnd.uniform(6,14); drops.append((o,ang,vh,vz))
def slow_t(f):  # 当たったあと 0.2倍速→だんだん元へ
    if f<T_HIT: return -1
    x=f-T_HIT
    return (0.25*x if x<20 else 5+ (x-20)*1.0)/30
for f in range(0,150):
    st=slow_t(f)
    for o,ang,vh,vz in drops:
        if st<0: o.location=(0,0,-50)
        else:
            z=0.2+vz*st-9.8*st*st
            o.location=(IMP.x+math.cos(ang)*vh*st, IMP.y+math.sin(ang)*vh*st, z if z>-0.3 else -50)
        o.keyframe_insert('location',frame=f)
# 水面の衝撃の輪
bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=0.05,location=(IMP.x,IMP.y,0.25)); ring=bpy.context.object
rm,re_=emat('ring',(0.8,0.92,1,1),10); ring.data.materials.append(rm)
for f in range(0,150):
    st=slow_t(f)
    if st<0: ring.scale=(0.001,0.001,0.001)
    else: s=1+st*16; ring.scale=(s,s,1+st*2)
    ring.keyframe_insert('scale',frame=f)
    re_.inputs[1].default_value=max(0,10*(1-max(0,st)/1.2)) if st>=0 else 0; re_.inputs[1].keyframe_insert('default_value',frame=f)
# カメラ：見せ場だけ回り込む
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=32
tgt=bpy.data.objects.new('tgt',None); sc.collection.objects.link(tgt)
con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
def smooth(u): u=max(0,min(1,u)); return u*u*(3-2*u)
for f in range(0,150):
    if f<T_DIVE:
        cp=Vector((-10,-24,6)); tp=eagle_pos(f)*0.6+Vector((-4,0,4))*0.4
    elif f<T_HIT:
        u=smooth((f-T_DIVE)/(T_HIT-T_DIVE)); cp=Vector((-10,-24,6)).lerp(Vector((6,-11,1.6)),u); tp=eagle_pos(f).lerp(IMP,u*0.7)
    else:
        u=smooth((f-T_HIT)/75); ang=math.radians(-60+70*u); R=12-2*u
        cp=Vector((math.cos(ang)*R,math.sin(ang)*R,1.6+2.5*u)); tp=IMP.lerp(eagle_pos(f),u*0.8)+Vector((0,0,1))
    cam.location=cp; tgt.location=tp; cam.keyframe_insert('location',frame=f); tgt.keyframe_insert('location',frame=f)
sc.render.image_settings.file_format='PNG'
frames=range(0,150) if MODE=='all' else [int(x) for x in MODE.split(',')]
for f in frames:
    sc.frame_set(f); sc.render.filepath=f'{OUT}/f_{f:04d}.png'; bpy.ops.render.render(write_still=True)
