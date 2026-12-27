"""Physical props and continuity marks shared by the modern tape directors."""
from math import sin, cos, pi, tau, radians, sqrt, atan2, exp
from random import Random

import bpy
from mathutils import Vector, Matrix, Quaternion
import tape_scene as T
import tape_lib as L
import tape_sets_hist as H

V = Vector
U = V((0,0,1))
M = L.mat
lamp = L.light
cylinder = L.cyl


def box(name, size, pos, mat, bevel=.004, rot=(0,0,0), parent=None):
    ob=L.box(name,size,pos,mat,rot)
    if bevel:
        mod=ob.modifiers.new("8 Soft edge","BEVEL")
        mod.width=min(bevel,min(size)*.489)
        mod.segments=3
        mod.harden_normals=True
    ob.parent=parent
    return ob


def empty(name,p=(0,0,0)):
    ob=bpy.data.objects.new(name,None)
    L.col().objects.link(ob)
    ob.location=p
    return ob


def rod(name,p,q,r,m,n=14,tip=None,parent=None):
    a,b=V(p),V(q)
    ob=L.cyl(name,r,(a-b).length,(a+b)*.5,m,n,r2=tip)
    ob.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
    ob.parent=parent
    return ob


def sphere(name,p,r,m,scale=(1,1,1),parent=None):
    ob=L.ball(name,r,p,m,3,scale=scale)
    ob.data.polygons.foreach_set("use_smooth",[True]*len(ob.data.polygons))
    ob.parent=parent
    return ob


def wire(name,pts,r,m,parent=None,smooth=True,closed=False):
    c=bpy.data.curves.new(name,"CURVE")
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=2
    c.resolution_u=6
    s=c.splines.new('BEZIER' if smooth else 'POLY')
    points=s.bezier_points if smooth else s.points
    points.add(len(pts)-1)
    for point,p in zip(points,pts):
        point.co=p if smooth else (*p,1.)
        if smooth:
            point.handle_left_type=point.handle_right_type='AUTO'
    s.use_cyclic_u=closed
    ob=bpy.data.objects.new(name,c)
    ob.parent=parent
    L.col().objects.link(ob)
    c.materials.append(m)
    return ob


def ring(name,p,r,depth,m,normal=U,parent=None,facets=24):
    n=V(normal).normalized()
    a=n.orthogonal().normalized()
    b=n.cross(a)
    return wire(name,[V(p)+r*(a*cos(tau*j/facets)+b*sin(tau*j/facets)) for j in range(facets)],
                depth,m,parent,False,True)


def print_on(name,text,p,h,m,rot=(90,0,0),parent=None):
    font=bpy.data.curves.new(name,"FONT")
    font.body=text
    font.align_x="CENTER"
    font.align_y="CENTER"
    font.size=h
    font.space_line=1.13
    font.resolution_u=3
    ob=bpy.data.objects.new(name,font)
    ob.parent=parent
    L.col().objects.link(ob)
    ob.location=p
    ob.rotation_euler=L.rad(rot)
    font.materials.append(m)
    return ob


