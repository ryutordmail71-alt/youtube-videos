# 大小の風船をつなぎ、コックを開けると小さい方がしぼむ（3DCGのイメージ。半径は sim.py の計算どおり）
import bpy, math, sys, json
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=a[0] if a else '/home/claude/fusen/r3d/'; FS=int(a[1]) if len(a)>1 else 1; FE=int(a[2]) if len(a)>2 else 150; STEP=int(a[3]) if len(a)>3 else 1
LS=json.load(open('/home/claude/fusen/sim.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.cycles.max_bounces=4; sc.cycles.glossy_bounces=2; sc.cycles.transmission_bounces=4; sc.cycles.diffuse_bounces=2
sc.render.resolution_x=960; sc.render.resolution_y=960; sc.render.fps=30
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.05,0.07,0.12,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.6
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
def mat(name,col,rough=0.3,coat=0.6,sss=0.0,trans=0.0,ior=1.45,alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.08
    b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=ior
    return m
# 床（台）
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-1.25)); fl=bpy.context.object; fl.data.materials.append(mat('fl',(0.10,0.12,0.17),0.9,0.0))
# 管とコック
TL=0.55
bpy.ops.mesh.primitive_cylinder_add(radius=0.07,depth=2*TL,location=(0,0,0),rotation=(0,math.pi/2,0)); tb=bpy.context.object
tb.data.materials.append(mat('tube',(0.92,0.96,1.0),0.12,0.0,trans=0.85)); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.12,depth=0.26,location=(0,0,0),rotation=(math.pi/2,0,0)); vb=bpy.context.object
vb.data.materials.append(mat('vb',(0.85,0.85,0.88),0.25,0.3)); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cube_add(location=(0,0,0.24)); hd=bpy.context.object; hd.scale=(0.26,0.045,0.035)
hd.data.materials.append(mat('hd',(0.95,0.75,0.1),0.3,0.5))
pv=bpy.data.objects.new('pv',None); sc.collection.objects.link(pv); hd.parent=pv; pv.location=(0,0,0)
# コックは「閉」＝管に直角、「開」＝管と平行
pv.rotation_euler=(0,0,math.pi/2); pv.keyframe_insert('rotation_euler',frame=22)
pv.rotation_euler=(0,0,0); pv.keyframe_insert('rotation_euler',frame=34)
R0=0.36
def balloon(name,col,side):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=64,ring_count=32); o=bpy.context.object; bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(name,col,0.28,0.7,sss=0.15))
    # 首（結び目の筒）
    bpy.ops.mesh.primitive_cone_add(radius1=0.075,radius2=0.12,depth=0.16,rotation=(0,side*math.pi/2,0)); nk=bpy.context.object
    nk.location=(side*(TL+0.06),0,0); nk.data.materials.append(mat(name+'n',col,0.35,0.4)); bpy.ops.object.shade_smooth()
    return o
bl=balloon('small',(0.9,0.12,0.12),-1)   # 左＝小さい風船（赤）
br=balloon('big',(0.12,0.35,0.95),1)     # 右＝大きい風船（青）
for f,(l1,l2) in enumerate(LS,start=1):
    for o,l,side in ((bl,l1,-1),(br,l2,1)):
        R=R0*l; o.scale=(R*1.05,R,R*0.97); o.location=(side*(TL+0.1+R*1.02),0,0)
        o.keyframe_insert('scale',frame=f); o.keyframe_insert('location',frame=f)
# 光（大きくやわらかく。管に白い線が出ないよう斜め上・後ろ）
def area(loc,en,size,col=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=loc); L=bpy.context.object; L.data.energy=en; L.data.size=size; L.data.color=col
    c=L.constraints.new('TRACK_TO'); c.target=tg; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
tg=bpy.data.objects.new('tg',None); sc.collection.objects.link(tg); tg.location=(0.55,0,-0.15)
area((-3,-4,4),600,7,(1,0.95,0.9)); area((4,3,3),350,7,(0.7,0.8,1.0))
bpy.ops.object.camera_add(); cam=bpy.context.object; sc.camera=cam; cam.data.lens=46
c=cam.constraints.new('TRACK_TO'); c.target=tg; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
for f,loc in ((1,(-0.6,-7.4,3.0)),(150,(1.4,-7.1,2.7))):
    cam.location=loc; cam.keyframe_insert('location',frame=f)
sc.render.image_settings.file_format='PNG'
for f in range(FS,FE+1,STEP):
    sc.frame_set(f); sc.render.filepath=f'{OUT}f{f:04d}.png'; bpy.ops.render.render(write_still=True)
