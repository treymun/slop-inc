"""Shared geometry for the lost-property films. Distances in metres.
The successive steps preserve parent transforms so printed details and
worn edges travel on the same sheet as a prop changes hands.
"""
from math import sin, cos, pi, radians, sqrt, atan2, exp
import random
import bpy
from mathutils import Vector as V, Euler, Matrix, Quaternion
import tape_scene as T
import mortuary8 as M
from mortuary8 import box, mesh, rod, ring, text, anchor, parent, source, noise_mat, hose
from working8 import animate, key, path, move, smooth, set_up, op_camera, rx, ry, rz, TAU
from wardrobe8 import cloth


def group(name,p=(0.,0.,0.),root=None,rot=(0.,0.,0.)):
    q=anchor(name,p)
    q.parent=root
    q.rotation_euler=tuple(radians(d) for d in rot)
    return q


def stick(o,g):
    o.parent=g
    return o


def flat(name,corners,m,thick=.0,g=None):
    q=stick(mesh(name,corners,[tuple(range(len(corners)))],m),g)
    if thick:
        skin=q.modifiers.new("Bottom edge","SOLIDIFY")
        skin.thickness=thick
        skin.offset=-1.
    return q


def mark(g,s,p,h,m,font="IBMPlexMono-SemiBold",angle=0.,align="CENTER",max_width=0.):
    o=stick(text(s,p,h,m,(0.,0.,angle),font,align),g)
    if max_width:
        # Text width estimate. Use predictable typesetter sizes for indicators.
        width=len(s)*h*.608
        if width>max_width:o.scale.x=max_width/width
    return o


def oval(name,profile,m,g=None,points=56,shape=None):
    vv=[];ff=[]
    for j,(w,d,h) in enumerate(profile):
        for k in range(points):
            a=k*TAU/points
            p=(w*cos(a),d*sin(a),h)
            vv.append(shape(p,j,a) if shape else p)
            if j:
                l=j*points+k;r=j*points+(k+1)%points
                ff.append((l-points,r-points,r,l))
    o=stick(mesh(name,vv,ff,m),g)
    o.data.polygons.foreach_set('use_smooth',[True]*len(ff))
    return o


def plank(name,centre,dimensions,m,edge=.0025,turn=0,g=None):
    return stick(box(name,dimensions,centre,m,edge,(0.,0.,turn)),g)


def scripted(obj,rows):
    """Interpolate exact targets without overshoot. Angles in degrees."""
    for f,p,r in rows:
        obj.location=p
        obj.rotation_euler=tuple(radians(a) for a in r)
        obj.keyframe_insert("location",frame=f)
        obj.keyframe_insert("rotation_euler",frame=f)
    for c in T.L._fcurves(obj.animation_data.action):
        for k in c.keyframe_points:
            k.interpolation="LINEAR"


def morph(name,shapes,faces,m,thick=.0,soft=False,g=None):
    """Compatible plate topologies sampled at physical extremes."""
    o=stick(mesh(name,shapes[0][1],faces,m),g)
    if soft:o.data.polygons.foreach_set("use_smooth",[True]*len(faces))
    if thick:
        mod=o.modifiers.new('Rag edge','SOLIDIFY');mod.thickness=thick
    o.shape_key_add(name="Rough")
    for i,(f,points) in enumerate(shapes[1:],1):
        layer=o.shape_key_add(name="Action %d"%f)
        for v,p in zip(layer.data,points):v.co=p
        layer.value=0.;layer.keyframe_insert("value",frame=shapes[i-1][0])
        layer.value=1.;layer.keyframe_insert("value",frame=f)
        if i+1<len(shapes):
            layer.value=0.;layer.keyframe_insert("value",frame=shapes[i+1][0])
    for c in T.L._fcurves(o.data.shape_keys.animation_data.action):
        for k in c.keyframe_points:k.interpolation="LINEAR"
    return o


def describe(spec,stage,style,person,medium,note,cues,**scan):
    set_up(spec,stage,style,person,medium,note,cues,**scan)
    spec["frames"]=270
    spec.setdefault("vhs",{})
    spec.setdefault("film",{})


def blocking(p,lean,turn,look,nod,roll,feet,cant=0.,hip=0.,base=4.):
    return dict(seat=p,hips=(hip,base,.0),shoulders=(turn,lean,cant),
                look=(look,nod,roll),feet=feet)


def project(scene,n,shots,shake=.00043,stop=5.6):
    """A continuous camera path except for hard physical changes of angle."""
    op_camera(scene,n,[(f,x,y) for f,x,y,l,d,r in shots],
              [(f,l) for f,x,y,l,d,r in shots],
              [(f,d) for f,x,y,l,d,r in shots],
              stop,shake,[(f,r) for f,x,y,l,d,r in shots])

