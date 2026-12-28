"""Morgue B / the late window. A second, independent witness to 15 May.
The collection clerk has an unattended call desk and an analogue camcorder.
The first bell has no caller. The second call is almost within reach.
"""
import math
from math import sin, cos, pi, exp, radians
from random import Random
import bpy
from mathutils import Vector as V
import tape_lib as L
import mortuary8 as M
from mortuary8 import box, rod, text, ring, hose, noise_mat, source, anchor
from working8 import key, smooth, path, set_up, op_camera, animate, move
from wardrobe8 import cloth, solid

TOP=1.018
TOTAL=260
TAU=2*pi


def prepare(tid,s):
    who=dict(identity=8,shirt="ward",tight_collar=True,expression="numb",cut="short02",
      beats=[[1,.02],[64,.1],[93,.61],[112,.18],[132,.49],[153,.47],[191,.09],[215,.74],[248,.61]],
      gaze=[[1,-.27,-.6],[79,-.49,-.77],[107,-.51,-.71],[112,-.86,-.03],[147,-.72,-.31],
            [159,-.72,-.23],[163,-.18,.17],[196,-.22,.21],[216,.28,.39],[236,.10,-.09],[249,.13,-.02]],
      blink=[62,91,149,154],
      lids=[[1,.94],[50,.81],[80,.55],[87,.12],[105,.11],[137,.13],[154,.11],[170,.0],[207,.02],[224,.09]],
      gripR=[[1,.54],[28,.37],[42,.11],[54,.04],[60,.19],[71,.067],[104,.074],[132,.11],[205,.09],[232,.19],[250,.58]],
      gripL=[[1,.51],[72,.5],[89,.28],[107,.37],[124,.43],[144,.24],[160,.16],[185,.46],
             [204,.42],[211,.18],[217,.0],[238,.04],[251,.21]])
    cues=[[1,"trolley running over tile joints, power transformer under the lens"],
          [15,"unattended reception bell taps twice"],[24,"second ring shorter"],
          [31,"trolley disappears into corridor, last wheel skip"],
          [41,"sleeve pulls on far side of hatch"],[54,"fingers tap window ledge"],
          [62,"metal lip ticks twice"],[75,"weight in the casing, thin metal bowing"],
          [93,"exertion behind wired glass"],[117,"button catches aluminium, slides free"],
          [133,"obs light clicks out"],[150,"fingertips squeak"],
          [164,"plunger moves, third bell rings, unmuffled"],
          [188,"fluorescent choke rattles, rotor settles"],[201,"the operator draws breath"],
          [218,"left palm hits the pane, hard vibration in frame"],
          [226,"safety glass rattles twice"],[236,"hand slips down the glass"],
          [245,"camera slips, casing strikes the counter"],[252,"screened cable tugs out"],[259,"stop"]]
    s["frames"]=TOTAL
    set_up(s,stage,"office",who,"vhs","Ward B, the night collections window. The clerk keeps the unattended call bell in shot. A second person rises on the wrong side of the glass.",
       cues,counter=2042,clock_date="MAY 15 1997",clock_start="4:44:49 AM",strain=133,kick_at=217/30,
       grab=245,unravel=242,loss=255,wear=1.07,pickup=1.22,poster_frame=181)
    s['vhs'].update(date="MAY 15 1997",time="4:44:49 AM",clock=True,grab=245,violence=.47,end_glitch=True)
    s["skin"]={"tint":[.57,.759,.69]}


