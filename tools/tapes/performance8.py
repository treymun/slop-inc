"""Morgue B • an original performance in the hospital costume rig.

Anatomical landmarks in metres. Room +Y away from door. First a quiet
heel on stainless steel, then the brass key, fingertips collecting on
the rail, weight on right elbow, turn, hesitation, slide, catch, look.
Different parts of the body arrive on different frames.
"""
from math import cos, sin, radians, sqrt, pi
import os

import bpy
from mathutils import Matrix, Vector, Quaternion
import numpy as np
import tape_scene as T
from cast_geo8 import basis

UP = Vector((0,0,1))
SOUTH = Vector((0,-1,0))
EAST = Vector((1,0,0))
TABLE = .735
EDGE = .18
TOTAL = 330


def clamp(x, a=0., b=1.):
    return min(b,max(a,x))


def smooth(a,b,f):
    t=clamp((f-a)/(b-a))
    return t*t*(3-2*t)


def blend(a,b,u):
    return a*(1.-u)+b*u


def key(f,*pairs):
    # A monotone Hermite through the blocking marks. No accidental foot
    # drift at a plant, and no pause when continuing in the same direction.
    if f<=pairs[0][0]:
        return pairs[0][1]
    if f>=pairs[-1][0]:
        return pairs[-1][1]
    def tangent(idx):
        if not 0<idx<len(pairs)-1:
            return 0.
        (t0,p),(t1,q),(t2,r)=pairs[idx-1:idx+2]
        u=(q-p)/(t1-t0)
        v=(r-q)/(t2-t1)
        return (2*u*v/(u+v)) if u*v>0. else 0.
    for j, ((t0,a),(t1,b)) in enumerate(zip(pairs,pairs[1:])):
        if f<=t1:
            span=t1-t0
            x=(f-t0)/span
            return (a+(b-a)*x*x*(3.-2.*x)
                    + tangent(j)*span*x*(1.-x)**2
                    - tangent(j+1)*span*x*x*(1.-x))


def path(f,*pairs):
    return Vector(key(f,*[(t,xyz[i]) for t,xyz in pairs]) for i in range(3))


def rx(d):
    return Matrix.Rotation(radians(d),3,'X')


def ry(d):
    return Matrix.Rotation(radians(d),3,'Y')


def rz(d):
    return Matrix.Rotation(radians(d),3,'Z')


def triad(axis,guide):
    return Matrix(basis(np.asarray(axis),np.asarray(guide)).tolist())


def limb(start,target,pole,l1,l2):
    # Law of cosines, pole-vector constrained. Cap just short of lockout.
    ray=target-start
    distance=clamp(ray.length,abs(l1-l2)+.018,l1+l2-.0018)
    along=ray.normalized()
    perp=pole-along*pole.dot(along)
    if perp.length<1e-5:
        perp=along.orthogonal()
    x=(distance**2+l1**2-l2**2)/(2*distance)
    joint=start+along*x+perp.normalized()*sqrt(max(0.,l1*l1-x*x))
    return joint,start+along*distance


