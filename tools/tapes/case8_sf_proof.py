"""The proof lamp. A map-room demonstration, two feeds and a shared line.

The two leaves rise to a ridge at the spine. All the typesetting and
overprint follow the paper, and the hands track points on the outer
leaves throughout the reveal. No water apart from the printer's ink.
"""
from case8_paper import *
from performance8 import triad
import cast_geo8 as G


WHO=17
TOP=.868
GLASS=.963
MAP=GLASS+.0018
CX=-.061
CY=.002
FOLD=.077
LENGTH=.154
PRESS=.094
RD=(-.161,-1.,-.264)
LD=(.108,-1.,-.228)
RN=(-.117,-.08,1.)
LN=(.095,.031,1.)


def prepare(tid,s):
    june=dict(identity=WHO,expression="dread",outfit="cardigan",dye=1,
        beats=[[1,.191],[34,.33],[57,.27],[83,.178],[113,.32],[138,.52],
          [159,.601],[182,.36],[199,.59],[223,.64],[243,.83],[269,.51]],
        gaze=[[1,.22,-.78],[12,-.51,-.71],[23,.04,-.73],[35,.04,-.77],[43,.144,-.68],
          [67,.11,-.85],[121,.027,-.78],[143,-.15,-.79],[153,.76,-.46],[176,.67,-.52],
          [201,.71,-.48],[219,.57,-.59],[232,.29,-.63],[238,-.42,-.1],
          [242,-.91,.11],[253,-.69,.14],[267,-.57,.038]],
        blink=[18,32,68,93,139,156,181,213,237,264],
        gripR=[[1,.201],[18,PRESS],[37,PRESS],[217,PRESS],[243,.147],[266,.24]],
        gripL=[[1,PRESS],[160,PRESS],[178,.247],[206,.304],
               [224,PRESS],[239,PRESS],[251,.246],[270,.392]])
    cues=[[1,"rain on the high window, press below running at half speed"],
          [12,"bakery hatch rattles"],[24,"breath through the nose"],
          [29,"tap on a lamp switch"],[32,"lamp ballast wakes up and hums"],
          [47,"right hand returns to tracing paper"],[58,"cut to desk feed, motor adjusts focus"],
          [76,"dry drag of paper over glass"],[89,"waxed cotton sleeve rubs a thumb guard"],
          [108,"backlight at full power, buzz rises"],[121,"the ridge of the paper snaps flat"],
          [139,"last sugar grains slide away"],[151,"first telephone ring, near and hard"],
          [163,"bakelite shivers on the cradle"],[176,"hand releases the proof"],
          [191,"second ring a half beat late, same note from further away"],
          [210,"bell decay in the wall, hard cut to the presentation camera"],
          [227,"a sleeve crosses the telephone cord"],[237,"a knock from the other side of the partition"],
          [250,"June holds her breath"],[267,"press below stops"]]
    describe(s,stage,"home",june,"stream",
        "A London map-room demonstration switches to the proof camera as the red overprint dissolves in a surge of light.",
        cues,cuts=[58,210],packet=212,wear=.56)
    s["vhs"].update(clock=False,violence=.044)


def pigment(m,stops):
    shader=m.node_tree.nodes.get("Principled BSDF")
    for f,rgb,e in stops:
        for ident,value in (("Base Color",(*rgb,1.)),("Emission Color",(*rgb,1.)),("Emission Strength",e)):
            p=shader.inputs.get(ident)
            if p is None:continue
            p.default_value=value
            p.keyframe_insert("default_value",frame=f)


