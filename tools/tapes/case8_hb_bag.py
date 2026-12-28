"""The red sack. A quay newsreel preserved in a tinsmith's envelope.

Camera on the sorting side of a sunken mail counter. The bundle for
inspection is on the bench in front of the outer, laced mail sack.
Only the slip whose corner was burnt in an oven has its flap free.
"""
from case8_paper import *
from period8_tools import bind
from period8_tailor import fit
from performance8 import triad
import cast_geo8 as G

TOP=.91
BATCH=.072
BAND=TOP+.094
TIE=-.014
CROSS=BATCH-.006


def prepare(tid,s):
    luc=dict(identity=6,expression="dread",cut="short04",hat=False,
        beats=[[1,.24],[31,.1],[46,.27],[68,.36],[100,.41],[109,.33],[131,.52],[161,.83],
               [208,.29],[234,.67],[251,.79],[270,.54]],
        blink=[17,47,102,143,186,228,261],
        gaze=[[1,.27,-.56],[12,.43,-.55],[17,-.62,.19],[21,-.54,.21],[29,-.33,.17],[36,.13,-.63],[49,-.45,-.43],
              [57,-.13,-.79],[97,.06,-.73],[143,.19,-.81],[182,-.04,-.74],[215,.14,-.83],
              [234,.05,-.91],[251,-.25,-.15],[259,-.16,.21],[270,.04,.21]],
        gripR=[[1,.95],[79,.95],[100,.986],[128,.94],[226,.95],[258,.962]],
        gripL=[[1,.301],[10,.301],[17,.106],[29,.26],[44,.071],[72,.047],[101,.06],[118,.11],[137,.31],[176,.243],[245,.23],[270,.29]])
    sounds=[[1,"quay engine wash, morning rigging and a bicycle going over cobbles"],
            [10,"brushed canvas handle springs free"],[17,"a short ship whistle"],[41,"paper crushed under the left hand"],
            [63,"box camera set down on the mail counter"],[78,"steel slides into the loop"],
            [96,"string tightening"],[102,"the string parts"],[107,"wooden handle knocks once"],
            [113,"first letters turn loose"],[129,"a second, louder flutter"],
            [146,"top envelope slides over flour"],[166,"soft ring of brass in the opened flap"],
            [185,"brass strikes the oak"],[191,"little hop"],[199,"hollow roll across the board"],
            [216,"coin-like chatter settling to silence"],[228,"the bicycle bell at the office door"],
            [254,"a second whistle answers much farther out"]]
    describe(s,stage,"office",luc,"film",
        "Brest • The red sack. A quay newsreel operator stages the untying twice, then finds a wedding ring on the negative.",
        sounds,cuts=[63,146,228],wear=.81,dye="amber",splice_strength=.71)
    s["film"].update(tint="sepia",dark=False,violence=.12)
    s["vhs"].update(clock=False)


def palette():
    M.metalwork()
    global oak,elm,pine,oxide,rust,wool,thread,stamp,post,ash,bran,grey,red,sun,fog,sugar,ribbon,bronze,cards
    oak=noise_mat("Varnished counter",(.063,.022,.008),(.33,.144,.039),6,.4,.085,(.66,14,27),.00029)
    elm=noise_mat("Window moulding",(.019,.025,.024),(.196,.162,.089),9,.48,.09,(8,5,.62),.00054)
    pine=noise_mat("Mallet head",(.098,.033,.006),(.366,.187,.057),5,.31,.18,(.6,8,13),.00011)
    oxide=noise_mat("Old ship green",(.017,.039,.041),(.17,.231,.194),5,.624,.22,(1,1,3),.00047)
    ash=noise_mat("Rag paper",(.401,.331,.238),(.818,.706,.525),17,.77,.0,(1,1,1),.00011)
    bran=noise_mat("Burnt crust",(.008,.004,.001),(.128,.051,.016),13,.856,0.,(1.1,.64,1),.00017)
    bronze=noise_mat("Brazed band",(.52,.218,.044),(.963,.676,.223),31,.19,.744,(2,2,.5),.000072)
    grey=noise_mat("Thin zinc",(.134,.134,.155),(.397,.371,.352),14,.34,.46)
    thread=cloth("Packing cord",(.229,.119,.045),(.526,.392,.21),.89,.04,.0012)
    wool=cloth("Sea serge",(.011,.019,.026),(.041,.058,.079),thread=.003)
    red=cloth("Oiled post bag",(.074,.005,.007),(.351,.024,.014),.79,.24,.0022)
    ribbon=cloth("Petersham",(.642,.529,.327),(.892,.843,.682),thread=.003)
    rust=noise_mat("Old wire",(.032,.023,.016),(.202,.123,.072),24,.52,.56)
    sugar=noise_mat("Baker's flour",(.381,.339,.268),(.733,.686,.55),39,.93)
    stamp=noise_mat("Post office wax",(.05,.004,.001),(.31,.018,.008),29,.36)
    post=T.L.mat("Iron gall",(.013,.009,.007),rough=.8)
    sun=T.L.mat("Channel sky",(.713,.757,.731),emit=(.72,.8,.98),emit_strength=1.96)
    fog=T.L.mat("Quay",(.203,.258,.264),emit=(.213,.252,.28),emit_strength=1.1)
    cards=[ash,sugar,noise_mat("Letter card",(.312,.246,.191),(.531,.439,.294),23,.8),
           noise_mat("Ships' paper",(.198,.231,.217),(.478,.54,.492),32,.71)]
    T.L.world((.12,.17,.25),.17)


