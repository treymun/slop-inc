"""Counter 6. Passenger phone, transfer hall on a Thursday morning.
An agent returns two slips with one ticket number. The departures
board is an electromechanical split-flap bank; the call is a separate
device lying beside the two slips in the foreground.
"""
from case8_paper import *
import cast_geo8 as G
import bmesh
from performance8 import triad

TOP=1.001
WHO=4
PRESS=.13
DIRECTION=(.08,-1.,-.342)
NORMAL=(-.22,-.073,1.)


def prepare(tid,s):
    agent=dict(identity=WHO,cut="ponytail01",outfit="cardigan",dye=3,expression="weak",
        gaze=[[1,.79,.11],[24,.82,.18],[46,.64,.04],[52,-.09,-.81],[74,-.42,-.62],
          [112,-.176,-.88],[156,.33,-.73],[168,.41,-.64],[189,.35,-.73],
          [204,.36,-.51],[214,.048,.193],[233,.068,.211],[242,.68,.08],[254,.17,.08],[265,.028,.116]],
        beats=[[1,.17],[21,.131],[35,.54],[58,.33],[73,.26],[132,.29],[167,.41],[204,.62],[231,.75],[259,.82]],
        blink=[12,40,72,101,169,212,256],
        gripR=[[1,PRESS],[17,PRESS],[33,.367],[50,.163],[64,PRESS],[149,PRESS],[174,.332],[205,.381],[228,.218],[267,.386]],
        gripL=[[1,.116],[156,.116],[174,.317],[196,.391],[218,.442],[235,.419],[266,.321]])
    sounds=[[1,"air terminal, flutter of high roof and a cart passing at left"],
        [11,"printer ready key pushed"],[13,"solenoid clicks in the departure board"],[20,"split flap cascade"],[26,"worn flap sticks once"],
        [32,"last day strip stops on seven"],[39,"status flap lands OPEN"],[53,"shoe on the polished floor"],
        [75,"fingers tap both cards"],[88,"tickets scrape forward on the counter"],[117,"corner stops at a scratch"],
        [126,"withdraw one slip"],[138,"tear rubs over the other corner"],[147,"fingers leave paper"],
        [155,"phone motor on metal"],[163,"short rest"],[178,"second sustained vibration"],
        [192,"last buzz"],[204,"agent breathes in"],[219,"terminal announcement about to start"],
        [232,"trolley’s squeaking wheel comes round again"],[254,"first pawl of a new change"],[266,"cut before the date flips"]]
    describe(s,stage,"home",agent,"phone",
             "Counter 6, Dubai. A passenger filming the departures board follows the agent's hand to a second copy of a ticket.",
             sounds,wear=.61,packet=181)
    s["vhs"].update(clock=False,violence=.067)


def palette():
    global linoleum,metal,teal,dark,sky,cream,bronze,blue,white,amber,honey,pale,green,red,pink,graphite,frost,glass,foam
    M.metalwork()
    linoleum=noise_mat("Mineral resin",(.094,.116,.128),(.312,.337,.347),47,.526,.093,(.87,1.34,1.01),.000076)
    metal=noise_mat("Extruded frame",(.139,.199,.211),(.557,.629,.677),16,.286,.687,(1.,9.,7.),.00018)
    teal=noise_mat("Petrol blue",(.017,.086,.103),(.036,.216,.257),18,.291,.367)
    dark=noise_mat("Ceramic border",(.0035,.005,.008),(.022,.026,.031),63,.222,.34)
    graphite=noise_mat("Split flap",(.005,.009,.019),(.028,.036,.047),53,.43,.21)
    cream=noise_mat("Roof panel",(.462,.432,.363),(.862,.803,.631),7,.619,.039)
    bronze=noise_mat("Sun visor",(.186,.093,.018),(.656,.417,.12),23,.334,.618,(1.9,14,5),.00016)
    blue=T.L.mat("Fast track",(.0,.112,.318),rough=.33)
    white=noise_mat("Coated ticket stock",(.63,.622,.532),(.853,.789,.685),36,.83)
    pale=T.L.mat("Back lit white",(.775,.837,.883),emit=(.84,.919,.965),emit_strength=1.32)
    amber=T.L.mat("Panel",(.923,.516,.082),emit=(1.,.537,.056),emit_strength=.671)
    honey=T.L.mat("Arrival",(.79,.511,.211),emit=(1.,.711,.348),emit_strength=1.64)
    sky=T.L.mat("Terminal glass",(.622,.735,.853),emit=(.527,.785,1.),emit_strength=2.06)
    frost=T.L.mat("Ground haze",(.499,.457,.359),emit=(.751,.677,.55),emit_strength=1.31)
    green=T.L.mat("Accept",(.038,.401,.068),emit=(.03,.843,.135),emit_strength=1.23)
    red=T.L.mat("Decline",(.728,.01,.021),emit=(.967,.034,.037),emit_strength=1.21)
    pink=T.L.mat("Wayfinding",(.312,.009,.075),emit=(.34,.016,.058),emit_strength=.13)
    glass=T.L.mat("Touch",(.005,.013,.033),rough=.139,spec=.34)
    foam=T.L.mat("Display",(.008,.064,.075),emit=(.006,.078,.099),emit_strength=.863)
    T.L.world((.216,.263,.372),.196)