def castor_cart():
    # An unattended transfer bed already moving out of sight. The sheet is
    # supported by a raised footboard, one covered shoulder, the folded edge
    # of a blanket and the mattress. The last corner lags the wheels.
    cart=anchor("Returns")
    def on(o):
        o.parent=cart
        return o
    on(box("Overnight frame",(2.05,.705,.062),(0,0,.815),M.brushed,.018))
    on(box("Oilcloth",(2.01,.699,.104),(0,0,.892),M.powder,.046))
    on(box("Brake rail",(1.77,.059,.057),(0,0,.274),M.chrome,.012))
    for i in (-1,1):
        for k in (-1,1):
            x,y=.82*i,.246*k
            on(rod("Upright",(x,y,.16),(x,y,.814),.022,M.brushed))
            on(rod("Strut",(x,y,.264),(x-.53*i,0,.781),.019,M.chrome))
            on(rod("Axle",(x,y-.035,.083),(x,y+.035,.083),.072,M.brushed,32))
            on(ring("Hard tyre",(x,y,.083),.065,.018,M.gasket))
            on(rod("Bumper",(1.04*i,.29*k,.795),(1.04*i,.29*k,1.13),.014,M.chrome))
        on(rod("Push",(1.04*i,.294,1.125),(1.04*i,-.294,1.125),.018,M.chrome))
    vv=[];ff=[]
    for i in range(88):
        u=i/87
        for j in range(45):
            v=(j-22)/22
            edge=max(0.,abs(v)-.7)
            x=u*1.974-.987
            y=.48*v/(1+edge*1.2)
            z=.947+.109*exp(-((x+.65)/.25)**2-3*v*v)+.255*exp(-((x+.22)/.478)**2-2.55*v*v)
            z+=.055*exp(-((x-.49)/.46)**2-3*v*v)+.098*exp(-((x-.783)/.197)**2-4*v*v)
            drape=min(1.,edge*3.8)
            crease=sin(x*34+v*3)+.35*cos(x*71-v*12)
            y+=.012*drape*crease
            z+=.0067*crease+.009*sin(17*x+21*v)-.27*drape**1.16*(1+.17*sin(21*x-4*v))
            vv.append((x,y,z))
            if i and j:
                k=len(vv)-1
                ff.append((k-46,k-1,k,k-45))
    o=on(M.mesh("Coverlet",vv,ff,M.shade))
    o.data.polygons.foreach_set("use_smooth",[True]*len(ff))
    o.modifiers.new("Turned hem","SOLIDIFY").thickness=.003
    o.shape_key_add(name="Fold")
    lift=o.shape_key_add(name="Draught")
    for v in lift.data:
        pull=smooth(.3,.98,v.co.x)*smooth(.25,.33,-v.co.y)
        v.co.y-=.073*pull
        v.co.z+=.043*pull
        v.co.x+=.048*pull
    animate(lift,"value",[(1,.2),(8,.68),(14,.16),(20,.78),(28,.39),(36,.91),(48,.29)])
    for f in range(1,55):
        t=(f-1)/30.
        cart.location=V((.35-t*1.67,2.19,.0024*cos(46*t)+.0014*sin(t*91)))
        cart.keyframe_insert("location",frame=f)


def vestibule():
    rng=Random(240)
    L.world((.054,.096,.127),.102)
    paint=noise_mat("Lime lining",(.084,.122,.134),(.215,.242,.25),6,.66,.0,(.7,.6,1.62),.001)
    mortar=solid("Old lining",(.038,.059,.061))
    tiles=[noise_mat("Muted glaze",a,b,21,.39,.04,(1,1,.67)) for a,b in
        [((.14,.197,.188),(.27,.36,.321)),((.139,.182,.148),(.24,.344,.286)),((.109,.125,.12),(.32,.29,.239))]]
    tiles.append(M.powder)
    box("Glazed concrete floor",(8,9,.082),(0,1,-.045),M.rusted)
    box("Suspended ceiling",(8,8,.113),(0,1,2.916),paint)
    box("Morgue west wall",(8,.145,3.),(0,3.56,1.5),paint)
    box("Rendering",(8,.02,1.5),(0,3.48,.75),mortar)
    M.ceramic("Archive tiles",(-3.6,3.468,.01),36,8,.18,(90,0,0),tiles,rng)
    for i in range(10):
        box("Recessed aluminium",(8,.019,.012),(0,-.12+i*.42,2.857),M.deep,.001)
    for i in [-1,1]:
        box("Runner",(1.52,.076,.098),(i*1.694,3.392,.84),M.brushed,.014)
        box("Protection strip",(1.47,.024,.052),(i*1.694,3.35,.84),M.deep)
        box("Beyond",(1.74,.08,2.45),(i*1.734,3.385,1.22),M.powder,.022)
        box("Stainless foot",(1.68,.011,.42),(i*1.73,3.34,.22),M.brushed)
        box("Opaque pane",(1.185,.03,.59),(i*1.675,3.331,1.756),M.black,.022)
        box("Service glass",(1.137,.009,.553),(i*1.675,3.31,1.756),M.pale if i<0 else M.glass)
        box("Hand plate",(.12,.031,.39),(i*1.068,3.32,1.12),M.chrome)
        for j in range(17):
            box("Obscured",(.003,.009,.56),(i*1.675-.524+.065*j,3.303,1.756),M.brushed,.001)
    for x in [-.858,.858]:
        box("Reinforced rail",(.067,.194,2.56),(x,3.325,1.28),M.brushed)
        box("Door stop",(.022,.197,2.46),(x,3.31,1.23),M.black)
    for j in range(2):
        x=-.402+.804*j
        box("Lift door",(.786,.076,2.46),(x,3.346,1.23),M.brushed)
        box("Kick plate",(.747,.015,.36),(x,3.302,.2),M.powder)
        box("Weather seal",(.016,.05,2.44),(x+(.387 if j==0 else -.387),3.314,1.22),M.deep)
        box("Vent grille",(.433,.057,.407),(x,3.29,1.687),M.rusted)
        for k in range(12):
            box("Angled fin",(.403,.022,.026),(x,3.252,1.495+.034*k),M.brushed,.002,(21,0,0))
    box("Number",(.74,.13,.252),(0,3.30,2.611),M.black,.019)
    text("U 2",(0,3.218,2.616),.224,M.amber)
    box("Memorandum",(.36,.01,.32),(-.41,3.281,1.173),M.paper,.001,rot=(0,4,0))
    text("BETRIEB",(-.414,3.269,1.215),.067,M.black)
    text("EINGESTELLT",(-.417,3.269,1.126),.046,M.red)
    box("Receiver bank",(.24,.12,.446),(.976,3.216,1.64),M.brushed,.015)
    for i in range(4):
        rod("Call lamp",(.976,3.174,1.775-.095*i),(.976,3.113,1.775-.095*i),.026,M.amber if i==3 else M.black,28)
    for x in (-1.78,1.78):
        for y in (.79,2.78):
            box("Baffle",(.395,1.49,.041),(x,y,2.817),M.brushed)
            for j in (-1,1):
                rod("Tube",(x+.066*j,y-.71,2.781),(x+.066*j,y+.71,2.781),.028,M.tube)
    castor_cart()
    source("Cooler light",(-1.5,2.48,2.695),(-.3,1.4,.06),94,(.48,.77,1.),1.17,.21)
    source("Sodium window",(2.77,2.46,1.89),(.48,1.1,.7),81,(1.,.278,.097),.6,.43)
    source("Window return",(-2.4,.7,1.14),(1.,.52,.96),25,(.37,.72,.84),.95,.74)
    source("Rim of his collar",(.07,1.86,2.16),(0,.5,1.46),36,(.73,.9,1.),.58,.19)
    op=source("Hatch lamp",(-.74,-.272,1.959),(-.084,.71,1.28),6,(.65,.93,.74),.421,.142)
    animate(op.data,"energy",[(1,5),(131,6),(133,.12),(135,2.5),(139,.25),(164,.25),(168,.64),(178,.43),(184,.94),(187,3.85),(193,3.44),(213,3.35),(225,2.9),(239,1.7),(247,.24)])
    source("Viewfinder",(-.25,-.825,1.757),(.12,.33,1.54),.81,(.64,.92,1.),.127,.092,False)
    source("Desk return",(-.38,-.26,1.36),(-.43,-.25,1.07),1.21,(1.,.56,.31),.215,shadow=False)


