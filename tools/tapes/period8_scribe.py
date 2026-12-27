"""The scribe's hands. Millimetres, with the writing hand referenced to the nib."""
from math import ceil
import bpy
import bmesh
from mathutils import Vector, Matrix
import tape_scene as T

L = T.L
V = Vector


def _cut(actors):
    for obj in actors['patient']['meshes']:
        groups = {g.index for g in obj.vertex_groups if 'Hand' in g.name}
        ids = [v.index for v in obj.data.vertices
               if sum(g.weight for g in v.groups if g.group in groups) > .31]
        if not ids:
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in ids], context='VERTS')
        bm.to_mesh(obj.data)
        bm.free()


def _skin(name, mat, masses, fingers):
    # Layer the flexors and palm then produce a single watertight surface with
    # two millimetre voxels. Done in hand space, so we build it only once.
    bm = bmesh.new()
    def swell(p, scale):
        m = Matrix.Translation(p) @ Matrix.Diagonal((*scale,1))
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=m)
    for p, scale in masses:
        swell(p, scale)
    for finger in fingers:
        for a,b in zip(finger,finger[1:]):
            u,v = V(a[:3]), V(b[:3])
            n = max(1, ceil((v-u).length / 5))
            for j in range(n+1):
                t = j/n
                r = a[3]*(1-t) + b[3]*t
                swell(u.lerp(v,t), (r,r,r))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mesh.remesh_voxel_size = 1.85
    bpy.ops.object.voxel_remesh()
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for _ in range(6):
        bmesh.ops.smooth_vert(bm, verts=list(bm.verts),factor=.81,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bmesh.ops.scale(bm, vec=(.001,.001,.001), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
    obj.select_set(False)
    return obj


def signing(actors, stroke, tilt, n):
    _cut(actors)
    skin = L.mat("V hand",(.67,.37,.26),rough=.59,spec=.27)
    nail = L.mat("V nail",(.735,.426,.332),rough=.41,spec=.33)
    cuff = L.mat("V starch",(.76,.72,.61),rough=.7)
    coal = L.mat("V serge",(.024,.022,.021),rough=.85)
    gild = L.mat("V link",(.61,.38,.115),rough=.31,metal=.76)
    right = _skin("Signing hand",skin,[
        ((-93,65,68),(34,28,26)),
        ((-82,39,55),(35,38,37)),
        ((-79,17,54),(36,31,39)),
        ((-59,42,58),(21,30,23)),
        ((-96,15,32),(19,35,21)),
    ],[
        [(-70,48,60,20),(-45,39,52,16),(-37,29,39,13),(-27,25,33,11)],
        [(-79,14,79,15),(-63,-14,76,12),(-45,-18,56,10.5),(-30,-7,38,9)],
        [(-89,10,66,14),(-87,-22,62,12),(-66,-29,38,10),(-39,-8,28,9)],
        [(-97,8,48,13),(-95,-25,44,11),(-78,-30,21,9),(-57,-15,16,8)],
        [(-103,11,28,12),(-99,-17,23,9),(-90,-24,12,8),(-71,-13,9,7.5)]
    ])
    left = _skin("Blotting hand",skin,[
        ((0,0,0),(34,26,23)),((-8,-26,-1),(39,39,22)),
        ((-12,-53,-1),(43,34,21)),((-39,-28,-3),(18,27,18))
    ],[
        [(-24,-21,0,19),(-49,-32,-6,15),(-69,-55,-10,12),(-80,-69,-12,10)],
        [(-36,-59,-1,14),(-47,-95,-2,11),(-56,-117,-9,10),(-60,-135,-15,9)],
        [(-13,-64,0,14),(-19,-103,-1,11),(-23,-130,-9,9.5),(-24,-149,-15,9)],
        [(6,-60,-1,13),(5,-96,-3,10),(4,-122,-10,9),(5,-141,-16,8)],
        [(23,-56,-2,12),(28,-88,-4,9),(31,-107,-11,8),(33,-122,-17,7)]
    ])
    for x,y,z in [(-58,-131,-6),(-24,-144,-6),(5,-137,-8),(33,-119,-10)]:
        nail_obj=L.ball("Nail",.006,(x*.001,y*.001,z*.001),nail,3,scale=(.85,1.2,.29))
        nail_obj.parent=left
        nail_obj.rotation_euler.x=.32
    o=L.ball("Index",.006,(-.031,-.014,.044),nail,3,scale=(.97,.33,1.25))
    o.rotation_euler.y=-.71
    o.rotation_euler.x=.24
    o.parent=right
    # A plain band on the free hand.
    o=L.cyl("Band",.0116,.005,(.005,-.086,-.0025),gild,32,rot=(94,0,-1))
    o.parent=left
    for side,hand in [('Left',left),('Right',right)]:
        # Cuffs follow the last few inches of the sleeve, not the fingers.
        sleeve=L.cyl("Double cuff",.039,.044,(0,0,0),cuff,32,r2=.042)
        wool=L.cyl("Serge",.047,.014,(0,0,.011),coal,32,r2=.049)
        wool.parent=sleeve
        link=L.ball("Cufflink",.006,(0,-.04,-.009),gild,3)
        link.parent=sleeve
        for o in (sleeve,wool):
            bevel=o.modifiers.new("Bound edge","BEVEL")
            bevel.width,bevel.segments=.0017,2
        bp=actors['patient']['bp']
        sleeve.rotation_mode='QUATERNION'
        last=None
        for i in range(n):
            wrist=bp[side+'Hand'][i]
            direction=(bp[side+'ForeArm'][i]-wrist).normalized()
            hand.location=stroke(i+1) if side=='Right' else wrist
            hand.keyframe_insert('location',frame=i+1)
            if side=='Right':
                hand.rotation_euler=tilt(i+1).to_euler()
                hand.keyframe_insert('rotation_euler',frame=i+1)
            sleeve.location=wrist+direction*.025
            q=direction.to_track_quat('Z','Y')
            if last and last.dot(q)<0:
                q.negate()
            last=q
            sleeve.rotation_quaternion=q
            sleeve.keyframe_insert('location',frame=i+1)
            sleeve.keyframe_insert('rotation_quaternion',frame=i+1)