def port():
    # Day seen through three small salt-crusted lights. A cargo boom
    # passes the right-hand pane and takes a little of the light with it.
    plank("Tide",(0,5.21,.09),(17,12,.12),grey)
    plank("Sky",(0,7.77,3.27),(30,.05,16),sun,0)
    for j in range(12):
        x=-4+j*.71;h=.16+((j+3)*7)%31*.03
        plank("Shore office",(x,5.94,h/2),(.91,1.,h),fog)
        rod("Stack",(x-.24,5.64,.87),(x-.24,5.64,1.34+h*.6),.052,fog)
    hull=group("Crossing")
    plank("Sheer",(0,0,.32),(3.6,.43,.55),M.deep,g=hull)
    plank("Wheelhouse",(.12,0,.804),(1.05,.36,.53),grey,g=hull)
    for j in range(5):
        plank("Lights",(-.253+j*.182,-.191,.92),(.147,.018,.18),M.deep,g=hull)
    stick(rod("Funnel",(-.54,0,.54),(-.51,.0,1.54),.138,rust),hull)
    for j in range(2):
        stick(rod("Masts",(1.1-j*2.38,0,.39),(1.1-j*2.38,0,2.81-j*.27),.024,rust),hull)
    stick(hose("Aerial",rust,.006,[(-1.28,0,2.51),(-.55,0,2.36),(1.1,0,2.79)]),hull)
    animate(hull,"location",[(1,(-.1,3.79,.22)),(132,(.46,3.79,.187)),(270,(1.23,3.79,.211))])
    for j in range(4):
        x=-1.36+j*.893
        plank("Mullion",(x,1.48,1.53),(.094,.22,1.83),elm,.012)
        plank("Astragal",(x,1.345,1.52),(.123,.088,1.83),oxide,.009)
        if j<3:
            for u in [.295,.59]:
                plank(" glazing bar",(x+u,1.47,1.51),(.027,.104,1.72),oxide)
    for z in [.88,1.29,1.94,2.28]:
        plank("Transom",(0,1.469,z),(3.4,.15,.061),elm,.006)
    for h,z in [(2.,.0),(1.,2.71)]:
        plank("Lintel",(0,1.56,z),(4.,.21,h),oxide)
    for sign in [-1,1]:
        plank("Tongue and groove wall",(sign*1.47,.33,1.21),(.18,2.46,3.),elm)
        for i in range(10):
            plank("Mail crate",(sign*1.21,.091+.13*i,1.09),(.34,.129,1.424),oak)
        for i in range(5):
            plank("Shelf",(sign,.631,.94+.224*i),(.37,1.26,.037),elm)
            for j in range(5):
                plank("Spine",(sign,.148+.2*j,.845+.222*i),(.23,.177,.142),cards[(i*j)%4])
        for x,z in [(.057,1.94),(.677,1.298)]:
            eye=.893*sign
            rod("Hanger",(eye,.62,z+.058),(eye,.62,z+.17),.011,rust)
            rod("Return",(eye,.613,z+.161),(1.107*sign,.613,z+.161),.012,rust)
            stick(M.ring("Mooring",(eye,.628,z),.068,.007,M.brass),None)
    plank("Floor",(0,0,-.043),(5,5,.082),elm)
    plank("Counter faces",(0,-.078,.394),(1.84,.821,.812),oxide)
    for i in range(7):
        y=.275-i*.127
        plank("Old sorting board",(0,y,TOP-.034),(1.921,.1264,.068),oak,.001)
        for x in [-.462,.435]:
            rod("Flush pin",(x,y,TOP-.002),(x,y,TOP+.00022),.0034,M.rusted)
    # Prominent scores and flour within the landing area.
    rnd=random.Random(322)
    for j in range(79):
        x=rnd.uniform(-.414,.446);y=rnd.uniform(-.362,.279)
        plank("Scratch",(x,y,TOP+.000069),(rnd.uniform(.007,.118),.00061,.000052),pine if j%3 else elm,turn=rnd.uniform(-9,7))
    for j in range(40):
        x=.13+j*.0041
        plank("Baker's tally",(x,-.29,TOP+.0002),(.00083,.013,.00018),post,turn=65 if j%5==4 else 17)
    for j in range(139):
        x=rnd.gauss(.017,.076);y=rnd.gauss(-.243,.014)
        T.L.ball("Flour",rnd.uniform(.0001,.00116),(x,y,TOP+.00027),sugar,subdiv=1,scale=(1.,1.5,.54))