def service_bell():
    g=anchor("Night return",(-.376,-.193,TOP))
    def add(o):
        o.parent=g
        return o
    def turning(name,profile,material):
        # Lathed bell, lower lip doubled over. Brushed finish follows the
        # tangent so a local highlight travels with the operator.
        vv=[];ff=[]
        for j,(r,z) in enumerate(profile):
            for k in range(80):
                a=TAU*k/80
                vv.append((r*cos(a),r*sin(a),z))
                if j:
                    i=j*80+k
                    m=j*80+(k+1)%80
                    ff.append((i-80,m-80,m,i))
        o=M.mesh(name,vv,ff,material)
        o.data.polygons.foreach_set("use_smooth",[True]*len(ff))
        return add(o)
    turning("Cast rubber foot",[(.002,.001),(.072,.001),(.076,.003),(.077,.008),(.075,.011),(.067,.017),(.063,.02),(.001,.02)],M.gasket)
    add(ring("Shoulder",(0,0,.0124),.071,.0012,M.brass,"XY"))
    add(ring("Milled rim",(0,0,.007),.077,.001,M.chrome,"XY"))
    bell=turning("Bronze bell",[(.02,.076),(.047,.042),(.057,.025),(.061,.022),(.0615,.024),(.06,.027),
            (.055,.031),(.054,.044),(.052,.055),(.047,.064),(.04,.071),(.029,.078),(.018,.081),
            (.011,.082),(.011,.089),(.006,.089)],M.brass)
    add(ring("Bead",(0,0,.027),.060,.00127,M.chrome,"XY"))
    add(ring("Bead",(0,0,.031),.055,.00092,M.brushed,"XY"))
    stem=turning("Spring plunger",[(.0035,.077),(.0035,.114),(.014,.114),(.014,.119),(.012,.121),(.001,.122)],M.chrome)
    for f in range(1,TOTAL+1):
        stroke=max(max(0.,1.-abs(f-k)/3.7) for k in (15,24,164))
        ring_time=sum((sin((f-k)*2.886)*exp(-(f-k)/7.2) if f>=k else 0) for k in (15,24,164))
        stem.location.z=-.019*stroke+.0023*ring_time
        stem.keyframe_insert("location",frame=f)
        bell.rotation_euler.x=.0097*ring_time
        bell.keyframe_insert("rotation_euler",frame=f)
    for j in range(2):
        pt=(-.565-j*.055,-.172-j*.017,TOP+.002+j*.0018)
        box("Duplicate claim card",(.219,.138,.002),pt,M.card if j==0 else M.paper,.0003,(0,0,7-21*j))
    text("417",(-.646,-.19,TOP+.005),.047,M.black,(0,0,-14),"Barlow-Bold")
    text("QUITTUNG",(-.64,-.159,TOP+.0051),.017,M.red,(0,0,-14),"IBMPlexMono-SemiBold")
    for i in range(4):
        rod("Blue carbon",(-.6,-.173-.018*i,TOP+.005),(-.571,-.18-.018*i,TOP+.005),.00076,M.deep)
    rod("Pencil",(-.638,-.115,TOP+.01),(-.494,-.199,TOP+.01),.0043,M.red,6)
    rod("Lead",(-.494,-.199,TOP+.01),(-.489,-.202,TOP+.009),.0012,M.deep)
    for k in range(8):
        theta=TAU*(.14+k*.079)
        p=(-.377+.084*cos(theta),-.193+.084*sin(theta),TOP+.001)
        rod("From the foot",p,(p[0]-.002,p[1]+.001,TOP+.0008),.0004,M.rusted)


