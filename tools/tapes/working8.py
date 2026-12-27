"""Performance and location kit for the correspondence reels.

Spline blocking in world metres. Each gesture names the destination of the
heel of the hand, a direction for the knuckles, and the back of the hand.
A physical prop can then follow the wrist, rest on a set, or transfer
between the two on a chosen frame.
"""
from math import radians, sin, cos, sqrt, exp, pi
import bpy
from mathutils import Vector as V, Euler, Matrix, Quaternion
import tape_scene as T
import mortuary8 as M
from performance8 import key, path, smooth, rx, ry, rz, triad, limb, clamp, UP, SOUTH, EAST

TAU=pi*2
REST={"home":"Confused_Scratch","gown":"Stumble_Walk","office":"Walking_Scan_with_Sudden_Look_Back",
      "soldier":"Mirror_Viewing"}


def set_up(s,build,style,who,medium,notes,cues,**marks):
    for b in ("Spine","Spine01","RightFoot","LeftFoot"):
        if b not in T.BONES_TRACKED:
            T.BONES_TRACKED+=(b,)
    T.S.SETS["on_location"]=build
    s.update(char=style,glb=style+"_lib0.glb",set="on_location",pos=[0.,0.,0.],yaw=0.,sway=0.,
             clips=[{"clip":REST[style],"from":0,"to":2,"speed":.001}],
             acting=who,light_scale=1.,ambient_scale=1.,skin={},extras=[],
             cam=dict(pos=[0,-2,1.7],target=[0,0,1.25],lens=34,shake=0.,rshake=0.,flinch=0.,roll=0.,follow=0.),
             scan8=dict(medium=medium,note=notes,**marks),sound8=cues,fx={"events":[i for i,q in cues if i>6]})


def animate(o,prop,rows,style=None):
    for f,val in rows:
        setattr(o,prop,val)
        o.keyframe_insert(prop,frame=f)
    if style:
        for c in T.L._fcurves(o.animation_data.action):
            if c.data_path==prop:
                for k in c.keyframe_points:
                    k.interpolation=style
    return o


def op_camera(scene,n,points,focal,distance=0.,stop=3.1,shake=0.,roll=0.,swivel=0.):
    cam=scene.camera
    d=cam.data
    cam.animation_data_clear()
    d.animation_data_clear()
    d.dof.use_dof=bool(distance)
    d.clip_start=.016
    d.dof.aperture_fstop=stop
    d.dof.aperture_blades=6
    origin=[(f,p) for f,p,t in points]
    aim=[(f,t) for f,p,t in points]
    cam.rotation_mode="QUATERNION"
    def value(index,time):
        return key(time,*index) if type(index) in (tuple,list) else index
    last=None
    for f in range(1,n+1):
        a=value(shake,f)
        phase=f/30.
        pos=path(f,*origin)+V((sin(phase*19.12)+1.8*cos(phase*4.9),
                             .55*cos(phase*16.41),-.94*sin(phase*17.75)+1.8*sin(phase*5.8)))*a
        target=path(f,*aim)+V((1.1*sin(phase*5.17)+.7*sin(phase*35.1),0.,cos(phase*9.7)+sin(phase*22.63)))*a
        angle=radians(value(roll,f)+a*93.*sin(phase*8.43))+swivel*sin(phase*3.)
        q=(target-pos).to_track_quat("-Z","Y")@Quaternion((0,0,1),angle)
        if last is not None and last.dot(q)<0:q.negate()
        last=q.copy()
        cam.location=pos
        cam.rotation_quaternion=q
        d.lens=value(focal,f)
        if distance:
            d.dof.focus_distance=value(distance,f)
            d.dof.keyframe_insert("focus_distance",frame=f)
        for item,k in ((cam,"location"),(cam,"rotation_quaternion"),(d,"lens")):
            item.keyframe_insert(k,frame=f)


