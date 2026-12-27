"""The sixth minute, camera original. Berlin / May 1997."""
import os, math
import bpy
from mathutils import Vector, Matrix, Quaternion
import tape_scene as T
import mortuary8 as room
from performance8 import TOTAL, animate, key, path, clamp, smooth


def prepare(tid,spec):
    if "Spine" not in T.BONES_TRACKED:
        T.BONES_TRACKED += ("Spine","RightFoot","LeftFoot")
    T.S.SETS["wing_b"]=room.stage
    spec.update(set="wing_b",frames=TOTAL,pos=[0,0,0],yaw=0,extras=[],sway=0.,
                clips=[dict(clip="Stumble_Walk", **{"from":0,"to":2},speed=.001)],
                skin={}, scan8={"medium":"vhs","note":"Ward B inventory. A key fouls the camera housing."},
                light_scale=1.,ambient_scale=1.)
    spec["vhs"].update(grab=316,violence=.49,end_glitch=True)
    spec["acting"]=dict(identity=0,outfit="ward",tight_collar=True,cut="ponytail01",expression="dread",
        beats=[[1,.0],[59,0],[80,.45],[99,.54],[142,.22],[184,.55],[216,.69],[258,.31],[281,.1],[296,.58],[311,.71],[324,.94]],
        gaze=[[1,-.3,.02],[76,-.3,-.32],[111,-.12,-.44],[159,-.06,-.38],[208,.2,-.21],
              [238,.3,-.28],[242,.61,.06],[281,.58,.05],[286,-.13,-.11],[292,-.17,-.18],[301,.03,-.15],[330,.01,-.13]],
        lids=[[1,1.],[45,1.],[49,.83],[51,.92],[61,.56],[70,.13],[74,.02],[80,.0]],
        blink=[94,147,205,241],
        gripR=[[1,.07],[45,.07],[50,.12],[53,.09],[66,.44],[101,.29],[111,.2],[124,.37],[178,.39],[202,.13],
               [233,.17],[253,.33],[289,.13],[305,.01],[312,.04],[319,.84],[330,.92]],
        gripL=[[1,.18],[72,.18],[109,.47],[137,.26],[168,.16],[196,.2],[227,.42],[261,.69],[300,.18]])
    spec["sound8"]=[[8,"distant refrigerator, warped belt"],[24,"glass card slides"],[39,"first knock of key"],
        [47,"second knock of key"],[58,"thumbnail against steel"],[71,"first inward breath"],[92,"fabric pulls across metal"],
        [105,"heel catches"],[118,"steel cabinet resonates"],[144,"right heel slides off"],[167,"left heel"],
        [186,"bed bearing creak"],[201,"shoe touches tile"],[206,"other shoe catches"],
        [228,"name plate taps"],[241,"two answering knocks in the hall"],[273,"rubber heel, close"],
        [289,"second step"],[296,"inhalation"],[308,"recorder cable scrapes coat"],[316,"casing strike"],[326,"stop"]]


def direct(tid,spec,scene,actors,n):
    a=actors["patient"]
    trace=animate(a,n)
    room.badge(a)

    operate(scene.camera,trace,scene,n)
    scene.view_settings.exposure=.50
    scene.view_settings.look="AgX - Medium High Contrast"
    # The tape's damage follows the actual movement, not the import clip.
    a["spec"]["fx"]={"events":[39,47,105,144,197,243,296,316]}


