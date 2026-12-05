import bpy, math, random
from lib3d import *
def cream_mat(name='cream'):
    return mat(name,(0.80,0.68,0.47),rough=0.9,sss=0.08)
def lumpy(ob, strength=0.08, size=0.25, seed=1):
    tex=bpy.data.textures.new(f'cl{seed}','CLOUDS'); tex.noise_scale=size
    md=ob.modifiers.new('d','DISPLACE'); md.texture=tex; md.strength=strength
    return ob
def scoop(loc, r=0.05, name='scoop'):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=r, location=loc); ob=bpy.context.object; ob.name=name
    lumpy(ob, r*0.25, r*0.8, 2); bpy.ops.object.shade_smooth(); assign(ob, cream_mat()); return ob
def block(loc, size, name='blk', m=None):
    ob=rbox(name,size,loc,bevel=min(size)*0.12,seg=3)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    md=ob.modifiers.new('s','SUBSURF'); md.levels=2; md.render_levels=2
    lumpy(ob, min(size)*0.06, min(size)*0.5, 3)
    assign(ob, m or cream_mat()); return ob
def bead(loc, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r, location=loc); ob=bpy.context.object
    bpy.ops.object.shade_smooth(); assign(ob,m); return ob
def lin(ob):
    ad=ob.animation_data
    if ad and ad.action and hasattr(ad.action,'fcurves'):
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
