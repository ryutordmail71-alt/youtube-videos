"""
博士（青い眼鏡の馬）テスト用3Dモデル
Blenderの「Scripting」タブに貼り付けて ▶ 実行すると、シーンにモデルが作られます。
※ 実行すると今のシーンの中身は消えます。新規ファイルで実行してください。
"""
import bpy
import math
from mathutils import Vector

# ---------- 初期化 ----------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
for block in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
    for item in list(block):
        if item.users == 0:
            block.remove(item)

# ---------- マテリアル ----------
def mat(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

BODY  = mat("体",     (0.78, 0.74, 0.68), 0.6)   # 明るいグレージュ
MUZZ  = mat("鼻先",   (0.93, 0.88, 0.82), 0.6)
MANE  = mat("たてがみ", (0.30, 0.30, 0.34), 0.7)
DARK  = mat("黒",     (0.02, 0.02, 0.02), 0.3)
WHITE = mat("白",     (1, 1, 1), 0.2)
BLUE  = mat("眼鏡",   (0.05, 0.25, 0.85), 0.25, 0.3)
GLASS = mat("レンズ", (0.7, 0.85, 1.0), 0.05)
GLASS.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.25
GROUND = mat("床",    (0.92, 0.92, 0.94), 0.8)

def finish(obj, material, smooth=True):
    obj.data.materials.append(material)
    if smooth:
        bpy.ops.object.shade_smooth()
    return obj

def ball(loc, scale, material, name):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.name = name
    return finish(o, material)

def rod(p1, p2, r, material, name):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=d.length,
                                        location=(p1 + p2) / 2)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.name = name
    return finish(o, material)

# ---------- 体 ----------
ball((0, 0, 1.25), (1.3, 0.62, 0.62), BODY, "胴体")
for x in (0.8, -0.8):
    for y in (0.3, -0.3):
        rod((x, y, 1.1), (x, y, 0.12), 0.16, BODY, "脚")
        rod((x, y, 0.14), (x, y, 0.0), 0.18, DARK, "ひづめ")

# 首と頭
rod((0.85, 0, 1.45), (1.35, 0, 2.35), 0.3, BODY, "首")
ball((1.45, 0, 2.5), (0.47, 0.4, 0.42), BODY, "頭")
ball((1.88, 0, 2.34), (0.34, 0.31, 0.28), MUZZ, "鼻先")
for y in (0.11, -0.11):
    ball((2.17, y, 2.38), (0.03, 0.045, 0.035), DARK, "鼻の穴")

# 目
for y in (0.25, -0.25):
    ball((1.74, y, 2.64), (0.075, 0.075, 0.085), DARK, "目")
    ball((1.8, y * 1.06, 2.67), (0.022, 0.022, 0.022), WHITE, "ハイライト")

# 耳
for y in (0.2, -0.2):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.11, depth=0.32,
                                    location=(1.32, y, 2.95),
                                    rotation=(math.radians(-12 if y > 0 else 12), math.radians(-10), 0))
    finish(bpy.context.object, BODY).name = "耳"

# たてがみ・しっぽ
for i in range(7):
    t = i / 6
    p = Vector((0.75, 0, 1.75)).lerp(Vector((1.3, 0, 2.85)), t)
    ball((p.x - 0.12, 0, p.z + 0.08), (0.16, 0.1, 0.16), MANE, "たてがみ")
ball((1.62, 0, 2.86), (0.14, 0.12, 0.1), MANE, "前髪")
rod((-1.25, 0, 1.4), (-1.6, 0, 0.75), 0.11, MANE, "しっぽ")
ball((-1.62, 0, 0.72), (0.14, 0.14, 0.18), MANE, "しっぽ先")

# ---------- 青い眼鏡 ----------
for y in (0.25, -0.25):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.028,
                                     major_segments=48, minor_segments=16,
                                     location=(1.88, y, 2.64), rotation=(0, math.radians(90), 0))
    finish(bpy.context.object, BLUE).name = "眼鏡フレーム"
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.13, depth=0.01,
                                        location=(1.88, y, 2.64), rotation=(0, math.radians(90), 0))
    finish(bpy.context.object, GLASS).name = "レンズ"
    side = 0.41 if y > 0 else -0.41
    rod((1.86, side * 0.97, 2.66), (1.3, side, 2.7), 0.018, BLUE, "つる")
rod((1.9, 0.12, 2.67), (1.9, -0.12, 2.67), 0.025, BLUE, "ブリッジ")

# ---------- 床・ライト・カメラ ----------
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
finish(bpy.context.object, GROUND, smooth=False).name = "床"

bpy.ops.object.light_add(type="AREA", location=(4, -3, 5))
key = bpy.context.object
key.data.energy = 700
key.data.size = 4
key.rotation_euler = (math.radians(45), 0, math.radians(50))
bpy.ops.object.light_add(type="SUN", location=(-3, 3, 6))
bpy.context.object.data.energy = 1.0

bpy.context.scene.world = bpy.data.worlds.new("World")
bpy.context.scene.world.use_nodes = True
bpy.context.scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.85, 0.95, 1)
bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4

bpy.ops.object.camera_add(location=(6.6, -4.0, 3.2))
cam = bpy.context.object
direction = Vector((0.45, 0, 1.6)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
bpy.context.scene.camera = cam

# ---------- レンダー設定 ----------
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.view_settings.view_transform = "Standard"

# 背景モード（コマンドライン実行）のときだけ画像を書き出す
if bpy.app.background:
    import os
    out = os.path.abspath("hakase_render.png")
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("hakase_horse.blend"))
    print("saved", out)