def hall():
    # Steel wishbones set off the scalloped vault. Overhead information
    # runs down the perspective of the passenger hall.
    plank("Floor",(0,3.4,-.051),(29.,24.,.102),linoleum)
    plank("Airside",(0,11.,9.),(117.,.1,18.),sky,0.)
    plank("Apron",(0.,10.,.47),(51.,.1,1.233),frost)
    for j in range(13):
        x=-10.8+j*1.817
        plank("Glass blade",(x,5.641,2.8),(.057,.163,5.67),metal)
        for y in (1.58,4.977):
            rod("Post",(x,y,.02),(x,y,3.37),.066,metal)
            for d in (-1,1):
                rod("Splayed column",(x,y,2.64),(x+d*.883,y,4.05),.069,cream)
            ring("Suspension",(x,y,2.86),.15,.017,bronze)
        plank("Screen wall",(x+.91,5.631,.28),(1.83,.1,.56),teal)
        for z in (1.897,3.25,3.81):
            plank("Tie",(x+.91,5.677,z),(1.862,.126,.06),metal)
        for k in range(8):
            ff=(k+.5)/8.; st=sin(ff*pi)
            x0=x+ff*1.817
            stick(box("Clam shell",(.247,8.23,.071),(x0,2.14,4.03+.341*st),
                cream,.004,(0,-31*cos(pi*ff),0)),None)
        for y in [1.712,4.771]:
            plank("Light well",(x+.87,y,3.89),(1.251,.133,.143),teal)
            plank("Daylight tube",(x+.856,y,3.819),(1.243,.121,.034),pale)
    # The glazed airside still holds the heat. Long streaks on
    # the apron, the tail of a taxiing aircraft and a moving shuttle.
    for j in range(4):
        x=-13.5+7*j
        plank("Distant apron",(x,9.51,.521),(6.919,.115,.84),cream)
        plank("Runway stripe",(x,9.464,.787),(6.33,.075,.087),amber)
        rod("Guidance pole",(x,9.224,.486),(x,9.224,2.786),.018,metal)
        plank("Antenna",(x,9.202,2.747),(.311,.073,.044),honey)
    plane=group("Port wing")
    vv=[];ff=[]
    for j,(x,r,h) in enumerate([(-8.13,.018,.36),(-7.94,.29,.29),(-7.,.691,.126),
       (-5.48,.979,0.),(-3.36,1.061,0.),(3.762,1.061,0.),(5.286,1.023,-.017),
       (6.111,.989,-.056),(6.536,.961,-.089),(6.968,.904,-.131),
       (7.347,.802,-.175),(7.967,.618,-.239),(8.283,.513,-.287),
       (8.494,.373,-.297),(8.611,.21,-.317),(8.642,.018,-.323)]):
        for k in range(44):
            a=TAU*k/44
            vv.append((x,r*cos(a),h+r*sin(a)))
            if j:
                l=j*44+k;n=j*44+(k+1)%44
                ff.append((l-44,n-44,n,l))
    body=stick(mesh("Cabin",vv,ff,cream),plane)
    body.data.polygons.foreach_set("use_smooth",[True]*len(ff))
    for i in range(24):
        x=-4.783+i*.389
        stick(T.L.ball("Port",.084,(x,-1.029,.16),glass,subdiv=2,scale=(1.,.577,1.414)),plane)
    for x in (-5.101,4.761):
        plank("Flight door",(x,-1.018,-.021),(.23,.068,.812),metal,.021,g=plane)
    for j in range(3):
        x=5.932+j*.333
        flat("Flight deck",[(x,-1.038+.036*j,.173),(x+.291,-1.018+.045*j,.158),
             (x+.205,-.936+.038*j,.44),(x-.071,-.951+.039*j,.481)],glass,.074,plane)
    stick(hose("Airline",pink,.043,[(-6.,-.919,-.037),(-3.81,-1.013,-.431),
             (.17,-.998,-.462),(4.81,-.948,-.44),(8.43,-.493,-.41)]),plane)
    flat("Tail fin",[(-6.02,0,.686),(-7.796,0,3.41),(-8.14,0,3.43),(-7.614,0,.11)],teal,.044,plane)
    flat("Fin flash",[(-6.01,-.066,.641),(-7.796,-.067,3.41),(-7.609,-.064,2.871)],pink,.045,plane)
    flat("Foil",[(1.2,-.773,.01),(-3.178,-3.285,.538),(-4.348,-3.491,.541),(-2.154,-.645,-.085)],cream,.088,plane)
    animate(plane,"location",[(1,(-6.67,8.365,1.453)),(270,(3.021,8.365,1.434))])
    # A narrow moving shuttle recedes past the glass wall.
    cart=group("Apron service")
    plank("Shuttle body",(0,0,.648),(2.9,.62,.822),teal,.104,g=cart)
    plank("Cab",(.82,0,1.157),(1.081,.581,.35),cream,.069,g=cart)
    for x in (.771,1.148):
        plank("Windshield",(x,-.278,1.171),(.248,.05,.244),dark,.021,g=cart)
    for x in [-1.03,.994]:
        stick(rod("Tire",(x,-.377,.24),(x,.277,.24),.243,dark,28),cart)
    animate(cart,"location",[(1,(.87,6.514,0)),(270,(-3.76,6.514,0))])
    for x in (-2.831,1.81):
        plank("Departures",(x,2.876,2.07),(2.632,.151,.778),dark,.017)
        plank("Lightbox header",(x,2.793,2.371),(2.55,.031,.149),pink)
        text("TRANSFER   /   DEPARTURES",(x,2.77,2.375),.137,pale,font="Barlow-SemiBold")
        for j,(time,city) in enumerate([("08:06","BEIRUT"),("08:10","TOKYO"),("08:13","LONDON"),("08:26","VIENNA")]):
            text(time+"     "+city,(x-.951,2.789,2.207-j*.135),.101,pale,align="LEFT")
            text("A  %02d"%(10+2*j),(x+.871,2.785,2.206-j*.134),.105,amber)
        for sign in [-1,1]:
            rod("Hanger",(x+sign*.928,2.849,2.47),(x+sign*.928,2.849,4.48),.017,metal)
    for x in [-1.963,-1.423,-.891,.946,1.459,1.997]:
        plank("Seats",(x,2.64,.461),(.481,.498,.071),teal,.068)
        stick(box("Back",(.481,.08,.568),(x,2.86,.724),teal,.064,(-13.,0.,0)),None)
        rod("Airport leg",(x,2.733,.01),(x,2.733,.454),.022,metal)
        rod("Support",(x-.26,2.632,.384),(x+.257,2.632,.384),.032,metal)
        hose("Arm rest",metal,.021,[(x-.24,2.694,.37),(x-.24,2.523,.613),
             (x-.24,2.612,.701),(x-.24,2.77,.737),(x-.24,2.84,.417)])
    carry=group("Hold bag",(-.765,2.24,.071),rot=(0.,0.,-9))
    plank("Bag",(0.,.0,.31),(.404,.297,.625),bronze,.06,g=carry)
    for i in range(9):
        plank("Flute",(-.142+i*.035,-.146,.323),(.012,.024,.526),amber,.006,g=carry)
    for x in (-.077,.077):
        stick(rod("Pull",(x,.068,.591),(x,.068,.884),.01,metal),carry)
    plank("Grip",(0.,.068,.876),(.195,.059,.033),graphite,.008,g=carry)
    for x in [-.118,.12]:
        stick(rod("Castor",(x-.011,-.106,-.03),(x+.011,-.106,-.03),.037,dark),carry)
    plank("Passenger facing",(0.,-.152,.487),(2.821,.828,.941),teal,.022)
    plank("Aluminium flashing",(0.,-.127,.953),(2.903,.931,.043),metal,.014)
    plank("Countertop",(0.,-.124,TOP-.0185),(2.896,.919,.037),linoleum,.006)
    for y in (-.529,.32):
        rod("Worn edge",(-1.44,y,TOP-.004),(1.44,y,TOP-.004),.0045,bronze)
    # To the side: a thermal printer, bag tag curls, a queue number and
    # a second transfer booth. These stay far behind the two hero cards.
    x=-.409
    plank("Printer",(x,.067,TOP+.076),(.245,.188,.152),graphite,.023)
    plank("Thermal cover",(x,.021,TOP+.158),(.232,.096,.021),dark,.008)
    q=group("Advance",(x+.091,.105,TOP+.153))
    stick(rod("Advance key",(0.,0.,0.),(0.,0.,.014),.016,teal,24),q)
    stick(ring("LED",(0.,0.,.014),.013,.0011,amber,"XY"),q)
    animate(q,"location",[(1,(x+.091,.105,TOP+.153)),(9,(x+.091,.105,TOP+.153)),
                     (12,(x+.091,.105,TOP+.148)),(16,(x+.091,.105,TOP+.148)),
                     (19,(x+.091,.105,TOP+.153))])
    plank("Printer slot",(x,-.03,TOP+.103),(.203,.01,.037),metal)
    for i in range(3):
        plank("Running light",(x+.063+i*.013,-.035,TOP+.066),(.006,.004,.006),green if i==0 else red)
    for py in [-.263,-.171]:
        plank("Luggage tag",(x,py,TOP+.00048),(.229,.076,.00081),white)
        for k in range(33):
            plank("Bar code",(x-.073+k*.00163,py,TOP+.00095),(.00052*(1+k%3),.052,.0001),dark)
        mark(None,"LHR",(x+.048,py,TOP+.00097),.045,blue,"Barlow-Bold")
    for xx in [-1.23,1.24]:
        plank("Adjacent desk",(xx,.07,TOP+.18),(.351,.163,.38),dark,.025)
        plank("Display",(xx,-.014,TOP+.18),(.321,.009,.329),pink)
        text("5" if xx<0 else "7",(xx,-.023,TOP+.187),.292,pale,font="Barlow-Bold")


