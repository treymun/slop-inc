"""Tape returned from Vienna. Only the room and its occupants change."""
import bpy, math
from mathutils import Vector, Euler, Matrix
import morgue8
import mortuary8 as M
from performance8 import TOTAL, key, smooth


def prepare(tid,spec):
    morgue8.prepare(tid,spec)
    spec['scan8']=dict(medium='vhs',note='Austrian line test, second pass. The operator repeats every step but the hook starts empty.',
                      counter=2005,pickup=1.25,wear=1.34,strain_at=46/30,unravel_at=301/30,grab_at=315/30,loss_at=325/30)
    spec['acting'].update(blink=[103,163,223,275],lids=[[1,1],[14,1],[19,.74],[22,.97],[28,.76],[49,.72],[58,.3],[63,.15],[81,0]],
                          gaze=[[1,-.2,.03],[77,-.4,.06],[112,.19,-.21],[152,-.03,.24],[164,-.14,.02],
                                [204,.1,-.32],[236,-.03,.13],[252,.16,.03],[271,-.11,-.04],[299,.07,-.05],[330,.1,-.08]])
    spec["sound8"]=[i for i in spec["sound8"] if i[0] not in [24,241]]
    spec["sound8"].extend([[15,"first reply off camera"],[23,"second reply before source"],[79,"handle lifts"],
                           [95,"rubber tears away from metal"],[127,"refrigeration breath"],[184,"hinge grinds"],[196,"door hits seal"]])
    spec["sound8"].sort()


def direct(tid,spec,scene,actors,n):
    morgue8.direct(tid,spec,scene,actors,n)
    patient=actors["patient"]
    duty_card()
    hanging_key(patient)
    ice_box()
    cover=bpy.data.objects["Seamed shroud"].data.shape_keys
    cover.animation_data_clear()
    cover.key_blocks["Intake"].value=0.


def duty_card():
    badge=bpy.data.objects["ID • ward order"]
    for o in badge.children:
        if o.type=="FONT" and o.data.body=="417":
            o.data.body="2055"
            o.data.size=.034
        elif o.type=="FONT" and o.data.body=="M. WEISS":
            o.data.body="14  MÄRZ"
            o.data.size=.014
    contact=M.noise_mat("Long wear",(.219,.143,.081),(.59,.384,.153),37,.59,.51,(1,1,3),.00025)
    # Arc of bright scratches where the old ferrule used to hit the turning plate.
    x,y,z=-1.030,-1.569,1.525
    M.box("Ghost of a key",(.048,.0003,.137),(x,y-.0001,z-.106),contact,.00012,rot=(0,2,0))
    from random import Random
    rng=Random(717)
    for _ in range(48):
        radius=rng.uniform(.122,.191)
        base=rng.uniform(-.19,.06)
        width=rng.uniform(.021,.159)
        arc=[(x+radius*math.sin(base+i*width*.2),y-.00041,z-radius*math.cos(base+i*width*.2)) for i in range(6)]
        arc=[(u,v,w) for u,v,w in arc if x-.039<u<x+.039 and 1.291<w<1.491]
        if len(arc)>=2:
            M.hose("Strike",M.brass if rng.random()<.5 else M.deep,rng.uniform(.00010,.00042),arc,False)
    M.box("Paint",(.057,.0005,.039),(x,y-.00051,z-.071),M.powder,.00015,rot=(0,2,0))
    M.text("04",(x,y-.00079,z-.071),.037,M.cream,rot=(90,2,0),font='Barlow-Bold')