def hatch():
    rng=Random(7619)
    wood=noise_mat("Burnished hospital rail",(.081,.039,.018),(.27,.087,.024),5,.34,.0,(.43,42.,22.),.00016)
    laminate=noise_mat("Formica",(.088,.119,.108),(.21,.26,.229),38,.34,.04,(1,1,1),.00015)
    box("Partition base",(4.36,.187,1.01),(0,.065,.505),M.deep,.016)
    box("Ledger counter",(3.49,.473,.053),(0,-.105,TOP-.029),wood,.011)
    box("Bakelite inset",(3.44,.449,.009),(0,-.106,TOP-.0045),laminate,.003)
    for y in (-.339,.127):
        box("Band",(3.431,.013,.019),(0,y,TOP-.023),M.brass,.003)
    for side in (-1,1):
        x=.886*side
        box("Sliding frame",(.073,.075,1.06),(x,0,1.55),wood,.007)
        box("Slider",(.024,.020,1.05),(x-side*.037,-.016,1.55),M.brushed)
        box("Slider",(.011,.025,1.05),(x-side*.049,.002,1.55),M.gasket)
        box("Stile",(.71,.115,1.1),(1.272*side,0,1.56),M.powder)
        for z in (1.069,1.115,1.902,1.977):
            rod("Tie",(x,0,z),(x,-.039,z),.0052,M.brass,24)
    box("Transom",(3.29,.194,.87),(0,.016,2.381),wood,.016)
    box("Outer lip",(1.754,.047,.044),(0,-.016,2.007),M.brass,.002)
    box("Lower channel",(1.73,.037,.039),(0,0,TOP+.154),wood)
    box("Inner lip",(1.762,.016,.027),(0,-.012,TOP+.152),M.brass,.002)
    box("Counter return",(1.765,.018,.018),(0,.014,TOP+.176),M.deep)
    # A second line in the safety glass, slightly off the nominal diagonal.
    wire=solid("Copper in glass",(.028,.046,.053),.31,.34)
    for q in (-1,1):
        for i in range(-14,15):
            u=.155*i-.046
            a=max(-.835,u-.495)
            b=min(.835,u+.495)
            if b<=a:continue
            rod("Wire",(a,.001*q,1.592+.81*(a-u)*q),(b,.001*q,1.592+.81*(b-u)*q),.00033,wire,5)
    # An oblique fluorescent streak and old wiping marks, no planar mirror
    # blocking the camera. The two halves slide in their brass race.
    blur=L.mat("Finger haze",(.37,.47,.42),rough=.81,alpha=.064)
    for i in range(5):
        u=rng.uniform(.279,1.36)
        r=rng.uniform(.279,.361)
        span=rng.uniform(.2,.83)
        line=[(-.494+r*cos(u+j*span/22),-.0017,1.409+r*sin(u+j*span/22)) for j in range(23)]
        hose("Wipe",blur,rng.uniform(.00069,.0029),line,False)
    for i in range(19):
        a=rng.uniform(-.67,.63)
        b=rng.uniform(1.273,1.78)
        if abs(a)<.25:continue
        rod("Scratch",(a,-.0018,b),(a+rng.uniform(.003,.037),-.00185,b+rng.uniform(.003,.017)),.00026,M.brushed,4)
    box("Hours",(.32,.003,.133),(.582,-.017,1.246),M.paper,.001,(0,-3,0))
    text("NACHTDIENST",(.586,-.02,1.263),.042,M.black,(90,-3,0),"Barlow-Bold")
    text("Bitte klingeln",(.579,-.0203,1.218),.031,M.red,(90,-3,0))
    for x,z in [(.445,1.309),(.714,1.319)]:
        box("Yellowed tape",(.035,.002,.068),(x,-.020,z),M.card,.0002,(0,9,0))
    box("Hatch B",(.217,.026,.277),(-.694,-.036,1.777),M.powder,.008)
    text("B",(-.694,-.051,1.787),.256,M.cream,(90,0,0),"Barlow-Bold")
    for i in (-1,1):
        for j in (-1,1):
            rod("Bolt",(-.694+.089*i,-.047,1.777+j*.118),(-.694+.089*i,-.053,1.777+j*.118),.004,M.chrome)
    service_bell()
    # Old intercom, handset cradle cut away, push-to-talk button held by
    # folded paper so one person can operate the camera.
    pg=anchor("Intercom",(.529,-.216,TOP+.054))
    def add(o):
        o.parent=pg
    add(box("Ivory ABS",(.237,.112,.103),(0,0,0),M.white,.012))
    for j in range(17):
        h=.032*max(.11,1-((j-8)/9.)**2)**.5
        add(box("Slot",(.004,.006,h*2),(-.088+.0082*j,-.055,.008),M.deep,.002))
    add(rod("Intercom light",(.081,-.051,.023),(.081,-.06,.023),.0086,M.pilot,24))
    add(box("Press",(.041,.024,.026),(.08,-.059,-.014),M.red))
    add(box("Wedge",(.034,.012,.005),(.08,-.065,-.03),M.card,.0003,(0,-7,0)))
    pg.rotation_euler.z=radians(-16)
    hose("Cable",M.deep,.005,[(.652,-.25,1.039),(.71,-.226,1.031),(.784,-.344,1.026),(.8,-.37,.87),(.47,-.39,.71)])
    # Glass leaves a second faint image of the lamp from the room behind.
    ghost=L.mat("Hatch reflection",(.54,.745,.73),rough=.16,alpha=.097)
    for j in range(2):
        box("Reflection",(.295,.0006,.018),(.452,-.005,1.87+.044*j),ghost,.0002,(0,6.7,0))


