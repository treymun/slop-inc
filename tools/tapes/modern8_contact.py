"""Two-link contact in metres, after the source animation has been sampled.
The guide describes the preferred side of the bend, not a second IK target.
Shoulder remains attached to the animated clavicle throughout.
"""
from modern8_practical import *


def ease_stride(a,scene,windows):
    """Join unmatched gait phases at rotation level, keeping the travelled
    distance, IK targets and the performer's original timing on either side.
    Windows include the untouched poses just before and after each join."""
    bones=[p for p in a["arm"].pose.bones if p.rotation_mode=="QUATERNION"]
    hips=a["arm"].pose.bones["Hips"]
    root=a["root"]
    for start,end in windows:
        samples=[]
        for f in range(start,end+1):
            scene.frame_set(f)
            samples.append(([p.rotation_quaternion.copy() for p in bones],
                (a["arm"].matrix_world@hips.head).z,root.delta_location.z))
        for f,z in ((start,samples[0][2]),(end,samples[-1][2])):
            root.delta_location.z=z
            root.keyframe_insert("delta_location",index=2,frame=f)
        for f in range(start+1,end):
            t=(f-start)/(end-start)
            w=min(1.,sin(pi*t)**2*1.24)
            angles,h,z=samples[f-start]
            for bone,q,lo,hi in zip(bones,angles,samples[0][0],samples[-1][0]):
                if abs(q.dot(lo))>.999999 and abs(q.dot(hi))>.999999:continue
                bone.rotation_quaternion=q.slerp(lo.slerp(hi,t),w)
                bone.keyframe_insert("rotation_quaternion",frame=f)
            goal=samples[0][1]*(1.-t)+samples[-1][1]*t
            root.delta_location.z=z+w*(goal-h)
            root.keyframe_insert("delta_location",index=2,frame=f)


def plant(a,side,keys,guides,start=1):
    controls=[]
    for bone in ("Arm","ForeArm","Hand"):
        ctrl=empty("8 "+side+" "+bone)
        ctrl.rotation_mode="QUATERNION"
        p=a["arm"].pose.bones[side+bone]
        c=p.constraints.new("COPY_ROTATION")
        c.target=ctrl
        c.owner_space=c.target_space="WORLD"
        controls.append(ctrl)
    bones=[side+"Arm",side+"ForeArm",side+"Hand"]
    for j,(shoulder,source_elbow,source_wrist) in enumerate(zip(*(a["bp"][b]for b in bones))):
        f=j+1
        length=(source_elbow-shoulder).length
        reach=(source_wrist-source_elbow).length
        mix=H.keyed([(t,w) for t,_,w in keys],f) if f>=start else 0.
        wrist=source_wrist.lerp(V(H.keyed([(t,p) for t,p,_ in keys],f)),mix)
        shaft=wrist-shoulder
        axis=shaft.normalized()
        dist=min(length+reach-.001,max(shaft.length,abs(length-reach)+.001))
        wrist=shoulder+axis*dist
        centre=(length*length-reach*reach+dist*dist)/(2.*dist)
        toward=source_elbow.lerp(V(H.keyed(guides,f)),mix)-shoulder
        normal=(toward-axis*toward.dot(axis)).normalized()
        elbow=shoulder+axis*centre+normal*sqrt(max(0.,length**2-centre**2))
        upper=(source_elbow-shoulder).rotation_difference(elbow-shoulder)
        fore=upper@(source_wrist-source_elbow)
        lower=fore.rotation_difference(wrist-elbow)@upper
        for bone,ctrl,change,pos in zip(bones,controls,(upper,lower,lower),(shoulder,elbow,wrist)):
            base=a["mats"][bone][j]
            mat=change.to_matrix().to_4x4()@base
            mat.translation=pos
            q=mat.to_quaternion()
            if ctrl.rotation_quaternion.dot(q)<0.:q.negate()
            ctrl.rotation_quaternion=q
            ctrl.keyframe_insert("rotation_quaternion",frame=f)
            a["bp"][bone][j]=pos.copy()
            a["mats"][bone][j]=mat