def half(holder,label,size,upper,x,z,flip=False,tint=None):
    # Crop actual raised type on the hinge. The top of the old glyph
    # turns down and its reverse becomes the foot of the new glyph.
    f="Barlow-Bold"
    card=text(label,(0.,0.,0.),size,tint or amber,(0.,0.,0.),f)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    m=bpy.data.meshes.new_from_object(card.evaluated_get(graph))
    bpy.data.objects.remove(card,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
        dist=.00002,plane_co=(0.,0.,0.),plane_no=(0.,1.,0.),clear_inner=upper,clear_outer=not upper)
    bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new("Type • "+label,m)
    bpy.context.scene.collection.objects.link(o)
    o.parent=holder
    o.location=(x,0.,z)
    if flip:o.rotation_euler.x=pi
    return o


def flap(root,x,y,width,ht,size,values,frames,tint=None):
    axis=group("Drum",(x,y,.015),root)
    unit=ht*.5
    # Independent leaves with a small setback behind the live leaf.
    # A surplus leaf is parked on edge outside its two active states.
    for j,(one,two) in enumerate(zip(values,values[1:])):
        a,b=frames[j:j+2]
        slot=group("Pawl",root=axis)
        plank("Stock upper",(0,unit*.49,-.002),(width,unit-.001,.003),graphite,.0006,g=slot)
        plank("Stock lower",(0,-unit*.51,-.002),(width,unit-.001,.003),graphite,.0006,g=slot)
        half(slot,two,size,True,0,.00016,tint=tint)
        half(slot,one,size,False,0,.00016,tint=tint)
        blade=group("Rotating strip",(0,0,.0021),slot)
        plank("Leaf",(0,.5*unit,0),(width,unit-.001,.002),dark,.00044,g=blade)
        half(blade,one,size,True,0,.00109,tint=tint)
        half(blade,two,size,False,0,-.00107,flip=True,tint=tint)
        animate(blade,"rotation_euler",[(a,(0.,0.,0.)),(b-1,(pi,0,0))],"LINEAR")
        if j:animate(slot,"location",[(1,(0,0,-.06)),(a,(0,0,0))],"CONSTANT")
        if j<len(values)-2:animate(slot,"location",[(a,(0,0,0)),(b,(0,0,-.06))],"CONSTANT")
    for t in [-1.,1.]:
        stick(rod("Pin",(width*t*.5,-.002,.003),(width*t*.5,.002,.003),.0011,metal),axis)