def bag():
    # The sack itself is still threaded shut. Numbered postal clips
    # at the handles, and the turn of a worn canvas gusset.
    pouch=group("Poste maritime",(.454,-.01,TOP),rot=(0.,0.,14))
    def crimp(p,j,t):
        x,y,z=p
        fold=(.004+.008*max(0,j-4)/4)*sin(13*t+z*2.7)+.004*sin(t*7-17*z)
        return x+fold*cos(t)-.014*j/8,y+fold*sin(t)+z*.053,z+.003*cos(t*6)*min(1.,j)
    sack=oval("Post sack",[(.173,.121,.002),(.193,.128,.012),(.194,.132,.037),
        (.18,.121,.106),(.17,.093,.157),(.152,.075,.208),(.133,.046,.224),
        (.119,.024,.243),(.127,.026,.269),(.109,.017,.268)],red,pouch,88,crimp)
    for j in (1,6,7,8):
        line=[sack.data.vertices[88*j+i%88].co for i in range(89)]
        stick(hose("Seam",ribbon if j==7 else post,.0023,line,False),pouch)
    for i in range(13):
        x=-.112+i*.018
        stick(hose("Lacing",thread,.0026,[(x,.037,.244),(x,.004,.277),(x+.01,-.023,.25)]),pouch)
    for x in [-.106,.086]:
        loop=stick(hose("Handles",red,.016,[(x,-.026,.234),(x-.026,-.056,.301),
            (x+.018,.031,.329),(x+.03,.043,.245)]),pouch)
        if x<0:
            animate(loop,"location",[(1,(.0,.0,-.007)),(9,(.0,.0,-.007)),(14,(.0,.0,.003)),
                                      (18,(.0,.0,-.001)),(23,(.0,.0,.0))])
    stick(box("Docket",(.167,.002,.092),(0,-.127,.102),ash,.001,(15,0,0)),pouch)
    stick(text("BREST",(0,-.131,.124),.044,post,(105,0,0),"OldStandard-Bold"),pouch)
    stick(text("DOVER  /  40",(0,-.144,.083),.017,post,(105,0,0)),pouch)
    for j in range(7):
        plank("Forms",(-.438,-.134,TOP+j*.007+.0035),(.244,.216,.007),cards[j%4],turn=4-j*.7)
    for x in (-.514,-.389):
        rod("Twine reel",(x,-.121,TOP+.053),(x,-.121,TOP+.168),.028,pine,40)
        for i in range(18):
            ring("Spun cord",(x,-.121,TOP+.061+i*.0052),.034+(i%5)*.0003,.003,thread,"XY")