def stage(options):
    M.metalwork()
    vestibule()
    hatch()
    contact()
    return {}


def rise(f):
    # He starts on the far side of the counter, on one knee. The elbow
    # locks first, then the rear foot comes through, and only then the chin.
    sit=path(f,(1,(-.042,.894,.251)),(32,(-.041,.887,.249)),(52,(-.015,.756,.38)),
              (66,(-.024,.706,.444)),(81,(-.055,.682,.491)),(94,(-.059,.672,.61)),
              (111,(-.083,.64,.73)),(128,(-.112,.59,.836)),(136,(-.107,.573,.819)),
              (158,(-.082,.564,.861)),(170,(-.075,.595,.887)),(189,(-.028,.617,.884)),
              (207,(.014,.573,.866)),(218,(.033,.531,.795)),(226,(.046,.5,.822)),
              (237,(.039,.527,.809)),(251,(-.019,.577,.731)),(260,(-.047,.616,.719)))
    sit.y+=.058*smooth(31,45,f)*(1.-smooth(100,116,f))
    yaw=key(f,(1,5),(54,13),(92,3),(120,12),(154,6),(173,-4),(200,-7),(220,-14),(239,-11),(260,7))
    bend=key(f,(1,14),(68,26),(87,31),(99,23),(117,14),(127,9),(135,12),(165,4),(197,4),(219,17),(256,26))
    chest=key(f,(1,46),(40,35),(57,33),(78,36),(92,29),(131,17),(159,13),(168,6),(184,5),(205,8),(217,17),(225,13),(260,32))
    turn=key(f,(1,4),(48,19),(58,12),(74,17),(92,14),(132,2),(165,-10),(196,1),(217,-11),(245,-14))
    cant=key(f,(1,2),(45,4),(63,8),(81,9),(106,-4),(128,-8),(138,-6),(165,-4),(204,3),(218,11),(227,8),(242,5),(260,17))
    head=key(f,(1,-19),(52,-18),(88,-15),(106,-21),(111,-31),(129,-31),(151,-25),(164,-19),(188,-7),(204,-4),(219,26),(250,21))
    nod=key(f,(1,9),(62,11),(92,14),(107,18),(119,23),(131,26),(142,29),(154,26),(163,17),(169,-1),(187,-5),(208,-2),(219,-11),(241,-6),(260,11))
    feet={"Right":((-.219,.486,.121),-8.,0.),
          "Left":(path(f,(1,(.109,1.105,.213)),(84,(.109,1.105,.213)),(103,(.189,.865,.216)),
                       (119,(.183,.719,.119)),(187,(.183,.719,.119)),(201,(.202,.533,.18)),
                       (211,(.186,.369,.119))),key(f,(1,20),(119,18),(211,9)),key(f,(1,41),(98,31),(119,0),(197,15),(211,0)))}
    return dict(seat=sit,hips=(yaw,bend,0.),shoulders=(turn,chest+.35*sin(.17*f),cant),
                look=(head,nod,key(f,(1,-6),(64,-14),(119,12),(146,9),(166,-3),(192,-9),(209,-11),(226,-3),(260,14))),feet=feet)


