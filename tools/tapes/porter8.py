"""Switchboard field technician's duplicate. Two reels occupy the same frame.

First expose ns_kitchen. Run this file in ordinary Python, supplying its
negative folder and a reel folder (default SLOP_EXPOSURES/switchboard).
The 4:3 receiver is an emissive spherical faceplate in the photographed
room. One distinct exposure per kitchen frame. No image holds during the
cup turn. Set SLOP_TV if the reel directory needs to live elsewhere.
"""
import os
import sys
from pathlib import Path
from math import pi,sqrt,cos,sin,radians,exp,atan2
import random


def location():
    return Path(os.getenv("SLOP_TV", Path(os.getenv("SLOP_EXPOSURES","."))/"switchboard"))


def dub(neg,out):
    import json
    import cv2 as cv
    import numpy as np
    cv.setNumThreads(2)
    slate=json.loads((neg/"ready.json").read_text())
    assert slate["id"]=="ns_kitchen" and slate["frames"]==366 and slate["rate"]==30
    out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(231982)
    h,w=396,528
    # Worn phosphors, one line sync error at startup. The change in the
    # television's light on the wall is keyed independently in the set.
    y,x=np.mgrid[:h,:w]
    vignette=np.clip(1.165-.31*((x/w*2-1)**2+(y/h*2-1)**2),.48,1.)
    for f in range(1,271):
        image=np.zeros((h,w,3))
        if 26<=f<=181:
            picture=cv.imread(str(neg/("%04d.jpg"%(f+185))))
            picture=cv.resize(picture,(w,h),interpolation=cv.INTER_AREA)
            image=picture*.76+cv.cvtColor(picture,cv.COLOR_BGR2GRAY)[...,None]*.24
            image*=np.array([1.19,1.08,.94])
            image[...,2]=np.roll(image[...,2],1,1)
            if f in (26,27,28,29,31):
                image=np.roll(image,(31-f)*67,0)
        if f<26 or f>=182:
            image[:]=8 if f<=21 else (103 if f<187 else 13)
        hash_=rng.normal(0.,51 if f in (23,24,25,182,183,184,185,186) else 4,(h,w))
        band=np.exp(-((y-((f*6+50)%(h+131)-71))/41.)**2)
        gain=(.94-.16*(y%2)-.164*band)*vignette
        pic=np.clip(image*gain[...,None]+hash_[...,None]+7,0,255).astype("uint8")
        assert cv.imwrite(str(out/("%04d.jpg"%f)),pic,[cv.IMWRITE_JPEG_QUALITY,96])
    print(out)


if __name__=="__main__":
    dub(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else location())
    raise SystemExit(0)


import bpy
from mathutils import Vector as V
import tape_scene as T
import mortuary8 as M
import ward8 as W
from mortuary8 import anchor, parent, text, source, rod, box, hose, ring, mesh, noise_mat
from working8 import set_up, move, op_camera, key, path, smooth, animate, rx,ry,rz,TAU


def prepare(tid,s):
    who=dict(identity=12,expression="weak",shirt="driver",tight_collar=True,
        beats=[[1,.18],[28,.21],[47,.4],[122,.61],[143,.69],[186,.33],[223,.29],[269,.58]],
        blink=[19,48,92,136,161,199,244],gaze=[[1,.32,-.21],[18,.66,.51],[29,.14,-.51],[130,.09,-.62],
         [138,.71,.57],[179,.79,.22],[192,.14,-.43],[226,.22,-.59]],
        gripR=[[1,.569],[28,.585],[54,.553],[113,.529],[143,.59],[196,.601],[238,.512]],
        gripL=[[1,.585],[34,.575],[111,.53],[141,.606],[211,.57],[256,.552]])
    cues=[[1,"low trolley and fluorescent din"],[7,"rubber seam, sole on wax"],[16,"bearing squeal"],
        [23,"valve pops, degauss circuit kicks"],[28,"right caster hits lip"],[34,"shelf shudders"],
        [53,"a little whistle on the set"],[74,"the cup turns on the table"],[98,"cold porcelain scraped"],
        [131,"the wall phone rings"],[158,"the contact repeats"],[181,"flyback falls to static"],
        [192,"brake meets his shoe"],[202,"pull back, metal heel"],[211,"the corner drops"],
        [229,"a small glint, brass against ceramic"],[249,"muted second call"]]
    set_up(s,stage,"office",who,"vhs","Berlin. A fitter exposes the trolley over a service cassette. The set plays a different tape.",
           cues,wear=.69,counter=1832,dropouts=[.75,4.29,6.11])
    s["vhs"].update(violence=.135)