def signature(g,x,y,z):
    def run(*points):
        stick(hose("L. Moreau",post,.00048,[(x+u*.00111,y+v*.00117,z) for u,v in points]),g)
    run((1,4),(6,2),(13,9),(16,18),(12,16),(7,4),(1,0),(7,1),(13,-2),(20,1))
    run((16,2),(17,1))
    run((21,0),(27,17),(27,1),(37,16),(32,0),(37,6))
    run((38,7),(35,1),(40,0),(43,5),(41,8),(38,7),(43,5),(46,8),(44,0),(48,7),(51,5))
    run((50,3),(55,4),(56,7),(52,7),(49,2),(53,0),(58,4),(63,7),(61,2),(57,1),(63,7),(62,0),(68,6))
    run((68,6),(67,0),(73,4),(74,7),(71,0),(86,4))
    run((75,-1),(32,-4),(27,-2),(56,-3),(91,-5))


def letter(j):
    g=group("Envelope %02d"%j)
    main=j==39
    front=cards[[2,3,1,0,0][j%5]]
    w=.098;d=.054
    rim=[(-w,-d,0),(w,-d,0),(w,d,0),(-w,d,0)]
    if main:
        rim=[(-w+.019,-d,0),*rim[1:],(-w,-d+.026,0)]
        for k in range(1,17):
            a=pi*k/34; x=-w+sin(a)*.019+.002*sin(a*17); y=-d+cos(a)*.027+.001*cos(a*23)
            rim.append((x,y,0))
        dark=rim[4:]+[rim[0]]
        frayed=[(x+.0032+.0006*sin(271*x),y+.0029,.00031) for x,y,z in dark]
        flat("Scorched crumb",[(x,y,.00028) for x,y,z in dark]+frayed[::-1],bran,0.,g)
        stick(hose("Burnt edge",post,.00037,[(x,y,.00062) for x,y,_ in dark],False),g)
        for k,p in enumerate(frayed):
            stick(T.L.ball("Crust",.00063+.0003*sin(k),p,bran,subdiv=1,scale=(.71,1.48,.5)),g)
    flat("Letterpress",rim,front,.00222,g)
    if j<31:return g
    # Fold and gluing line. The opened letter has a lifted mouth on
    # the camera side, with a real cavity to hold the brass band.
    stick(hose("Thumb crease",grey,.00018,[(-.096,.051,.0003),(-.034,.017,.00028),
                 (.014,.013,.00021),(.095,.051,.0003)]),g)
    if main:
        # An opened throat. The turn of the lip throws a thin shadow
        # across the band. It is free of the seal on the address side.
        vv=[];ff=[]
        for row in range(7):
            t=row/6
            for i in range(19):
                u=i/9-1
                width=.091-.007*t
                y=.053-t*(.048-.012*u*u)
                h=.00052+(.014-.009*u*u)*sin(t*pi*.5)
                vv.append((u*width,y,h))
                k=len(vv)-1
                if i*row:ff.append((k-20,k-1,k,k-19))
        leaf=stick(mesh("Unsealed flap",vv,ff,front),g)
        leaf.data.polygons.foreach_set("use_smooth",[True]*len(ff))
        leaf.modifiers.new("Glue line","SOLIDIFY").thickness=.00043
        stick(hose("Gum",ash,.00041,vv[-19:],False),g)
    signature(g,-.066,-.026,.00062)
    place="DOVER" if main else ["HALIFAX","DOVER","NANTES","BREST","LORIENT"][j%5]
    if main:
        name=mark(g,place,(-.046,.026,.0117),.0154,post,"OldStandard-Bold")
        name.rotation_euler=(radians(-12.),radians(-3.4),0.)
        # The cancellation stops at the lip, then resumes on the back.
        return_mark=mark(g,"1919",(.052,.026,.0112),.009,post,"OldStandard-Bold")
        return_mark.rotation_euler=(radians(-12.),radians(4.),0.)
    else:
        mark(g,place,(-.047,.032,.00064),.0154,post,"OldStandard-Bold")
        mark(g,"L. MOREAU",(-.046,.018,.0006),.0097,post,"SpecialElite-Regular")
        mark(g,"1919",(.058,.024,.00064),.008,post,"OldStandard-Bold")
    for r in [.014,.0166]:
        stick(ring("Cancellation",(.058,.024,.00063),r,.00044,post,"XY"),g)
    for i in range(4):
        stick(hose("Postmark",post,.0003,[(.066+k*.004,.019+i*.003+.0016*sin(k),.00066) for k in range(8)]),g)
    x=.068;y=-.025
    stick(rod("Seal",(x,y,.0003),(x,y,.00166),.0132,stamp,25),g)
    stick(ring("Seal lip",(x,y,.00171),.0101,.00089,stamp,"XY"),g)
    mark(g,"M",(x,y,.00184),.0134,M.rusted,"OldStandard-Bold")
    return g


