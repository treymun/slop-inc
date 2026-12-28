"""LAST PORT
Three positions from one keeper's gallery. The steamer reaches the island
with enough pressure for the whistle; the deck lights disappear before
anyone on shore can return a signal. The hand bell gets the last word.
"""
from period8_tools import *
import period8_channel as channel
from period8_bridgecoat import pea
from period8_weather import smoke
from period8_enamel import enamel
import random


def prepare(s):
    o=s["set_opts"]
    for old in ("ev_caps","ev_coat"):
        s.pop(old,None)
    s["props"]={}
    o.pop("steamer")
    o.update(radius=2.164,lens_e=.372,core_e=5.711,lamp_e=31.,
             beam_e=4741.,beam_phase=-1.1,beam_z=1.597,beam_tilt=10.,
             beam_deg=18.,beam_out=.719,period=7.,vol_tile=4,
             fog=.0139,sea_e=.483,table=(-1.353,1.152),lights=[])
    s.update(ambient_scale=.716,light_scale=.851,yaw=149,pos=[.587,1.267,.0])
    actor(s,5,"pain",[(1,.119),(13,.14),(19,.567),(27,.181),(44,.42),(48,.753),
           (56,.146),(72,.869),(86,.17),(98,.44),(106,.123),(115,.106),
           (128,.263),(134,.873),(142,.461),(154,.096),(165,.184)],
          [(1,-.42,.167),(18,.171,-.143),(31,-.41,.056),(47,.162,-.141),
           (61,-.073,.031),(87,.141,.038),(115,.218,.276),(126,-.772,.371),
           (135,-.317,-.428),(146,.197,-.168),(153,.173,.091),(161,.049,.194)],
          [17,26,49,71,87,101,130,141,154],hat=True,hair=False,tight_collar=True,
          lids=[(1,.19),(20,.817),(32,.03),(49,.756),(56,.263),(102,.081),(118,0.),
                (135,.861),(143,.61),(153,.323),(162,.035)],
          gripR=[(1,.791),(24,.871),(49,.809),(75,.673),(92,.093),(108,.802),
            (116,.979),(133,.998),(153,.798),(165,.942)],
          gripL=[(1,.29),(20,.263),(38,.361),(49,.22),(87,.431),(107,.212),
             (127,.481),(135,.171),(143,.231),(161,.672)])
    bend(s,pose("Head","y",(1,11),(14,17),(23,1),(32,-12),(47,-8),(56,6),
         (118,1),(127,-31),(134,-12),(142,3),(157,18),(165,13)),
         pose("Head","x",(1,4),(19,13),(26,0),(39,-1),(48,11),(57,-3),
         (89,6),(117,-46),(126,-42),(134,-7),(146,-12),(162,-41)),
         pose("Spine","x",(1,0),(21,-2),(31,-1),(49,-3),(57,-3),(110,-13),
              (127,-16),(136,6),(144,1),(158,-11),(165,-11)),
         pose("neck","x",(1,1),(102,4),(116,-8),(134,5),(161,1)))
    mouth=lambda x,t,h:dict(mouth=True,off=[x,t,h])
    s["reach"]=[dict(bone="RightForeArm",keys=[
          [1,[.953,1.379,1.1],.943],[17,[.961,1.375,1.103],.949],[24,[.948,1.348,1.098],.948],
          [47,[.981,1.363,1.087],.938],[78,[.977,1.369,1.083],.95],
          [91,[.946,1.334,1.19],.98],[108,[.903,1.276,1.486],1.],
          [122,[.907,1.269,1.486],1.],[129,[.901,1.26,1.409],1.],
          [134,[.879,1.216,1.134],1.],[137,[.87,1.214,1.108],1.],
          [147,[.876,1.26,1.244],1.],[158,[.891,1.281,1.399],1.],
          [165,[.907,1.273,1.416],1.]]),
          dict(bone="LeftForeArm",keys=[
          [1,[.419,1.475,1.078],.873],[13,mouth(-.107,.051,-.071),.981],
          [20,mouth(-.102,.045,-.026),1.],[33,mouth(-.108,.059,-.071),.96],
          [45,mouth(-.111,.043,-.035),1.],[53,mouth(-.119,.056,-.041),.97],
          [72,mouth(-.114,.046,-.038),.967],[92,mouth(-.125,.076,-.061),.924],
          [104,[.487,1.462,1.147],.98],[115,[.412,1.525,1.147],.983],
          [123,mouth(-.161,.119,-.082),.97],[132,mouth(-.092,.038,.014),1.],
          [138,mouth(-.093,.049,.026),1.],[144,mouth(-.113,.058,.001),1.],
          [154,[.418,1.531,1.166],.978],[165,[.469,1.481,1.102],.929]])]
    directions(s,"The assistant keeper films through the working lens, then sights a steamer off the rocks. When the cabin lights go out he turns the camera back into the lantern room.",
         [(1,"steady clockwork, water low on rock, a high wind beyond the panes"),
          (19,"the keeper coughs, muffled in his sleeve"),
          (38,"the lamp swings across the passing ship, small bearings clatter"),
          (48,"he coughs again in the metal room"),(59,"cut to the lee gallery, wind and wash"),
          (72,"a third cough behind the camera"),(82,"port lights fail aft to forward"),
          (96,"wheelhouse dark, wind dips"),(100,"long, uneasy note from the steamer"),
          (105,"mast lamp dies as the horn trails off"),(111,"back on the glass, clockwork near"),
          (126,"loop of bell rope runs over brass sheave"),
          (134,"warning bell, keeper doubles over coughing under the strike"),
          (143,"lantern mechanism passes him once more"),(153,"one weak answering clink"),
          (161,"only the wind and bearings still going")],
          cuts=[59,111],wear=.853,dye="night",edge_flare=.78,splice_strength=.823)