def gate():
    g=group("Transfer 6",(.312,.158,1.334),rot=(88.,0.,-4.2))
    plank("Base",(.312,.15,TOP+.012),(.268,.133,.024),graphite,.011)
    rod("Post",(.312,.191,TOP+.012),(.312,.191,1.253),.017,metal)
    plank("Cabinet",(0.,0.,-.022),(.468,.297,.053),dark,.015,g=g)
    plank("Plate",(0.,0.,.003),(.457,.285,.004),teal,.006,g=g)
    plank("Slotted face",(0.,-.018,.005),(.446,.231,.006),graphite,.002,g=g)
    mark(g,"TRANSFERS    /    06",(0,.122,.008),.0265,pale)
    mark(g,"H 072",(-.131,.056,.011),.062,pale,"Barlow-Bold")
    mark(g,"LONDON",(.094,.056,.011),.059,pale,"Barlow-Bold")
    for i in range(3):
        x=-.186+i*.057
        if i==1:continue
        plank("Date strip",(x,-.044,.014),(.052,.102,.004),dark,.002,g=g)
        mark(g,"1" if i==0 else "M",(x,-.043,.017),.086,amber,"Barlow-Bold")
    flap(g,-.129,-.044,.052,.101,.086,["0","1","2","3","7"],[13,17,21,28,33])
    plank("Month",(-.012,-.044,.014),(.078,.102,.004),dark,.002,g=g)
    mark(g,"AR",(-.011,-.043,.017),.076,amber,"Barlow-Bold")
    for i,x in enumerate([-.186,-.129,-.072,-.012]):
        stick(rod("Hinge",(x-.025,-.044,.019),(x+.025,-.044,.019),.00104,graphite),g)
    flap(g,.122,-.044,.166,.101,.049,["FLOWN","     ","OPEN"],[21,32,40],pale)
    mark(g,"D X B     →     L H R",(.003,-.117,.012),.019,pale,"IBMPlexMono-SemiBold")


