import bpy, math, random, sys
from mathutils import Vector
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 440; sc.render.film_transparent = False
sc.cycles.max_bounces = 4
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.02, 0.025, 0.05, 1); bg.inputs[1].default_value = 1
def mat(name, col, metal=0, rough=0.5, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = emit; b.inputs['Emission Strength'].default_value = 3
    return m
# board with hole: a big disc minus a hole -> use torus-like: cylinder ring
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=3.2, fill_type='NOTHING')
ob = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.extrude_region_move(); bpy.ops.transform.resize(value=(0.12, 0.12, 0.12)); bpy.ops.mesh.edge_face_add() if False else None
bpy.ops.object.mode_set(mode='OBJECT')
# simpler: funnel via cone
bpy.data.objects.remove(ob)
bpy.ops.mesh.primitive_cone_add(vertices=128, radius1=0.35, radius2=3.4, depth=0.9, end_fill_type='NOTHING', location=(0, 0, -0.45))
fun = bpy.context.object; fun.data.materials.append(mat('f', (0.05, 0.07, 0.16, 1), 0.2, 0.35))
bpy.ops.object.shade_smooth()
# glowing rim of hole
bpy.ops.mesh.primitive_torus_add(major_radius=0.37, minor_radius=0.03, location=(0, 0, -0.9))
bpy.context.object.data.materials.append(mat('r', (0, 0, 0, 1), emit=(0.9, 0.15, 0.2, 1)))
bpy.ops.mesh.primitive_torus_add(major_radius=3.4, minor_radius=0.05, location=(0, 0, 0))
bpy.context.object.data.materials.append(mat('r2', (0.6, 0.6, 0.65, 1), 1, 0.2))
silver = mat('s', (0.9, 0.9, 0.92, 1), 1.0, 0.08)
rnd = random.Random(3); N = 46; F = 40; balls = []
for i in range(N):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12)
    b = bpy.context.object; b.data.materials.append(silver); bpy.ops.object.shade_smooth()
    balls.append((b, rnd.uniform(2.2, 3.2), rnd.uniform(0, 6.28), rnd.uniform(-12, 22), rnd.uniform(18, 28)))
def zcone(r): return -0.9 + (r - 0.35) / (3.4 - 0.35) * 0.9 + 0.11
for f in range(F + 1):
    for b, r0, a0, t0, T in balls:
        u = (f - t0) / T
        if u < 0: r = r0; a = a0; z = zcone(r)
        elif u < 1:
            r = 0.35 + (r0 - 0.35) * (1 - u) ** 1.6; a = a0 + 9 * u ** 1.5 + 2 * u; z = zcone(r)
        else:
            k = (u - 1) * T; r = 0.2; a = a0 + 11 + k * 0.6; z = zcone(0.35) - 0.02 * k * k - 0.05 * k
        b.location = (r * math.cos(a), r * math.sin(a), z)
        b.keyframe_insert('location', frame=f)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -4.6, 4.4); co.rotation_euler = (math.radians(46), 0, 0); cam.lens = 34
for loc, en, col in [((3, -3, 5), 900, (1, 0.95, 0.9)), ((-4, 2, 3), 400, (0.5, 0.6, 1)), ((0, 0, -0.5), 30, (1, 0.2, 0.25))]:
    l = bpy.data.lights.new('l', 'AREA' if en > 100 else 'POINT'); l.energy = en; l.color = col
    if en > 100: l.size = 4
    lo = bpy.data.objects.new('l', l); lo.location = loc; sc.collection.objects.link(lo)
    if en > 100: lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
sc.frame_start = 0; sc.frame_end = F
sc.render.filepath = out + '/b_'; sc.render.image_settings.file_format = 'JPEG'
bpy.ops.render.render(animation=True)