def reach(side,f,loc,rot):
    if side=="Right":
        p=path(f,(1,(-.284,.643,.462)),(28,(-.261,.553,.625)),(37,(-.211,.35,.942)),(43,(-.199,.327,1.105)),
                 (51,(-.209,.247,1.08)),(54,(-.21,.208,1.069)),(59,(-.215,.201,1.070)),(64,(-.218,.191,1.065)),
                 (128,(-.218,.191,1.065)),(146,(-.219,.193,1.065)),(175,(-.217,.19,1.065)),(215,(-.219,.19,1.066)),
                 (235,(-.205,.194,1.069)),(246,(-.176,.269,1.081)),(260,(-.166,.304,.973)))
        d=path(f,(1,(-.13,-.72,-.49)),(23,(.06,-.91,.78)),(37,(-.01,-.22,1.)),(44,(-.11,-.95,.04)),
               (52,(-.05,-.98,-.13)),(64,(-.04,-.98,-.14)),(142,(-.04,-.98,-.14)),(196,(-.16,-.98,-.14)),(228,(-.11,-.98,-.16)),(248,(-.37,-.49,-.13)))
        normal=path(f,(1,(-1.,0,.08)),(20,(-1.,.4,.36)),(36,(-.56,1.,.26)),(47,(-.04,.11,1.)),(260,(-.01,-.02,1.)))
        # Brace with the heel of the hand, then let the wrist roll as
        # the shirt takes tension. Only the distal phalanges reach the lip.
        p.z+=key(f,(1,0),(32,.035),(44,.031),(49,.013),(54,.019),(60,.024),
                 (64,.025),(84,.024),(147,.025),(216,.026),(234,.03),(244,.031),(255,.017),(260,.01))
        normal.x-=.39*smooth(43,55,f)
        d.z+=.096*smooth(42,51,f)
        p.z-=key(f,(48,0),(54,.01),(59,.008),(75,.009),(129,.009),(198,.011),(223,.009),(238,.009),(245,.007),(250,0))
        p.y+=.102*smooth(239,254,f)
        return dict(to=p,direction=d,normal=normal,reach=9,pole=(-1.,.63,-.48),bend=96.,
                    lift=path(f,(1,(0,-.028,.01)),(44,(-.01,-.043,.048)),(58,(0,-.05,-.007)),(124,(.002,-.017,-.031)),
                              (162,(.007,-.046,-.048)),(224,(.013,-.025,-.028))))
    p=path(f,(1,(.196,.567,.253)),(30,(.212,.511,.218)),(66,(.234,.464,.306)),(87,(.23,.492,.369)),
             (117,(.237,.467,.617)),(137,(.245,.364,.736)),(169,(.277,.414,.876)),
             (187,(.26,.364,.897)),(195,(.197,.284,.979)),(204,(.225,.25,1.16)),
             (211,(.282,.198,1.388)),(214,(.306,.144,1.43)),(218,(.314,.038,1.467)),
             (226,(.314,.038,1.467)),(235,(.313,.038,1.442)),(243,(.292,.04,1.362)),(260,(.234,.118,1.187)))
    d=path(f,(1,(-.11,-.37,-1)),(155,(-.06,-.29,-1.)),(183,(-.09,-.46,-1.)),(199,(-.24,-.91,.27)),
              (206,(-.11,-.64,.87)),(212,(.13,-.1,1.)),(217,(.137,-.056,1.)),(238,(.115,-.054,.98)),(260,(-.17,.031,.99)))
    normal=path(f,(1,(.96,-.11,0)),(172,(1.,-.25,.18)),(189,(1.,-.23,.03)),(201,(.96,.22,.61)),
                  (209,(.31,1.,.44)),(216,(0.,1.,.08)),(237,(.03,1.,.083)),(254,(.42,.98,.11)))
    press=smooth(208,218,f)*(1.-smooth(242,260,f))
    p.y+=-.01658*press+key(f,(216,.0),(221,.0),(224,.0),(235,.00056),(240,.00224),(244,.0053),(246,.0064),(252,.0))
    normal.x+=0.282*press
    d.y+=0.285*press
    return dict(to=p,direction=d,normal=normal,bend=93.,reach=key(f,(1,0),(183,1),(219,-12),(246,-14)),
                lift=path(f,(1,(0,.01,0)),(186,(0,-.008,0)),(211,(.02,-.056,.023)),(225,(.026,-.043,.032)),(260,(.021,-.043,0))),
                pole=path(f,(1,(.61,.89,-.12)),(177,(.62,.73,-.12)),(202,(.54,.81,-.82)),(216,(.73,.39,-1.)),(240,(.74,.65,-.93))))