def edge_mesh(g,z):
    cut=[(-.097,-.045,z),(.077,-.045,z)]
    for i in range(16):
        a=i*pi/30
        cut.append((.097-.02*cos(a)+.00061*sin(i*3),-.045+.018*sin(a)+.00037*cos(i*2),z))
    cut.extend([(.097,.045,z),(-.097,.045,z)])
    flat("Matching tear",cut,white,.0018,g)
    for i in range(21):
        p=cut[i%len(cut)]
        if i<16:plank("Fibres",(p[0],p[1],z-.0007),(.0017,.00042,.00071),white,turn=i*7,g=g)


def slipline(f,flight):
    # The first card rides the second until the agent draws it back
    # to show the matching notch in the pair.
    x,y=(-.082,.127) if flight else (-.091,.096)
    def v(a,b,c):return (a,b,TOP+c*.001)
    if flight:
        return path(f,(1,v(x,y,5.2)),(75,v(x,y,5.2)),(91,v(-.086,.054,5.2)),
            (116,v(-.093,-.175,5.2)),(122,v(-.093,-.175,5.2)),
            (130,v(-.098,-.141,5.2)),(143,v(-.101,-.091,4.9)),(147,v(-.103,-.086,2.8)))
    return path(f,(1,v(x,y,2.45)),(75,v(x,y,2.45)),(91,v(-.095,.023,2.45)),(116,v(-.102,-.206,2.45)))


