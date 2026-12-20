import bpy, math, random, sys
from mathutils import Vector
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x = 1600; sc.render.resolution_y = 1000; sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'Filmic' if 'Filmic' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'AgX'
sc.view_settings.look = 'None'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.012, 0.012, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
def mat(name, col, metal=0, rough=0.5, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    return m
# floor: dark glossy
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat('fl', (0.01, 0.02, 0.022, 1), 0.0, 0.25))
paper = mat('p', (0.62, 0.58, 0.47, 1), 0, 0.45); band = mat('b', (0.45, 0.04, 0.07, 1), 0, 0.4)
edge = mat('e', (0.70, 0.67, 0.58, 1), 0, 0.7)
rnd = random.Random(21)
def bundle(loc, rot, sx=1.6, sy=0.75, th=0.16):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object
    o.scale = (sx, sy, th); o.data.materials.append(paper)
    bev = o.modifiers.new('bv', 'BEVEL'); bev.width = 0.015; bev.segments = 2
    bpy.ops.mesh.primitive_cube_add(size=1); bb = bpy.context.object; bb.data.materials.append(band)
    bb.parent = o; bb.scale = (0.12, 1.02, 1.03)
    return o
# main stack (lower part intact)
H = 0
for i in range(14):
    z = 0.08 + i * 0.165
    bundle((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), z), (0, 0, rnd.uniform(-0.05, 0.05)))
top = 0.08 + 14 * 0.165
# collapsing top: bundles tilting, sliding off
for i in range(7):
    a = rnd.uniform(0, 6.28); r = 0.3 + i * 0.35
    bundle((math.cos(a) * r * 0.9, math.sin(a) * r * 0.5 - 0.2, top + 0.3 + i * 0.45), (rnd.uniform(-0.9, 0.9), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 3)))
# loose single sheets flying
for i in range(30):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(1.0, 4.5)
    z = rnd.uniform(0.6, 6.0)
    o = bundle((math.cos(a) * r, math.sin(a) * r * 0.6 + 0.5, z), (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)), 1.0, 0.47, 0.006)
# fallen bundles on floor
for i in range(4):
    a = 0.6 + i * 1.5; r = 2.4 + (i % 2) * 0.8
    bundle((math.cos(a) * r, math.sin(a) * r * 0.7, 0.08), (0, 0, rnd.uniform(0, 3)))
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (-3.4, -10.2, 2.4); cam.lens = 42
co.rotation_euler = (Vector((-2.6, 0, 2.9)) - co.location).to_track_quat('-Z', 'Y').to_euler()
cam.dof.use_dof = True; cam.dof.focus_distance = 10.4; cam.dof.aperture_fstop = 2.2
def area(loc, en, col, size):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.color = col; l.size = size
    lo = bpy.data.objects.new('l', l); lo.location = loc; sc.collection.objects.link(lo)
    lo.rotation_euler = (Vector((0, 0, 2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((-4, -5, 7), 900, (1.0, 0.92, 0.82), 4)      # key warm
area((5, 4, 4), 2600, (0.25, 0.9, 0.7), 3)           # rim green
area((-5, 5, 3), 1800, (1.0, 0.15, 0.2), 3)          # rim red
area((0, -6, 0.5), 200, (0.5, 0.7, 1.0), 6)          # fill
sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