def rope_end(root,p,q,r,u,mat):
    prop(rope("Seizing",[(r*cos(t),r*sin(t),p+(q-p)*t/(tau*u)) for t in (i*tau/18 for i in range(int(18*u)+1))],
               mat,.0037),root)


def signal(a,n,gold):
    bronze=layered("Worn bell",(.067,.032,.011),(.625,.376,.144),5,.031,.356,.741)
    green=L.mat("Oxide",(.029,.053,.042),rough=.742)
    wood=layered("Handle",(.037,.021,.013),(.361,.167,.05),5,.011,.344)
    lanyard=layered("Hemp",(.222,.111,.046),(.523,.321,.191),8,.018,.84)
    # A cranked brass bell fixed on the nearest window frame.
    post=V((.994,1.638,2.031))
    bracket=pivot("Bell bracket",post)
    box("Bell plate",(.163,.043,.376),(0,.121,-.017),green,bracket,edge=.013)
    for d in (-1,1):
        prop(rod("Arm",(.074*d,.129,.091),(.081*d,-.063,.079),.013,bronze),bracket)
        prop(rod("Brace",(.071*d,.126,-.124),(.081*d,-.043,.079),.011,bronze),bracket)
        for z in (-.12,.086):
            prop(L.cyl("Bolt",.011,.021,(.067*d,.101,z),gold,12,(90,0,0)),bracket)
    prop(rod("Axle",(-.094,-.053,.084),(.094,-.053,.084),.012,bronze),bracket)
    bell=prop(pivot("Alert",(.0,-.054,.086)),bracket)
    rings("Ship's bell",[(.026,.026,.01),(.043,.043,-.022),(.067,.067,-.029),(.081,.081,-.044),
         (.083,.083,-.081),(.093,.093,-.139),(.123,.123,-.168),(.123,.123,-.181),
         (.109,.109,-.183),(.089,.089,-.147),(.073,.073,-.066),(.049,.049,-.043)],bronze,bell,72)
    for h,r in ((-.051,.085),(-.147,.103),(-.164,.122)):
        prop(rope("Chased",[(r*cos(t),r*sin(t),h) for t in (i*tau/60 for i in range(61))],gold,.0027),bell)
    swing=prop(pivot("Striker",(0,0,-.036)),bell)
    prop(rod("Tongue",(.0,.0,.0),(.0,.0,-.152),.006,green),swing)
    prop(L.ball("Clapper",.024,(0,0,-.132),bronze,3),swing)
    pull=pivot("Tug line",(.0,.0,.0))
    rings("Hand grip",[(.009,.009,-.092),(.025,.025,-.089),(.026,.026,-.081),
          (.016,.016,-.061),(.018,.018,.064),(.021,.021,.073),(.024,.024,.085),
          (.019,.019,.094),(.006,.006,.101)],wood,pull,36)
    for z in (.076,-.078):
        prop(L.cyl("Ring",.025,.008,(0,0,z),bronze,24),pull)
    rope_end(pull,-.088,-.115,.0147,4.,lanyard)
    prop(rope("Thumb loop",[(.019*cos(t),-.061*sin(t),-.102-.128*sin(t)) for t in (i*pi/24 for i in range(25))],
             lanyard,.006),pull)
    # A short grab rail and a pulley over a return weight, so that
    # a full arm's travel pays out line without stretching the cord.
    rod("Handle",(.739,1.376,1.004),(1.391,1.376,1.004),.019,bronze)
    for x,y in ((.739,1.797),(1.391,1.503)):
        rod("Arm",(x,1.376,1.004),(x,y,.98),.017,green)
    sheave=(.972,1.494,2.107)
    for dx in (-.029,.0,.029):
        L.cyl("Wheel",.071 if dx else .058,.018,(.972+dx,1.494,2.107),bronze,32,(0,90,0))
    rope("Over the wheel",[(.972,1.494-.062*cos(t),2.107+.062*sin(t)) for t in (i*pi/19 for i in range(20))],
         lanyard,.0067)
    lead=pivot("Line fall",(.0,.0,.0))
    rope("Second sheave",[(.972,1.556,2.107),(1.163,1.556,2.107),(1.183,1.556,2.101),
                         (1.203,1.556,2.081),(1.209,1.556,2.063)],lanyard,.0067)
    L.cyl("Roller",.045,.026,(1.163,1.556,2.061),bronze,36,(90,0,0))
    rod("Pulley bridge",(.991,1.571,2.11),(1.166,1.571,2.061),.012,green)
    down=pivot("Return",(1.209,1.556,2.063))
    prop(rod("Back stay",(.0,.0,.0),(.0,.0,-1.),.007,lanyard),down)
    weight=L.cyl("Counterweight",.021,.086,(.972,1.606,1.371),green,24)
    lead.rotation_mode="QUATERNION"
    prop(rod("Cord",(0,0,0),(0,0,1.),.007,lanyard),lead)
    for j in range(3):
        prop(rope("Ply",[(.006*cos(t),.006*sin(t),(t-j*tau/3.)/67.)
             for t in (j*tau/3.+i*67./76. for i in range(77))],bronze if j==1 else lanyard,.0027),lead)
    wrist=a["bp"]["RightHand"]
    hands=[]
    for f in range(1,n+1):
        yank=value([(1,0.),(126,0.),(134,1.),(136,.774),(143,.481),(152,.07),(165,.0)],f)
        sway=2.11*sin(.113*f)+26.*damp(f,134,19,13)
        tilt=17.*yank-5.77*sin(.119*f)
        key(bell,f,angles=(11*yank+sway,.0,.0))
        key(swing,f,angles=(sway*1.3-28*yank,.0,.0))
        r=Matrix.Rotation(radians(tilt),3,"X")@Matrix.Rotation(radians(-19+.231*sway),3,"Z")
        pos=wrist[f-1]+r@V((-.041,.099,.0))
        settle=value([(1,0.),(95,0.),(108,1.)],f)
        rest=V((.927+.022*cos(f*.096),1.379+.021*sin(f*.131),1.487))
        q=rest.lerp(pos,settle)
        key(pull,f,q,(tilt,0,-19+.231*sway))
        start=q+r@V((0.,0.,.095))
        last=V((.972,1.432,2.107))
        pay=1.073-(last-start).length
        key(down,f,scale=(1.,1.,pay))
        key(weight,f,(1.209,1.556,2.063-pay))
        key(lead,f,start,scale=(1.,1.,(last-start).length))
        lead.rotation_quaternion=(last-start).to_track_quat("Z","Y")
        lead.keyframe_insert("rotation_quaternion",frame=f)
        turn=value([(1,0.),(78,0.),(100,1.)],f)
        hands.append((f,.986,tuple(V((0.,.61,-.79)).lerp(r@V((0.,1.,0.)),turn)),
                        tuple(V((-1.,0.,.04)).lerp(r@V((0.,0.,1.)),turn))))
    palm(a,"Right",hands)
    mouth=[]
    for f,(_,fw,up) in enumerate(T.mouth_points(a["bp"]),1):
        u=value([(1,.036),(14,1.),(51,1.),(87,.873),(105,.137),(116,.243),(126,.979),(142,1.),(155,.119)],f)
        hand=fw.cross(up)+.081*fw-.11*up
        mouth.append((f,u,tuple(hand),tuple(up)))
    palm(a,"Left",mouth)