def direct(tid,s,scene,actors,n):
    move(actors["patient"],n,rise,reach,"The last visitor")
    # A recorded proof of the moving plunger, not a guard camera. It takes
    # the operator several frames to notice that there is someone there.
    pts=[(1,(-.512,-.888,1.296),(-.417,-.158,1.133)),
         (17,(-.469,-.864,1.28),(-.372,-.181,1.129)),
         (27,(-.438,-.891,1.258),(-.366,-.183,1.122)),
         (48,(-.401,-1.021,1.35),(-.286,.047,1.132)),
         (63,(-.364,-1.08,1.314),(-.219,.139,1.121)),
         (77,(-.342,-1.105,1.327),(-.183,.187,1.124)),
         (94,(-.298,-1.203,1.405),(-.114,.289,1.236)),
         (108,(-.203,-1.33,1.487),(-.042,.324,1.318)),
         (133,(-.146,-1.291,1.529),(-.041,.401,1.383)),
         (155,(-.089,-1.199,1.51),(-.116,.299,1.353)),
         (168,(-.122,-1.23,1.492),(-.134,.308,1.37)),
         (181,(-.08,-1.007,1.465),(-.055,.424,1.553)),
         (204,(-.083,-.751,1.574),(-.047,.44,1.614)),
         (216,(-.05,-.62,1.536),(.113,.28,1.546)),
         (220,(-.041,-.74,1.487),(.143,.217,1.548)),
         (227,(-.045,-.765,1.549),(.09,.33,1.452)),
         (235,(-.109,-.976,1.468),(.142,.334,1.392)),
         (241,(-.185,-1.072,1.387),(.055,.211,1.309)),
         (246,(-.191,-.732,1.076),(-.15,.16,1.555)),
         (251,(-.206,-.651,1.13),(-.116,.16,1.491)),
         (260,(-.234,-.559,1.074),(-.091,.18,1.502))]
    lenses=[(1,43.),(27,46.),(52,42.),(76,49.),(111,35.),(159,36.),(189,56.),(201,57.),
            (215,39.),(220,36.),(247,25.)]
    focus=[(1,.761),(16,.702),(43,.986),(57,1.04),(68,1.28),(85,1.322),(104,1.53),
           (137,1.69),(168,1.159),(178,1.23),(185,1.672),(207,1.116),(217,.81),(232,1.039),(252,.423)]
    op_camera(scene,n,pts,lenses,focus,3.46,shake=[(1,.0012),(25,.001),(57,.0018),(82,.0016),(109,.0039),
              (144,.0022),(178,.0013),(201,.0011),(218,.006),(235,.0023),(246,.0087),(254,.0012)],
              roll=[(1,-2.),(17,-3.),(51,-.17),(80,1.6),(110,3.27),(138,.62),(166,.79),(198,-1.1),
              (216,-.9),(220,5.21),(228,-4.53),(236,4.1),(240,14.),(246,69.),(251,53.),(254,67.),(260,63.)])
    scene.view_settings.exposure=.17


def postcast(tid,s,scene,actors,n):
    import modern8_costume as tailor
    a=actors["patient"]
    tailor.office(a)
    for o in bpy.context.scene.objects:
        if o.name.startswith("8 Collar point"):
            for v in o.data.vertices:
                v.co.x*=.854
                v.co.z+=.005*(max(0,1.473-v.co.z*a["scale"])/.096)/a["scale"]
        if o.name.startswith("8 Stand"):
            o.hide_render=True
    from modern8_bed import collar_fit
    collar_fit(a,-.005)
    collar(a)
    press_uniform(a)