def tickets():
    for flight in (0,1):
        q=group("Sunday "+str(10+7*flight))
        edge_mesh(q,0.)
        plank("Header",(-.003,.032,.00019),(.188,.021,.00034),blue,g=q)
        mark(q,"BOARDING   ·   LONDON",(-.089,.032,.00041),.0109,white,"IBMPlexMono-SemiBold",align="LEFT")
        mark(q,"H 072",(.045,.032,.00041),.0165,white,"Barlow-Bold")
        mark(q,"SUN %d MAR"%(10+7*flight),(-.024,.004,.00052),.0247,dark,"Barlow-Bold")
        mark(q,"HART / E.",(-.055,-.024,.0005),.0121,dark)
        mark(q,"OPEN" if flight else "FLOWN",(.021,-.024,.00051),.015,teal if flight else pink,"Barlow-Bold")
        for i in range(17):
            plank("Stub",(.06+i*.00156,-.002,.00045),(.00064*(1+i%2),.037,.00013),dark,g=q)
        for j in range(13):
            plank("Perforation",(.048,-.037+.006*j,.00053),(.00034,.0028,.00013),teal,g=q)
        scripted(q,[(f,slipline(f,flight),(0,0,-.91 if flight else 1.)) for f in range(73,149)])


def phone():
    mob=group("Appointment")
    plank("Pearl finish",(0.,0.,0.),(.086,.166,.011),metal,.005,g=mob)
    plank("Glass",(0.,0.,.0056),(.0845,.165,.0021),glass,.001,g=mob)
    stick(rod("Camera",(-.019,.076,.0065),(-.019,.076,.00686),.0022,dark),mob)
    plank("Earpiece",(0.,.076,.00669),(.024,.0017,.0003),graphite,.0003,g=mob)
    plank("Volume",(-.0431,.031,0.),(.002,.021,.004),bronze,g=mob)
    for j in range(2):
        stick(rod("Socket",(-.033+j*.069,-.081,0.),(-.033+j*.069,-.0834,0.),.0009,dark),mob)
    call=group("Incoming call",root=mob)
    plank("Backlight",(0.,0.,.00681),(.077,.137,.00022),foam,g=call)
    mark(call,"08:13",(.0,.051,.0071),.0108,pale)
    mark(call,"GRAN",(.0,.019,.0071),.0262,pale,"Barlow-Bold")
    mark(call,"INCOMING",(.0,-.003,.0071),.0096,pale)
    for j,x in enumerate([-.02,.02]):
        stick(rod("Answer",(x,-.043,.00712),(x,-.043,.00724),.0108,green if j else red,28),call)
        stick(hose("Phone",pale,.0011,[(x-.0058,-.045,.00744),(x-.0044,-.041,.00744),
             (x+.0044,-.041,.00744),(x+.0058,-.045,.00744)]),call)
    animate(call,"location",[(1,(0.,0.,-.004)),(153,(0.,0.,-.004)),(154,(0.,0.,0.))])
    rows=[]
    for f in range(151,198):
        amp=sin(f*2.78)*key(f,(151,0),(155,1),(161,1),(164,0),(176,0),(179,1),(191,1),(194,0))
        dx=key(f,(153,0.),(164,.002),(179,.002),(194,.0063))
        rows.append((f,(.067+amp*.0019+dx,-.202+amp*.00051,TOP+.0058+.00053*abs(amp)),(0.,amp*.65,-11.+345*dx)))
    scripted(mob,rows)