def operate(c,trace,scene,n):
    """Held against a shoulder until the key strikes. A slow servo attempt
    to see the face, lost framing when the feet hit, and a last try at
    reading the badge. Keep the contact in camera and let the glance arrive late."""
    c.animation_data_clear()
    d=c.data
    d.animation_data_clear()
    c.rotation_mode="QUATERNION"
    d.sensor_width=36.
    d.clip_start=.013
    dof=d.dof
    dof.use_dof=True
    dof.aperture_blades=6
    dof.aperture_fstop=3.45
    dof.aperture_rotation=.12
    prev=None
    rng=__import__('random').Random(196)
    settle=Vector()
    omega=Vector()
    for f in range(1,n+1):
        sec=f/30.
        pos=path(f,
            (1,(-1.225,-2.39,1.505)),(19,(-1.19,-2.309,1.46)),
            (29,(-1.14,-2.241,1.422)),(47,(-.521,-2.08,1.526)),
            (61,(-.444,-2.018,1.52)),(82,(-.413,-1.887,1.569)),
            (102,(-.484,-1.97,1.493)),(116,(-.57,-2.082,1.391)),
            (128,(-.513,-2.106,1.444)),(152,(-.391,-2.116,1.447)),
            (177,(-.316,-2.065,1.447)),(200,(-.229,-1.948,1.484)),
            (216,(-.14,-2.078,1.523)),(244,(-.051,-1.938,1.553)),
            (257,(-.087,-1.92,1.482)),(268,(-.153,-1.895,1.515)),
            (289,(-.152,-1.75,1.558)),(304,(-.119,-1.639,1.55)),
            (313,(-.115,-1.524,1.53)),(316,(-.09,-1.499,1.493)),
            (322,(.024,-1.672,1.322)),(330,(.12,-1.82,1.016)))
        target=path(f,
            (1,(-1.019,-1.62,1.372)),(18,(-1.026,-1.613,1.409)),
            (25,(-1.028,-1.615,1.422)),(35,(-.59,-.578,1.254)),
            (46,(.173,.61,.923)),(56,(-.106,.496,.925)),
            (68,(-.381,.44,.91)),(78,(-.507,.49,.929)),
            (93,(-.467,.418,1.063)),(107,(-.13,.327,1.113)),
            (115,(.049,.331,.883)),(128,(-.077,.31,1.197)),
            (139,(-.134,.281,1.318)),(161,(-.062,.259,1.249)),
            (178,(-.117,.11,1.167)),(194,(-.122,-.142,1.063)),
            (205,(-.069,-.258,.965)),(214,(-.127,-.347,1.263)),
            (230,(.031,-.425,1.365)),(248,(.012,-.545,1.321)),
            (260,(.032,-.625,1.295)),(269,(-.026,-.719,1.4)),
            (281,(-.059,-.729,1.493)),(291,(.024,-.803,1.502)),
            (303,(.018,-.833,1.552)),(314,(-.021,-.944,1.508)),
            (317,(-.154,-1.225,1.428)),(320,(-.384,-1.141,1.21)),
            (326,(1.009,-.819,.492)),(330,(.706,-.822,.22)))
        zoom=key(f,(1,57),(25,57),(33,48),(48,27),(58,28),(75,46),(83,48),
                       (95,39),(111,26),(137,31),(181,32),(206,25),(221,32),
                       (237,58),(250,59),(259,41),(270,32),(301,36),(330,36))
        # Focus is hand pulled past the plastic guard and behind the moving
        # shoulders once. A small lens breath displaces the plate.
        depth=key(f,(1,.94),(8,.831),(16,.72),(32,.64),(38,.95),(45,3.6),
                    (55,2.63),(84,2.34),(106,2.36),(134,2.48),(172,2.23),
                    (201,1.67),(218,2.25),(230,1.49),(242,1.365),(256,1.37),
                    (273,1.134),(286,.966),(302,.745),(319,.66),(330,.627))
        jolt=key(f,(1,.23),(23,.28),(33,.76),(39,1.04),(47,1.13),(56,.31),
                   (92,.31),(105,.91),(112,1.45),(128,.43),(185,.48),
                   (208,1.21),(222,.46),(247,.51),(260,.71),(288,.42),(312,.47),(318,2.3),(330,3.))
        roll=key(f,(1,-3.2),(23,-1.5),(44,3.46),(69,-1.54),(95,-1.8),(113,-6.9),
                   (135,1.3),(167,.41),(197,-1.4),(212,3.41),(236,-1.8),
                   (258,-.85),(282,-2.25),(313,.61),(318,9),(323,43),(330,73))
        # Operator foot impulses and damping. A small amount of high frequency
        # change keeps the shoulder rig distinct from the tape transport.
        omega=.67*omega+.002*Vector([rng.uniform(-1,1) for _ in range(3)])-.26*settle
        settle+=omega
        drift=Vector((.008*math.sin(3.*sec)+.002*math.sin(19.*sec),
                      .006*math.cos(4.09*sec),.004*math.cos(1.8*sec)+.002*math.sin(17.3*sec)))
        pos+=drift*.72+settle*jolt
        target+=jolt*settle*2.6+Vector((.008*math.cos(4.7*sec),0,.008*math.sin(3.58*sec)))
        rot=(target-pos).to_track_quat("-Z","Y") @ Quaternion((0,0,1),math.radians(roll+jolt*math.sin(sec*9.12)*.49))
        if prev is not None and rot.dot(prev)<0:
            rot.negate()
        prev=rot.copy()
        c.location=pos
        c.rotation_quaternion=rot
        d.lens=zoom
        dof.focus_distance=depth
        dof.aperture_fstop=key(f,(1,3.8),(39,3.8),(52,5.8),(233,5.2),(259,4.3),(283,5.6),(317,4.0))
        c.keyframe_insert("location",frame=f)
        c.keyframe_insert("rotation_quaternion",frame=f)
        d.keyframe_insert("lens",frame=f)
        dof.keyframe_insert("focus_distance",frame=f)
        dof.keyframe_insert("aperture_fstop",frame=f)