def animate(a, n):
    arm=a["arm"]
    arm.animation_data_clear()
    arm.animation_data_create()
    action=bpy.data.actions.new("Mara • the first transfer")
    arm.animation_data.action=action
    s=arm.scale.x
    rest={b.name:b.head_local*s for b in arm.data.bones}
    seat=(rest["RightUpLeg"]+rest["LeftUpLeg"])*.5
    old_q={}
    trace=[]
    for f in range(1,n+1):
        loc, rot = {}, {}
        def bone(name, position, orientation):
            loc[name]=position.copy()
            rot[name]=orientation.copy()

        def fk(name, parent, orientation):
            bone(name,loc[parent]+rot[parent]@(rest[name]-rest[parent]),orientation)

        # Position of hip sockets. Delay the rise until the hanging heel has
        # found the floor. Keep the other foot back on the first cautious step.
        hips=path(f,(1,(-.037,.494,.854)),(80,(-.037,.494,.854)),
            (106,(-.018,.467,.858)),(119,(-.028,.437,.865)),
            (142,(-.052,.324,.858)),(161,(-.018,.244,.856)),
            (177,(-.045,.207,.858)),(186,(-.072,.118,.855)),
            (198,(-.085,-.063,.794)),(203,(-.075,-.132,.779)),
            (220,(-.04,-.21,.892)),(233,(-.013,-.244,.879)),
            (248,(-.085,-.298,.889)),(266,(-.113,-.496,.859)),
            (282,(-.028,-.684,.883)),(299,(.018,-.737,.884)),
            (316,(.011,-.789,.852)),(330,(.00,-.804,.86)))
        # Measured from the subdivided cotton seat, not the bone centre.
        # Slide out of pressure when the front of the thigh clears the rim.
        load=key(f,(1,0),(78,0),(94,.009),(104,.015),(114,.028),
            (119,.033),(127,.036),(134,.031),(141,.026),(149,.016),
            (160,.011),(169,.010),(179,.021),(183,.022),(188,.016),(194,0.))
        hips.z-=load
        yaw=key(f,(1,90),(96,90),(114,78),(138,31),(163,3),(177,4),
            (198,-5),(226,3),(246,8),(266,-3),(284,-5),(308,-1),(330,-5))
        pelvis=key(f,(1,-90),(74,-90),(96,-68),(114,-33),(132,-11),(153,-5),
            (175,-9),(192,6),(207,12),(219,2),(239,4),(276,0),(314,5),(330,5))
        lean=key(f,(1,-90),(66,-90),(78,-84),(95,-61),(110,-25),(124,7),
            (136,13),(157,4),(174,9),(189,24),(203,33),(221,4),(234,10),
            (252,7),(266,13),(282,7),(299,6),(315,19),(330,16))
        twist=key(f,(1,0),(80,0),(110,-9),(130,-17),(144,-8),(163,10),
            (178,7),(196,-4),(222,2),(248,-8),(267,10),(283,6),(315,3))
        cant=key(f,(1,0),(80,0),(104,-8),(131,-16),(153,-11),(181,-15),
            (196,-14),(220,4),(236,4),(249,-5),(263,-3),(282,2),(316,-2))
        breath=smooth(62,125,f)*(.47*sin(.184*f)+.22*sin(.51*f))
        pelvic=rz(yaw)@rx(pelvis)
        bone("Hips", hips+pelvic@(rest["Hips"]-seat),pelvic)
        for name,parent,t in (("Spine02","Hips",.48),("Spine01","Spine02",.86),("Spine","Spine01",1.)):
            fk(name,parent,rz(yaw+twist*t)@rx(blend(pelvis,lean+breath,t))@ry(cant*t))
        chest=rot["Spine"]
        nod=key(f,(1,2),(50,2),(56,5),(63,3),(78,26),(94,32),(112,19),
            (126,28),(143,33),(158,22),(175,25),(195,21),(220,24),(235,29),
            (259,17),(281,14),(289,12),(296,-7),(301,-5),(313,-3),(330,-9))
        look=key(f,(1,-14),(58,-14),(73,-10),(100,-9),(117,-15),(138,1),
            (161,18),(184,12),(206,9),(229,12),(246,33),(270,34),(288,28),
            (295,1),(301,3),(313,3),(330,1))
        roll=key(f,(1,0),(75,0),(101,5),(140,5),(166,-4),(192,4),(237,-9),(287,-4),(297,-6),(330,-5))
        fk("neck","Spine",chest@rx(.42*nod)@ry(.32*roll)@rz(.31*look))
        fk("Head","neck",chest@rx(nod)@ry(roll)@rz(look))
        for b in ("headfront","head_end"):
            fk(b,"Head",rot["Head"])

        for side,sign in (("Right",-1),("Left",1)):
            right=sign<0
            up,leg,foot,toe=[side+b for b in ("UpLeg","Leg","Foot","ToeBase")]
            hip=hips+pelvic@(rest[up]-seat)
            l1=(rest[leg]-rest[up]).length
            l2=(rest[foot]-rest[leg]).length
            delay=0 if right else 14
            step=f-delay
            # Knees clear the edge on separate beats. The lower leg drops
            # only once the knee is past the stainless flange.
            turn=key(step,(1,90+sign*4),(90,90+sign*4),(108,82+sign*5),
                     (126,39+sign*8),(147,5+sign*6),(169,sign*10),(194,sign*11))
            lift=key(step,(1,1),(75,1),(90,6),(106,19),(117,27),(132,21),
                     (151,1),(162,-3),(174,-7),(185,-19),(192,-38))
            bend=key(step,(1,-4),(77,-4),(91,-9),(106,-17),(117,-15),
                     (129,-29),(139,-66),(153,-81),(169,-87),(186,-86))
            outward=rz(turn)@SOUTH
            thigh=outward*cos(radians(lift))+UP*sin(radians(lift))
            shin=outward*cos(radians(bend))+UP*sin(radians(bend))
            ankle_fk=hip+thigh*l1+shin*l2
            footyaw=key(f,(1,4*sign),(181,8*sign),(218,4*sign),(265,7*sign),(330,5*sign))
            if right:
                planted=path(f,(1,(-.205,-.341,.14)),(239,(-.205,-.341,.14)),
                    (252,(-.213,-.382,.181)),(264,(-.18,-.735,.218)),
                    (273,(-.151,-.853,.14)),(330,(-.151,-.853,.14)))
            else:
                planted=path(f,(1,(.093,-.188,.145)),(255,(.093,-.188,.145)),
                    (273,(.101,-.3,.204)),(284,(.115,-.585,.153)),
                    (291,(.115,-.59,.145)),(330,(.115,-.59,.145)))
            t=smooth(175+delay*.25,201+delay*.36,f)
            ankle=ankle_fk.lerp(planted,t)
            knee,ankle=limb(hip,ankle,thigh*(1-t)+(rz(footyaw)@SOUTH)*t+UP*(1-t)*.1,l1,l2)
            leg_rotation=rz(blend(turn,footyaw,t))
            side_axis=leg_rotation@EAST
            bone(up,hip,triad(knee-hip,side_axis)@triad(rest[leg]-rest[up],EAST).transposed())
            bone(leg,knee,triad(ankle-knee,side_axis)@triad(rest[foot]-rest[leg],EAST).transposed())
            drop=key(step,(1,-63),(70,-63),(99,-52),(131,-33),(150,8),(170,19),(190,9),(202,0))
            drop=blend(drop,0.,t)
            if right:
                drop+=key(f,(1,0),(239,0),(250,14),(260,4),(270,-8),(274,0),(330,0))
            else:
                drop+=key(f,(1,0),(258,0),(272,17),(284,4),(291,0),(330,0))
            bone(foot,ankle,leg_rotation@rx(drop))
            fk(toe,foot,rot[foot])

            shoulder,upper,lower,hand=[side+b for b in ("Shoulder","Arm","ForeArm","Hand")]
            shift=key(f,(1,0),(67,0),(102,.019),(128,.015),(166,-.018),(196,.012),(223,-.025),(287,-.021),(330,.012))
            fk(shoulder,"Spine",chest@rz(-sign*shift*250))
            joint=loc[shoulder]+rot[shoulder]@(rest[upper]-rest[shoulder])+chest@Vector((0,-.026,shift))
            if not right:
                joint+=chest@Vector((.028,-.067,-.029))*smooth(183,221,f)*(1.-smooth(264,305,f))
            l1=(rest[lower]-rest[upper]).length
            l2=(rest[hand]-rest[lower]).length
            if right:
                joint.z-=.032*smooth(106,126,f)*(1.-smooth(172,195,f))
                target=path(f,(1,(-.004,.235,.803)),(46,(-.004,.235,.803)),
                    (56,(-.017,.219,.808)),(68,(-.064,.205,.79)),
                    (85,(-.155,.213,.782)),(103,(-.284,.202,.776)),
                    (119,(-.318,.199,.763)),(166,(-.318,.199,.763)),
                    (189,(-.318,.199,.767)),(199,(-.319,.11,.828)),
                    (213,(-.312,.109,.912)),(232,(-.28,-.186,.926)),
                    (247,(-.374,-.352,.94)),(267,(-.355,-.712,.904)),
                    (281,(-.299,-.937,.977)),(293,(-.285,-1.031,1.02)),
                    (307,(-.242,-1.203,1.25)),(318,(-.131,-1.353,1.436)),
                    (330,(-.048,-1.394,1.45)))
                direction=path(f,(1,(.91,-.34,-.04)),(48,(.91,-.34,-.04)),
                    (67,(.4,-.92,-.15)),(102,(.08,-1,-.13)),(141,(-.07,-1,-.11)),
                    (191,(-.07,-1,-.11)),(208,(-.06,-.63,-.7)),(225,(-.19,-.07,-1.)),
                    (258,(-.05,-.36,-.98)),(282,(.07,-.62,-.78)),(306,(.25,-.92,.21)),
                    (319,(.38,-.5,.81)),(330,(.46,-.52,.77)))
                normal=path(f,(1,(0,0,1)),(187,(0,0,1)),(217,(-1,-.23,.1)),
                    (260,(-1,-.14,.1)),(299,(-1,-.46,.3)),(317,(-.35,.93,.2)),(330,(-.44,.92,.23)))
            else:
                target=path(f,(1,(-.03,.687,.79)),(72,(-.03,.687,.79)),
                    (96,(.018,.688,.813)),(114,(.13,.664,.85)),
                    (137,(.255,.436,.872)),(163,(.242,.202,.787)),
                    (184,(.242,.202,.787)),(198,(.216,.125,.839)),
                    (208,(.22,-.211,.99)),(229,(.091,-.385,1.214)),
                    (247,(.06,-.444,1.241)),(259,(.077,-.554,1.26)),
                    (278,(.157,-.876,1.191)),(294,(.26,-.998,1.059)),(330,(.298,-1.17,1.029)))
                direction=path(f,(1,(1.,0.,-.06)),(80,(1.,0.,-.06)),
                    (104,(.93,-.2,-.1)),(147,(.26,-.95,-.12)),(185,(.26,-.95,-.12)),
                    (213,(-.27,-.51,.88)),(226,(-.5,.19,.77)),(255,(-.5,.2,.77)),
                    (280,(-.62,-.3,-.4)),(300,(-.08,-.31,-.92)),(330,(-.08,-.65,-.8)))
                normal=path(f,(1,(0,0,1)),(180,(0,0,1)),(210,(1.,-.1,.2)),
                    (227,(.3,-.98,.1)),(256,(.3,-.98,.1)),(294,(1.,-.14,.15)),(330,(1.,-.14,.15)))
                # The left palm touches the badge. Locate the wrist in the
                # moving rib cage frame so the fingers cannot pass through.
                press=smooth(198,216,f)*(1.-smooth(256,280,f))
                if press>0:
                    base=Vector((.146,-.210,1.221))-rest["Spine"]
                    base.y+=key(f,(1,0),(218,0),(223,.003),(240,-.004),(254,-.004),(270,0))
                    base.y-=.036*smooth(255,268,f)
                    base.x+=.009*sin(f*.12)
                    base.z+=.008*sin(f*.148)
                    target=target.lerp(loc["Spine"]+chest@base,press)
                    # Carry the fingertips around the garment rather than
                    # reaching through it along the chord between poses.
                if 186<=f<=216:
                    sweep=path(f,(186,(.198,.176,.907)),(191,(.221,.112,.897)),
                        (196,(.288,-.055,.889)),(200,(.303,-.242,.891)),
                        (204,(.254,-.394,.935)),(208,(.197,-.484,1.008)),
                        (212,(.148,-.491,1.091)),(216,(.116,-.442,1.163)))
                    target=target.lerp(sweep,smooth(186,194,f)*(1.-smooth(211,216,f)))
                if press>0:
                    target.y-=.019*smooth(257,268,f)*(1.-smooth(268,277,f))
                    direction=direction.lerp(chest@Vector((-.60,.045,.79)),press)
                    normal=normal.lerp(chest@Vector((.18,-1.,.1)),press)
            # External pole keeps the elbow out of the rib cage. Lift away
            # from the steel until the forearm is bearing the body.
            t=smooth(99,152,f)
            pole=Vector((.04,sign,.2)).lerp(Vector((sign*.91,.42,-.41)),t)
            if not right:
                pole.z+=.67*smooth(183,192,f)*(1.-smooth(193,204,f))
                pole+=Vector((-.43,-1.18,-1.18))*smooth(202,217,f)*(1.-smooth(265,301,f))
            else:
                # The edge of the slab forces her elbow around the steel lip.
                weight=smooth(49,80,f)*(1.-smooth(105,133,f))
                pole.y+=.79*weight
                pole.z+=.81*weight
            elbow,wrist=limb(joint,target,pole,l1,l2)
            oldaxis=rest[lower]-rest[upper]
            arm_ref=chest@SOUTH
            r1=triad(elbow-joint,arm_ref)@triad(oldaxis,SOUTH).transposed()
            # A separate hand frame allows the palm to rest against steel.
            d=direction.normalized()
            # As the handle is released the fingers uncurl along the
            # forearm before lifting. Clamp extension through the change
            # of contact and prevent the palm flipping at the joint.
            forward=(wrist-elbow).normalized()
            angle=forward.angle(d)
            if right:
                limit=key(f,(1,59),(46,64),(73,93),(103,91),(181,91),
                          (192,81),(200,36),(206,24),(222,35),(299,46),(319,71))
            else:
                limit=key(f,(1,66),(117,68),(172,73),(184,61),
                          (199,27),(203,29),(211,54),(226,53),(259,53),(279,47),(297,29))
            if angle>radians(limit):
                swing=d-forward*d.dot(forward)
                d=forward*cos(radians(limit))+swing.normalized()*sin(radians(limit))
            outside=normal.normalized()
            radial=outside.cross(d)*(-sign)
            b1=triad(rest[hand]-rest[lower],Vector((0,-1,.13)))
            r3=triad(d,radial)@b1.transposed()
            r2=triad(wrist-elbow,radial)@b1.transposed()
            bone(upper,joint,r1)
            bone(lower,elbow,r2)
            bone(hand,wrist,r3)

        pose={}
        for b in arm.data.bones:
            name=b.name
            if name not in loc:
                continue
            # Work with bone origins only. The legacy import has helper
            # lengths unrelated to the distance to the next skin joint.
            target=(rot[name]@b.matrix_local.to_3x3()).to_4x4()
            target.translation=loc[name]/s
            local=b.matrix_local.inverted()
            if b.parent:
                local=local@b.parent.matrix_local@pose[b.parent.name].inverted()
            basis_matrix=local@target
            pose[name]=target
            pb=arm.pose.bones[name]
            pb.rotation_mode='QUATERNION'
            q=basis_matrix.to_quaternion()
            if name in old_q and old_q[name].dot(q)<0:
                q.negate()
            old_q[name]=q.copy()
            pb.rotation_quaternion=q
            pb.location=basis_matrix.translation
            pb.keyframe_insert("rotation_quaternion",frame=f)
            pb.keyframe_insert("location",frame=f)
        trace.append(loc)
    bpy.context.view_layer.update()
    bp, mats=T.sample_bones(arm,n)
    a["bp"],a["mats"]=bp,mats
    error=max((trace[f][b]-bp[b][f]).length for b in ("Head","LeftHand","RightHand") for f in range(n))
    if error>.003:
        raise ValueError("Landmark drift %.5f m"%error)
    if os.getenv("PLATE_STATS"):
        import json
        with open(os.environ["PLATE_STATS"],"w") as out:
            json.dump([{b:list(v) for b,v in sample.items()} for sample in trace],out)
    return trace

