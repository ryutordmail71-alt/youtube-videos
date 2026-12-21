import bpy, math, random, sys
from mathutils import Vector
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 1100; sc.cycles.max_bounces = 4
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.025, 0.05, 1)
def mat(name, col, metal=0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    return m
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat('fl', (0.04, 0.05, 0.1, 1), 0, 0.6))
paper = mat('p', (0.80, 0.78, 0.66, 1), 0, 0.7); band = mat('b', (0.55, 0.12, 0.15, 1), 0, 0.5)
rnd = random.Random(7); N = 26; F = 44; sheets = []
for i in range(N):
    z = 0.06 + i * 0.12
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z)); o = bpy.context.object
    o.scale = (1.6, 0.75, 0.05); o.data.materials.append(paper)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z)); bb = bpy.context.object
    bb.scale = (0.18, 0.77, 0.052); bb.data.materials.append(band); bb.parent = o; bb.location = (0, 0, 0); bb.scale = (0.11, 1.03, 1.04)
    # top sheets leave first
    tl = (N - 1 - i) * 1.25 + rnd.uniform(-0.4, 0.4)
    ang = rnd.uniform(0, 6.28); vx, vy = math.cos(ang) * rnd.uniform(2, 4), math.sin(ang) * rnd.uniform(1, 2.5)
    sheets.append((o, z, tl, vx, vy, rnd.uniform(-6, 6), rnd.uniform(-3, 3)))
for f in range(F + 1):
    t = f
    for o, z, tl, vx, vy, wr, wp in sheets:
        if t < tl: o.location = (0, 0, z); o.rotation_euler = (0, 0, 0)
        else:
            k = (t - tl) / 30.0
            o.location = (vx * k * 1.4, vy * k * 1.4, z + 2.8 * k - 9 * k * k * 0.5 if z + 2.8 * k - 4.5 * k * k > -2 else -2)
            o.rotation_euler = (wp * k, wr * k * 0.3, wr * k)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -6.5, 3.6); co.rotation_euler = (math.radians(68), 0, 0); cam.lens = 38
for loc, en, col in [((3, -3, 6), 900, (1, 0.95, 0.88)), ((-4, 1, 3), 350, (0.5, 0.6, 1))]:
    l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.color = col; l.size = 4
    lo = bpy.data.objects.new('l', l); lo.location = loc; sc.collection.objects.link(lo)
    lo.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
sc.frame_start = 0; sc.frame_end = F
sc.render.filepath = out + '/s_'; sc.render.image_settings.file_format = 'JPEG'
sc.frame_set(16); sc.render.filepath = out + '/hero.jpg'; bpy.ops.render.render(write_still=True)