def scarf():
    yarn=cloth("Sunday scarf",(.186,.009,.016),(.637,.063,.043),.827,.13,.005)
    hem=cloth("Pale hem",(.511,.423,.303),(.809,.734,.612),thread=.0054)
    g=group("Folded scarf",(.222,-.208,TOP),rot=(0.,0.,-17.))
    def tip(x,t):
        return .018+.008*sin(x*116-.7*t)+.004*cos(t*27)+.012*sin(t*8.-x*9.)**2
    for fold in range(2):
        vv=[];ff=[]
        for j in range(52):
            y=-.093+j*.007
            for i in range(29):
                x=-.066+i*.005
                h=tip(x,y)
                vv.append((x+fold*.03,y+fold*.039,h+.032*fold))
                k=len(vv)-1
                if i*j:ff.append((k-30,k-29,k,k-1))
        o=stick(mesh("Knitted strip",vv,ff,yarn),g)
        o.data.polygons.foreach_set("use_smooth",[True]*len(ff))
        o.modifiers.new("Deep pile","SOLIDIFY").thickness=.012
        for i in range(29):
            x=-.066+i*.005
            h=tip(x,-.09)
            p=V((x+fold*.03,-.09+fold*.039,h+.032*fold))
            stick(hose("Tassel",yarn if i%8 else hem,.00146,
                [p,p+V((.002,-.011,-.005)),(p.x+.006*sin(i),p.y-.031,.005+.011*fold),
                (p.x+.004*cos(i),p.y-.043+.005*cos(i),.005+.007*fold)]),g)


def stage(opts):
    palette()
    hall()
    gate()
    tickets()
    phone()
    scarf()
    source("Concourse",(-.565,.067,3.221),(-.05,.319,1.13),39.,(.561,.777,1.),.817,.42)
    source("Relief",(-1.472,.859,2.136),(-.106,.44,1.283),43.,(.996,.639,.366),.296,1.418)
    source("Long wall",(.984,4.893,3.185),(-.114,1.778,1.015),562.,(.976,.737,.557),3.42,2.088,False)
    source("Check-in",(-.063,-1.664,2.27),(-.124,.421,1.296),21.,(.929,.948,.977),1.146,.466,True)
    source("Seat row",(-2.1,3.58,3.284),(-.01,2.027,1.699),97.,(.494,.795,1.),1.557)
    source("Apron",(.632,7.832,5.684),(-.186,.477,1.233),1281.,(1.,.721,.484),.78,1.681)
    source("Slot light",(-.997,-.264,1.591),(-.053,-.075,1.015),6.28,(.431,.61,.994),.778,.097)
    return {}


def figure(f):
    lean=key(f,(1,8),(19,6),(47,9),(68,11),(82,13),(116,28),(134,24),(146,21),(173,13),(206,8),(232,6),(260,8))
    return blocking(path(f,(1,(-.143,.512,.827)),(32,(-.106,.529,.831)),(68,(-.092,.502,.822)),
                          (116,(-.108,.461,.802)),(144,(-.104,.473,.809)),(197,(-.086,.51,.829)),(256,(-.137,.508,.827))),
        lean+.32*sin(f*.1),key(f,(1,9),(44,16),(58,11),(113,23),(144,19),(174,5),(225,1),(257,7)),
        key(f,(1,29),(33,39),(58,-21),(92,-18),(144,-4),(181,14),(209,17),(224,6),(244,21),(264,5)),
        key(f,(1,4),(31,2),(66,28),(109,19),(159,26),(190,24),(211,15),(223,-2),(254,-1),(270,-4)),
        key(f,(1,-4),(36,2),(64,1),(132,-8),(206,4),(235,9),(260,3)),
        {"Right":((-.234,.413,.111),-6,0),"Left":((.035,.562,.113),18,0)},cant=2.2*cos(f*.074))