def faceplate():
    strip=location()
    assert (strip/"0270.jpg").is_file(), "Expose and dub ns_kitchen first"
    glass=T.L.mat("Flint glass",(.027,.044,.051),rough=.214)
    nodes=glass.node_tree.nodes
    bs=nodes.get("Principled BSDF")
    bs.inputs["Specular IOR Level"].default_value=.29
    im=nodes.new("ShaderNodeTexImage")
    im.image=bpy.data.images.load(str(strip/"0001.jpg"))
    im.image.source="SEQUENCE"
    im.image_user.frame_start=1
    im.image_user.frame_offset=0
    im.image_user.frame_duration=270
    im.image_user.use_auto_refresh=True
    im.extension="CLIP"
    glass.node_tree.links.new(im.outputs["Color"],bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value=2.45
    verts=[];uv=[];faces=[]
    nx,ny=48,36
    for j in range(ny+1):
        v=2*j/ny-1
        for i in range(nx+1):
            u=2*i/nx-1
            uv.append((i/nx,j/ny))
            verts.append((.202*u*(1.-.046*v**6),-.024+.013*u*u+.009*v*v,.15*v*(1.-.047*u**6)))
            k=len(verts)-1
            if i*j:
                faces.append((k-nx-2,k-nx-1,k,k-1))
    o=mesh("Rounded receiver • trolley 04",verts,faces,glass)
    layer=o.data.uv_layers.new(name="Active raster")
    for i,t in enumerate(o.data.loops):
        layer.data[i].uv=uv[t.vertex_index]
    for p in o.data.polygons:p.use_smooth=True
    return o


def receiver():
    front=anchor("Receiver • 1978",(0.,-.226,1.101))
    def add(o):
        o.parent=front
        return o
    add(box("Oiled walnut",(.631,.411,.443),(0,.236,0),walnut,.024))
    add(box("High voltage case",(.46,.10,.321),(-.037,.452,.017),M.gasket,.036))
    add(box("Scuffed bezel",(.629,.039,.432),(0,.027,0),M.black,.017))
    add(box("Beading",(.593,.018,.407),(0,.008,0),W.old,.008))
    add(box("Bakelite trim",(.454,.024,.38),(-.058,-.006,0),W.matte,.011))
    add(box("Inset",(.429,.019,.346),(-.058,-.014,.011),M.gasket,.009))
    add(faceplate()).location=(-.058,-.024,.011)
    add(text("A U R O R A     •     S  5 0",(-.066,-.0193,-.16),.0132,M.cream))
    add(box("Channel changer",(.109,.022,.378),(.222,-.004,0),walnut,.006))
    for z in [.074,.14]:
        add(rod("Knurled dial",(.214,-.011,z),(.214,-.036,z),.029,M.brushed,42))
        add(rod("Inner dial",(.214,-.035,z),(.214,-.041,z),.025,W.matte,42))
        add(box("Index",(.006,.007,.039),(.214,-.045,z),W.khaki,.002,(0,27 if z>.1 else -14,0)))
        for j in range(13):
            a=(j-6)*.34
            x,h=.214+.034*sin(a),z+.034*cos(a)
            add(rod("Setting",(x,-.015,h),(x,-.017,h),.0017,M.cream,8))
    for j in range(16):
        add(box("Speaker slit",(.075,.006,.005),(.221,-.017,.018-j*.009),M.black,.002))
    add(box("Power strip",(.082,.012,.032),(.221,-.022,-.15),W.matte))
    add(rod("Pilot",(.25,-.029,-.149),(.25,-.034,-.149),.0042,M.pilot,16))
    add(box("Switch",(.029,.016,.015),(.201,-.034,-.151),W.khaki))
    for s in (-1,1):
        add(box("Plinth",(.055,.321,.026),(s*.247,.206,-.229),M.gasket))
        for i in range(14):
            add(box("Heat slot",(.008,.115,.009),(s*(.084+i*.013),.298,.219),M.deep))
            add(box("Vent",(.008,.106,.009),(s*.315,.316,.147-i*.017),M.gasket))
    return front


def travel(f):
    return key(f,(-24,-.973),(2,-.423),(23,-.033),(28,.0),(30,-.009),(36,-.003),
               (45,-.005),(179,-.005),(187,.001),(194,-.004),(199,.0),
               (208,-.095),(215,-.171),(221,-.166),(232,-.168),(261,-.168))


def trolley():
    unit=anchor("Trolley 04")
    def add(o):
        o.parent=unit
        return o
    # Bent tubular handle, stretcher strap and the worn grips from the ward.
    for s in (-1,1):
        y=.229*s
        add(rod("Stringer",(-.381,y,.209),(.381,y,.209),.021,M.white))
        add(rod("Handle riser",(-.36,y,.805),(-.537,y,1.015),.02,W.blue))
        add(rod("Corner",(-.537,y,1.015),(-.537,y,1.043),.02,M.chrome))
        for x in (-.341,.341):
            add(rod("Frame",(x,y,.185),(x,y,.814),.0127,M.chrome))
            add(rod("Socket",(x,y,.186),(x,y,.258),.021,M.brushed))
            add(rod("Socket",(x,y,.724),(x,y,.803),.021,W.blue))
            add(rod("Bolt",(x,y,.124),(x,y,.208),.025,M.chrome))
            add(rod("Race",(x,y,.151),(x,y,.18),.034,W.old))
            add(ring("Bearing",(x,y,.14),.027,.006,M.brushed,"XY"))
            for j in (-1,1):
                add(box("Fork",(.044,.009,.092),(x-.013,y+.025*j,.111),W.blue,.007,(0,21,0)))
            x-=.028
            add(rod("Axle",(x,y-.036,.067),(x,y+.036,.067),.011,M.brushed,6))
            pivot=add(anchor("Contact",(x,y,.067)))
            parent(pivot,[ring("Solid rubber",(0,0,0),.052,.015,M.gasket),
               ring("Band",(0,0,0),.045,.009,M.brushed),
               rod("Hub",(0,-.016,0),(0,.016,0),.024,M.rusted,32)]+
               [rod("Spoke",(0,0,0),(.045*sin(TAU*i/6),0,.045*cos(TAU*i/6)),.006,W.milk) for i in range(6)])
            for j in range(11):
                a=TAU*j/11+.31*s
                v=V((.065*sin(a),0,.065*cos(a)))
                rod("Compression line",v+V((0,-.007,0)),v+V((0,.007,0)),.00095,M.deep,7).parent=pivot
            animate(pivot,"rotation_euler",[(f,(0,travel(f)/.067,0)) for f in range(1,271)])
    add(rod("Grip",(-.537,-.236,1.043),(-.537,.236,1.043),.018,M.gasket))
    add(box("Latch",(.067,.062,.021),(-.537,.016,1.045),W.pink))
    for z in (.281,.824):
        add(box("Shelf",(.807,.579,.071),(0.,0.,z),W.blue,.011))
        add(box("Buffer",(.814,.581,.018),(0.,0.,z-.011),M.gasket,.007))
        add(box("Rubber mat",(.782,.554,.006),(0.,0.,z+.036),W.matte))
        for x in (-.341,.341):
            add(rod("Rivet",(x,-.289,z+.014),(x,-.294,z+.014),.009,M.brushed))
    add(receiver())
    # Disconnected lead. The plug swings beneath the ballast shelf.
    add(hose("Twisted flex",W.matte,.0057,[(.105,.231,1.047),(.317,.207,1.017),(.423,.093,.903),
         (.434,-.199,.852),(.277,-.321,.857),(.191,-.321,.849)]))
    pivot=add(anchor("Flex",(.191,-.321,.849)))
    parent(pivot,[hose("Mains cable",W.matte,.0058,[(0,0,0),(-.037,0,-.123),(.017,.006,-.229),(.018,0,-.314)]),
          rod("Strain relief",(.018,0,-.291),(.018,0,-.331),.009,W.pink),
          rod("Cable end",(.018,0,-.322),(.018,0,-.361),.025,W.khaki,32),
          box("Plug",(.068,.043,.039),(.018,0,-.367),W.khaki,.012)]+
          [rod("Bare plug pin",(.018+i*.016,0,-.375),(.018+i*.016,0,-.418),.004,M.brass) for i in (-1,1)])
    def sway(f):
        return .063*sin(.229*f-.431)+sum((f>=a)*b*exp(-max(0,f-a)/31)*sin(.192*(f-a)) for a,b in [(23,-.535),(188,-.14),(204,.44),(215,-.33)])
    animate(pivot,"rotation_euler",[(f,(.036*sin(.12*f),sway(f),.47*cos(.068*f))) for f in range(1,271)])
    add(box("Safety",(.456,.005,.048),(-.049,-.293,.828),W.ribbon))
    add(text("VOR ANRUF STECKER ZIEHEN",(-.049,-.296,.829),.025,W.umber))
    add(box("Stock card",(.182,.006,.057),(-.205,-.296,.28),M.paper))
    add(text("DIENST  04",(-.205,-.301,.28),.036,W.umber))
    for i in range(4):
        add(box("Programme box",(.242,.209,.041),(-.144,-.003,.342+i*.043),W.skin if i==3 else W.matte,.004))
        add(box("Address",(.121,.004,.029),(-.144,-.108,.34+i*.043),M.card))
        add(text(["03 / A","001 C","7","02"][i],(-.145,-.111,.341+i*.043),.014,W.umber))
    add(rod("Extension",(.266,.108,.32),(.266,.108,.366),.076,W.matte))
    for i in range(6):
        add(ring("Cable",(.266,.108,.37+i*.012),.087+.004*cos(i),.008,W.matte,"XY"))
    animate(unit,"location",[(f,(travel(f),0,0)) for f in range(1,271)])
    animate(unit,"rotation_euler",[(f,(0.,-.0057*exp(-abs(f-27)/5)*sin(.917*f)-.0043*exp(-abs(f-210)/5)*cos(.57*f),0.)) for f in range(1,271)])


def bell(f):
    return max(smooth(i,i+1,f)*(1.-smooth(i+12,i+18,f)) for i in (131,158,249))


def exchange():
    # The same switchboard extension and pfennigs as in Corridor C.
    prior=set(bpy.data.objects)
    handle=W.call_box()
    handle.location=W.HOOK
    handle.rotation_euler=(0.,radians(-3.),-pi*.5)
    mount=anchor("Trolley line")
    for ob in set(bpy.data.objects)-prior-{mount}:
        if not ob.parent:ob.parent=mount
    # Convert old right wall to north.
    mount.rotation_euler.z=pi*.5
    mount.location=(-.041,-1.302,.232)
    p=(.356,.271,1.577)
    q=(.391,.438,1.49)
    points=[]
    for j in range(420):
        u=j/419
        a=TAU*37*u
        y=p[1]+(q[1]-p[1])*u-.051*sin(u*pi)
        z=p[2]+(q[2]-p[2])*u-.392*sin(u*pi)
        x=p[0]+(q[0]-p[0])*u
        h=V((0,q[1]-p[1]-.051*pi*cos(u*pi),q[2]-p[2]-.392*pi*cos(u*pi))).normalized()
        points.append(V((x+.0081*sin(a),y-.0081*h.z*cos(a),z+.0081*h.y*cos(a))))
    hose("Spring lead",W.matte,.0033,points,False)
    rod("Lower cap",(.389,.442,1.487),(.389,.477,1.487),.016,W.matte)
    rod("Strain relief",(.389,.439,1.456),(.389,.439,1.49),.0088,W.matte)
    rod("Crimp",(.355,.272,1.588),(.355,.272,1.553),.009,W.matte)
    for i in range(12):
        text("123456789*0#"[i],(.43+i%3*.043,.394,1.803-i//3*.043),.022,M.cream)
    for x in (.236,.546):
        for z in (1.506,1.887):
            rod("Screw head",(x,.46,z),(x,.449,z),.0062,M.brushed)
            box("Slot",(.007,.002,.0018),(x,.448,z),W.matte,.00051,(0,38.,0))
    box("Call window",(.081,.066,.071),(.391,.441,1.974),W.blue,.009)
    box("Ruby lens",(.064,.023,.056),(.391,.397,1.974),W.pink,.01)
    lamp=box("Contact",(.061,.022,.052),(.391,.393,1.974),M.pilot,.007)
    animate(lamp,"scale",[(f,(1.,1. if bell(f)>.35 else .01,1.)) for f in range(1,271)])
    a=source("Calling",(.398,.335,1.987),(.421,.46,1.92),3.,(1.,.038,.003),.123,.086)
    animate(a.data,"energy",[(f,.011+bell(f)*(3.17+.44*sin(2.1*f))) for f in range(1,271)])
    animate(handle,"rotation_euler",[(f,(.006*bell(f)*sin(1.89*f),radians(-3.)+.009*bell(f)*sin(f*2.13),-pi*.5)) for f in range(1,271)])
    rod("Armoured entry",(.386,.49,1.781),(.386,.49,3.11),.013,M.brushed)
    for z in (2.06,2.361,2.565):
        rod("Stay",(.386,.49,z-.011),(.386,.49,z+.011),.019,W.old)
    # Dangling DIN lead two inches short of the wall socket.
    hose("Jack",W.teal,.004,[(.569,.475,1.622),(.612,.475,1.516),(.655,.477,1.467),(.667,.463,1.395)])
    box("DIN jack",(.032,.023,.049),(.667,.463,1.377),W.khaki)
    for i in (-1,1):
        rod("Pin",(.667+i*.008,.462,1.363),(.667+i*.008,.462,1.342),.002,M.brass)
    box("Telephone point",(.116,.053,.108),(.79,.479,1.343),W.milk)
    box("Right socket",(.032,.018,.041),(.79,.451,1.343),W.matte)
    for j in (-1,1):
        rod("Screw",(.79+.041*j,.454,1.343),(.79+.041*j,.45,1.343),.004,M.brushed)


def crack():
    # Brass bow is visible under the broken front edge. The engraved plate
    # is deliberately withheld until the later witness takes up the tile.
    rng=random.Random(2347)
    stone=noise_mat("Asphalt tile",(.048,.065,.067),(.222,.231,.211),32,.36,.12,(1,1.14,1),.00027)
    mortar=noise_mat("Cement",(.042,.036,.026),(.237,.159,.112),153,.76,.04,(1,1,1),.00043)
    grit=noise_mat("Fragments",(.115,.077,.031),(.47,.331,.194),42,.73,0.,(3,1,1),.00026)
    brass=noise_mat("Key brass",(.287,.101,.019),(.924,.558,.186),123,.209,.69,(.7,4.,1.8),.000053)
    braid=noise_mat("Green cord",(.007,.099,.026),(.052,.381,.126),271,.55,0.,(6,1,1),.0003)
    # Tile vertices at x=.284,.591 and y=-.279,.028
    box("Floor bed",(9,6,.117),(0,-2.046,-.076),mortar)
    for i in range(-11,11):
        for j in range(-11,3):
            if i==j==0:continue
            mat=W.blue if j==1 else (W.ash if rng.random()<.5 else stone)
            box("Floor",(.303,.303,.017),(.4375+i*.307,-.1255+.307*j,-.0085),mat,.00092)
    pts=[(.285,-.181),(.296,-.195),(.298,-.191),(.311,-.209),(.308,-.215),(.327,-.231),
         (.329,-.247),(.354,-.257),(.349,-.268),(.363,-.277),(.589,-.277),(.589,.026),(.285,.026)]
    verts=[(x,y,h+max(0,.235-(x+y))*.144) for h in (-.016,0.) for x,y in pts]
    k=len(pts)
    faces=[tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
    corner=mesh("Proud edge",verts,faces,stone)
    corner.data.materials.append(mortar)
    for j in list(corner.data.polygons)[1:]:j.material_index=1
    M.ease_edges(corner,.00066)
    for i in range(55):
        x,y=.286+rng.random()*.079,-.277+rng.random()*.082
        z=-.014 if y<-.24 or x<.32 else -.013
        a=rng.uniform(.0005,.0046)
        box("Loose aggregate",(a*1.74,1.12*a,.97*a),(x,y,z),grit if i%4==3 else mortar,a*.14,
           tuple(rng.uniform(-71.,67.) for _ in range(3)))
    # Bow lies partly raised, resting on the bed of fragmentary tile.
    g=anchor("Caretaker's key",(.322,-.267,.0055))
    g.rotation_euler=(.069,.085,radians(48.))
    parent(g,[ring("Bow",(0,0,0),.0128,.0032,brass,"XY"),
              ring("Circular ridge",(0,0,.0016),.0141,.0011,brass,"XY"),
              rod("Shank",(.012,0,0),(.089,0,0),.004,brass,32),
              rod("Collar",(.013,0,0),(.021,0,0),.0063,brass,32),
              rod("Collar",(.024,0,0),(.026,0,0),.0056,brass,32),
              box("Bit",(.017,.014,.004),(.076,-.008,0.),brass,.0018)]+
              [box("Ward",(.003,.008,.004),(.07+i*.006,-.014,0),brass,.00067) for i in range(3)])
    # Hand-tied double loop disappears into the crack.
    pts=[(.345,-.245,-.004),(.332,-.262,-.004),(.317,-.282,.004),(.306,-.279,.008),(.31,-.269,.011),
         (.316,-.263,.008),(.315,-.268,-.002),(.303,-.274,.003),(.295,-.298,.003),(.273,-.304,.003),
         (.246,-.294,.002),(.263,-.285,.002),(.274,-.282,.001),(.289,-.262,-.006),(.31,-.231,-.006),(.344,-.223,-.006)]
    hose("Cord",braid,.00195,pts)
    for z in (.005,.007,.009):
        ring("Knot",(.307,-.276,z),.0041,.00155,braid,"XY")
    for i in range(21):
        x,y=rng.uniform(.222,.471),rng.uniform(-.406,-.292)
        hose("Scuff",M.gasket,.000093,[(x,y,.00015),(x+.004,y+.0005,.00015),(x+.037*rng.random()+.005,y,.0001)])
    for x in [.069,.11,.179]:
        box("Wear",(.031,.003,.00022),(x,-.231,.0001),M.gasket,.00001)
    beam=source("Under the wheel",(.489,-.424,.182),(.318,-.266,.006),1.2,(1.,.672,.338),.051,.018)
    animate(beam,"location",[(189,(.701,-.309,.206)),(219,(.347,-.287,.162)),(230,(.272,-.218,.104)),
                (249,(.186,-.26,.094)),(270,(.18,-.36,.103))])
    animate(beam.data,"energy",[(1,.018),(198,.02),(218,.367),(228,1.3),(235,.72),(249,.084),(270,.21)])


def stage(options):
    global walnut
    W.finish()
    walnut=noise_mat("Walnut veneer",(.049,.017,.007),(.266,.093,.049),9.,.311,.027,(.777,8.,24.),.00019)
    rng=random.Random(1849)
    T.L.world((.081,.142,.157),.196)
    box("Ward wall",(8.061,.156,3.092),(0,.602,1.546),W.pale)
    M.ceramic("Wainscot",(-3.993,.524,0.),40,7,.20,(90,0,0),W.tiles,rng)
    box("Skirting",(8.071,.074,.123),(0,.491,.061),W.blue)
    box("Oak rail",(8.04,.078,.077),(0,.481,.705),W.skin,.011)
    box("Brass rail",(8.04,.017,.018),(0,.436,.707),W.old)
    box("Crown",(8.04,.039,.042),(0,.501,1.411),W.blue)
    for i in [-2,-1,0,1,2]:
        rod("Screw",(i*.423,.427,.71),(i*.423,.419,.71),.008,W.old,6)
    # Ledger window behind the switchboard clerk.
    box("Booth",(.89,.047,.996),(-.397,.489,1.917),W.blue)
    box("Wire glass",(.82,.033,.896),(-.397,.454,1.937),W.frost)
    for i in range(18):
        box("Slats",(.834,.074,.009),(-.397,.414,1.51+i*.05),W.old,.0021,rot=(17.+8*cos(i*.7),0,0))
    for i in range(3):
        rod("Ladder cord",(-.72+i*.326,.371,1.5),(-.72+i*.326,.371,2.369),.002,W.umber)
    box("Sill",(.94,.138,.035),(-.396,.437,1.451),W.skin,.009)
    box("Ledger",(.187,.066,.03),(-.117,.402,1.479),M.paper)
    for x in (-1.604,1.681):
        box("Frame",(1.17,.183,2.36),(x,.47,1.179),W.blue,.022)
        box("Leaf",(1.056,.092,2.256),(x,.355,1.126),W.milk,.014)
        box("Brass plate",(.24,.041,.11),(x,.294,1.827),W.old,.009)
        text("C  /  %d"%(4 if x<0 else 5),(x,.271,1.827),.061,M.cream)
        box("Collision guard",(1.034,.033,.359),(x,.295,.234),M.brushed,.011)
        rod("Latch",(x-.39,.297,1.09),(x-.39,.209,1.09),.027,W.teal)
        rod("Bail",(x-.39,.209,1.09),(x-.248,.209,1.09),.02,M.brushed)
    for i in range(2):
        rod("Riser",(.975-i*.077,.449,0),(.975-i*.077,.449,2.982),.017,W.old)
        for z in (.342,1.137,1.932):
            rod("Coupler",(.975-i*.077,.449,z),(.975-i*.077,.449,z+.05),.023,M.brushed)
    box("Card",(.243,.006,.332),(.737,.506,1.943),W.card,rot=(0,1.,0))
    box("Tab",(.098,.004,.054),(.737,.499,2.091),W.ribbon)
    text("DIENST",(.736,.496,2.035),.044,W.umber)
    text("06  -  14     C",(.737,.496,1.998),.021,W.pink)
    for i in range(8):
        box("Signature",(rng.uniform(.061,.162),.001,.0037),(.728,.502,1.968-i*.019),W.umber)
    source("Check light",(-.278,-.673,1.713),(-1.17,-.051,1.626),6.4,(.671,.799,.819),.57,.232)
    box("Header line",(.153,.001,.002),(.736,.5,2.021),W.pink)
    for i,name in enumerate(("Aufzug","Befehl","Wache","Nachtdienst")):
        text(name,(.646,.498,1.957-i*.038),.0123,W.umber,align="LEFT")
    crack()
    exchange()
    trolley()
    source("Cold shift",(1.031,-1.46,2.67),(-.479,.161,1.2),68,(.426,.837,.93),1.724,.341)
    source("Half open door",(-1.94,-.441,2.414),(-.037,.091,.571),54,(1.,.606,.292),1.317,.318)
    source("Floor kick",(.933,-.727,.309),(.218,-.219,.014),5.,(.849,.669,.537),.439,.165)
    source("Low return",(-.482,-1.939,1.549),(.073,.078,.707),16,(.407,.756,.855),.86,.74,False)
    # Screen throw on the top of his hands, under the operator and floor.
    l=source("Cathode",(-.082,-.286,1.091),(-.538,-1.152,1.04),.01,(.46,.824,1.),.385,.279)
    animate(l.data,"energy",[(f,.047+(5.+.51*cos(.411*f))*smooth(21,26,f)*(1.-smooth(178,189,f))) for f in range(1,271)])
    return {}


def step(f):
    x=-1.011+travel(min(f,48))
    u=(x+1.027)/.792+.162
    beat=TAU*u
    onward=1.-smooth(15,31,f)
    force=smooth(176,190,f)*(1.-smooth(194,220,f))
    seat=.88-.017*cos(2*beat-.47)*onward-.024*force-.042*smooth(199,213,f)
    feet={}
    for side,sign in (("Right",-1),("Left",1)):
        p=(u+(.5 if sign==1 else 0.))%1.
        pitch=onward*key(p,(0.,-6.),(.086,0.),(.412,0.),(.624,19.),(.723,29.),(.926,-9.),(1.,-6.))
        rise=onward*.068*sin(pi*max(0.,(p-.6)/.4))**1.51
        toe=.174 if pitch>0 else -.113
        h=.1165*cos(radians(pitch))+toe*sin(radians(pitch))
        dy=toe*(1.-cos(radians(pitch)))-.1165*sin(radians(pitch))
        back=sign<0
        d=smooth(190,213,f) if back else 0.
        elev=sin(d*pi)
        xx=x-((2*p-.6)*.396-.792*smooth(.6,1.,p)+dy+.023)-.228*d
        feet[side]=((xx,sign*(.114+.14*rise+.045*elev),h+rise+elev*.059),90.-sign*4.,pitch-8*elev)
        seat=min(seat,h+rise+sqrt(max(.13,.791**2-(xx-x)**2-.0017)))
    yaw=90.+3.7*onward*sin(beat+.62)
    lean=key(f,(1,9.),(25,6.),(38,11.),(75,15.),(126,16.),(141,5.),(173,6.),(190,14.),(214,5.),(250,20.))
    chest=-6.15*sin(beat+1.31)*onward-2.78-4.*smooth(28,99,f)+3.7*force
    look=key(f,(1,-17.),(16,4.),(27,-14.),(42,-25.),(67,-35.),(127,-31.),(142,31.),(165,27.),(183,7.),(210,-17.),(239,-22.))
    nod=key(f,(1,11.),(14,6.),(38,20.),(89,21.),(129,19.),(141,-17.),(159,-8.),(181,12.),(197,36.),(219,44.),(257,33.))
    return dict(seat=(x+.026*force-.127*smooth(199,218,f),-.008+.019*cos(beat+.3)-.04*smooth(17,57,f),seat),
        hips=(yaw,1.+force*2.,-1.3*cos(beat)),shoulders=(chest,lean+1.01*sin(f*.13),-1.+2.71*sin(f*.073)),
        look=(look,nod+.76*sin(f*.155),2.66*cos(.077*f)),feet=feet)


def grip(side,f,loc,rot):
    s=1. if side=="Left" else -1.
    return dict(to=(-.619+travel(f),s*.161,1.081),direction=(.985,-s*.09,.026),normal=(-.072,s*.023,.998),
                pole=(-.377,s*.533,-.87),lift=(0,-.036,-.017),bend=82.)


def direct(tid,spec,scene,actors,n):
    move(actors["patient"],n,step,grip,"No picture until he lets go")
    # Steps forward, then leans around the receiver. The tilt after the
    # number is a technician crouching to find the source of the scraping.
    pts=[(1,(.747,-2.211,1.537),(-.704,-.114,1.129)),
         (22,(.68,-2.322,1.269),(-.257,-.024,1.161)),
         (42,(.579,-1.924,1.32),(-.104,-.061,1.257)),
         (68,(.188,-1.146,1.205),(-.04,-.236,1.118)),
         (91,(.14,-.987,1.15),(-.069,-.24,1.082)),
         (113,(.109,-1.095,1.228),(-.066,-.237,1.116)),
         (130,(.25,-1.197,1.333),(.063,-.183,1.178)),
         (144,(.452,-1.292,1.495),(.367,.271,1.729)),
         (161,(.539,-1.179,1.563),(.427,.312,1.751)),
         (174,(.471,-1.214,1.53),(.491,.396,1.645)),
         (187,(.639,-1.301,1.102),(.25,-.111,.879)),
         (203,(.727,-1.174,.453),(.263,-.211,.158)),
         (218,(.611,-.838,.242),(.226,-.251,.073)),
         (239,(.455,-.644,.168),(.304,-.249,.033)),
         (256,(.436,-.625,.143),(.318,-.253,.024)),
         (270,(.423,-.602,.141),(.324,-.251,.023))]
    focus=[(1,2.57),(22,2.43),(41,1.685),(68,.943),(91,.762),(113,.884),(133,1.144),(147,1.596),
        (166,1.496),(180,1.53),(197,1.17),(207,1.051),(222,.661),(239,.445),(258,.412),(270,.396)]
    op_camera(scene,n,pts,[(1,32.),(34,31.),(67,45.),(93,49.),(126,39.),(144,44.),(164,52.),
       (189,30.),(208,32.),(230,48.),(265,64.)],focus,6.1,shake=[(1,.0024),(75,.0018),(145,.0021),(194,.0071),(218,.0026),(241,.00086)],
       roll=[(1,1.04),(33,-1.294),(79,-1.22),(130,1.3),(145,4.44),(176,.66),(194,-8.7),(218,1.52),(265,-.33)])
    scene.view_settings.exposure=.373


def postcast(tid,spec,scene,actors,n):
    import modern8_costume
    modern8_costume.office(actors["patient"])

