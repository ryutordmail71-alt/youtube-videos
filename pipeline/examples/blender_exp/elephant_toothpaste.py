"""
実験系テスト：象の歯磨き粉（フラスコから泡が噴き出す）
使い方: python3 elephant_toothpaste.py [frame ...]
  引数なし → 全フレームを frames/ に書き出し
  引数あり → 指定フレームだけ書き出し（確認用）
"""
import bpy, math, random, sys, os
from mathutils import Vector

FPS = 24
DURATION = 4.0
N_FRAMES = int(FPS * DURATION)
OUT = os.path.abspath("frames")
os.makedirs(OUT, exist_ok=True)

# ---------- 初期化 ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, color, rough=0.5, transmission=0.0, ior=1.45, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = ior
    if emission:
        b.inputs["Emission Color"].default_value = (*emission[0], 1)
        b.inputs["Emission Strength"].default_value = emission[1]
    return m

GLASS  = mat("ガラス", (0.95, 0.98, 1.0), 0.02, 1.0, 1.45)
LIQUID = mat("液体", (0.85, 0.15, 0.55), 0.1, 0.7, 1.33)
FOAM   = mat("泡", (0.95, 0.72, 0.2), 0.5)
BUBBLE = mat("気泡", (1.0, 0.9, 0.95), 0.05, 0.6)
TABLE  = mat("実験台", (0.12, 0.13, 0.16), 0.35)
WALL   = mat("壁", (0.16, 0.22, 0.32), 0.8)

def lathe(name, profile, material, segs=64):
    verts, faces = [], []
    n = len(profile)
    for i in range(segs):
        a = 2 * math.pi * i / segs
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob

# ---------- フラスコ ----------
FLASK = [(0.0, 0.0), (0.53, 0.0), (0.56, 0.03), (0.56, 0.1), (0.2, 0.8),
         (0.13, 0.9), (0.13, 1.17), (0.16, 1.19), (0.16, 1.21), (0.12, 1.21)]
flask = lathe("フラスコ", FLASK, GLASS)
sol = flask.modifiers.new("厚み", "SOLIDIFY")
sol.thickness = 0.02

def flask_r(z):
    """フラスコ外側の半径（衝突判定用）"""
    pts = [(0.56, 0.0), (0.56, 0.1), (0.2, 0.8), (0.13, 0.9), (0.13, 1.21)]
    if z <= 0: return 0.56
    for (r1, z1), (r2, z2) in zip(pts, pts[1:]):
        if z1 <= z <= z2:
            return r1 + (r2 - r1) * (z - z1) / (z2 - z1)
    return 0.0

LIQ = [(0.0, 0.025), (0.52, 0.025), (0.53, 0.1), (0.36, 0.46), (0.0, 0.46)]
liquid = lathe("液体", LIQ, LIQUID)

# ---------- 台・壁 ----------
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
bpy.context.object.data.materials.append(TABLE)
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 4, 5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(WALL)

# ---------- ライト ----------
def area(loc, energy, size, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.data.energy, l.data.size, l.data.color = energy, size, color
    d = Vector((0, 0, 0.9)) - l.location
    l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
area((-3, -3, 4), 600, 3)
area((3.5, -1, 2.5), 350, 2, (0.7, 0.85, 1.0))
area((0, 3, 3), 400, 3, (1.0, 0.8, 0.6))   # 逆光でガラスの輪郭を出す

scene.world = bpy.data.worlds.new("W")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.07, 0.1, 1)

# ---------- カメラ（縦型 9:16） ----------
bpy.ops.object.camera_add(location=(0, -5.6, 2.1))
cam = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 8
scene.cycles.transmission_bounces = 8
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

# ---------- 泡のシミュレーション（事前計算） ----------
random.seed(3)
MOUTH = Vector((0, 0, 1.2))
T_START, T_END, RATE = 1.0, 3.7, 240
G = -3.2
blobs = []
for k in range(int((T_END - T_START) * RATE)):
    t0 = T_START + k / RATE
    a = random.uniform(0, 2 * math.pi)
    lat = random.uniform(0.05, 0.4) * min(1.0, (t0 - T_START) / 0.8 + 0.2)
    vz = random.uniform(1.25, 1.75)
    blobs.append(dict(t0=t0, r=random.uniform(0.15, 0.21),
                      p=MOUTH + Vector((random.uniform(-.04, .04), random.uniform(-.04, .04), 0)),
                      v=Vector((lat * math.cos(a), lat * math.sin(a), vz)),
                      rest=False))

SUB = 6
dt = 1 / FPS / SUB
history = []  # frame -> list of (co, r)
for f in range(N_FRAMES):
    for s in range(SUB):
        t = (f * SUB + s) * dt
        for b in blobs:
            if t < b["t0"] or b["rest"]:
                continue
            b["v"].z += G * dt
            b["v"].x *= 0.995; b["v"].y *= 0.995
            b["p"] += b["v"] * dt
            p, rr = b["p"], b["r"]
            rad = math.hypot(p.x, p.y)
            fr = flask_r(p.z)
            # フラスコ側面に沿って滑り落ちる
            if p.z < 1.2 and rad < fr + rr * 0.55 and b["v"].z < 0:
                k = (fr + rr * 0.55) / max(rad, 1e-4)
                p.x *= k; p.y *= k
                b["v"].z *= 0.92
                b["v"].x *= 0.9; b["v"].y *= 0.9
                b["v"] += Vector((p.x, p.y, 0)).normalized() * 0.05
            # 台に着地して広がって止まる
            if p.z < rr * 0.45:
                p.z = rr * 0.45
                b["v"] *= 0.55
                b["v"].z = 0
                if b["v"].length < 0.08:
                    b["rest"] = True
    tt = f / FPS
    grow = lambda b: min(1.0, (tt - b["t0"]) / 0.15) if tt >= b["t0"] else 0
    history.append([(b["p"].copy(), b["r"] * (0.4 + 0.6 * grow(b))) for b in blobs if tt >= b["t0"]])

mb = bpy.data.metaballs.new("泡")
mb.resolution = 0.05
mb.render_resolution = 0.035
mb.threshold = 0.6
foam = bpy.data.objects.new("泡", mb)
scene.collection.objects.link(foam)
mb.materials.append(FOAM)

# 反応前の小さな気泡
bubbles = []
for i in range(18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=random.uniform(0.015, 0.035))
    o = bpy.context.object
    o.data.materials.append(BUBBLE)
    bubbles.append((o, random.uniform(0.1, 0.42), random.uniform(0, 2 * math.pi),
                    random.uniform(0.2, 1.0), random.uniform(0.5, 1.0)))

def set_frame(f):
    tt = f / FPS
    scene.frame_set(f + 1)
    mb.elements.clear()
    for co, r in history[f]:
        e = mb.elements.new()
        e.co = co
        e.radius = r
    # 液面が下がる
    drop = max(0.0, min(1.0, (tt - 1.0) / 2.5))
    liquid.scale.z = 1.0 - 0.45 * drop
    # 気泡：液体の中を上がる（噴出前に増える）
    for o, rr, a, start, speed in bubbles:
        top = 0.44 * liquid.scale.z
        if tt < start:
            o.hide_render = True
            continue
        o.hide_render = False
        z = 0.05 + ((tt - start) * speed * 0.6) % max(top - 0.05, 0.01)
        rmax = (flask_r(z) - 0.06) * rr / 0.42
        o.location = (rmax * math.cos(a + tt), rmax * math.sin(a + tt), z)

frames = [int(x) for x in sys.argv[1:]] or range(N_FRAMES)
for f in frames:
    set_frame(f)
    scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("frame", f, flush=True)