def release(j,f):
    # Three loose dispatches ride down the face of the packet. The
    # downward pitches, bounces and lateral fans are timed separately.
    pre=(.0019*sin(17*j),BATCH+.0019*sin(5*j),TOP+.00234*(j+1))
    turn=1.29*cos(j*4)
    if j<37:
        t=key(f,(103+j%4,0.),(128+j%5,1.))
        p=V(pre)+V((.016*sin(.67*j)*t,-.014*((j/37.)**4)*t,0.))
        return p,(0.,0.,turn+sin(.66*j)*6.7*t)
    ofs=(j-37)
    x=[-.128,.116,-.007][ofs]
    y=[-.077,-.071,-.167][ofs]
    angle=[13,-9,-4][ofs]
    at=[111,106,117][ofs]
    land=at+[28,35,41][ofs]
    fz=TOP+[.00269,.00324,.0086][ofs]
    p=path(f,(at,pre),(at+7,(x*.32,BATCH-.061,pre[2]+.015)),
           (land-10,(x*.88,y+.04,TOP+.037)),(land-3,(x*.97,y+.008,fz+.0082)),(land,(x,y,fz)),
           (land+2,(x,y-.002,fz+.00131)),(land+5,(x,y-.003,fz)))
    ang=path(f,(at,(0,0,turn)),(at+8,(13.,x*107,angle*.51)),(land-11,(24.,-x*47,angle*1.28)),
             (land-3,(6.,0,angle)),(land,(0.,0,angle)),(land+3,(1.1,0.,angle)),(land+5,(0.,0.,angle)))
    return p,ang


def letters():
    for j in range(40):
        g=letter(j)
        scripted(g,[(f,*release(j,f)) for f in ([1,103,111,128,135,270] if j<37 else range(104,168))])
    # A brass wedding band. Pitched out of the mouth of the one open
    # letter and precessing on the bench as it settles. Radius 11 mm.
    jewel=group("Ring for M.")
    oval("Turned brass",[(.0091,.0091,-.00214),(.0107,.0107,-.00214),(.0113,.0113,-.00168),
            (.0115,.0115,.00135),(.0109,.0109,.00216),(.0091,.0091,.00216),
            (.00868,.00868,.00177),(.00868,.00868,-.00167),(.0091,.0091,-.00214)],bronze,jewel)
    for z in [-.00167,.00168]:
        stick(ring("Beading",(0,0,z),.01111,.00032,bronze,"XY"),jewel)
    rows=[]
    for f in range(110,236):
        if f<174:
            p,a=release(39,f)
            v=path(f,(159,(.019,.011,.00298)),(166,(.019,-.006,.0034)),(173,(.022,-.051,.0098)))
            p+=Euler(tuple(radians(x) for x in a)).to_matrix()@v
            ang=(a[0]+key(f,(166,0),(173,35.)),a[1],a[2])
        else:
            q=key(f,(174,37),(182,71),(191,89),(202,62),(212,32),(221,7),(228,0))
            angle=key(f,(174,-4),(184,7),(191,56),(203,182),(213,386),(226,890),(230,970))
            p=path(f,(174,(.011,-.226,0)),(183,(.008,-.251,0)),(188,(.006,-.26,0)),(193,(-.004,-.264,0)),
                (201,(-.026,-.266,0)),(215,(-.037,-.262,0)),(226,(-.041,-.26,0)))
            p.z=TOP+.0003+.0115*sin(radians(q))+.00216*abs(cos(radians(q)))+key(f,(174,.009),(185,0),(188,.0037),(191,0),(194,.00165),(198,0))
            ang=(q,0.,angle)
        rows.append((f,p,ang))
    scripted(jewel,rows)


def blade_angle(f):
    return path(f,(1,(8.,-1.,17.)),(11,(4.,-3.,13.)),(21,(-9.,-19.,-11.)),
                  (26,(-6.,-21.,-19.)),(38,(2.,-6.,-13.)),(59,(0.,0.,0.)))


