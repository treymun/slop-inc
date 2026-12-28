"""Listening post. A slow arc of light can feel as loud as the strike."""
from period8_tools import *
from period8_traverse import trench,slit,conduit,dust,S
from period8_station import hurricane
from period8_weather import smoke
import period8_tunic as kit


def prepare(s):
    # The public negative had repeated this movement with a hard reset.
    # One continuous head turn. The panic builds entirely within that arc.
    s["clips"][0].update(speed=.494,loops=1)
    s["film"].update(mode="night",violence=.11)
    s.update(light_scale=.687,ambient_scale=.374,yaw=-9,collar_bone="Spine")
    s["set_opts"].update(seed=123,half=1.183,depth=1.769,no_clutter=True,length=7.8,
        moon=.427,flare_at=992,flare_e=0.,lantern=None,shells=0,firestep=False,
        mist=dict(h=2.89,d=.051,c=(.594,.663,.841)))
    actor(s,3,"pain",[(1,.104),(13,.224),(18,.423),(31,.183),(47,.661),
           (55,.819),(63,.986),(78,.614),(89,.179),(101,.261),(113,.387),
           (123,.852),(129,.982),(144,.563),(159,.882),(176,.456)],
        [(1,.781,-.374),(11,-.227,.621),(22,-.763,.592),(38,.17,.797),
          (51,.756,.487),(62,.237,-.162),(79,.396,.718),(93,-.353,.34),
          (108,-.421,.771),(122,-.661,.096),(135,.171,-.149),(167,.076,-.447)],
        [13,16,37,49,77,82,98,122,133,148,152,163],hat=False,cut="short01",
        lids=[(1,.17),(18,.08),(28,.389),(36,.618),(48,.439),(56,.887),(69,.942),
              (81,.49),(93,.19),(103,.043),(118,.613),(125,.98),(144,.919),(159,.37),(180,.977)],
        gripR=[(1,.431),(23,.236),(38,.076),(52,.194),(58,.317),(71,.096),
               (100,.104),(118,.372),(131,.289),(144,.121),(177,.25)],
        gripL=[(1,.459),(31,.105),(48,.036),(57,.261),(78,.039),(94,.03),
               (104,.183),(119,.067),(127,.329),(146,.114),(174,.209)])
    bend(s,pose("Head","x",(1,7),(18,-6),(34,-10),(48,-3),(60,14),(76,8),
           (97,-19),(115,-39),(121,-36),(132,-24),(139,-28),(151,-13),(167,-19),(180,-4)),
        pose("Head","y",(1,-4),(16,-21),(43,-12),(58,11),(81,14),(94,4),
           (105,13),(117,18),(129,9),(144,-2),(158,14),(180,11)),
        pose("neck","x",(1,4),(39,-4),(65,8),(102,-2),(114,6),(143,4),(179,11)),
        pose("Spine","x",(1,7),(28,-4),(45,-3),(58,5),(73,3),(83,1),(98,-8),(112,-3),
           (127,4),(154,2),(180,5)))
    ear=lambda d,t=-.032,h=-.081:dict(mouth=True,off=[d*1.097,min(.091,t+.071),h+.127])
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.994,-1.631,-.631),pole_angle=-48,keys=[
         [1,[.01,.436,1.059],.976],[16,ear(.144,.081,-.111),.994],
         [29,ear(.127,-.014,-.063),1.],[39,ear(.111),1.],[61,ear(.112,-.029,-.069),1.],
         [82,ear(.117,-.037,-.071),1.],[104,ear(.151,-.041,-.086),1.],
         [118,ear(.119,-.052,-.083),1.],[138,ear(.113),1.],[169,ear(.122,-.045,-.081),1.],
         [180,ear(.12,-.037,-.077),1.]]),
         dict(bone="LeftForeArm",pole=(2.351,-1.394,-.61),pole_angle=-136,keys=[
         [1,[.439,.514,.984],.993],[17,[.394,.542,1.083],.992],
         [35,ear(-.197,.009,-.089),1.],[44,ear(-.127,-.021,-.078),1.],
         [53,ear(-.111),1.],[72,ear(-.117,-.029,-.078),1.],[82,ear(-.129,-.027,-.086),1.],
         [101,ear(-.231,.051,-.061),1.],[113,ear(-.177,-.021,-.081),1.],
         [122,ear(-.116),1.],[134,ear(-.114,-.051,-.086),1.],
         [151,ear(-.129,-.043,-.069),1.],[178,ear(-.117,-.029,-.079),1.]])]
    directions(s,"The operator at a listening bay lets the light pass over him twice. The bareheaded watchman cannot bear it even with his eyes shut.",
        [(1,"night air, one telephone line humming"),
         (15,"first small cry, jacket shifts"),(28,"the light catches the wire"),
         (40,"thin shell whistle passing high"),(49,"breath held, palms seal the ears"),
         (57,"nearby strike, lamp rattles, sand trickles"),(74,"sound muffled under pressure"),
         (99,"a small whimper"),(107,"sleeve shifts as he dares to look up"),
         (119,"a second whistle, very near"),(125,"lower thump, operator backs into revetment"),
         (137,"the lamp swings back into its hook"),(158,"one dry breath, dull ringing left behind")],
        dye="night",wear=.879,grab=125,edge_flare=.39)


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,False,watch=True,webbing=False,brace=True,collar=.601)
    pts=T.mouth_points(a["bp"])
    for side,d in (("Left",-1.),("Right",1.)):
        path=[]
        for f,(mouth,fw,up) in enumerate(pts,1):
            u=value([(1,.0),(12 if d>0 else 23,.17),(26 if d>0 else 39,1.)],f)
            right=fw.cross(up)
            fingers=up*.201-fw-right*d*.107
            thumb=-fw*.137-up-.104*d*right
            withdraw=value([(1,.011),(13,.431),(26,.067),(53,.092),(71,.031),
                (97,.663 if d<0 else .143),(121,.143),(146,.09),(174,.036)],f)
            path.append((f,u,tuple(fingers.lerp(fw,-withdraw*.12)),tuple(thumb.lerp(up,withdraw*.4))))
        palm(a,side,path)
    h,end,depth=trench(s,n,123)
    slit(-.961,2.581,1.933,26)
    slit(.616,4.371,1.827,-13)
    conduit(h,-1.167,5.617,-1,1.193)
    wire=layered("Listening wire",(.009,.006,.004),(.107,.083,.051),8,.015,.48,.541)
    hook=(-.637,.716,1.912)
    hurricane(hook,n,8.715,1.32,57,.981)
    rod("Nail",(-1.083,.716,1.921),(-.61,.715,1.923),.019,wire)
    rod("End",(-.608,.715,1.901),(-.608,.715,1.954),.015,wire)
    rod("Stay",(-1.082,.721,1.704),(-.774,.715,1.919),.01,wire)
    for j in range(6):
        a0=V((-1.177,-.773+.154*j,2.403))
        b=V((1.177,-.531+.213*j,2.140))
        rope("Overhead line",[a0.lerp(b,t)+V((.0,.019*sin(7*t),-(.231+.01*j)*sin(t*pi)))
             for t in (i/17 for i in range(18))],wire,.0042+.00097*j)
    for j,at in enumerate((-68,-11,63,106)):
        smoke("Barrage",(.493,.531,.617),(-.259,3.795,1.684),
               (2.428,1.679,1.899),1.986,(.914,.0,.891),at,132,j*.83)
    dust(57,(-.361,.801,1.927),(.179,.041,-1.139),37,142,.289,23,7)
    dust(125,(.72,.099,1.833),(-.183,.111,-1.627),52,98,.39,29,9)
    beam=L.light("Arc light","SPOT",(1.87,-2.547,4.476),(.779,.867,1.),2531,
                 size=.091,spot=13.561,shadow=True)
    beam.data.spot_blend=.547
    for f in range(1,n+1,2):
        aim=value([(1,(-1.887,.593,1.491)),(25,(-.636,.729,1.499)),
             (43,(.119,.673,1.583)),(51,(.396,.661,1.538)),(74,(1.713,.479,1.517)),
             (96,(1.552,.563,1.34)),(113,(.173,.424,1.427)),(126,(-.244,.389,1.369)),
             (141,(-.493,.461,1.41)),(180,(-2.673,.831,1.573))],f)
        beam.rotation_euler=(V(aim)-beam.location).to_track_quat("-Z","Y").to_euler()
        beam.keyframe_insert("rotation_euler",frame=f)
    key_power(beam,[(1,781),(32,2219),(52,2411),(70,882),(96,1061),
                    (111,1711),(124,2153),(142,963),(180,436)])
    panel((-.692,.209,1.693),(.141,.719,1.546),8.731,.274,(1.,.553,.293))
    panel((.834,.041,1.888),(.0,.684,1.581),8.731,1.436,(.714,.843,1.))
    panel((.25,2.339,2.171),(.0,.68,1.239),39,.782,(.639,.751,1.))
    scene.view_settings.exposure=-.367
    def listen(f):
        eye=value([(1,(-.571,-.624,1.52)),(43,(.167,-.417,1.376)),
             (81,(.468,-.151,1.411)),(107,(.323,-.326,1.391)),
             (119,(.016,-.327,1.332)),(133,(.073,-.468,1.632)),(180,(-.496,-.706,1.571))],f)
        aim=value([(1,(-.261,.661,1.527)),(26,(.061,.649,1.461)),
             (52,(.149,.681,1.468)),(89,(.163,.699,1.489)),(114,(.019,.564,1.389)),
             (127,(.021,.407,1.277)),(148,(.047,.447,1.364)),(180,(-.079,.489,1.212))],f)
        impact=damp(f,57,17,9)-1.75*damp(f,125,22,12)
        at=focus(hook,a["bp"]["Head"][f-1],value([(1,.015),(15,.92),(23,.984)],f))
        return eye,aim,43,1.61+2.081*impact,at
    operate(scene,n,listen,4.47,.691)


ROLL={"sy_hypersens":(prepare,direct)}