def paint():
    global oak,glass,enamel,tin,brass,leather,iron,biscuit,russet,twist
    global sugar,sky,slate,quartz,mint,hot,low,rain,cloud,peach,trail
    global stock,street,canal,dividers,red,blue,trees,ink,warm,pink,silver,sticky
    M.metalwork()
    oak=noise_mat("Old plan table",(.016,.009,.002),(.281,.087,.019),4,.46,.075,(.31,34.,11.),.0003)
    glass=noise_mat("Clouded opal",(.067,.132,.096),(.412,.532,.345),13,.26,.104)
    enamel=noise_mat("Ivory enamel",(.271,.221,.117),(.823,.681,.408),42,.28,.314)
    leather=noise_mat("Desk mat",(.011,.022,.017),(.054,.132,.071),34,.714,.051,(1,1,8),.00032)
    tin=noise_mat("Metal trim",(.044,.064,.077),(.242,.314,.338),31,.315,.651,(1,.23,18),.00028)
    brass=noise_mat("Antique brass",(.117,.044,.009),(.649,.39,.067),12,.274,.62,(4,.91,7),.00014)
    iron=noise_mat("Iron",(.021,.023,.027),(.083,.082,.076),5,.527,.51)
    biscuit=noise_mat("Endpaper",(.344,.14,.021),(.623,.451,.235),11,.74,.008)
    russet=noise_mat("Postbox red",(.104,.013,.006),(.437,.021,.006),12,.236,.161,(2,2,2),.000073)
    twist=noise_mat("Receiver",(.014,.004,.002),(.129,.021,.01),18,.212,.032,(2,2,2),.000061)
    sugar=noise_mat("Sugar",(.523,.431,.292),(.951,.824,.633),22,.291,.165)
    sky=T.L.mat("Closing time",(.133,.181,.326),emit=(.122,.236,.443),emit_strength=1.33)
    cloud=T.L.mat("Rain",(.039,.088,.127),emit=(.032,.066,.126),emit_strength=1.66)
    rain=T.L.mat("Water on glass",(.153,.341,.466),emit=(.14,.253,.439),emit_strength=1.52)
    hot=T.L.mat("Shop window",(.76,.469,.158),emit=(1.,.439,.071),emit_strength=3.51)
    mint=T.L.mat("Extension",(.221,.929,.476),emit=(.126,.969,.512),emit_strength=2.69)
    low=T.L.mat("Unlit",(.008,.027,.013),rough=.34)
    slate=T.L.mat("Dial",(.005,.009,.015),rough=.26)
    peach=T.L.mat("Numbers",(.877,.751,.521),rough=.33)
    quartz=T.L.mat("Illumination",(.82,.713,.58),rough=.17)
    warm=(.696,.59,.41)
    stock=T.L.mat("Proof paper",warm,rough=.716)
    red=T.L.mat("Rubric",(.329,.048,.016),rough=.78)
    ink=T.L.mat("Lampblack",(.011,.021,.019),rough=.75)
    blue=T.L.mat("Park fence",(.036,.207,.192),rough=.78)
    trees=T.L.mat("Common",(.248,.382,.183),rough=.652)
    dividers=T.L.mat("Fire insurance",(.481,.308,.148),rough=.69)
    silver=T.L.mat("Silver ink",(.208,.137,.089),rough=.69)
    pink=T.L.mat("Parcel",(.664,.403,.289),rough=.69)
    street=T.L.mat("Fine hand",(.327,.008,.003),rough=.716)
    sticky=T.L.mat("Road",(.389,.037,.003),rough=.716)
    canal=T.L.mat("Printed on back",warm,rough=.716)
    trail=T.L.mat("Towing path",warm,rough=.716)
    # Positive and negative exposures of the same strip. Front ink
    # disappears while the reverse ink of the waterway comes through.
    paper=[(1,warm,.021),(31,warm,.021),(34,warm,.346),(37,warm,.18),
        (42,warm,.403),(90,warm,.403),(108,warm,1.078),(119,warm,1.14),
        (131,warm,.921),(228,warm,.919)]
    pigment(stock,paper)
    for m,c in ((street,(.323,.009,.001)),(sticky,(.656,.133,.018))):
        pigment(m,[(1,c,.026),(34,c,.173),(92,c,.16),(103,c,.323)]+paper[6:])
    for m,c in ((canal,(.009,.117,.193)),(trail,(.013,.044,.093))):
        pigment(m,paper[:7]+[(114,c,.86),(126,c,.69),(228,c,.77)])
    pigment(quartz,[(1,warm,.06),(31,warm,.076),(34,warm,1.024),(38,warm,.53),
                    (45,warm,.82),(88,warm,.82),(109,warm,2.67),(131,warm,2.018)])
    T.L.world((.113,.167,.212),.122)