def knife(f):
    return path(f,(1,(-.327,.201,TOP+.051)),(11,(-.299,.174,TOP+.072)),
        (19,(-.241,.131,BAND+.063)),(27,(-.216,.101,BAND+.168)),
        (34,(-.242,.11,BAND+.138)),(48,(-.245,.092,BAND+.057)),(62,(-.211,.074,BAND+.039)),
        (78,(-.191,CROSS,BAND+.017)),(88,(-.161,CROSS,BAND+.018)),(96,(-.164,CROSS,BAND+.026)),
        (102,(-.176,CROSS,BAND+.041)),(111,(-.221,.078,BAND+.111)),(126,(-.234,.129,BAND+.149)),
        (181,(-.221,.153,BAND+.201)),(227,(-.27,.133,BAND+.206)),(241,(-.265,.147,BAND+.197)),
        (270,(-.253,.196,BAND+.128)))


def steel():
    q=group("Mail opener")
    stick(rod("Antique grip",(-.075,0,0),(.081,0,0),.0142,pine,30),q)
    for x in [-.073,.068,.076]:
        stick(rod("Collar",(x-.003,0,0),(x+.003,0,0),.0154,M.brass,24),q)
    for x in [-.049,.052]:
        stick(rod("Rivet",(x,-.01467,0),(x,.01467,0),.0025,bronze),q)
    blade=[(.079,-.0017,-.009),(.172,-.0017,-.009),(.194,0,.001),(.176,0,.01),(.081,0,.011)]
    flat("Blade",blade,M.brushed,.0018,q)
    flat("Honed edge",[(.08,-.0016,.005),(.181,-.0008,.003),(.194,0,.001),(.176,0,.01),(.081,0,.011)],M.chrome,.0004,q)
    scripted(q,[(f,knife(f),blade_angle(f)) for f in range(1,271)])


def twine():
    # Two strands under load. Both ends travel on the rebound, so
    # the loop does not dissolve when the steel catches it.
    for s in (1,-1):
        rows=[]
        for f in [1,77,90,97,102,104,107,112,119,127,134,143]:
            spring=key(f,(1,0.),(102,0.),(107,.62),(114,1.))
            fall=key(f,(1,0.),(111,0.),(132,1.))
            h=key(f,(1,.031),(87,.031),(97,.039),(102,.052),(108,.076),(114,.062),(119,.059),(131,0.))
            width=.058+(.076 if s<0 else .059)*spring
            unwind=key(f,(114,0.),(120,.35),(127,.84),(132,1.))
            tx=TIE+s*.04*spring-.044*fall
            vert=[(TIE,CROSS,.0002+TOP),(TIE,CROSS+s*.061,TOP+.002),
                  (TIE,CROSS+s*(.063+unwind*.014),TOP+.079-.064*fall),
                  (TIE-.013*fall,CROSS+s*(.06+.057*spring),BAND-.001-.087*fall),
                  (TIE+s*.003-.026*fall,CROSS+s*(.025+.083*spring),BAND+.001-.093*fall),
                  (TIE+s*.002-.014*fall,CROSS+s*(.012+.103*spring),BAND+h*.57-.091*fall),
                  (tx,CROSS+s*width*spring,BAND+h-.091*fall)]
            rows.append((f,vert))
        for lane in range(2):
            shapes=[]
            for f,pts in rows:
                vv=[];ff=[]
                for j,(x,y,z) in enumerate(pts):
                    for b in range(7):
                        u=b*TAU/7
                        vv.append((x+.00124*cos(u)+.0016*lane,y+.0005*sin(u),z+.00127*sin(u)))
                        if j:
                            i=j*7+b;k=j*7+(b+1)%7
                            ff.append((i-7,k-7,k,i))
                shapes.append((f,vv))
            morph("Flax",shapes,ff,thread,soft=True)
        burr=group("Knot")
        for j in range(3):
            stick(ring("Overhand",(0,.002*s*j,0),.0026+j*.00042,.00113,thread,"XZ"),burr)
        stick(hose("Loose end",thread,.00112,[(0,0,0),(.018,-.007,.003),(.028,.002,.013)]),burr)
        animate(burr,"location",[(f,pts[-1]) for f,pts in rows])