def hanging_key(a):
    # Brass ring on the patient bracelet. The short cloth loop runs over
    # the rolled return. Its anchor slides around the cuff as gravity pulls.
    group=bpy.data.objects["Morgue B • key 417"]
    group.animation_data_clear()
    loose=bpy.data.objects["Loose key"]
    loose.animation_data_clear()
    loop=M.anchor("Ward lanyard")
    clasp=M.anchor("Safety clasp")
    M.parent(clasp,[M.ring("Eyelet",(0.,0.,0.),.007,.0021,M.chrome,"YZ"),
                    M.ring("Loose tack",(0.,0.,0.),.009,.0018,M.brass)])
    M.parent(loop,[M.rod("Silk",(i*.003,0,0),(i*.003,0,1),.002,M.powder,10) for i in (-1,1)]+[
                   M.rod("Thread",(0.,-.001,0.),(0.,-.001,1),.00115,M.cream,8)])
    loc=[]
    velocity=Vector((0.,0.,0.))
    for f in range(1,TOTAL+1):
        hand=Vector(a["bp"]["RightHand"][f-1])
        upper=Vector(a["bp"]["RightForeArm"][f-1])
        axis=(upper-hand).normalized()
        toward=Vector((-.08,-1.,.18)).lerp(Vector((-1.,-.67,.11)),smooth(59,101,f))
        toward=toward.lerp(Vector((-.96,-.24,-.83)),smooth(186,212,f))
        normal=(toward-axis*toward.dot(axis)).normalized()
        eye=hand+axis*.046+normal*.029
        # The tag has to clear both the edge guard and the heel of the palm.
        # Slide to the outside before the palm plants against the lip.
        end=eye+Vector((-.048,-.11,-.056)).lerp(Vector((-.12,-.073,-.048)),smooth(47,77,f))
        # Once there is no longer a rail supporting the lanyard, integrate
        # a fixed-length pendulum, with a stop against the side of the hand.
        if f>=184:
            point=loc[-1].copy()
            before=point.copy()
            velocity*=.965
            velocity.z-=9.81/900.
            point+=velocity
            rel=(point-eye).normalized()
            bound=key(f,(183,-.808),(192,-.62),(198,-.39),(206,-.329),(218,-.474),(225,-.482),(241,-.31),(272,-.261),(312,-.03))
            if rel.x>bound:
                rel.x=bound
                scale=math.sqrt((1.-bound*bound)/(rel.y*rel.y+rel.z*rel.z+1e-8))
                rel.y*=scale
                rel.z*=scale
            point=eye+rel*.143
            end=end.lerp(point,smooth(183,193,f))
            velocity=end-before
        loc.append(end)
        clasp.location=eye
        loop.location=eye
        loop.rotation_mode="QUATERNION"
        loop.rotation_quaternion=(end-eye).to_track_quat("Z","Y")
        loop.scale.z=(end-eye).length
        for o,k in ((clasp,"location"),(loop,"location"),(loop,"rotation_quaternion"),(loop,"scale")):
            o.keyframe_insert(k,frame=f)
    # Integrate a damped, driven compound pendulum in two axes. First two
    # strikes match the counter impulses. Outside the tray it swings free.
    angle=Vector((0,0))
    vel=Vector((0,0))
    for i,p in enumerate(loc):
        f=i+1
        accel=(loc[min(TOTAL-1,i+1)]-2*p+loc[max(0,i-1)])*900.
        for j in range(4):
            drive=Vector((-accel.y,accel.x))/.156
            vel+=(-angle*63.-vel*3.35+drive)/120.
            angle+=vel/120.
            limit=.04+.62*smooth(185,204,f)
            if angle.x>limit:
                angle.x=limit
                vel.x=-.25*abs(vel.x)
            angle.x=max(angle.x,-.64)
            angle.y=max(-.54,min(.52,angle.y))
        group.location=p
        group.rotation_euler=(angle.x-.037,angle.y+.038,.109+.046*math.sin(f*.27)-.62*smooth(186,272,f))
        group.keyframe_insert("location",frame=f)
        group.keyframe_insert("rotation_euler",frame=f)
        impulse=key(f,(1,-.09),(28,-.08),(34,-.42),(39,.17),(43,-.32),(47,.14),(50,-.14),
                     (54,.07),(59,-.024),(78,0))
        loose.rotation_euler=(impulse+.31*angle.x,.26+.15*math.sin(.251*f)*smooth(49,68,f)+.23*angle.y,
                              -.2+.086*math.sin(.173*f))
        loose.keyframe_insert("rotation_euler",frame=f)