def move(a,n,reference,staging,show):
    """The reference supplies a root position, pelvis, chest, head, feet and
    hands per-frame. All orientations are in the actor's front-facing frame.
    Wrists use a secondary solver to avoid flips at large elbow flexions.
    """
    arm=a["arm"]
    arm.animation_data_clear()
    arm.animation_data_create()
    arm.animation_data.action=bpy.data.actions.new(show)
    scale=arm.scale.x
    rest={b.name:b.head_local*scale for b in arm.data.bones}
    seat=(rest["RightUpLeg"]+rest["LeftUpLeg"])*.5
    old_q={}
    samples=[]
    for f in range(1,n+1):
        loc={};rot={}
        def bone(name,p,r):
            loc[name]=p.copy()
            rot[name]=r.copy()
        def fk(name,parent,r):
            bone(name,loc[parent]+rot[parent]@(rest[name]-rest[parent]),r)
        base=reference(f)
        yaw,lean,tilt=base["hips"]
        pelvic=rz(yaw)@rx(lean)@ry(tilt)
        hips=V(base["seat"])
        bone("Hips",hips+pelvic@(rest["Hips"]-seat),pelvic)
        twist,pitch,cant=base["shoulders"]
        for name,parent,w in (("Spine02","Hips",.45),("Spine01","Spine02",.86),("Spine","Spine01",1.)):
            fk(name,parent,rz(yaw+twist*w)@rx(lean+(pitch-lean)*w)@ry(tilt+(cant-tilt)*w))
        look,nod,roll=base["look"]
        chest=rot["Spine"]
        fk("neck","Spine",chest@rz(.38*look)@rx(.43*nod)@ry(.29*roll))
        fk("Head","neck",chest@rz(look)@rx(nod)@ry(roll))
        for b in ["headfront","head_end"]:
            fk(b,"Head",rot["Head"])
        for side,sign in (("Right",-1),("Left",1)):
            up,leg,foot,toe=[side+b for b in ("UpLeg","Leg","Foot","ToeBase")]
            hip=hips+pelvic@(rest[up]-seat)
            dest,turn,drop=base["feet"][side]
            knee,ankle=limb(hip,V(dest),rz(turn)@SOUTH,(rest[leg]-rest[up]).length,(rest[foot]-rest[leg]).length)
            lateral=rz(turn)@EAST
            bone(up,hip,triad(knee-hip,lateral)@triad(rest[leg]-rest[up],EAST).transposed())
            bone(leg,knee,triad(ankle-knee,lateral)@triad(rest[foot]-rest[leg],EAST).transposed())
            bone(foot,ankle,rz(turn)@rx(drop))
            fk(toe,foot,rot[foot])

            shoulder,upper,lower,hand=[side+b for b in ("Shoulder","Arm","ForeArm","Hand")]
            mark=staging(side,f,loc,rot)
            shift=V(mark.get("lift",(0.,-.022,0.)))
            fk(shoulder,"Spine",chest@rz(sign*mark.get("reach",0.)))
            joint=loc[shoulder]+rot[shoulder]@(rest[upper]-rest[shoulder])+chest@shift
            l1=(rest[lower]-rest[upper]).length
            l2=(rest[hand]-rest[lower]).length
            pole=V(mark.get("pole",chest@V((sign*.6,.43,-.84))))
            elbow,wrist=limb(joint,V(mark["to"]),pole,l1,l2)
            oldaxis=rest[lower]-rest[upper]
            ref=chest@SOUTH
            r1=triad(elbow-joint,ref)@triad(oldaxis,SOUTH).transposed()
            d=V(mark["direction"]).normalized()
            forward=(wrist-elbow).normalized()
            limit=radians(mark.get("bend",67.))
            if forward.angle(d)>limit:
                swing=d-forward*d.dot(forward)
                d=forward*cos(limit)+swing.normalized()*sin(limit)
            normal=V(mark["normal"]).normalized()
            across=normal.cross(d)*(-sign)
            b1=triad(rest[hand]-rest[lower],V((0,-1,.13)))
            bone(upper,joint,r1)
            bone(lower,elbow,triad(wrist-elbow,across)@b1.transposed())
            bone(hand,wrist,triad(d,across)@b1.transposed())
        pose={}
        for b in arm.data.bones:
            name=b.name
            if name not in loc:continue
            target=(rot[name]@b.matrix_local.to_3x3()).to_4x4()
            target.translation=loc[name]/scale
            local=b.matrix_local.inverted()
            if b.parent:
                local=local@b.parent.matrix_local@pose[b.parent.name].inverted()
            change=local@target
            pose[name]=target
            pb=arm.pose.bones[name]
            pb.rotation_mode="QUATERNION"
            q=change.to_quaternion()
            if name in old_q and old_q[name].dot(q)<0:q.negate()
            old_q[name]=q.copy()
            pb.rotation_quaternion=q
            pb.location=change.translation
            pb.keyframe_insert("rotation_quaternion",frame=f)
            pb.keyframe_insert("location",frame=f)
        samples.append(loc)
    bpy.context.view_layer.update()
    bp,mats=T.sample_bones(arm,n)
    a.update(bp=bp,mats=mats)
    err=max((samples[f][b]-bp[b][f]).length for b in ("Head","LeftHand","RightHand") for f in range(n))
    if err>.003:raise RuntimeError(f"Landmark drift {err*1000:.1f} mm")
    return samples

