"""Two-link contact in metres, after the source animation has been sampled.
The guide describes the preferred side of the bend, not a second IK target.
Shoulder remains attached to the animated clavicle throughout.
"""
from modern8_practical import *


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