def room():
    # A little upper-floor bindery. Chutes of rain outside the sash,
    # a factory roof and the tram passing under the windows.
    rnd=random.Random(95403)
    plank("Yard",(.0,1.,-.106),(8.,4.,.21),oak)
    plank("Sky",(.0,5.,2.),(23.,.051,6.81),sky)
    for j in range(24):
        x=-6.+.541*j
        h=rnd.uniform(1.373,2.241)
        plank("Distant block",(x,4.41,h*.5),(.534,.287,h),cloud)
        for z in [.624,.908,1.171,1.462,1.74,2.03]:
            if z>h-.113:break
            for k in range(4):
                u=x-.183+k*.121
                pane=hot if rnd.random()>.58 else rain if rnd.random()>.433 else iron
                plank("Shop",(u,4.251,z),(.067,.014,.134),pane)
                if pane==hot and k%2:
                    plank("Sash",(u,4.232,z+.014),(.064,.02,.012),cloud)
            plank("Cornice",(x,4.239,z+.115),(.542,.059,.027),iron)
        flat("Gable",[(x-.265,4.249,h),(x+.265,4.249,h),(x+.01,4.316,h+.163)],cloud,.189)
        rod("Chimney",(x-.11,4.42,h-.04),(x-.11,4.42,h+.247),.035,cloud)
        rod("Pot",(x-.11,4.42,h+.247),(x-.11,4.42,h+.285),.046,iron)
        if j%3==1:
            rod("Antenna",(x,4.42,h),(x,4.42,h+.513),.008,iron)
            rod("Reception",(x-.127,4.42,h+.46),(x+.127,4.42,h+.46),.005,iron)
    outside=T.L.mat("Blue engineering brick",(.038,.095,.13),emit=(.01,.021,.059),emit_strength=.791)
    for x in (-1.41,1.86):
        plank("Railway hotel",(x,3.547,.851),(.854,.421,1.731),outside)
        plank("Clock tower",(x-.157,3.399,1.872),(.268,.275,.563),outside)
        rod("Lead roof",(x-.153,3.388,2.13),(x-.153,3.388,2.179),.203,tin)
        rod("Clock face",(x-.157,3.26,1.956),(x-.157,3.243,1.956),.084,hot,28)
        rod("Minute hand",(x-.157,3.235,1.956),(x-.128,3.235,2.018),.007,iron)
        rod("Hour hand",(x-.157,3.235,1.956),(x-.135,3.235,1.917),.009,iron)
        for j in range(10):
            xx=x-.391+j*.086
            pane=hot if j%4 else cloud
            plank("Dormer",(xx,3.331,1.536),(.055,.016,.103),pane)
            plank("Dormer",(xx,3.331,1.337),(.056,.016,.103),pane)
            plank("Reflected streak",(xx+.003,3.326,1.198),(.028,.015,.107),pane)
    tram=group("Evening service")
    plank("Coach",(0.,.0,.74),(4.,.63,.771),russet,.074,g=tram)
    for j in range(13):
        plank("Light",(-1.78+.29*j,-.321,.903),(.247,.032,.296),hot if j%3 else cloud,g=tram)
    animate(tram,"location",[(1,(-1.26,3.152,0)),(270,(3.322,3.152,0))])
    for x in (-2.053,-1.056,-.14,.879,1.914):
        plank("Sash",(x,1.45,1.81),(.074,.158,2.462),iron)
        plank("Bead",(x,1.358,1.81),(.097,.037,2.471),oak)
    for z in (.961,1.32,1.95,2.58):
        plank("Horizontal",(-.02,1.47,z),(4.72,.15,.048),iron)
    plank("Sill",(0.,1.415,.486),(4.69,.244,.973),oak)
    plank("Window seat",(0.,1.264,.975),(4.76,.662,.067),oak)
    # Fine rivulets on the glass, a few of them moving.
    for j in range(158):
        x=rnd.uniform(-1.24,1.31);z=rnd.uniform(1.083,2.17)
        h=rnd.uniform(.017,.129)
        g=group("Rain",(x,1.526,z))
        water=sky if j%7 else hot
        stick(hose("Rivulet",water,rnd.uniform(.00052,.00166),
              [(0,0,0),(.003,.0,h*.4),(.001,.0,h*.66),(.002,.0,h)]),g)
        if j%3==0:
            stick(T.L.ball("Droplet",.0048,(0.,0.,.0),glass,subdiv=2,scale=(1,.66,1.63)),g)
            stick(T.L.ball("Shop reflection",.0024,(.0017,-.0023,-.002),water,subdiv=2,scale=(1,.76,1.38)),g)
            f=1+int(rnd.uniform(0,128))
            animate(g,"location",[(f,(x,1.526,z)),(f+57,(x-.003,1.526,z-.19)),
                (f+74,(x-.004,1.526,z-.21)),(f+139,(x-.014,1.526,z-.45))])
    for s in [-1.,1.]:
        plank("Wall",(s*1.69,-.195,1.87),(.31,3.,4.),leather)
        # Oak and brass plan drawers with separate pulls and label slots.
        for j in range(11):
            x=s*1.202;z=.412+j*.157
            plank("Drawer",(x,.841,z),(.542,.758,.15),oak,.016)
            for dx in [-.201,.201]:
                rod("Pull",(x+dx,.477,z),(x+dx,.422,z),.013,brass)
                rod("Knob",(x+dx,.422,z),(x+dx,.405,z),.02,brass)
            plank("Label holder",(x,.457,z),(.15,.024,.052),brass)
            plank("Label",(x,.442,z),(.137,.005,.041),biscuit)
            text(str(22+j+11*int(s==1)),(x,.437,z),.038,ink)
    for j in range(4):
        x=-.853+.028*cos(j);w=.042+.003*sin(17*j)
        rod("Carton",(x-.16,1.091,1.059+.082*j),(x+.079,1.091,1.059+.082*j),w,biscuit,19)
        rod("Dark end",(x+.073,1.091,1.059+.082*j),(x+.08,1.091,1.059+.082*j),w*.81,iron,19)


