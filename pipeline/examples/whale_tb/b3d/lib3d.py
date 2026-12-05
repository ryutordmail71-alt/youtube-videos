"""Blender（bpy）で短い3D場面を作る部品。CPU 2コアなので、サンプル少なめ＋ノイズ除去で描く。"""
import bpy, math, os
from mathutils import Vector

A = '/home/claude/b3d/assets'

def reset(res=(720, 1280), samples=24, fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.film_transparent = False
    return sc

def hdri(name, strength=1.0, rot=0.0, bg_strength=None):
    sc = bpy.context.scene; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = rot
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f'{A}/{name}.hdr')
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    if bg_strength is None:
        nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    else:  # 光は HDRI、見える背景は暗い単色
        lp = nt.nodes.new('ShaderNodeLightPath'); bg2 = nt.nodes.new('ShaderNodeBackground')
        bg2.inputs['Color'].default_value = (0.02, 0.025, 0.035, 1); bg2.inputs['Strength'].default_value = bg_strength
        mix = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
        nt.links.new(bg.outputs['Background'], mix.inputs[1]); nt.links.new(bg2.outputs['Background'], mix.inputs[2])
        nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

def mat(name, color=(0.8, 0.8, 0.8), rough=0.4, metal=0.0, trans=0.0, ior=1.45, alpha=1.0, emit=None, sss=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Transmission Weight' in b.inputs: b.inputs['Transmission Weight'].default_value = trans
    b.inputs['IOR'].default_value = ior; b.inputs['Alpha'].default_value = alpha
    if coat and 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value = coat
    if sss and 'Subsurface Weight' in b.inputs: b.inputs['Subsurface Weight'].default_value = sss
    if emit:
        b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m

def assign(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(m)

def rbox(name, size, loc, bevel=0.02, seg=4, m=None, sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); ob = bpy.context.object; ob.name = name
    ob.scale = size; bpy.ops.object.transform_apply(scale=True)
    md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'NONE'
    if sub:
        s = ob.modifiers.new('sub', 'SUBSURF'); s.levels = sub; s.render_levels = sub
    bpy.ops.object.shade_smooth()
    if m: assign(ob, m)
    return ob

def floor(m=None, size=80):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); ob = bpy.context.object; ob.name = 'floor'
    if m: assign(ob, m)
    return ob

def toothbrush(L=0.19, loc=(0, 0, 0), rot=(0, 0, 0), handle_mat=None, bristle_mat=None, name='tb'):
    """長さ L（m）の歯ブラシ。x 方向に柄、+x の先にブラシ。毛は上（+z）向き。"""
    s = L / 0.19
    parts = []
    hm = handle_mat or mat('handle', (0.03, 0.03, 0.035), rough=0.08, trans=0.85, ior=1.49, coat=0.5)
    bm = bristle_mat or mat('bristle', (0.95, 0.95, 0.97), rough=0.35, sss=0.2)
    # 柄（細長い角丸の棒、先へ向けて細く）
    h = rbox(name + '_h', (0.150 * s, 0.011 * s, 0.006 * s), (-0.02 * s, 0, 0), bevel=0.0045 * s, seg=6, m=hm, sub=1)
    # ネック〜ヘッド
    hd = rbox(name + '_head', (0.030 * s, 0.012 * s, 0.006 * s), (0.068 * s, 0, 0), bevel=0.004 * s, seg=6, m=hm, sub=1)
    parts += [h, hd]
    # 毛束（5列×11列）。ピラミッド形：まん中の列ほど長い。外側と中央で毛の色味（かたさ違いのイメージ）を少し変える
    bm2 = mat('bristle_c', (0.86, 0.9, 0.97), rough=0.3, sss=0.2)
    for i in range(11):
        for j in range(5):
            x = 0.0545 * s + i * 0.0028 * s; y = (-0.0050 + j * 0.0025) * s
            prof = 1 - abs(j - 2) / 2.0
            hh = (0.0075 + 0.0055 * prof + 0.001 * math.sin(i / 10 * math.pi)) * s
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.00105 * s, depth=hh, location=(x, y, 0.003 * s + hh / 2))
            c = bpy.context.object; bpy.ops.object.shade_smooth(); assign(c, bm2 if j == 2 else bm); parts.append(c)
    # まとめる
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = h
    for p in parts:
        bpy.context.view_layer.objects.active = p
        for md in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active = h
    bpy.ops.object.join(); ob = bpy.context.object; ob.name = name
    ob.location = loc; ob.rotation_euler = rot
    return ob

def bathtub(loc=(0, 0, 0), m_shell=None, m_water=None, name='tub'):
    """洋式の浴そう（外1.6×0.8×0.55m）。水は8分目。"""
    ms = m_shell or mat('tubshell', (0.93, 0.94, 0.95), rough=0.15, coat=0.6)
    mw = m_water or mat('water', (0.55, 0.8, 0.95), rough=0.02, trans=1.0, ior=1.33)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.275)); ob = bpy.context.object
    ob.scale = (1.6, 0.8, 0.55); bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for f in ob.data.polygons: f.select = f.normal.z > 0.9
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    so = ob.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.07; so.offset = -1
    bv = ob.modifiers.new('bv', 'BEVEL'); bv.width = 0.03; bv.segments = 3; bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); assign(ob, ms)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.44)); w = bpy.context.object; w.scale = (1.45, 0.65, 1); assign(w, mw)
    w.parent = ob; ob.location = loc; ob.name = name
    return ob

def import_gltf(path, loc=(0, 0, 0), rotz=0.0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    for r in roots:
        r.location = loc; r.rotation_euler[2] = rotz; r.scale = (scale, scale, scale)
    return roots

def camera(loc, look, lens=35, dof=None):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; bpy.context.scene.camera = cam
    cam.data.lens = lens
    tgt = bpy.data.objects.new('tgt', None); bpy.context.scene.collection.objects.link(tgt); tgt.location = look
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    if dof:
        cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = dof
    return cam, tgt

def key(ob, frame, loc=None, rot=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert('location', frame=frame)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert('rotation_euler', frame=frame)

def area(loc, energy, size=2.0, color=(1, 1, 1), look=(0, 0, 0)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object
    l.data.energy = energy; l.data.size = size; l.data.color = color
    try: l.visible_camera = False
    except Exception: pass
    d = Vector(look) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return l

def render(outdir, f0, f1, step=1):
    sc = bpy.context.scene; os.makedirs(outdir, exist_ok=True)
    for f in range(f0, f1 + 1, step):
        p = f'{outdir}/{f:04d}.png'
        if os.path.exists(p): continue  # 途中から再開できる
        sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