def gallery(scene,n):
    dark=layered("Ironwork",(.012,.013,.017),(.103,.117,.138),8,.016,.563,.543)
    brass=layered("Sill brass",(.109,.061,.021),(.712,.412,.143),6,.01,.427,.781)
    enamel=layered("Old paint",(.151,.127,.099),(.442,.391,.329),8,.022,.742)
    pane=L.mat("Storm glass",(.151,.258,.326),rough=.17,alpha=.067,spec=.721,metal=.403)
    light=L.mat("Glass glint",(.371,.486,.591),rough=.093,alpha=.17,spec=.833)
    rock=2.164
    w=rock*2.*sin(pi/12)
    m=rock*cos(pi/12)
    rng=random.Random(1189)
    for idx in range(12):
        phi=15+30*idx
        eye=(m*cos(radians(phi)),m*sin(radians(phi)),0)
        frame=pivot("Frame",eye,phi-90)
        if idx in (1,2,3,4):
            paneob=skin("Windward glass",[[(-w*.5,.0,z),(w*.5,.0,z)] for z in (.963,2.719)],pane,frame)
            paneob.visible_shadow=False
            # Water draws thin, uneven vertical trails while the lens turns.
            for j in range(27):
                x=rng.uniform(-.471,.487)
                top=rng.uniform(1.167,2.701)
                k=rng.uniform(.023,.133)
                pts=[(x+.0027*sin(t*9.+j),.006,top-k*t) for t in (q/8 for q in range(9))]
                dampness=prop(rope("Salt",pts,light,.0013 if j%2 else .0021),frame)
                dampness.visible_shadow=False
                bead=prop(L.ball("Salt bead",.0034,(x,.008,top),light,1,(1,.87,1.297)),frame)
                for f in (1,45,71,101,131,165):
                    u=(f-1)/164
                    key(bead,f,(x+.0026*sin(u*11),.009,top-.186*k-u*k*.824))
        # Vertical stepped rebates, riveted at the pane intersections.
        for x in (-w/2,w/2):
            box("Glazing bar",(.042,.069,1.697),(x,.002,1.85),dark,frame,edge=.006)
            for h in (1.037,1.097,1.751,1.891,2.599):
                prop(L.cyl("Rivet",.009,.021,(x,.039,h),brass,18,(90,0,0)),frame)
        for z in (.766,.826,.934):
            box("Moulding",(w,.067,.037),(0,-.054,z),enamel,frame,edge=.007)
        box("Reflecting edge",(w,.019,.013),(0.,-.099,1.003),brass,frame)
        # An external gallery with rails and a plank walkway. It also
        # locates the second camera when it turns back towards the glass.
        box("Gallery boards",(w+.341,.814,.086),(0.,.413,.078),dark,frame)
        for h in (.637,.987):
            box("Guard rail",(w+.413,.031,.039),(0.,.758,h),dark,frame)
        prop(rod("Gate post",(-.618,.743,.084),(-.618,.743,1.067),.027,dark),frame)
    for ob in list(scene.objects):
        if ob.name.startswith(("lens_panel","lens_dome_","lens_rail","oilskin","telescope")):
            ob.hide_render=True
    # Eight actual concentric cut faces and two prisms, coupled to the
    # old clock shaft. Every element is solid at the edge of the frame.
    root=bpy.data.objects.get("lens_piv")
    glass=L.mat("Optic",(.264,.31,.309),rough=.127,metal=.491,alpha=.473,
                emit=(1.,.642,.313),emit_strength=.189)
    edge=L.mat("Hot edge",(.571,.467,.212),rough=.129,metal=.834,alpha=.731,
                emit=(1.,.671,.27),emit_strength=.471)
    for j in range(8):
        r=j*tau/8
        facet=prop(pivot("Bullseye",(.447*cos(r),.447*sin(r),1.5)),root)
        facet.rotation_euler=(radians(90),0,r+pi/2)
        for k in range(9):
            a=.001 if not k else .021*k
            b=.021*(k+1)
            rings("Prism",[(a,a,.012),(a+.001,a+.001,.023+.009*cos(k*.6)),
                   (b-.002,b-.002,.007),(b,b,.0)],glass if k else edge,facet,48)
            prop(rope("Prism edge",[(b*cos(t),b*sin(t),.006) for t in (i*tau/48 for i in range(49))],
                 edge if k%2 else brass,.0014),facet)
        for q in (-1.,1.):
            for k in range(4):
                box("Flat",(.343,.017,.016),(.0,q*(.191+.023*k),.0),glass,facet)
        box("Frame",(.021,.551,.032),(-.183,.0,-.013),brass,facet)
    for d in (-1.,1.):
        for i in range(10):
            z=1.5+d*(.311+.039*i)
            r=.459-.023*i
            rings("Cased prism",[(r-.018,r-.018,z-.021),(r+.012,r+.012,z-.009),
                                  (r,r,z+.018),(r-.016,r-.016,z+.021)],glass,root,64)
            prop(rope("Divider",[(r*cos(t),r*sin(t),z-.009) for t in (i*tau/64 for i in range(65))],brass,.003),root)
    for z,r,h in ((.123,.471,.03),(.617,.325,.02),(.717,.396,.031),(.803,.421,.09)):
        L.cyl("Clockwork base",r,h,(.0,.0,z),brass,48)
    for i in range(73):
        t=tau*i/73
        box("Cog",(.097,.021,.065),(.389*cos(t),.389*sin(t),.796),dark,root,(0,0,360*i/73))
    for j in range(3):
        r=.594+j*.062
        rope("Brass rail",[(r*cos(t),r*sin(t),.884+j*.036) for t in (tau*i/80 for i in range(81))],brass,.011)
    for i in range(8):
        t=i*pi/4
        rod("Rail foot",(.654*cos(t),.654*sin(t),.021),(.654*cos(t),.654*sin(t),.97),.013,brass)


