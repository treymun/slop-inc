"""Small location kit shared by the four contemporary case records.

Build geometry in metres. All action cues are one-based frames on a 30 Hz clock.
"""
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix, Quaternion
from mortuary8 import box, rod, ring, hose, text, anchor, parent, source, noise_mat, mesh
from working8 import set_up, move, op_camera, key, path, animate, smooth, rx,ry,rz,TAU
from wardrobe8 import solid, cloth
from kitchen8 import lathe, sphere
import bpy
import tape_scene as T
import mortuary8 as M


def mount(group,*children):
    parent(group,children)
    return children[-1]


def print_on(card,words,x,y,z,height,ink=None,rot=0.,font="Barlow-Bold",align="CENTER"):
    return mount(card,text(words,(x,y,z),height,ink or M.black,(0.,0.,rot),font,align))


def dress(name,p=(0,0,0),rotation=(0,0,0)):
    o=anchor(name,p)
    o.rotation_euler=tuple(radians(x) for x in rotation)
    return o


def pose(obj,f,coord,mat=None):
    obj.location=coord
    obj.keyframe_insert("location",frame=f)
    if mat is not None:
        obj.rotation_mode='QUATERNION'
        q=mat.to_quaternion()
        if obj.rotation_quaternion.dot(q)<0:q.negate()
        obj.rotation_quaternion=q
        obj.keyframe_insert("rotation_quaternion",frame=f)


def frame(a,bone,f):
    return a["bp"][bone][f-1],a["mats"][bone][f-1].to_3x3().normalized()@a["arm"].data.bones[bone].matrix_local.to_3x3().transposed()


def bodypose(x,y,z,turn,lean,twist,look,nod,roll,cant=0.,stand=(0.,0.)):
    px,py=stand
    feet={s:(V((px,py,.107))+rz(turn)@V((d*.143,d*.075,0.)),turn+d*7.,0.) for s,d in (("Right",-1),("Left",1))}
    return dict(seat=(x,y,z),hips=(turn,lean*.216,.16*cant),shoulders=(twist,lean,cant),look=(look,nod,roll),feet=feet)


def lamp(name,rgb,gain=1.):
    return T.L.mat(name,rgb,emit=rgb,emit_strength=gain,rough=.337)


def twist(name,color,width,points,turns=20):
    # Three helices following a centre line, maintaining a continuous braid frame
    # through tight turns. Kept low frequency for handheld close-ups.
    pts=list(map(V,points))
    spans=[(q-p).length for p,q in zip(pts,pts[1:])]
    samples=[[],[],[]]
    up=V((0,0,1))
    st=0.
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        d=(q-p).normalized()
        if abs(up.dot(d))>.996:up=V((0,1,0))
        a=up.cross(d).normalized()
        up=d.cross(a)
        n=max(2,round(turns*7*spans[i]/sum(spans)))
        for j in range(n+int(i==len(spans)-1)):
            t=j/n
            for k,spl in enumerate(samples):
                angle=TAU*((st+spans[i]*t)*turns/sum(spans)+k/3)
                spl.append(p.lerp(q,t)+(up*cos(angle)+a*sin(angle))*(width*.48))
        st+=spans[i]
    return [hose(name,color,width*.55,spl,False) for spl in samples]


def tuck(a):
    """Taper the hidden throat beneath the pullover, including pose keys.
    Especially important at strong head turns in the booth and the wheelhouse.
    """
    import cast8 as C
    import numpy as np
    centre=C.rest(a,"Head")+np.array((0.,-.011,.074))
    for o in list(bpy.context.scene.objects):
        if o.parent!=a["arm"] or o.type!="MESH" or not o.name.startswith("Portrait"):continue
        def array(q):
            v=np.empty(3*len(q),dtype=np.float32)
            q.foreach_get("co",v)
            return v.reshape((-1,3))*a["scale"]
        x,y,z=(array(o.data.vertices)-centre).T
        w=np.clip((-z-.044)/.051,0.,1.)*np.clip((y+.061)/.031,.0,1.)
        taper=np.clip(.058/np.maximum(.001,np.sqrt(x*x+y*y)),.12,1.)
        delta=np.column_stack((x,y,x*0.))*(w*(taper-1.))[:,None]
        blocks=[o.data.vertices]+([k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [])
        for q in blocks:q.foreach_set("co",np.asarray((array(q)+delta)/a["scale"],dtype=np.float32).ravel())
        o.data.update()