def touch():
    # Support point taken from the actual posed finger mesh. Both slips
    # travel on this point until friction arrests the lower card.
    vertices,_,_,poses=G.glove(WHO,True,"Right")
    d=V(DIRECTION).normalized()
    mat=triad(d,V(NORMAL).cross(d))
    return min((mat@V(v) for v in vertices*(1.-3.*PRESS)+poses[0]*(3.*PRESS)),key=lambda p:p.z)


def hands(side,f,loc,rot):
    if side=="Right":
        p=slipline(f,1)+V((-.042,.012,-.00063))-point
        if f<=52:
            button=V((-.318,.105,TOP+.1663))-point
            p=path(f,(1,button+V((.008,.009,.043))),(8,button+V((0,0,.005))),
                (10,button),(12,button-V((0,0,.005))),(16,button-V((0,0,.005))),
                (24,button+V((.036,-.014,.068))),(33,button+V((.098,-.009,.093))),
                (41,p+V((-.056,-.024,.136))),(52,p+V((-.061,-.052,.096))))
            return dict(to=p,direction=DIRECTION,normal=NORMAL,lift=(0.,-.073,.013),
                        pole=path(f,(1,(-.839,.618,-.561)),(43,(-.85,.612,-.34))),bend=104.)
        p+=path(f,(52,(-.061,-.052,.096)),
          (67,(-.022,-.005,.034)),(75,(0,0,0)),(145,(0,0,0)),(154,(-.009,.013,.042)),
          (173,(-.059,.137,.069)),(191,(-.091,.163,.087)),(219,(-.069,.165,.035)),
          (264,(-.081,.179,.042)))
        return dict(to=p,direction=DIRECTION,normal=NORMAL,lift=(0.,-.073,.013),pole=(-.85,.612,-.34),bend=104.)
    p=path(f,(1,(.102,.232,1.07155)),(153,(.102,.232,1.07155)),
      (175,(.109,.214,1.126)),(198,(.063,.143,1.129)),(219,(.066,.153,1.126)),
      (241,(.099,.166,1.151)),(268,(.101,.221,1.125)))
    return dict(to=p,direction=(-.204,-1.,-.185),normal=(.172,.031,1.),lift=(0.,-.054,.0),
                pole=(.78,.42,-.77),bend=96.)


def direct(tid,spec,scene,actors,n):
    global point
    point=touch()
    move(actors["patient"],n,figure,hands,"Last Sunday • the transfer counter")
    scene.view_settings.exposure=.341
    project(scene,n,[
        (1,(.038,-1.016,1.531),(.076,.232,1.34),40.,1.296,-1.),
        (14,(.094,-.974,1.547),(.108,.197,1.362),39.,1.225,-1.56),
        (37,(.144,-.94,1.569),(.201,.212,1.358),46.,1.151,-.89),
        (49,(.128,-.948,1.563),(.185,.189,1.333),45.,1.172,-1.1),
        (65,(.018,-.872,1.544),(-.059,.181,1.222),44.,1.137,1.82),
        (87,(-.119,-.71,1.534),(-.122,.038,1.054),46.,.919,2.31),
        (113,(-.18,-.557,1.514),(-.077,-.138,1.018),47.,.65,-1.24),
        (137,(-.151,-.442,1.483),(-.092,-.145,1.006),49.,.572,-1.87),
        (155,(-.117,-.424,1.463),(-.059,-.144,1.009),50.,.548,-.28),
        (176,(-.061,-.398,1.439),(-.036,-.158,1.01),48.,.493,1.78),
        (191,(-.031,-.41,1.471),(-.028,-.165,1.023),47.,.517,1.815),
        (211,(-.069,-.625,1.514),(-.075,.127,1.214),42.,.813,-2.08),
        (230,(-.113,-.815,1.491),(-.061,.278,1.421),46.,1.17,-1.66),
        (253,(-.128,-.776,1.479),(-.024,.32,1.424),49.,1.073,-1.23),
        (270,(-.097,-.742,1.491),(.013,.284,1.416),48.,1.062,-1.74)],.00103,5.)