def aim(ob,at):
    ob.rotation_euler=(V(at)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob


def key(ob,attr,sequence):
    for f,val in sequence:
        setattr(ob,attr,val)
        ob.keyframe_insert(attr,frame=f)
    return ob


def intensity(light,seq):
    key(light.data,"energy",seq)
    return light


def glow(mat,seq):
    key(L.emission_socket(mat),"default_value",seq)


def hide(*names):
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith(names):
            ob.hide_render=True


def slate(spec,medium,reason,cues):
    spec["scan8"]=dict(medium=medium,note=reason)
    spec["sound8"]=[list(x) for x in cues]


def act(cfg,identity,expression,beats,gaze=(),**flags):
    cfg["acting"] = dict(identity=identity,expression=expression,beats=beats,**flags)
    if gaze:
        cfg["acting"]["gaze"]=gaze


def pose(cfg,bone,axis,keys):
    cfg.setdefault("pose_add",[]).append(dict(bones=[bone],axis=axis,keys=keys))


def mark(cfg,keys,lens,shake=.005,roll=1.03,seed=1917,**extra):
    """Camera position and target marks in physical coordinates, one-based frames."""
    def timed(i):
        return [[(k[0]-1)/30.,list(k[i])] for k in keys]
    cfg["cam"]=dict(pos=list(keys[0][1]),target=list(keys[0][2]),
                    pos_keys=timed(1),target_keys=timed(2),
                    lens=lens if isinstance(lens,(float,int)) else [[(k-1)/30.,v] for k,v in lens],
                    roll=roll,shake=shake,rshake=shake*2.14,flinch=shake*1.48,seed=seed,**extra)


def focus(scene,keys,stop=5.6):
    cam=scene.camera.data
    cam.dof.use_dof=True
    cam.dof.aperture_blades=6
    cam.dof.aperture_fstop=stop
    # Physical focus is driven in diopters. Avoid a one-frame focus snap at the near end.
    values=[(f,1./v) for f,v in keys]
    key(cam.dof,"focus_distance",[(f,1./H.keyed(values,f)) for f in range(1,scene.frame_end+1)])


def exposure(scene,keys):
    for f,v in keys:
        scene.view_settings.exposure=v
        scene.keyframe_insert("view_settings.exposure",frame=f)


def rail(name,rows,m,seg=64,shade=True):
    # Horizontal slices of a turned object. Each row has centre, two radii and
    # optionally a shape exponent for rectangular porcelain and pressed steel.
    v,fs=[],[]
    for i,row in enumerate(rows):
        x,y,z,a,b=row[:5]
        power=row[5] if len(row)>5 else 1.
        def s(u):
            return (1 if u>0 else -1)*abs(u)**power
        for j in range(seg):
            k=(i-1)*seg
            u=tau*j/seg
            v.append((x+s(cos(u))*a,y+s(sin(u))*b,z))
            if i:
                p,q=k+j,k+(j+1)%seg
                fs.append((p,q,q+seg,p+seg))
    return H.mesh_from(name,v,fs,m,smooth=shade)


def ruffle(name,x,y,z,w,h,material,folds=7,amp=.018,hang=.1,seed=9):
    """Draped cloth surface with taper, hems and uneven radii. Pivot at the rail."""
    u,v=64,25
    verts=[]
    for i in range(v+1):
        t=i/v
        for j in range(u+1):
            a=j/u
            phase=tau*folds*a+.44*sin(t*3.1+a*2.7+seed)
            sag=hang*(.06+.35*t*t)*sin(a*pi*3.+seed)
            verts.append(((a-.5)*w*(.94+.08*t)+.013*t*sin(phase+seed),
                          -sag+amp*(.72+.39*t)*(sin(phase)+.28*sin(1.92*phase+seed)),
                          -h*t+.015*t*t*sin(a*13+seed)+.006*cos(phase)))
    faces=[(p,p+u+1,p+u+2,p+1) for i in range(v) for j in range(u) for p in [i*(u+1)+j]]
    ob=H.mesh_from(name,verts,faces,material,True,(x,y,z))
    thick=ob.modifiers.new("Woven edge","SOLIDIFY")
    thick.thickness=.0024
    return ob


def add_sleeve(actor,side,material,r=.046,cuff=None):
    """Articulated rib cuff above the rest-hand seam, registered to forearm motion."""
    arm=actor["bp"][side+"ForeArm"]
    hand=actor["bp"][side+"Hand"]
    ob=rail("8 cuff",[(0,0,z,w*r,w*r*.96) for z,w in [(-.1,1.16),(-.094,1.13),(-.075,1.25),
        (-.048,1.17),(-.046,1.07),(-.034,1.1),(-.011,1.06),(-.008,1.08),(-.003,.92)]],material,22)
    if cuff:
        ring("8 hem",(0,0,-.019),r*1.062,.0015,cuff,parent=ob)
    ob.rotation_mode="QUATERNION"
    prev=None
    for i,(a,b) in enumerate(zip(arm,hand),1):
        rot=(b-a).to_track_quat("Z","Y")
        if prev and prev.dot(rot)<0:
            rot.negate()
        ob.location=b
        ob.rotation_quaternion=prev=rot
        ob.keyframe_insert("location",frame=i)
        ob.keyframe_insert("rotation_quaternion",frame=i)
    return ob



def skin_frames(actor,bone):
    """World transforms of rest-space coordinates in metres."""
    rest=actor["arm"].data.bones[bone].matrix_local.inverted()
    scale=Matrix.Scale(1./actor["scale"],4)
    return [p@rest@scale for p in actor["mats"][bone]]


def fasten(ob,matrices,anchor,rot=None):
    basis=Matrix.Translation(V(anchor))@(rot if rot else Matrix.Identity(4))
    ob.rotation_mode="QUATERNION"
    prev=None
    for i,mat in enumerate(matrices,1):
        m=mat@basis
        q=m.to_quaternion()
        if prev and prev.dot(q)<0:
            q.negate()
        ob.location=m.translation
        ob.rotation_quaternion=prev=q
        ob.keyframe_insert("location",frame=i)
        ob.keyframe_insert("rotation_quaternion",frame=i)
    return ob


def portrait(a):
    return next((o for o in bpy.context.scene.objects if o.parent==a["arm"] and o.name.startswith("Portrait")),None)


def nose(a):
    face=portrait(a)
    h=V(a["arm"].data.bones["Head"].head_local)*a["scale"]
    if not face:
        return h+V((0,-.119,.08))
    return min((v.co*a["scale"] for v in face.data.vertices),key=lambda p:p.y+abs(p.x-h.x)*.12)



def glove_space(a,side="Right"):
    """World matrices of the anatomical hand, +X knuckles, +Y index, -Z right palm."""
    import cast_geo8 as G
    import cast8 as cast
    bone=side+"Hand"
    wrist=cast.rest(a,bone)
    elbow=cast.rest(a,side+"ForeArm")
    frame=Matrix(G.basis(wrist-elbow,[0.,-1.,.13]))
    basis=Matrix.Translation(V(wrist))@frame.to_4x4()
    return [m@basis for m in skin_frames(a,bone)]