def stage(opts):
    palette()
    port()
    bag()
    letters()
    steel()
    twine()
    source("South light",(-1.204,.826,2.058),(.017,.056,1.05),47.,(1.,.765,.526),.302,.591)
    source("Basin",(.96,1.404,1.722),(.054,.278,1.073),32.,(.551,.747,1.),.615,1.24)
    source("Bench bounce",(-.047,-.846,1.31),(.07,.211,1.305),4.32,(1.,.754,.481),.721,.491,True)
    lamp=source("Reflected lamp",(.364,-.343,1.516),(.012,-.21,.91),3.37,(1.,.891,.691),.087,.452,True)
    animate(lamp.data,"energy",[(1,1.1),(85,2.31),(172,2.41),(192,4.38),(243,.98)])
    return {}


def figure(f):
    lean=key(f,(1,9),(12,11),(22,3),(28,5),(44,16),(79,23),(99,25),(111,18),(137,13),(197,18),(238,23),(261,9),(270,8))
    return blocking(path(f,(1,(.043,.498,.849)),(13,(.052,.491,.839)),(27,(-.006,.511,.867)),(62,(-.029,.492,.841)),(101,(-.06,.495,.842)),
                         (125,(-.039,.49,.849)),(213,(-.012,.485,.825)),(246,(.004,.494,.841)),(270,(.007,.517,.854))),
          lean+.35*sin(f*.151),key(f,(1,13),(12,8),(24,-14),(43,-6),(74,7),(126,-2),(239,2),(270,-11)),
          key(f,(1,14),(10,18),(22,-13),(31,-17),(42,15),(68,-6),(111,-4),(169,11),(238,-13),(260,-39),(270,-41)),
          key(f,(1,21),(12,23),(20,1),(28,2),(49,25),(79,33),(104,35),(121,23),(188,26),(227,19),(238,17),(261,1),(270,-3)),
          key(f,(1,1),(66,-8),(114,4),(194,2),(232,-3),(270,7)),
          {"Left":((.168,.527,.116),14,0.),"Right":((-.205,.439,.116),-9,0.)},
          cant=3.*cos(f*.061))


def hands(side,f,loc,rot):
    if side=="Right":
        spin=Euler(tuple(radians(x) for x in blade_angle(f))).to_matrix()
        pole=path(f,(1,(-.64,.78,-.9)),(21,(-.84,.55,-.61)),(43,(-.95,.42,-.63)))
        return dict(to=knife(f)+spin@V((.0,.091,.038)),direction=spin@V((0,-1,0)),normal=spin@V((0,0,1)),
                    pole=pole,lift=(0,-.077,.0),bend=121.)
    if f<35:
        opening=V((.353,.001,TOP+.331))-tip
        p=path(f,(1,opening+V((-.008,.002,0.))),(9,opening),
             (15,opening+V((.003,.0,.038))),(20,(.312,.136,1.318)),
             (26,(.204,.185,1.238)),(35,(.158,.205,1.105)))
        d=path(f,(1,(.21,-1.,-.06)),(13,(.21,-1.,-.06)),(35,(-.236,-1.,-.114)))
        normal=path(f,(1,(.11,.16,1)),(13,(.11,.16,1)),(35,(.26,0,1)))
        return dict(to=p,direction=d,normal=normal,lift=(0,-.073,0),pole=(.87,.74,-.45),bend=116.)
    p=path(f,(35,(.122,.205,1.087)),
        (46,(.104,.207,1.054)),(98,(.102,.209,1.054)),(111,(.109,.218,1.079)),
        (138,(.18,.251,1.109)),(209,(.134,.257,1.087)),(234,(.119,.213,1.071)),
        (249,(.108,.185,1.059)),(270,(.121,.205,1.067)))
    p+=V((.036,0.,.018))
    # The thumb releases the loose tail just before the string gives.
    p+=path(f,(71,(0,0,0)),(85,(.007,.002,0.)),(101,(.014,.005,.012)),(116,(.008,.002,.016)),(127,(0,0,0)))
    return dict(to=p,direction=(-.236,-1.,-.114),normal=(.26,0,1),
        lift=(0,-.073,0),pole=(.87,.74,-.45),bend=96.)