def collar(a):
    import numpy as np
    from wardrobe8 import loft
    shirt=cloth("Felt band",(.031,.063,.051),thread=.007)
    piping=cloth("Faded edging",(.093,.144,.119),thread=.003)
    def cuff(i,row,t):
        z,w,h,g=row
        return np.array((w*sin(t),.027-h*cos(t)-.014*max(0.,cos(t)),z-.031*max(0.,cos(t))+.004*sin(t*2.))),g
    neck=["Spine","neck"]
    loft(a,"Hatch stiff collar",shirt,neck,[(1.416,.104,.089,.12),(1.436,.115,.086,.21),
        (1.457,.093,.093,.37),(1.477,.084,.081,.43),(1.486,.085,.074,.55),(1.479,.056,.055,.63)],cuff,48,2,False)
    loft(a,"Hatch binding",piping,neck,[(1.471,.086,.085,.44),(1.473,.086,.085,.45),
        (1.476,.087,.084,.49)],cuff,48,1,False)


def press_uniform(a):
    # Damp poplin. Suppress the hard convex sleeve head, move the gathers
    # under the yoke, and pull lighter folds across the employee's chest.
    metre=a["scale"]
    for ob in bpy.context.scene.objects:
        if ob.parent!=a["arm"] or ob.type!="MESH":continue
        if ob.name.startswith("Gusset sleeve"):
            for i in range(0,len(ob.data.vertices),48):
                row=[ob.data.vertices[k] for k in range(i,i+48)]
                u=i/48
                cent=sum((v.co for v in row),V())/48
                for j,p in enumerate(row):
                    a0=j*TAU/48
                    strength=1.-smooth(3,8,u)
                    flat=p.co-cent
                    pull=.957-.108*strength+.049*cos(4*a0+.86*u)+.024*sin(a0*6.4+u*1.73)
                    p.co=cent+flat*pull
                    p.co.x*=1.-strength*.056
                    p.co.z-=.0052*strength/metre
        if ob.name=="8 Shirt":
            for i,p in enumerate(ob.data.vertices):
                h=p.co.z*metre
                strength=smooth(1.302,1.405,h)*(1.-smooth(1.405,1.449,h))
                edge=smooth(.114,.186,abs(p.co.x)*metre)
                p.co.x*=1.+.047*edge*strength
                p.co.z+=.0027*edge*strength/metre
                t=(i%60)*TAU/60.
                line=.0054*sin(7.5*t+43.*h)+.003*sin(15*t-21*h)+.0014*cos(24*t+108*h)
                p.co.y+=line*edge*(1.-smooth(1.365,1.444,h))/metre
        ob.data.update()


def contact():
    # The heel, edge and thumb arrive together. Wipe is just the oil
    # disturbed in the surface film, and stays behind as the hand slips.
    gel=L.mat("Grease",(.43,.482,.46),rough=.34,alpha=.11)
    haze=L.mat("Bloom",(.286,.387,.389),rough=.63,alpha=.065)
    for mat,k in [(gel,1.),(haze,.46)]:
        alpha=mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
        animate(alpha,"default_value",[(1,0.),(217,0.),(218,.14*k),(226,.106*k),(242,.085*k),(260,.06*k)])
    rng=Random(764)
    for x,z,w,h in [(.322,1.492,.025,.034),(.247,1.562,.007,.012),(.375,1.588,.0058,.013)]:
        for j in range(7):
            a=rng.uniform(-2.3,3.7)
            span=rng.uniform(1.48,4.14)
            r=rng.uniform(.32,1.)
            pts=[(x+r*w*cos(a+k*.05*span),-.0024,z+r*h*sin(a+k*.05*span)) for k in range(21)]
            hose("Arc",gel,.00053,pts,False)
        for j in range(5):
            a=x+rng.uniform(-w,w)
            p=anchor("Slip",(a,-.002,z+rng.uniform(-h*.59,h*.59)))
            drop=rng.uniform(.09,.132)
            pts=[(-.0088*(k/23)**2,0,-drop*k/23.) for k in range(24)]
            o=hose("Trace",haze,rng.uniform(.00074,.00236),pts,False)
            o.parent=p
            animate(p,"scale",[(1,(.001,.001,.001)),(227,(.001,.001,.001)),(234,(.85,.83,.17)),(243,(1.,1.,.94)),(245,(1.,1.,1.))])
    # A shallow flex. The doubled sodium reflection gives it away.
    rattle=anchor("Return")
    for o in list(bpy.context.scene.objects):
        if o.name.split(".")[0] in ("Reflection","Wire","Wipe","Scratch","Hours","Yellowed tape"):
            o.parent=rattle
    animate(rattle,"location",[(1,(0,0,0)),(217,(0,0,0)),(218,(.001,-.004,-.002)),(219,(-.001,.0007,.001)),
              (220,(.0005,-.002,0)),(222,(0,0,.0006)),(225,(0,0,0)),(226,(0,-.001,0)),(228,(0,0,0))])

