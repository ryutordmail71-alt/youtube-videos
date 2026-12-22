# 暗闇で舌打ちの音が広がり、柱と壁から返ってくる（3DCGのイメージ）
import bpy, math, sys
OUT = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/home/claude/echo/r3d/'
FS = int(sys.argv[sys.argv.index('--')+2]) if '--' in sys.argv else 1
FE = int(sys.argv[sys.argv.index('--')+3]) if '--' in sys.argv else 120
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 2; sc.cycles.transparent_max_bounces = 6; sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=1
sc.render.resolution_x = 960; sc.render.resolution_y = 540; sc.render.fps = 30
sc.frame_start = 1; sc.frame_end = 120
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.006, 0.012, 1)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'

def mat_basic(name, col, rough=0.5, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m, b

def shell_mat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.12
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    nt.links.new(lw.outputs['Facing'], pw.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = 6
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(pw.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m, em

# 床・壁・柱
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); fl = bpy.context.object
mf, _ = mat_basic('floor', (0.02, 0.025, 0.035), 0.25); fl.data.materials.append(mf)
bpy.ops.mesh.primitive_cube_add(location=(3.4, 0, 1.5)); wall = bpy.context.object; wall.scale = (0.1, 6, 1.5)
mw, bw = mat_basic('wall', (0.12, 0.13, 0.16), 0.7, (0.9, 0.55, 0.2), 0.0); wall.data.materials.append(mw)
bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=1.6, location=(1.7, -0.9, 0.8)); pil = bpy.context.object
mp, bp = mat_basic('pillar', (0.12, 0.13, 0.16), 0.6, (0.4, 0.85, 1.0), 0.0); pil.data.materials.append(mp)
# あなた（音の出どころ）
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0, 0, 1.3)); src = bpy.context.object
ms, bs = mat_basic('src', (1, 1, 1), 0.3, (1, 1, 1), 2.0); src.data.materials.append(ms)

FPS = 30.0; V = 2.0; C0 = 12  # 音の速さ（スロー）・舌打ちのフレーム
def shell(name, center, col, start, rmax, fade_len):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=center)
    o = bpy.context.object; bpy.ops.object.shade_smooth()
    m, em = shell_mat(name, col); o.data.materials.append(m)
    o.visible_shadow = False
    e = start + rmax / V * FPS
    for f, s in ((1, 0.001), (start, 0.001), (e, rmax)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    for f, k in ((start, 9.0), (start + fade_len * 0.3, 6.0), (e, 0.0)):
        em.inputs['Strength'].default_value = k; em.inputs['Strength'].keyframe_insert('default_value', frame=f)
    for fc in list(o.animation_data.action.fcurves) if o.animation_data and hasattr(o.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    return o
dp = math.dist((0, 0, 1.3), (1.7, -0.9, 1.0)) - 0.18
dw = 3.3
shell('click', (0, 0, 1.3), (0.75, 0.95, 1.0), C0, 4.2, 60)
tp = C0 + dp / V * FPS; tw = C0 + dw / V * FPS
shell('echoP', (1.55, -0.82, 1.1), (0.35, 0.85, 1.0), tp, dp + 0.2, 40)
shell('echoW', (3.3, 0, 1.3), (1.0, 0.6, 0.25), tw, dw + 0.3, 50)
# 当たった物が光って「見える」
for b, t0, k in ((bp, tp, 1.2), (bw, tw, 0.5)):
    s = b.inputs['Emission Strength']
    s.default_value = 0; s.keyframe_insert('default_value', frame=t0 - 1)
    s.default_value = k; s.keyframe_insert('default_value', frame=t0 + 3)
    s.default_value = k * 0.25; s.keyframe_insert('default_value', frame=t0 + 40)
# 舌打ちの瞬間のフラッシュ
s = bs.inputs['Emission Strength']
for f, k in ((C0 - 1, 2), (C0, 30), (C0 + 4, 3)):
    s.default_value = k; s.keyframe_insert('default_value', frame=f)
# うっすら照明
bpy.ops.object.light_add(type='AREA', location=(1.5, -2, 5)); L = bpy.context.object; L.data.energy = 160; L.data.size = 6
L.data.color = (0.5, 0.6, 1.0)
# カメラ（ゆっくり横へ）
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 28
tgt = bpy.data.objects.new('t', None); sc.collection.objects.link(tgt); tgt.location = (1.7, -0.3, 1.0)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
for f, loc in ((1, (-0.6, -6.2, 2.8)), (120, (-1.6, -5.4, 2.3))):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
sc.render.image_settings.file_format = 'PNG'
STEP = int(sys.argv[sys.argv.index('--')+4]) if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+4 else 1
for f in range(FS, FE + 1, STEP):
    sc.frame_set(f); sc.render.filepath = f'{OUT}f{f:04d}.png'
    bpy.ops.render.render(write_still=True)