def ice_box():
    # Recessed ice chamber. Replace the shallow scenic flat behind B04
    # by a real opening with independent lining, floor, drain and side walls.
    tb=bpy.data.objects
    tb["Cold bank"].hide_render=True
    tb["Cold bank"].hide_viewport=True
    gasket=min((o for o in tb if o.name.startswith("Gasket")),key=lambda o:(o.location-Vector((-.823,2.792,1.213))).length)
    gasket.hide_render=True
    M.box("Bank backing",(2.67,.06,2.28),(.025,3.313,1.25),M.deep,.02)
    x,y,z=-.823,2.971,1.213
    M.box("Cold backing",(.767,.04,.618),(x,3.225,z),M.black)
    for sign in (-1,1):
        M.box("Seal",(.043,.56,.696),(x+.394*sign,y+.052,z),M.gasket)
        M.box("Mullion",(.021,.469,.613),(x+.374*sign,y,z),M.brushed)
        M.box("Insulation",(.761,.58,.033),(x,y+.042,z+.327*sign),M.gasket)
        M.box("Return",(.753,.48,.023),(x,y,z+.301*sign),M.brushed)
        M.rod("Skid",(x+.327*sign,2.681,z-.20),(x+.327*sign,3.212,z-.20),.024,M.brushed)
    M.box("Cold tray",(.688,.51,.04),(x,2.947,z-.213),M.brushed,.009)
    M.box("Folded sheet",(.58,.447,.08),(x,2.976,z-.167),M.shade,.036)
    for i in range(3):
        M.hose("Cold seam", M.paper,.007,[(x-.259,2.795,1.036+i*.012),(x-.043,2.747,1.039+i*.017),
                          (x+.251,2.805,1.033+i*.019)])
    door=tb["Door B-04"]
    fill=M.source("Compartment",(x-.276,2.706,1.371),(x,2.955,1.294),1.,(.32,.78,1.),.15,.027)
    # Delayed kick against the rubber and a heavy closing overshoot.
    for f in range(1,TOTAL+1):
        door.rotation_euler.z=math.radians(key(f,(1,0),(77,0),(84,3),(88,1.5),(100,42),(111,74),
                     (123,83),(141,81),(162,79),(172,77),(184,47),(196,0),(199,4.2),(202,0),(210,0)))
        door.keyframe_insert("rotation_euler",frame=f)
        fill.data.energy=key(f,(1,0),(90,0),(106,.38),(121,.49),(161,.62),(173,.14),(190,0))
        fill.data.keyframe_insert("energy",frame=f)



def postcast(tid,spec,scene,actors,n):
    # A witness inside B-04. Duplicate the actual costumed performance at
    # 10 seconds. She sees her own gesture before the operator records it.
    scene.frame_set(301)
    dg=bpy.context.evaluated_depsgraph_get()
    kept={"Portrait","Eyes","Lashes","Hair","Brow","Loose strands","Teeth","Ward blouse",
          "Collar","Narrow piping","V • binding","V • facing","V • underside","Placket"}
    group=M.anchor("The other side of the return line")
    eye=Vector((.015,-.873,1.568))
    for part in actors["patient"]["arm"].children:
        if part.name not in kept:
            continue
        obj=part.evaluated_get(dg)
        copied=bpy.data.meshes.new_from_object(obj,depsgraph=dg)
        copied.transform(Matrix.Translation(-eye)@obj.matrix_world)
        insert=bpy.data.objects.new("Cold copy • "+part.name,copied)
        scene.collection.objects.link(insert)
        insert.parent=group
    for f in range(1,n+1):
        emerge=key(f,(1,0),(93,0),(110,.14),(146,.91),(154,1),(163,.88),(178,0),(190,0))
        tilt=key(f,(1,0),(103,0),(115,.12),(134,.78),(139,.83),(155,1),(181,.05),(195,0))
        group.location=(-.918+.035*emerge,3.062-.253*emerge,1.197+.088*emerge)
        group.rotation_euler=(.03-.053*tilt,.087-.269*tilt,.48-.414*tilt)
        group.keyframe_insert("location",frame=f)
        group.keyframe_insert("rotation_euler",frame=f)