def uniform(a):
    fit(a,.036,3)
    arm=a["arm"]
    p=arm.data.bones["Head"].head_local*arm.scale.x
    cap=bind(a,"Head","Quay cap",p)
    cap=group("Adjustment",(.001,-.067,.032),cap,(-1.7,-2.45,-2.))
    oval("Sea blue",[(.083,.107,.107),(.086,.111,.113),(.092,.115,.151),
        (.13,.135,.171),(.134,.136,.183),(.121,.122,.194),
        (.042,.041,.214),(.001,.001,.21)],wool,cap,
        shape=lambda v,j,t:(v[0]+.007*sin(t*8)*j/10,v[1]+.004*j/8,v[2]+.003*sin(t*3+.16*j)))
    oval("Drill",[(.089,.115,.123),(.094,.119,.148)],ribbon,cap)
    stick(text("P O S T E",(0,-.119,.136),.018,post,(90,0,0),"OldStandard-Bold"),cap)
    stick(T.L.ball("Pompon",.021,(0,.0,.216),red,subdiv=3,scale=(1.,1.,.73)),cap)


def direct(tid,spec,scene,actors,n):
    global tip
    clear,_,_,posed=G.glove(6,False,"Left")
    d=V((.21,-1.,-.06)).normalized()
    mat=triad(d,-V((.11,.16,1.)).cross(d))
    tip=min((mat@V(v) for v in clear*.097+posed[0]*.903),key=lambda v:v.z)
    a=actors["patient"]
    move(a,n,figure,hands,"The forty names")
    uniform(a)
    scene.view_settings.exposure=.342
    project(scene,n,[
        (1,(-.41,-1.147,1.44),(.041,.314,1.282),40.,1.44,-2),
        (27,(-.389,-1.119,1.48),(.006,.33,1.305),42.,1.438,-1.4),
        (52,(-.297,-1.072,1.51),(-.034,.211,1.189),43.,1.274,-1),
        (62,(-.285,-1.066,1.509),(-.041,.201,1.181),43.,1.235,-.7),
        (63,(-.15,-.383,1.29),(-.054,.064,1.041),53.,.516,2.5),
        (97,(-.131,-.366,1.286),(-.048,.059,1.027),55.,.508,2.),
        (110,(-.139,-.377,1.287),(-.04,.048,1.031),55.,.501,2.),
        (145,(-.127,-.401,1.331),(-.015,-.023,.97),51.,.54,1.1),
        (146,(.012,-.382,1.405),(-.007,-.105,.92),44.,.553,-3.6),
        (162,(.021,-.371,1.374),(-.002,-.13,.928),49.,.502,-3.5),
        (181,(.029,-.388,1.337),(.008,-.197,.922),57.,.457,-1.),
        (207,(.021,-.424,1.261),(-.022,-.244,.922),66.,.387,.7),
        (227,(.013,-.424,1.245),(-.032,-.238,.914),68.,.379,.7),
        (228,(-.194,-.746,1.362),(-.003,.169,1.425),52.,.909,-.6),
        (245,(-.191,-.735,1.36),(-.009,.162,1.447),53.,.893,-.8),
        (270,(-.249,-.789,1.417),(-.05,.311,1.542),57.,1.063,-1.8)],
        .00042,5.9)


def postcast(tid,spec,scene,actors,n):
    # Shape both working curl poses against the 28 mm wooden haft.
    # This is in the wrist's local frame. Its roll and the direction
    # of the blade are linked for the entire reach and recoil.
    actor=actors["patient"]
    hand=bpy.data.objects.get("Fingers • Right")
    if not hand or not hand.data.shape_keys:return
    arm=actor["arm"]
    wrist=arm.data.bones["RightHand"].head_local
    fore=arm.data.bones["RightForeArm"].head_local
    old=triad(wrist-fore,V((0.,-1.,.13)))
    origin=V((0.,.091,.038))
    local=triad(V((0.,-1.,0.)),V((1.,0.,0.)))@old.transposed()
    scale=actor["scale"]
    for name in ("Curl 2","Curl 3"):
        layer=hand.data.shape_keys.key_blocks.get(name)
        if not layer:continue
        for pt in layer.data:
            p=local@((pt.co-wrist)*scale)+origin
            x,y,z=p
            if abs(x)>.073 or y>.054:continue
            radius=sqrt(y*y+z*z)
            if radius<.0001 or radius>.053:continue
            # Turn extended ends of the last two fingers inwards.
            t=max(0,min(1.,(-z-.008)/.027))*max(0,min(1.,(.012-y)/.027))
            a=.46*t
            d=max(.01374, radius*(1.-.14*t))/radius
            p.y=(y*cos(a)-z*sin(a))*d
            p.z=(y*sin(a)+z*cos(a))*d
            pt.co=wrist+local.transposed()@(p-origin)/scale