def table():
    plank("Oak plan table",(0.,-.138,TOP-.093),(2.4,.923,.186),oak,.014)
    for x in (-.923,.884):
        plank("Apron",(x,-.118,TOP*.491),(.177,.736,TOP*.99),oak)
    plank("Inlay",(-.061,-.062,TOP+.001),(.978,.621,.002),leather,.001)
    plank("Proof lamp",(CX,CY,TOP+.044),(.602,.419,.087),leather,.017)
    plank("Chrome trim",(CX,CY,GLASS-.013),(.591,.401,.021),tin,.008)
    plank("Illuminated platen",(CX,CY,GLASS-.004),(.527,.36,.008),quartz,.003)
    plank("Front strip",(CX,CY-.197,GLASS-.004),(.536,.019,.007),slate)
    for j in range(51):
        x=CX-.238+.00952*j
        h=.0095 if j%5==0 else .0048
        plank("Rule",(x,CY-.19-h/2,GLASS+.0001),(.00072,h,.00026),peach)
    for x in [CX-.27,CX+.27]:
        for y in [-.171,.174]:
            rod("Biscuit head",(x,y,GLASS-.003),(x,y,GLASS+.00041),.0044,tin)
    # Sheet register, slide rails, clamp screws and a battered press switch.
    rod("Register",(CX-.283,.197,GLASS+.007),(CX+.283,.197,GLASS+.007),.007,brass)
    for x in [CX-.247,CX+.247]:
        plank("Bearing",(x,.198,GLASS),(.031,.02,.033),iron)
    button=rod("Button",(CX-.278,-.009,GLASS-.006),(CX-.278,-.009,GLASS+.007),.011,russet)
    p=button.location.copy()
    animate(button,"location",[(1,p),(27,p),(30,p-V((0.,0.,.004))),
                               (34,p-V((0.,0.,.004))),(38,p)])
    ring("Button ring",(CX-.278,-.009,GLASS),.015,.003,brass,"XY")
    # Sugar and a cooling cup. The granules stray across the gauge.
    cup=group("One sugar",(-.495,-.136,TOP+.003))
    stick(rod("Saucer",(0.,.0,0.),(0.,.0,.0071),.079,enamel,42),cup)
    oval("Cup",[(.031,.031,.007),(.034,.034,.011),(.047,.047,.098),(.049,.049,.1),(.045,.045,.101),
               (.044,.044,.093),(.04,.04,.046)],enamel,cup)
    stick(hose("Handle",enamel,.0064,[(-.042,0,.026),(-.075,0,.041),(-.082,0,.066),(-.044,0,.084)]),cup)
    stick(rod("Black tea",(0,0,.074),(0,0,.076),.043,twist,42),cup)
    for j in range(6):
        plank("Cube",(-.028+j%3*.019,-.053,.016+j//3*.018),(.018,.018,.018),sugar,.002,j%3*6,g=cup)
    for j in range(4):
        x=-.515+j*.039
        rod("Roll",(x,.107,TOP+.031+j*.043),(x+.024,.546,TOP+.031+j*.043),.033,biscuit,25)
        rod("Core",(x,.106,TOP+.031+j*.043),(x+.001,.111,TOP+.031+j*.043),.025,leather,25)
    # Real working light at frame left.
    lamp=group("Angle lamp",(-.638,.068,TOP))
    stick(rod("Foot",(0.,0.,0.),(0.,0.,.031),.111,iron,32),lamp)
    for x in [-.018,.018]:
        for p,q in [((x,0,.031),(x,.164,.431)),((x,.164,.431),(.155+x,-.042,.695))]:
            stick(rod("Link",p,q,.009,tin),lamp)
    stick(rod("Swivel",(-.051,.164,.431),(.051,.164,.431),.027,brass),lamp)
    shade=group("Enamel shade",(.155,-.042,.697),lamp,(21.,-25.,13.))
    oval("Reflector",[(.13,.13,-.109),(.107,.107,-.052),(.082,.082,-.021),(.043,.043,0.),
                      (.040,.04,.043),(.012,.012,.048)],leather,shade)
    stick(T.L.ball("Bulb",.046,(0.,0.,-.071),hot,subdiv=3),shade)
    stick(ring("Edge",(0.,.0,-.108),.131,.0046,brass,"XY"),shade)


class Print:
    """Batch the hundreds of lots and engraved outlines on a moving leaf."""
    def __init__(self,g):
        self.g=g
        self.runs={}

    def plan(self,p,m,z):
        v,f=self.runs.setdefault(m,([],[]))
        f.append(tuple(range(len(v),len(v)+len(p))))
        v.extend((x,y,z) for x,y in p)

    def plot(self,x,y,w,d,m,z=.00018,slope=.0):
        self.plan([(x-w,y-d-slope*w),(x+w,y-d+slope*w),(x+w,y+d+slope*w),(x-w,y+d-slope*w)],m,z)

    def line(self,points,b,m,z=.00043):
        for (x,y),(u,v) in zip(points,points[1:]):
            r=b/max(.00001,sqrt((x-u)**2+(y-v)**2))
            dx=(v-y)*r;dy=(x-u)*r
            self.plan([(x+dx,y+dy),(u+dx,v+dy),(u-dx,v-dy),(x-dx,y-dy)],m,z)

    def finish(self):
        for m,(vv,ff) in self.runs.items():
            stick(mesh(m.name+" • overprint",vv,ff,m),self.g)


def ridge(f):
    return radians(key(f,(1,46.),(31,47.),(48,41.),(71,47.),(79,46.),
                       (91,42.),(112,17.),(119,8.),(122,.6),(125,2.),(129,.3)))


def register(s,f):
    return V((CX+s*FOLD*cos(ridge(f)),CY,MAP))


def outer(g,s):
    # The two page numbers are varnished on opposing leaves.
    r=Print(g)
    rnd=random.Random(413+s)
    w=LENGTH*.5
    plank("A–Z",(s*w,0.,-.00054),(LENGTH,.318,.00108),stock,.00018,g=g)
    for j in range(18):
        u=-.145+j*.017
        r.line([(.003*s,u),((LENGTH-.003)*s,u)],.00013,dividers)
    for j in range(9):
        x=s*(.006+.017*j)
        r.line([(x,-.152),(x,.152)],.00016,dividers)
    # Irregular blocks, alleyways and individual roof footprints.
    for iy in range(10):
        for j in range(5):
            x=(.016+j*.029)*s
            y=-.129+iy*.029
            tilt=.16*cos(iy+.3*s)
            d=.0098
            if ((j,iy) in ((3,7),(1,7),(1,1),(1,2),(3,3))):
                r.plot(x,y,.013,.011,trees,.00019)
                for k in range(6):
                    u=x+rnd.uniform(-.008,.008);v=y+rnd.uniform(-.006,.006)
                    r.plan([(u+.002*cos(i*pi/4),v+.002*sin(i*pi/4)) for i in range(8)],blue,.00031)
                continue
            if j<2 and iy in (4,5):continue
            r.plot(x,y,.0125,d,pink,.000195,tilt)
            for k in range(5):
                u=(k-2)*.0049
                r.plot(x+u,y+tilt*u+.0014,.00171,rnd.uniform(.0041,.0075),dividers,.000263,tilt)
                r.line([(x+u-.0018,y-.005+tilt*u),(x+u-.0018,y+.008+tilt*u)],.000156,silver)
            r.line([(x-.012,y-d-.012*tilt),(x+.012,y-d+.012*tilt)],.00024,ink)
            r.line([(x-.012,y+d-.012*tilt),(x+.012,y+d+.012*tilt)],.00022,ink)
    for i in range(3):
        x=s*(.007+.049*i)
        a=[(x+s*.009*sin(u*.312),-.147+u*.009) for u in range(34)]
        r.line(a,.0017,silver,.00052)
        r.line(a,.00127,stock,.00055)
    r.line([(.0,-.042),(.056*s,-.036),(.116*s,-.061),(.15*s,-.064)],.0019,red,.00057)
    r.line([(.0,-.046),(.056*s,-.04),(.116*s,-.065),(.15*s,-.068)],.00028,ink,.00067)
    # A street label and a punched blue number in the outer corner.
    r.plot(s*.104,-.093,.041,.032,stock,.00061)
    r.plot(s*.103,-.093,.034,.029,blue,.00067)
    mark(g,str(46+(s>0)),(.103*s,-.092,.00077),.057,stock,"Barlow-Bold")
    r.plot(.086*s,-.139,.061,.012,stock,.00082)
    mark(g,"EAST END" if s<0 else "LONDON",(.084*s,-.139,.00092),.021,ink,"OldStandard-Bold")
    r.plot(.064*s,.005,.05,.008,stock,.00072)
    mark(g,"CABLE LANE" if s<0 else "BELL YARD",(.064*s,.005,.00084),.0134,red)
    r.finish()


def script_no1(panel):
    # Dip-pen downstroke, then a flourish on the baseline.
    def pen(x,y,scale,*pairs):
        stick(hose("By hand",street,.00113*scale,
            [(x+u*.001*scale,y+v*.001*scale,.00115) for u,v in pairs]),panel)
    pen(.009,-.009,1.,(0,0),(3,19),(5,19),(8,1),(11,1),(17,22))
    pen(.003,-.009,1.,(20,4),(25,13),(29,7),(22,2),(21,7),(32,7))
    pen(.003,-.009,1.,(31,2),(32,1))
    stick(hose("No. 1",street,.00158,[(.043,-.001,.00148),(.055,.019,.00148),
             (.052,-.01,.00148)],False),panel)
    stick(hose("No. 1 serif",street,.00158,[(.043,-.01,.00148),(.061,-.01,.00148)],False),panel)
    pen(.002,-.009,1.,(1,-7),(28,-5),(61,-4),(55,-6))


def inner(g,s):
    # Rest coordinates point outwards from the ridge. The overprint is
    # split at the centre so both sheets really carry their own half.
    r=Print(g)
    plank("Gatefold",(s*FOLD*.5,.0,-.00053),(FOLD,.318,.00106),stock,.00023,g=g)
    for k in range(10):
        y=-.134+.0295*k
        u=s*.06
        r.plot(u,y,.011,.0091,pink,.00018)
        for j in range(4):
            x=u+s*(j-1.5)*.0052
            r.plot(x,y+.00038*sin(k*j),.00193,.0067-.0021*(j%3),dividers,.00029)
        r.line([(s*.048,y-.01),(s*.074,y-.01)],.00029,silver)
    r.line([(s*.044,-.152),(s*.044,.154)],.00029,silver)
    r.line([(s*.042,-.152),(s*.042,.154)],.00029,ink)
    r.line([(s*.043,-.034),(s*.077,-.042)],.0019,red)
    r.line([(s*.043,-.038),(s*.077,-.046)],.00028,ink)
    for j in range(8):
        y=-.137+j*.039
        x=s*.024
        if abs(y)<.03:continue
        r.plot(x,y,.011,.0135,sticky,.00049)
        r.plot(x+s*.002,y-.001,.008,.01,street,.00061)
        mark(g,str((j+1)*2+(s>0)),(x+s*.002,y-.001,.00079),.011,stock,"IBMPlexMono-SemiBold")
    r.line([(s*.01,-.151),(s*.01,.152)],.00102,street)
    r.line([(s*.006,-.151),(s*.006,.152)],.00057,street)
    # The raised red street gives up its ink. A second survey in a
    # deep blue ink passes *through* both plans to the sugar spill.
    for i in range(36):
        y=-.156+i*.00867
        a=.018+s*(.0064*sin(37*y)+.0054*sin(56*y+2))
        b=.018+s*(.0064*sin(37*(y+.00867))+.0054*sin(56*(y+.00867)+2))
        r.plan([(0,y),(s*a,y),(s*b,y+.00868),(0,y+.00868)],canal,.00031)
        r.line([(s*(a+.002),y),(s*(b+.002),y+.00868)],.00097,trail,.000345)
        if i%3==0:r.line([(s*.003,y),(s*a*.67,y+.0016)],.00061,trail,.00036)
    for y in (-.084,.064):
        r.line([(0,y),(.038*s,y+.009*s)],.00194,trail,.00038)
        r.line([(0,y+.006),(.038*s,y+.006+.009*s)],.00069,trail,.00038)
    if s>0:
        # Replace the map parcel under the handwritten disclaimer.
        r.plot(.043,-.001,.032,.028,stock,.00089)
        script_no1(g)
    else:
        r.plot(-.035,-.001,.027,.021,stock,.000883)
        mark(g,"407",(-.035,0,.001),.027,street,"IBMPlexMono-SemiBold")
    r.finish()
    # Once the positive and negative are both white, withdraw the
    # positive. This keeps the reversed waterway continuous under No.1.
    positive=group("Latent image",root=g)
    for obj in list(g.children):
        if obj.type not in {"MESH","FONT","CURVE"}:continue
        if obj.name.startswith("Gatefold"):continue
        if obj.type=="FONT" or obj.active_material in (street,sticky,stock):
            obj.parent=positive
    animate(positive,"location",[(1,(0.,0.,0.)),(108,(0.,0.,0.)),(109,(0.,0.,-.005))])


def proof():
    for s in [-1,1]:
        out=group("Folio "+str(46+(s>0)))
        outer(out,s)
        scripted(out,[(f,register(s,f),(0,0,0)) for f in range(1,132)])
        hinge=group("Ridge "+str(s))
        inner(hinge,s)
        scripted(hinge,[(f,(CX,CY,MAP+FOLD*sin(ridge(f))),(0.,s*ridge(f)*180./pi,0.))
                          for f in range(1,132)])
    rnd=random.Random(912)
    for i in range(126):
        r=.00059+.00137*rnd.random()
        x=CX+.00132*i-.086
        y=-.165-.004*sin(x*36)+rnd.gauss(0,.0034)
        p=V((x,y,GLASS+r*.47))
        grain=plank("Spilled sugar",p,(r*1.49,r*1.68,r),sugar,.00013,13*i)
        if abs(x-CX)<.024:
            j=rnd.randrange(3)
            animate(grain,"location",[(119+j,p),(123+j,p+V((-.001,-.001,.00452))),
              (127+j,p+V((-.002,-.003,.0002))),(137+j,p+V((-.002,-.004,0)))])


def switchboard():
    # Distinctive old housing, a new electronic extension panel. The
    # cord and the receiver vibrate but nobody answers during the film.
    q=group("Extension 407",(.378,-.008,TOP+.004),rot=(0.,0.,9.))
    plank("Foot",(0.,.0,.016),(.249,.244,.032),twist,.013,g=q)
    cradle=group("Console",(0.,0.,.045),q,(9.,0.,0.))
    plank("Housing",(0.,.0,.0),(.257,.251,.051),russet,.018,g=cradle)
    plank("Bakelite",(0.,-.017,.026),(.218,.183,.005),twist,.002,g=cradle)
    plank("Green screen",(0.,.033,.031),(.177,.056,.009),low,.004,g=cradle)
    plank("Engraving",(0.,-.101,.029),(.155,.012,.002),enamel,.0009,g=cradle)
    mark(cradle,"DIRECT    /    EXTENSION",(0.,-.102,.03062),.009,ink)
    for j in range(12):
        x=-.051+(j%3)*.051
        y=-.009-(j//3)*.024
        plank("Travel",(x,y,.034),(.041,.022,.011),russet,.0036,g=cradle)
        mark(cradle,"123456789*0#"[j],(x,y,.03974),.016,peach)
    for j in range(9):
        plank("Speaker",(-.092,-.077+j*.008,.0286),(.018,.0031,.002),slate,.001,g=cradle)
    for i in range(2):
        rod_a=rod("Pilot",(.091,-.013-i*.021,.0287),(.091,-.013-i*.021,.033),.006,mint if i else red)
        stick(rod_a,cradle)
    status=group("Incoming 407",root=cradle)
    for i,num in enumerate(["4","0","7"]):
        x=-.044+i*.044
        for j,seg in enumerate(["011","111","100","111","010","010","110"]):
            if seg[i]!="1":continue
            dx,dy=[(0.,1.),(1.,.5),(0.,0.),(1.,-.5),(0.,-1.),(-1.,-.5),(-1.,.5)][j]
            rect=(.004,.0138,.00061) if dx else (.019,.004,.00061)
            plank("Phosphor",(x+.011*dx,.033+.017*dy,.0361),rect,mint,.00021,g=status)
    animate(status,"location",[(1,(0.,0.,-.011)),(149,(0.,0.,-.011)),(150,(0.,0.,0.))])
    for s in [-1.,1.]:
        x=s*.081
        for y in (.077,.124):
            plank("Cradle horn",(x,y,.046),(.027,.019,.041),russet,.008,g=cradle)
        plank("Seat",(s*.097,.097,.035),(.061,.071,.019),twist,.008,g=cradle)
    bell=group("Receiver",root=cradle)
    for s in [-1,1]:
        cup=group("Speaker",(.105*s,0.,0.),bell,(0.,-s*14.,0.))
        oval("Horn",[(.029,.032,.0),(.036,.037,.003),(.037,.037,.021),
             (.034,.034,.046),(.029,.03,.052),(.023,.021,.059),(.001,.001,.061)],twist,cup)
        stick(ring("Cap band",(0.,0.,.012),.036,.0018,brass,"XY"),cup)
    vv=[];ff=[]
    for j in range(34):
        u=j/16.5-1
        x=u*.097
        for k in range(21):
            a=TAU*k/21
            vv.append((x,(.021+.007*u*u)*sin(a),.065-.028*u*u+(.013+.007*u*u)*cos(a)))
            if j:
                l=j*21+k;r=j*21+(k+1)%21
                ff.append((l-21,r-21,r,l))
    grip=stick(mesh("Bridge",vv,ff,twist),bell)
    grip.data.polygons.foreach_set("use_smooth",[True]*len(ff))
    rows=[]
    for f in range(148,208):
        v=key(f,(148,0.),(153,1.),(158,.8),(167,.0),(188,.0),(192,.7),(203,.0))*sin(f*2.17)
        rows.append((f,(v*.001,.103,.048+.0012*abs(v)),(.2*v,.67*v,.3*v)))
    scripted(bell,rows)
    cord=[(.135,.112,.105),(.163,.123,.067),(.174,.108,.028)]
    for j in range(186):
        a=j/185*19*TAU
        cord.append((.17+.0095*cos(a),.102-.248*j/185,.011+.0095*sin(a)))
    cord.extend([(.141,-.182,.017),(.039,-.203,.011),(-.025,-.17,.007),(-.023,-.117,.016)])
    stick(hose("Spiral",slate,.00224,cord),q)
    cord=hose("Line",iron,.0032,[(.32,.08,TOP+.026),(.404,.267,TOP+.007),(.657,.324,TOP-.001),(.738,.447,.07)])
    # Cast ringing spill on the metal surround of the proof lamp.
    indicator=source("Call",(.326,-.007,1.02),(.23,.013,.945),.02,(.128,1.,.373),.123,.053,False)
    animate(indicator.data,"energy",[(1,0.),(149,0.),(153,.21),(163,.14),(170,.04),(189,.04),
                                      (192,.183),(201,.094),(210,.04),(270,.04)])


def stage(opts):
    paint()
    room()
    table()
    proof()
    switchboard()
    source("North window",(.741,1.27,2.28),(-.117,.209,1.18),36.,(.331,.558,1.),.741,1.207)
    source("Contrapuntal",(-.878,.994,1.871),(-.132,.378,1.254),23.,(.592,.781,1.),.415,.838)
    source("Brass shade",(-.42,-.045,1.411),(-.108,.173,1.109),6.31,(1.,.513,.167),.176,.168)
    source("Copy monitor",(.411,-.879,1.647),(.154,.419,1.343),4.82,(.291,.511,.823),.43,.479)
    lamp=source("Proof bounce",(CX,.135,GLASS-.032),(-.082,.318,1.364),.0,(1.,.804,.466),.477,.22,False)
    animate(lamp.data,"energy",[(1,.011),(30,.011),(34,1.407),(37,.544),(42,.882),(92,.889),(111,1.84),(127,1.346)])
    return {}


def figure(f):
    lean=key(f,(1,9),(19,12),(51,23),(89,24),(122,25),(144,22),(173,17),(207,12),(229,13),(252,8),(270,8))
    return blocking(path(f,(1,(-.052,.474,.819)),(46,(-.081,.451,.805)),(103,(-.058,.445,.814)),
           (133,(-.019,.441,.812)),(161,(.0,.447,.809)),(197,(.063,.458,.817)),
           (234,(.081,.447,.816)),(250,(.061,.475,.821)),(268,(.053,.478,.822))),
        lean+.34*sin(f*.163),key(f,(1,-3),(17,-12),(37,-7),(86,4),(119,.5),(176,11),(219,18),(255,-16)),
        key(f,(1,12),(18,-13),(28,-19),(45,2),(96,4),(154,-8),(163,17),(193,26),(226,22),(235,18),(248,-38),(266,-45)),
        key(f,(1,16),(21,23),(42,26),(92,22),(144,25),(193,21),(224,23),(234,22),(245,4),(258,-5),(269,-4)),
        key(f,(1,-6),(72,4),(133,1),(186,-7),(215,-5),(255,11)),
        {"Right":((-.198,.361,.104),-12,0),"Left":((.121,.483,.107),7,0)},cant=2*sin(f*.073))


def offset(side):
    right=side=="Right"
    d=V(RD if right else LD).normalized()
    mat=triad(d,V(RN if right else LN).cross(d)*(1 if right else -1))
    glove,_,_,poses=G.glove(WHO,True,side)
    return min((mat@V(v) for v in (glove*(1-3*PRESS)+poses[0]*3*PRESS)),key=lambda p:p.z)


def hands(side,f,loc,rot):
    right=side=="Right"
    sign=-1 if right else 1
    p=register(sign,f)+V((.098*sign,.061,.00021))-points[side]
    if right:
        button=V((CX-.278,-.009,GLASS+.0066))-points["Right"]
        p=path(f,(1,p+V((-.037,.039,.074))),(14,button+V((.041,.044,.066))),
            (23,button+V((.007,.012,.031))),(27,button),(30,button-V((.0,.0,.004))),
            (34,button-V((.0,.0,.004))),(41,p+V((-.069,-.003,.043))),(48,p),
            (217,p),(254,p+V((-.014,.018,.008))),(270,p+V((-.021,.022,.013))))
        return dict(to=p,direction=RD,normal=RN,lift=(.0,-.068,.014),pole=(-.764,.736,-.485),bend=113.)
    p+=path(f,(1,(.025,.011,0.)),(20,(.023,.002,0.)),(43,(.0,.0,.0)),
        (165,(0.,0.,0.)),(178,(.036,.031,.061)),(196,(.078,.042,.082)),
        (218,(.129,.029,.105)),(228,(.156,.02,.093)),(238,(.157,.014,.086)),
        (249,(.144,.016,.107)),(268,(.107,.036,.159)))
    return dict(to=p,direction=LD,normal=LN,lift=(.0,-.06,.009),pole=(.84,.663,-.476),bend=113.)


def direct(tid,spec,scene,actors,n):
    global points
    points={side:offset(side) for side in ("Right","Left")}
    move(actors["patient"],n,figure,hands,"A street in the crease")
    scene.view_settings.exposure=.328
    project(scene,n,[
       (1,(.368,-1.184,1.234),(-.12,.222,1.289),44.,1.469,-.3),
       (27,(.356,-1.158,1.264),(-.107,.212,1.282),45.,1.428,-.43),
       (41,(.343,-1.126,1.317),(-.107,.193,1.244),44.,1.346,-.17),
       (57,(.321,-1.125,1.352),(-.084,.169,1.244),47.,1.331,-.14),
       (58,(-.068,-.35,1.604),(-.065,.029,.996),46.,.735,.8),
       (78,(-.066,-.286,1.591),(-.062,.019,.994),49.,.644,1.),
       (95,(-.065,-.197,1.528),(-.063,.012,.991),53.,.551,.6),
       (109,(-.063,-.166,1.497),(-.061,.009,.987),56.,.531,.27),
       (127,(-.063,-.154,1.491),(-.06,-.008,.967),52.,.544,-.41),
       (143,(-.048,-.162,1.497),(-.046,-.048,.968),47.,.55,-.23),
       (155,(-.006,-.196,1.512),(-.004,-.055,.974),46.,.561,.4),
       (176,(.276,-.267,1.561),(.278,.003,.945),53.,.677,-2.2),
       (191,(.359,-.284,1.526),(.367,.018,.936),57.,.661,-2.42),
       (209,(.364,-.284,1.491),(.369,.026,.949),58.,.619,-2.47),
       (210,(-.368,-1.088,1.251),(.069,.259,1.273),46.,1.499,.18),
       (232,(-.346,-1.041,1.297),(.076,.217,1.287),48.,1.379,.1),
       (246,(-.346,-1.032,1.306),(.066,.214,1.32),49.,1.327,.14),
       (270,(-.342,-1.011,1.341),(.051,.244,1.327),50.,1.343,.13)],
       .00022,6.4)