def direct(s,scene,actors,n):
    a=actors["patient"]
    coat,lapel,gilt=pea(a)
    gallery(scene,n)
    signal(a,n,gilt)
    channel.light(scene,n)
    for ob in scene.objects:
        if ob.name.startswith("lens_beam"):
            ob.data.specular_factor=.001
            ob.data.diffuse_factor=.016
            ob.data.spot_blend=.72
    # The hot spot on the window moves once per half-revolution. Light
    # scattered back from the glazing reaches the keeper on the same beat.
    lamp=panel((1.008,1.931,1.82),(.581,1.231,1.572),42,.749,(1.,.761,.444),False)
    key_power(lamp,[(1,4.2),(31,6.),(37,38.),(43,61.),(49,7.),(110,5.),
                      (136,8.),(142,83.),(147,63.),(159,7.)])
    panel((.871,1.899,2.287),(.576,1.214,1.193),16,1.363,(.533,.67,.98))
    panel((-.614,1.581,1.752),(.631,1.226,1.581),24,.71,(.611,.769,1.))
    panel((1.429,.286,1.961),(.591,1.124,1.414),37,1.1,(1.,.688,.394))
    scene.view_settings.exposure=-.539
    if hasattr(scene.eevee,'volumetric_samples'):
        scene.eevee.volumetric_samples=112
    def view(f):
        if f<59:
            eye=value([(1,(-1.129,-.436,1.552)),(21,(-1.321,.015,1.571)),
                       (44,(-1.354,.329,1.659)),(58,(-1.364,.467,1.681))],f)
            aim=value([(1,(.036,.933,1.448)),(23,(.147,1.221,1.285)),
                      (43,(.154,1.46,1.219)),(58,(.123,1.51,1.249))],f)
            head=a["bp"]["Head"][f-1]
            focus_point=focus((-.312,.241,1.437),head,value([(1,.021),(21,.883),(29,.986),(58,.966)],f))
            return eye,aim,29,-.721,focus_point
        if f<111:
            pos=value([(59,(.516,2.081,1.649)),(110,(.561,2.119,1.714))],f)
            q=channel.position(f)
            return pos,(q.x+.651,q.y-.091,-3.26),55.,-.641+.836*damp(f,103,17,12),q
        eye=value([(111,(.773,2.664,1.578)),(126,(.746,2.658,1.517)),
                   (138,(.581,2.641,1.33)),(147,(.532,2.649,1.367)),(165,(.464,2.648,1.501))],f)
        aim=value([(111,(.801,1.328,1.428)),(127,(.778,1.311,1.443)),
            (136,(.737,1.272,1.314)),(148,(.651,1.273,1.393)),(165,(.637,1.277,1.486))],f)
        return eye,aim,50.,1.18+1.091*damp(f,135,21,9),a["bp"]["Head"][f-1]
    operate(scene,n,view,5.413,.597)


ROLL={"ev_all_infected":(prepare,direct)}

