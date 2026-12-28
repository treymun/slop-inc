"""A ring that goes unanswered. The pressure wave lifts a mountain of
paper and the receiver of the minister's telephone swings over the edge,
its coiled lead bouncing. The office is closed indefinitely.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","Dawn through the ministry blinds. An unanswered telephone, a pressure wave, a receiver off its hook and a last look at the television.",
         [(1,"office at daybreak, footsteps on loose paper"),
          (8,"desk phone chimes for six frames"),(18,"desk phone second chime"),
          (32,"glass rolls against wood"),(44,"phone chimes a second time"),
          (55,"desk phone second chime"),(67,"foot kicks away small object"),
          (73,"a distant emergency carrier tone"),(84,"phone tries again"),
          (91,"dull thump and rattling glass"),(94,"chair shifts and blinds clatter"),
          (97,"sharp clack as receiver is knocked free, chime ends"),
          (105,"paper sheets flap across desk"),(109,"receiver hits edge"),
          (117,"cord twangs"),(120,"TV relay engages, alert tone clear"),
          (127,"receiver taps oak once more"),(141,"blank carrier drains to hiss"),
          (160,"EBS old ident, faint siren through window"),(174,"lamp buzz at edge of failure")])
    s.update(fx={},props={},ambient_scale=.094,light_scale=.261,
        set_opts=dict(win_emit=.47,win_e=46.,blamp_e=2.771,tube_e=6.,tv_cuts=[[0,0],[115,1]]))
    s["scan8"].update(pickup=1.163,grab=93,strain=126,wear=1.131)
    mark(s,[(1,(-1.821,-1.063,.617),(-1.341,.102,.136)),
        (12,(-1.698,-.83,.756),(-.817,.677,.432)),
        (24,(-1.507,-.4,1.013),(-.247,1.21,.794)),
        (36,(-1.236,-.083,1.344),(.128,1.472,1.141)),
        (51,(-.68,.173,1.448),(.021,1.309,.911)),
        (66,(-.144,.391,1.394),(.317,1.177,.877)),
        (79,(.401,.522,1.266),(.607,1.136,.887)),
        (89,(.561,.6,1.169),(.689,1.107,.88)),
        (93,(.554,.613,1.188),(.658,1.102,.931)),
        (99,(.561,.582,1.178),(.68,1.043,.876)),
        (108,(.627,.539,1.074),(.722,.989,.815)),
        (114,(.737,.434,.946),(.707,.943,.623)),
        (119,(.821,.39,.839),(.71,.906,.427)),
        (127,(.886,.368,.858),(.703,.882,.488)),
        (134,(.936,.336,.981),(1.246,.863,.969)),
        (140,(.974,.294,1.216),(2.059,.21,1.416)),
        (148,(.984,.126,1.373),(2.221,-1.271,1.952)),
        (159,(1.102,-.113,1.433),(2.551,-1.769,1.964)),
        (171,(1.211,-.383,1.492),(2.34,-1.736,2.036)),
        (180,(1.336,-.621,1.561),(2.248,-1.764,2.071))],
       [(1,32),(17,27),(32,29),(45,31),(64,39),(78,44),(91,45),(94,42),(103,42),
        (115,38),(127,37),(142,27),(151,35),(166,47),(180,58)],.0049,.941,612)


def phone():
    from modern8_inpatient import lead
    wall=M("8 Telephone",(.091,.077,.066),rough=.344)
    charcoal=M("8 Standard",(.046,.041,.039),rough=.247)
    silver=steel()
    cord=rubber()
    mark=M("8 Hotline",(.851,.717,.536),rough=.742)
    ruby=M("8 Ruby",(.311,.013,.017),emit=(1.,.017,.003),emit_strength=.124)
    lamp_keys=[(1,.0)]+[(f+u,z)for f in (8,18,44,55,84,93)
        for u,z in ((-1,.0),(0,9.),(5 if f!=93 else 3,7.8),(6 if f!=93 else 4,.0))]
    glow(ruby,lamp_keys)
    base=empty("8 PBX",(.693,1.15,.79))
    base.rotation_euler.z=-.034
    box("8 Shell",(.302,.269,.056),(.0,.0,.033),wall,.018,parent=base)
    box("8 Slope",(.294,.246,.047),(.0,.0,.063),charcoal,.016,(-12,0,0),base)
    for s in (-1,1):
        for y in (-.118,-.038):
            box("8 Saddle",(.041,.017,.041),(.099*s,y,.115),wall,.007,parent=base)
        box("8 Rub",(.061,.169,.014),(.091*s,.0,.008),cord,.004,parent=base)
    for j in range(4):
        for i in range(3):
            x=-.028+.033*i
            y=.005+.028*j
            z=.098-.206*y
            box("8 Key",(.027,.022,.019),(x,y,z),mark if i else wall,.003,(-12.,0,0),base)
    box("8 Holder",(.064,.061,.009),(.099,.047,.081),mark,.004,(-12,0,0),base)
    print_on("8 Print","411",(.099,.047,.087),.024,charcoal,(-12,0,180),base)
    for i in range(4):
        box("8 Line",(.03,.017,.009),(-.094,.0+.023*i,.092-.005*i),
           ruby if i==0 else wall,.004,(-12,0,0),base)
    rod("8 Ring",(-.056,-.136,.044),(-.056,-.14,.044),.011,ruby,16,parent=base)
    bounce((.653,.986,.846),(.621,1.077,.861),(1.,.026,.004),
            [(f,z*.053) for f,z in lamp_keys],.046)
    # Shifting cradle belatedly bottoms against a raised paper clip.
    key(base,"location",[(1,(.693,1.15,.79)),(89,(.693,1.15,.79)),(94,(.698,1.124,.804)),
                       (98,(.703,1.117,.791)),(102,(.703,1.119,.79))])
    key(base,"rotation_euler",[(1,(.0,.0,-.034)),(89,(.0,.0,-.034)),(93,(-.091,.014,.031)),
                      (98,(.023,.011,.059)),(101,(.0,.0,.061))])
    receiver=empty("8 Handset")
    rail=[(-.103,.0,.011),(-.067,.002,.021),(.019,.0,.023),(.067,.002,.021),(.103,.0,.011)]
    wire("8 Bridge",rail,.018,wall,receiver)
    box("8 Spine",(.191,.031,.023),(.0,.0,.027),wall,.011,parent=receiver)
    for s in (-1,1):
        x=s*.107
        rod("8 Earpiece",(x,.0,-.024),(x,.0,.022),.036,wall,22,.031,receiver)
        ring("8 Seam",(x,.0,-.014),.035,.0017,cord,parent=receiver)
        rod("8 Speaker",(x,.0,-.026),(x,.0,-.024),.031,charcoal,24,parent=receiver)
        for k in range(9):
            t=tau*k/9.
            rod("8 Hole",(x+.021*cos(t),.022*sin(t),-.029),(x+.021*cos(t),.022*sin(t),-.025),
              .003,cord,7,parent=receiver)
    cord_tip=V((.132,.0,.0))
    poses=[(1,(.691,1.071,.917),(.0,.0,-.032)),(89,(.691,1.071,.917),(.0,.0,-.032)),
       (93,(.696,1.04,.939),(-.16,.07,.044)),(96,(.698,1.016,.967),(-.32,.17,.089)),
       (99,(.703,.991,.954),(-.41,.238,.017)),(103,(.711,.942,.898),(-.914,.364,.041)),
       (109,(.738,.876,.735),(-1.46,.672,.074)),(117,(.736,.799,.414),(-1.851,1.17,.131)),
       (121,(.747,.824,.367),(-2.37,1.317,.317)),(127,(.791,.947,.483),(-2.91,1.639,.484)),
       (130,(.791,.91,.495),(-2.63,1.741,.439)),(136,(.734,.814,.414),(-2.471,1.398,.417)),
       (151,(.794,.931,.4),(-2.447,1.658,.335)),(168,(.782,.879,.391),(-2.313,1.529,.314))]
    points=[]
    for f in range(1,181):
        tone=H.keyed(lamp_keys,f)
        jiggle=.00034*tone*sin(2.41*f)
        x,y,z=H.keyed([(i,p)for i,p,r in poses],f)
        ax,ay,az=H.keyed([(i,r)for i,p,r in poses],f)
        receiver.location=x,y,z+jiggle
        receiver.rotation_euler=ax,-ay+jiggle*3.,az
        receiver.keyframe_insert("location",frame=f)
        receiver.keyframe_insert("rotation_euler",frame=f)
        points.append(receiver.location.copy()+receiver.rotation_euler.to_quaternion()@cord_tip)
    # Cord attached at the weighted end. Post-drop oscillation dissipates
    # faster than the rotation about its own axis.
    lead("8 Cable",[(.848,1.128,.831),(.874,1.087,.816),(.883,1.01,.81),
      [V((.897,.954,p.z*.26+.54)) for p in points],
      [V((p.x+.067,.886,p.z-.069))for p in points],points],cord,.007)
    wire("8 Coils",[(.876+.013*cos(i*1.073),1.104-.00103*i,.806+.012*sin(i*1.073))
       for i in range(96)],.0029,cord,smooth=False)



def ministry():
    hide("dm_phone","dm_handset","ev_deskdoc","ev_penpot","ev_phone_led","ev_blamp","ev_drawer_out")
    ivory=M("8 Stock",(.681,.63,.49),rough=.841)
    black=M("8 Ink",(.031,.037,.043),rough=.517)
    red=M("8 Seal",(.351,.031,.014),rough=.737)
    navy=M("8 Copy",(.04,.072,.127),rough=.793)
    glue=M("8 Buckram",(.18,.118,.044),rough=.591)
    brass=M("8 Gold",(.426,.279,.107),rough=.391,metal=.784)
    glass=M("8 Green",(.026,.127,.061),emit=(.031,.199,.068),emit_strength=.47,
            rough=.227,metal=.146)
    bulb=M("8 Filament",(.71,.581,.33),emit=(1.,.553,.143),emit_strength=5.,rough=.243)
    # Banker's lamp. Pins at both ends of the shade and a little brass
    # switch chain whose swing starts after the first tremor reaches it.
    x,y=-.619,1.488
    rod("8 Base",(x,y,.791),(x,y,.814),.124,brass,43,.096)
    rod("8 Base",(x,y,.814),(x,y,.848),.071,brass,41,.031)
    rod("8 Stem",(x,y,.849),(x,y,1.088),.014,brass)
    for i in [-1,1]:
        wire("8 Bracket",[(x,y,.902),(x+i*.119,y,.953),(x+i*.168,y,1.109),
               (x+i*.176,y,1.171),(x+i*.141,y,1.176)],.008,brass)
        sphere("8 Nut",(x+i*.174,y,1.176),.018,brass)
    def shade(u,v):
        t=pi*(v-.17)
        return x+.288*(u-.5),y+.095*cos(t),1.153+.079*sin(t)
    profile("Shade",glass,shade,24,41,None,.006)
    for end in (.0,1.):
        piping("Green",brass,shade,[(end,k/24) for k in range(25)],.003,None)
    rod("8 Hot",(-.742,y,1.155),(-.493,y,1.155),.031,bulb,18)
    chain=empty("8 Chain",(x-.133,y,1.137))
    wire("8 Pull",[(.0,.0,.0),(.0,.0,-.17)],.0017,brass,chain)
    for j in range(18):
        sphere("8 Bead",(.0,.0,-.01*j),.0037,brass,parent=chain)
    sphere("8 Finial",(.0,.0,-.18),.011,brass,parent=chain)
    key(chain,"rotation_euler",[(f,(.022*cos(f*.417),(.062+.611*exp(-.024*(f-94))
         if f>94 else .043)*sin(f*.31+.821),.0))for f in range(1,181,3)])
    pulses=[(1,14.),(54,13.),(88,14.),(92,1.),(93,.517),(95,16.),(98,.7),(105,17.),(107,10.),
              (109,17.),(116,9.),(126,12.),(166,13.),(175,.17)]
    bounce((x,y,1.106),(x+.016,y-.091,.812),(1.,.554,.247),pulses,.181,True)
    glow(bulb,[(k,p*.703)for k,p in pulses])
    glow(glass,[(k,p*.031)for k,p in pulses])
    # A cup of hot coffee was dropped with the lacquer pen pot. The
    # coffee lies up against the loose papers and wets their corners.
    linen=M("8 Ceramic",(.281,.407,.387),rough=.244)
    coffee=M("8 Coffee",(.077,.021,.006),rough=.124,spec=.81)
    p=empty("8 Cup",(-.267,1.327,.848))
    p.rotation_euler=(1.51,-.049,-.461)
    rail_mug=rail("8 Cup",[(0,0,z,w,w) for z,w in
        [(0.,.001),(.0,.037),(.002,.041),(.101,.051),(.109,.05),(.109,.046),
         (.103,.046),(.016,.036),(.011,.032),(.01,.001)]],linen,37)
    rail_mug.parent=p
    ring("8 Handle",(.052,.0,.07),.033,.009,linen,V((.0,1.,.0)),p)
    ring("8 Burn",(.0,.0,.083),.045,.003,coffee,parent=p)
    for j in range(21):
        size=.157 if j==0 else .047*abs(cos(j*5.3))**2.41+.004
        ox=0. if j==0 else .16*sin(8*j)
        oy=.022 if j==0 else .117*cos(j*9.13)
        sphere("8 Stain",(-.263+ox,1.219+oy,.794),size,coffee,(1.,.763,.0021/size))
    # Cabinet case, with a drawn sun, a fading date stamp and a little
    # house instead of a newscaster's name. It faces the chair.
    child=empty("8 Frame",(-.819,1.686,.897))
    child.rotation_euler=(.096,.0,-1.676)
    box("8 Walnut",(.274,.027,.218),(.0,.0,.0),glue,.003,parent=child)
    box("8 Photo",(.248,.001,.195),(.0,-.014,.0),ivory,.001,parent=child)
    ring("8 Sun",(.065,-.016,.055),.021,.0037,brass,V((0,1,0)),child)
    wire("8 House",[(-.084,-.017,-.052),(-.084,-.017,.004),(-.031,-.017,.057),
           (.031,-.017,.004),(.031,-.017,-.049),(-.084,-.017,-.052)],.0034,red,child,False)
    print_on("8 Crayon","DAD",(.068,-.018,-.038),.041,navy,parent=child)
    # Copies of the withdrawal notice scattered under the desk and face
    # up on the blotter. A single glass weight in the corner holds one down.
    rng=Random(331)
    for i,(x,y,z,yaw) in enumerate([(-.327,.127,.036,.547),(-.973,.36,.013,-.273),
          (-1.216,.072,.024,.107),(.284,.002,.024,-.19),(.241,1.391,.834,.124),
          (.396,1.51,.857,-.616),(.119,1.277,.879,-.112)]):
        row=empty("8 File",(x,y,z))
        row.rotation_euler.z=yaw
        box("8 File",(.249,.341,.019),(.0,.0,.0),[navy,glue,red][i%3],.004,parent=row)
        box("8 Page",(.217,.307,.011),(.006,.001,.012),ivory,.001,parent=row)
        print_on("8 State","OFFICE    /    %03d"%(31+i),(.0,.104,.018),.019,black,(0,0,0),row)
        print_on("8 Order","WITHDRAWN",(.014,-.041,.0189),.021,red,(0,0,-13),row)
        for j in range(8):
            w=rng.uniform(.077,.193)
            box("8 Text",(w,.002,.0005),(w*.5-.094,.067-.009*j,.018),black,0,parent=row)
        for j in range(3):
            box("8 Fold",(.015,.061,.006),(-.111,-.081+j*.083,.017),brass,.001,parent=row)
    # The top sheet catches the first gust and comes out from under the
    # brass clip. The front edge curls on itself as the paper turns.
    for i in range(6):
        leaf=empty("8 Copy")
        def curl(u,v):
            return (u-.5)*.211,(v-.5)*.29,.004*sin(12*u+4*v+i)+.017*v**7
        page=profile("Curl",ivory,curl,18,24,leaf,.001)
        page.data.materials.append(red if i%2 else navy)
        for poly in page.data.polygons:
            if poly.index//18==20 or poly.index//18 in (7,10,13) and 2<poly.index%18<14:
                poly.material_index=1
        page.shape_key_add(name="Flat")
        rise=page.shape_key_add(name="Dog ear")
        for pt in rise.data:
            x0,y0,z0=pt.co
            pt.co.z+=.045*sin(y0*19.37+.41*i)+.021*cos(x0*19.47+y0*7.03)
        on=91+i*3
        key(rise,"value",[(1,.0),(on,.0),(on+5,.961),(on+16,.23),(on+24,.981),(on+33,.334)])
        x=-.066+.068*(i%2)
        y=1.529-.019*i
        z=.811+.005*i
        key(leaf,"location",[(1,(x,y,z)),(on,(x,y,z)),(on+6,(x+.171,y-.077,z+.144)),
           (on+13,(x+.482+.021*i,y-.278,z+.347)),(on+22,(x+1.127-.136*i,y-.626,z+.266)),
           (on+37,(x+1.717-.192*i,y-.884,z-.18)),(on+58,(x+2.311-.277*i,y-1.211,.147)),
           (on+69,(x+2.476-.26*i,y-1.312,.076))])
        key(leaf,"rotation_euler",[(1,(.0,.0,-.361+.087*i)),(on,(.0,.0,-.361+.087*i)),
           (on+8,(.671,.116,.417)),(on+18,(2.073,-.437,.511+i*.416)),
           (on+47,(3.48,.536,-.436*i)),(on+65,(6.241,.036,-.812*i))])


def direct(tid,s,scene,actors,n):
    ministry()
    phone()
    bounce((-.879,2.427,2.079),(-.174,1.236,.906),(.419,.724,.963),73.,1.217,True)
    bounce((.541,.137,1.632),(.613,1.13,.851),(.397,.657,1.),28.64,.946)
    bounce((-.891,-.841,1.779),(-1.281,.157,.063),(.893,.641,.343),17.,.791,True)
    bounce((1.161,.896,.791),(.696,.913,.647),(1.,.513,.264),6.934,.431)
    bounce((.267,.714,.619),(.669,.897,.392),(.357,.649,.963),
        [(1,3.411),(83,2.811),(91,1.971),(101,1.241),(109,8.437),(129,13.447),
         (139,7.416),(148,.131)],.498)
    bounce((.347,.161,1.071),(1.83,.739,.487),(1.,.537,.284),19.331,1.046)
    bounce((1.57,-1.162,2.411),(2.691,-1.799,1.493),(.464,.681,.911),
       [(1,.641),(118,.61),(122,7.),(135,12.),(145,7.),(171,8.)],.791)
    bounce((.231,2.588,1.911),(.013,.879,.817),(1.,.561,.149),
       [(1,.0),(89,.0),(91,207.),(95,49.),(103,28.),(114,.0)],.343,True)
    exposure(scene,[(1,.241),(22,.313),(46,-.231),(67,-.191),(84,-.329),(92,-.503),
           (104,-.384),(116,.29),(130,.271),(148,-.084),(163,-.163),(180,-.063)])
    focus(scene,[(1,1.182),(19,1.614),(37,1.969),(59,1.34),(75,.81),(92,.614),
             (103,.55),(118,.681),(129,.655),(145,1.965),(158,2.117),(180,1.536)],4.478)

