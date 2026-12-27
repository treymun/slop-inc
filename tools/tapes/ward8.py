"""Corridor C • the recording which should not play forward.
The surveillance lens is fixed. The porter and orderlies are walking
backwards in time. The woman crossing them carries a second cassette.
"""
from math import sin, cos, pi, exp, sqrt, radians
import random
import os
import bpy
from mathutils import Matrix, Vector as V, Euler, Quaternion
import numpy as np
import tape_scene as T
import mortuary8 as M
from mortuary8 import anchor, parent, text, source, rod, box, hose, ring, mesh, noise_mat
from wardrobe8 import cloth
from working8 import set_up, move, op_camera, key, path, smooth, animate, rx,ry,rz,TAU

TOTAL=240
NORTH=V((0,1,0))
PORTER=-.894


def prepare(tid,s):
    courier=dict(identity=0,outfit="ward",tight_collar=True,standing=True,cut="ponytail01",expression="dread",
        beats=[[1,.12],[41,.16],[73,.51],[109,.23],[148,.34],[175,.18],[199,.66],[224,.42],[237,.26]],
        blink=[26,78,108,149,180,212],
        gaze=[[1,.02,-.09],[42,.13,.11],[54,-.39,.01],[103,-.18,-.16],[113,.64,.25],
              [142,.06,.21],[180,.13,.06],[199,-.3,-.56],[211,-.14,-.4],[217,.16,.32],[240,.09,.31]],
        gripR=[[1,.526],[86,.527],[161,.53],[198,.526],[227,.535],[240,.529]],
        gripL=[[1,.17],[82,.39],[133,.15],[153,.05],[164,.386],[169,.524],[205,.528],[228,.531]])
    cues=[[1,"reverse television amplifier hum, valve fan"],[8,"first wheels click on loose seam"],
        [26,"key brushes cuff under the bell"],[36,"shoe slips away from camera"],
        [58,"corded phone rings, wrong direction"],[71,"second set of soles forward"],
        [88,"rising rattle of empty tray"],[115,"receiver knocks ear"],[130,"handset lifted from its cradle in reverse"],
        [153,"third wheel squeak ahead"],[169,"cassette clacks into second hand"],
        [182,"chain draws taut behind porter"],[202,"shoe stops"],[211,"small breath at mic"],[233,"forward rotary click"]]
    set_up(s,stage,"gown",courier,"cctv","Block C time-lapse head, played backwards by the ward clerk. The courier and her key continue against the flow.",
           cues,camera="BLOCK C   /   04",packet=131,wear=1.1)
    s["extras"]=[
        dict(char="office",glb="office_lib0.glb",clips=[dict(clip="Walking_Scan_with_Sudden_Look_Back",**{"from":0,"to":2},speed=.001)],
             pos=[0,0,0],yaw=0,sway=0.,skin={},acting=dict(identity=12,expression="weak",shirt="driver",lod="support",
                 tight_collar=True,beats=[[1,.23],[105,.47],[216,.15]],blink=[70,147,188],
                 gripR=[[1,.57],[240,.574]],gripL=[[1,.576],[240,.57]])),
        dict(char="home",glb="home_lib0.glb",clips=[dict(clip="Confused_Scratch",**{"from":0,"to":2},speed=.001)],
             pos=[0,0,0],yaw=0,sway=0.,skin={},acting=dict(identity=11,expression="speak",outfit="cardigan",dye=2,cut="bob02",
                 blink=[24,127,173],gripL=[[1,.59],[116,.59],[132,.59],[141,.1],[170,.2]],gripR=[[1,.22],[135,.08],[214,.33]]))]
    s["vhs"]["violence"]=.32


def finish():
    global ash,pale,skin,blue,milk,twine,tiles,old,pink,ribbon,umber,khaki,card,matte,magnetic,teal,frost
    M.metalwork()
    ash=noise_mat("Old cork",(.047,.057,.05),(.19,.213,.187),76,.253,.09,(1.,2.,1.),.00016)
    pale=noise_mat("Corridor plaster",(.189,.206,.177),(.406,.384,.297),4.,.79,0.,(1.,1.,.55),.0014)
    skin=noise_mat("Stained wood",(.061,.029,.017),(.319,.108,.046),3.65,.41,.04,(12,16,.33),.00031)
    blue=noise_mat("Corridor blue enamel",(.033,.072,.088),(.071,.163,.186),14,.42,.24,(3.,3.,6.),.00016)
    milk=noise_mat("Dispenser",(.116,.178,.161),(.295,.326,.257),12.,.328,.13)
    twine=cloth("Stockroom blue",(.085,.133,.134),(.194,.25,.224))
    tiles=[noise_mat("Enamel "+str(i),c,tuple(v*1.19 for v in c),31,.28,.19,(1.,1.,1.),.00018)
           for i,c in enumerate([(.135,.213,.201),(.142,.207,.185),(.092,.146,.15),(.032,.087,.093)])]
    old=noise_mat("Oxidised",(.103,.062,.029),(.383,.243,.118),19,.341,.62,(1.,2.,3.),.00053)
    pink=noise_mat("Old wine",(.131,.013,.012),(.233,.025,.026),23,.29,.22)
    ribbon=noise_mat("Decal",(.78,.455,.104),(.844,.68,.143),32,.442)
    umber=noise_mat("Old print",(.031,.017,.019),(.092,.054,.019),18,.68)
    khaki=noise_mat("Ivory plastic",(.327,.317,.237),(.646,.546,.363),7.,.347,.09,(1.,2.,1.),.00023)
    card=noise_mat("Envelope",(.59,.537,.402),(.728,.684,.518),33,.813)
    matte=noise_mat("Impact ABS",(.008,.01,.014),(.015,.017,.021),78,.42,.05,(1.,2.,3),.00009)
    magnetic=noise_mat("Tape",(.009,.007,.008),(.029,.021,.025),81,.287,.44)
    teal=noise_mat("Bakelite",(.013,.021,.061),(.024,.093,.156),38,.24,.13)
    frost=T.L.mat("Shut room",(.39,.41,.36),emit=(.538,.683,.54),emit_strength=.449)


def doorway(side,y,number,warm=False):
    # The marked call lamp and the empty bed slip are visible even when
    # played back without HUD. Three of the wards have been stripped.
    g=anchor("Door • %02d" % number,(side*1.797,y,0))
    g.rotation_euler.z=-side*pi/2
    def add(o):o.parent=g;return o
    add(box("Dark jamb",(1.037,.118,2.317),(0,.028,1.153),blue))
    add(box("Lining",(.922,.022,2.247),(0,-.028,1.119),M.deep))
    add(box("Door",(.899,.022,2.176),(0,-.034,1.11),skin,.007))
    add(box("Kick plate",(.893,.012,.287),(0,-.046,.181),M.brushed))
    add(box("Sign",(.348,.021,.216),(-.13,-.049,1.603),M.paper))
    add(text("C %02d"%number,(-.132,-.065,1.621),.139,blue))
    add(box("Glass frame",(.168,.021,.795),(.261,-.05,1.68),M.rusted))
    add(box("Inner blind",(.146,.012,.763),(.261,-.063,1.68),M.amber if warm else frost if number%2 else M.deep))
    for i in range(6):
        add(rod("Wire",(.189,-.074,1.367+i*.122),(.334,-.074,1.367+i*.122),.0024,M.gasket))
    add(box("Blank chart",(.215,.014,.123),(-.127,-.056,1.397),M.card))
    add(box("Latch",(.045,.027,.161),(.378,-.065,1.05),old))
    add(rod("Lever",(.378,-.076,1.086),(.378,-.144,1.086),.017,M.chrome))
    add(rod("Lever",(.378,-.144,1.086),(.25,-.144,1.086),.016,M.brushed))
    add(box("Night bell",(.123,.076,.217),(-.639,-.009,1.272),khaki,.011))
    add(rod("Bell",(-.639,-.035,1.315),(-.639,-.074,1.315),.032,pink))
    add(box("Nurse call",(.18,.133,.166),(.62,.022,2.24),blue))
    add(box("Lens",(.158,.064,.14),(.62,-.073,2.24),M.pilot if warm else M.cream,.024))
    if warm:
        l=source("Call",(-1.47,y+.59,2.181),(-1.81,y+.61,2.34),3.4,(1.,.025,.008),.184,shadow=False)
        animate(l.data,"energy",[(1,4.),(20,4.),(32,.14),(44,.16),(55,3.4),(68,2.9),(77,.42),(95,1.1),
                              (102,3.9),(138,4.2),(176,1.6),(214,4.1),(240,.26)])


def corridor():
    finish()
    rng=random.Random(9407)
    T.L.world((.097,.151,.179),.144)
    box("Threshold",(3.88,11.6,.082),(0,.12,-.048),M.gasket)
    box("Dropped ceiling",(3.88,11.6,.074),(0,.12,3.08),pale)
    box("Recess behind the camera",(3.88,.18,3.14),(0,-5.32,1.56),milk)
    box("Exit",(3.88,.145,3.14),(0,5.96,1.56),pale)
    for sign in (-1,1):
        x=sign*1.86
        box("Light plaster",(.14,11.61,3.15),(x+.069*sign,.12,1.56),pale)
        M.ceramic("Wainscot",(x,5.86 if sign==1 else -5.34,0.),56,7,.2,(90,0,-sign*90),tiles,rng)
        box("Skirting",(.053,11.6,.141),(x-.028*sign,.2,.07),blue)
        for y in [-3.,-.5,2.,4.5]:
            for z in (.482,.917):
                box("Bumper",(.089,1.429,.088),(x-.061*sign,y,z),blue,.022)
                box("Bakelite edge",(.023,1.422,.066),(x-.109*sign,y,z),milk,.018)
        for i,y in enumerate([-1.745,.755,3.255]):
            if sign==1 and i==0:continue
            doorway(sign,y,7+2*i+(sign+1)//2,sign==-1 and i==1)
        for z in (2.758,2.886):
            rod("Heat line",(x-.098*sign,-5,z),(x-.098*sign,5.88,z),.033,M.white)
            for k in range(6):
                y=k*1.56-3.35
                rod("Coupling",(x-.098*sign,y,z),(x-.098*sign,y+.087,z),.039,old)
        box("Recess",(1.12,.078,2.323),(sign*.561,5.781,1.154),M.deep)
        box("Leaf",(1.067,.041,2.266),(sign*.549,5.728,1.157),blue)
        box("Half light",(.831,.031,.869),(sign*.55,5.702,1.694),M.gasket)
        box("Glass",(.782,.024,.824),(sign*.55,5.68,1.694),M.pale)
        for k in range(7):
            rod("Guard",(sign*(.223+k*.109),5.648,1.28),(sign*(.223+k*.109),5.648,2.11),.009,milk)
        rod("Handle",(sign*.143,5.61,.923),(sign*.143,5.61,1.392),.025,old)
        box("Kick plate",(.974,.022,.446),(sign*.551,5.692,.274),M.brushed)
        for z in [.958,1.302]:
            rod("Mount",(sign*.143,5.61,z),(sign*.143,5.74,z),.021,M.brushed)
    box("Green glass",(1.17,.069,.245),(0,5.73,2.512),M.green)
    text("NOTAUSGANG",(0,5.68,2.513),.154,M.deep)
    for row,z in enumerate([1.12,1.172,1.239]):
        for i in range(13):
            p=((i-6)*.032,5.569,z-.048*cos((i-6)*.247)+(-.004+.021*row)*(i-5)/5.)
            chain=ring("Chain",p,.022,.0053,M.brass,"XZ",i%2*.956)
            chain.scale.x=1.31
    box("Lock",(.087,.042,.127),(.036,5.534,.983),old,.016)
    ring("Hasp",(.036,5.54,1.05),.028,.008,M.brushed)
    for i in range(12):
        x=(i-5.5)*.309
        for j in range(36):
            y=j*.309-5.09
            mat=ash if i not in (1,10) else blue
            if j in (8,9,31):mat=blue if i not in (1,10) else ash
            box("Waxed terrazzo",(.308,.308,.012),(x,y,-.006),mat,.00096)
    for y in [-3.82,-.571,2.538,4.88]:
        box("Tray",(.437,1.514,.101),(0,y,2.973),blue,.018)
        for x in [-.136,0,.136]:
            rod("Tube",(x,y-.673,2.898),(x,y+.673,2.898),.031,M.tube if y>-.57 else frost)
        for x in [-.218,.218]:
            box("Lip",(.023,1.48,.109),(x,y,2.903),M.brushed)
    box("Open desk",(.141,2.14,1.021),(1.794,-1.73,1.807),blue,.018)
    box("Reception",(.032,1.985,.932),(1.699,-1.73,1.817),M.amber)
    for i in range(21):
        box("Half closed blinds",(.061,2.001,.016),(1.659,-1.73,1.37+i*.044),old,.002,rot=(0,-33,0))
    for i in range(3):
        box("Metalwork",(.141,.052,.929),(1.658,-2.655+i*.916,1.817),M.brushed)
    box("Counter",(.293,2.23,.071),(1.687,-1.73,1.291),M.brushed,.019)
    box("Shift book",(.209,.34,.03),(1.678,-1.15,1.347),card)
    for i in range(3):
        box("Spiral",(.019,.344,.007),(1.605+i*.016,-1.152,1.365),pink)
    for i,y in enumerate([-.287,1.52,1.89,4.21,-2.887]):
        g=anchor("Handbill",(-1.726,y,1.58))
        g.rotation_euler.z=pi*.5
        g.rotation_euler.y=rng.uniform(-.064,.064)
        parent(g,[box("Paper",(.323,.004,.468),(0,0,0),card),
            box("Ground",(.305,.003,.141),(0,-.004,.148),pink if i%2 else blue),
            text(["AUFZUG","UNFALL","C / 04","BESUCH","DIENST"][i],(0,-.008,.144),.064,M.white),
            box("Tab",(.113,.005,.056),(0,-.003,.232),khaki)]+
            [box("Index line",(rng.uniform(.09,.23),.001,.006),(0,-.005,.037-j*.021),umber) for j in range(10)])
    source("Cross-light",(1.545,-1.507,1.844),(-1.41,-2.15,.484),64,(1.,.493,.196),1.41,.677)
    source("Exit spill",(0,5.502,1.787),(.127,2.44,1.38),112,(.331,.783,1.),1.993,.811)
    source("North lights",(-.091,2.491,2.763),(-.171,1.79,1.24),55,(.541,.872,.866),1.21,.343)
    source("Alarm above stair",(-1.126,3.533,2.15),(.1,5.664,1.265),21.,(.914,.497,.274),.61,.495)
    l=source("Hospital",(-.13,-.502,2.718),(-.176,-1.26,1.03),42,(.414,.807,.802),1.356,.317)
    animate(l.data,"energy",[(1,42.),(47,41.),(56,35.),(92,39.),(123,34.),(135,19.),(159,15.),(181,36.),(225,41.)])
    source("Bounced foil",(-1.59,-1.384,1.586),(.41,-2.453,.987),23,(.36,.608,.884),1.23,.63,False)
    source("Monitor",(.614,-4.471,2.109),(.32,-2.419,1.338),21,(.51,.749,.693),.664,.488)


def bed_y(f):
    return key(f,(-44,-2.317),(27,-.683),(56,.063),(107,1.067),(149,1.519),
                 (185,2.313),(228,3.403),(257,3.849))


def gurney():
    g=anchor("Return to Block C")
    def add(o):o.parent=g;return o
    add(box("Frame",(.647,1.883,.088),(0,0,.714),M.brushed,.028))
    add(box("Mattress",(.662,1.876,.084),(0,0,.795),milk,.034))
    add(box("Drip tray",(.564,1.631,.047),(0,0,.246),blue,.017))
    for s in (-1,1):
        x=s*.286
        add(rod("Cross strut",(x,-.616,.248),(x,.538,.692),.028,M.white))
        add(rod("Cross strut",(x,-.585,.683),(x,.64,.246),.028,M.brushed))
        add(rod("Guide",(x,.882,.707),(x,.927,.951),.019,M.brushed))
        for t in (-1,1):
            y=t*.726
            add(rod("Strut",(x,y,.151),(x,y,.301),.027,M.chrome))
            add(rod("King bolt",(x,y,.167),(x,y,.213),.041,M.brushed))
            for off in (-.037,.037):
                add(box("Shoe",(.008,.093,.119),(x+off,y-.014,.132),blue,.004))
            add(rod("Axle",(x-.049,y-.027,.079),(x+.049,y-.027,.079),.019,M.brass))
            w=add(anchor("Braked wheel",(x,y-.027,.079)))
            parent(w,[ring("Tyre",(0,0,0),.059,.02,M.gasket,"YZ"),
                ring("Rim",(0,0,0),.052,.008,M.brushed,"YZ"),
                rod("Hub",(-.032,0,0),(.032,0,0),.026,M.rusted)]+
                [rod("Spoke",(0,0,0),(0,.057*sin(TAU*i/7),.057*cos(TAU*i/7)),.005,M.chrome) for i in range(7)])
            animate(w,"rotation_euler",[(f,(-bed_y(f)/.079,0,0)) for f in range(1,TOTAL+1)])
        # The down-side rail has been folded away and pinned below the bed
        for z in [.502,.593]:
            add(rod("Side rail",(x*1.2,-.701,z),(x*1.2,.711,z),.018,M.brushed))
        for y in [-.695,-.353,0,.347,.71]:
            add(rod("Stanchion",(x*1.2,y,.51),(x*1.2,y,.701),.009,M.rusted))
    add(rod("End bar",(-.319,.931,.951),(.319,.931,.951),.023,M.gasket))
    add(rod("Bottom bar",(-.343,-.916,.713),(.343,-.916,.713),.038,M.brushed))
    add(box("Toe plate",(.371,.017,.103),(.056,-.958,.716),M.card))
    add(text("HAUS  B",(.057,-.968,.72),.066,blue))
    # The blanket covers a sheet roll, no patient. A fold falls low on
    # the camera side. The corners stir in the draught at the door.
    def shape(u,v,f):
        edge=max(0.,abs(u)-.658)*2.92
        turn=max(0.,abs(v)-.911)*11.236
        fall=max(edge,turn)
        tail=.039*sin(21.*v+u*2.3)+.012*sin(39.*v**3+.83)+.013*cos(u*21+v*3)
        y=.951*min(.98,max(-.98,v))+.031*turn*sin(v*17+u*7)
        x=.337*min(1.,max(-1.,u/.652))+(tail+.035*u)*edge
        x+=edge*edge*.016*sin(9*v+f*.176)*(.36+.64*cos(f*.047))
        y+=.012*turn*sin(.126*f+11.*u)
        z=.866+.013*sin(14*u+5*v)*cos(v*14.-u*6.1)+.009*sin(21*u-11*v)
        z+=.191*exp(-((v-.33)/.289)**4-((u+.14)/.423)**4)+.044*exp(-((v+.39)/.319)**4-(u/.427)**4)
        return x,y,z-fall*(.32+.062*u+.032*cos(v*5.1)-tail)
    uv=[(i/26.-1.,j/62.-1.) for i in range(53) for j in range(125)]
    fabric=mesh("Blue striped blanket",[shape(u,v,1) for u,v in uv],
        [(i,i+125,i+126,i+1) for i in range(len(uv)-125) if i%125<124],M.shade)
    fabric.data.materials.append(twine)
    for face in fabric.data.polygons:
        face.use_smooth=True
        if face.index%124 in (12,14,15,103,104,106):face.material_index=1
    add(fabric)
    fabric.shape_key_add(name="Rest")
    for f in range(10,261,10):
        sk=fabric.shape_key_add(name="Pull "+str(f))
        sk.data.foreach_set("co",np.array([shape(u,v,f) for u,v in uv],dtype=np.float32).ravel())
        animate(sk,"value",[(f-10,0.),(f,1.),(f+10,0.)])
    animate(g,"location",[(f,(PORTER,bed_y(f),.0023*exp(-((f-8)/2)**2)+.003*exp(-((f-89)/3.)**2))) for f in range(1,TOTAL+1)])


def video():
    g=anchor("Tape 02")
    def add(o):o.parent=g;return o
    add(box("VHS • 120",(.188,.025,.103),(0,0,0),matte,.0021))
    add(box("Lid",(.188,.026,.015),(0,0,.044),M.gasket,.00081))
    add(box("Spine",(.173,.019,.003),(0,-.0005,.051),khaki,.0014))
    for sign in (-1,1):
        x=sign*.0597
        add(box("Clear window",(.061,.003,.049),(x,-.0125,.002),M.deep,.0011))
        add(rod("Spool",(x,-.011,0),(x,-.014,0),.022,magnetic,48))
        add(rod("Head",(x,-.014,0),(x,-.0144,0),.015 if sign==1 else .019,M.white,48))
        add(rod("Spindle",(x,-.0144,0),(x,-.0147,0),.0097,M.black))
        for i in range(6):
            a=i*TAU/6
            add(rod("Tooth",(x+.0076*cos(a),-.014, .0076*sin(a)),(x+.0076*cos(a),-.015,.0076*sin(a)),.0014,khaki))
        add(box("Polymer",(.054,.00051,.048),(x,-.0155,.002),M.glass,.00031))
        for i in range(5):
            add(box("Grip",(.016,.002,.0012),(x*1.381,-.0128,-.028-i*.0031),M.gasket))
    add(box("Label",(.072,.0014,.057),(0,-.014,-.002),M.paper,.0004,rot=(0,-1.7,0)))
    add(box("Red tab",(.072,.0004,.009),(-.0004,-.01491,.02),M.red,0,rot=(0,-1.7,0)))
    add(text("VHS   •   SP",(-.0004,-.0155,.02),.0081,M.white,rot=(90,-1.7,0)))
    add(text("02",(.001,-.0156,-.005),.049,umber,rot=(90,-5.,0),font="Barlow-Bold"))
    add(text("NACHTDIENST",(.002,-.0156,-.024),.0081,umber,rot=(90,-2.6,0)))
    rng=random.Random(480)
    for i in range(28):
        x,z=rng.uniform(-.086,.068),rng.uniform(-.044,.048)
        add(rod("Score",(x,-.01319,z),(x+.0135,-.0133,z-.0057*rng.random()),.00011,blue,6))
    return g


def duty():
    # Reuse exactly the same brass key and fob as the two lab scenes.
    before=set(bpy.data.objects)
    M.inventory()
    g=bpy.data.objects["Morgue B • key 417"]
    keeper=set(g.children_recursive)|{g}
    for ob in set(bpy.data.objects)-keeper-before:
        bpy.data.objects.remove(ob,do_unlink=True)
    for ob in (g,bpy.data.objects["Loose key"]):
        ob.animation_data_clear()
    g.scale=(.686,)*3
    loop=anchor("Cord")
    parent(loop,[rod("Cord",(i*.0031,0,0),(i*.0031,0,1),.00234,M.powder,12) for i in (-1,1)])
    collar=anchor("Bracelet")
    parent(collar,[ring("Loop",(0.,0.,i*.0031),.036,.0023,M.ochre,"XY") for i in (-1,1)])
    return g,collar,loop


HOOK=V((1.576,-.39,1.456))


def call_box():
    # The exchange can be recognised in the sequel by the cracked ear cap
    # and a fan of coins jammed above the release.
    g=anchor("Office line",(1.797,-.432,1.467))
    g.rotation_euler.z=-pi*.5
    parent(g,[box("Enamel hood",(.371,.087,.466),(0,.007,0),blue,.028),
              box("Dial face",(.156,.043,.234),(.081,-.064,.036),khaki,.008),
              box("Instruction",(.158,.003,.107),(.083,-.048,-.148),M.paper),
              text("0  /  417",(.083,-.051,-.143),.039,M.black),
              box("Shelf",(.101,.119,.026),(-.021,-.069,.137),M.brushed),
              box("Stop",(.116,.034,.043),(-.012,-.09,.121),M.rusted)]+
              [box("Number",(.026,.022,.028),(.039+i*.043,-.088,.104-j*.043),matte,.004) for i in range(3) for j in range(4)])
    for sign in (-1,1):
        rod("Hanger",(1.731,-.388+sign*.031,1.538),(1.557,-.388+sign*.031,1.538),.009,M.brushed)
        rod("Prong",(1.557,-.388+sign*.031,1.538),(1.557,-.388+sign*.031,1.581),.009,M.brushed)
    for i in range(3):
        rod("Pfennig",(1.681,-.369+i*.027,1.592),(1.665,-.369+i*.027,1.592),.021,M.brass)
    h=anchor("Line 417")
    parent(h,[box("Handle",(.031,.027,.186),(0,0,0),teal,.012),
              box("Chipped band",(.04,.034,.017),(0,0,.056),khaki,.004)])
    for i in (-1,1):
        z=.098*i
        parent(h,[box("Cap",(.046,.053,.047),(0,-.011,z),teal,.021),
                  rod("Diaphragm",(0,-.012,z),(0,-.059,z),.033,teal,32),
                  ring("Thread",(0,-.05,z),.032,.0021,matte,angle=0.),
                  rod("Mouthpiece",(0,-.058,z),(0,-.06,z),.028,M.black,32)])
        for j in range(12):
            a=TAU*j/12
            x,b=.017*sin(a),z+.017*cos(a)
            rod("Hole",(x,-.056,b),(x,-.061,b),.002,blue,8).parent=h
    return h


def stage(options):
    global deck,line,dangling
    corridor()
    gurney()
    deck=video()
    dangling=duty()
    line=call_box()
    return {}


def aisle(k,f):
    if k==0:
        return key(f,(-31,5.74),(33,3.461),(91,1.133),(121,.035),(147,-1.093),
                   (163,-1.646),(189,-2.628),(205,-2.889),(240,-2.889))
    if k==1:
        return bed_y(f)+1.301
    return key(f,(-19,-2.067),(59,-.552),(102,-.248),(137,-.248),(184,.597),(263,2.893))


def steps(k,f):
    length=(.483,.406,.335)[k]
    y=aisle(k,f)
    offset=(.05,.12,.08)[k]
    mark=(-2.889,4.441,-.248)[k]
    return (mark-y)/(2*length)+offset


def center(k,f):
    base=[.427,PORTER,1.279][k]
    if k==0:base+=key(f,(1,-.173),(93,-.181),(134,-.112),(186,.03),(239,.03))
    if k==2:base+=key(f,(1,-.19),(91,-.094),(120,-.021),(144,-.053),(235,-.001))
    return base


def stride(k,f):
    # Each stance shares a fixed heel point through 60% of the stride. The
    # phase is derived from signed distance, not from the wall clock.
    phase=steps(k,f)
    x,y=center(k,f),aisle(k,f)
    u=TAU*phase
    amp=min(1.,abs(aisle(k,f+3)-aisle(k,f-3))/(.177,.145,.129)[k])
    seat=(.874,.89,.838)[k]-.013*cos(2*u-.47)-.009*(1.-amp)
    feet={}
    xhip=x-.033*cos(u-1.65)-.005*sin(u*2.3)
    for side,sign in [("Right",-1),("Left",1)]:
        p=(phase+(.5 if sign==1 else 0.))%1.
        dist=(.483,.406,.335)[k]
        pitch=key(p,(.0,-6.),(.086,0.),(.412,0.),(.624,19.),(.723,29.),(.926,-9.),(1.,-6.))
        pitch*=amp
        lift=.066*sin(pi*max(0.,(p-.6)/.4))**1.53
        width=(.089,.111,.077)[k]
        fore=(2.*p-.6)*dist-2.*dist*smooth(.6,1.,p)
        heel=(.1404,.1165,.1134)[k]
        toe=(.161,.174,.161)[k] if pitch>0. else (-.066,-.113,-.068)[k]
        h=heel*cos(radians(pitch))+toe*sin(radians(pitch))
        dy=toe*(1.-cos(radians(pitch)))-heel*sin(radians(pitch))
        xfoot=x+sign*(width+.19*lift)
        yfoot=y+fore+.025+dy
        zfoot=h+lift
        # Shorten the spine's drop rather than stretch either thigh through
        # a planted foot. Leave a small bend in each standing knee.
        maxleg=(.747,.791,.727)[k]
        seat=min(seat,zfoot+sqrt(max(.13,maxleg**2-(yfoot-y)**2-(xfoot-xhip-sign*.076)**2)))
        feet[side]=((xfoot,yfoot,zfoot),-sign*1.87,pitch)
    hips=4.6*sin(u+1.47)
    chest=(-8*sin(u+1.65)+2.3)*amp
    tilt=-2.6*cos(u-1.66)
    if k==0:
        chest+=key(f,(1,2.),(41,-4.),(61,-13.),(86,-6.),(102,0.),(121,11.),(157,-2.),(186,0.),(206,4.),(229,-3.))
        look=key(f,(1,6.),(43,-8.),(61,-39.),(99,-18.),(115,36.),(141,9.),(185,7.),(202,-7.),(224,9.),(240,13.))
        nod=key(f,(1,4.),(63,13.),(91,16.),(115,-5.),(144,-12.),(182,-21.),(201,17.),(211,2.),(223,-28.),(240,-24.))
        cant=key(f,(1,3.),(65,-11.),(92,-6.),(126,8.),(170,2.),(203,-8.),(226,6.),(240,3.))
        lean=key(f,(1,7.),(120,6.),(172,5.),(199,10.),(222,3.),(240,4.))
    elif k==1:
        chest*=.46
        hips*=.59
        look=key(f,(1,-2.),(26,-11.),(53,-5.),(73,6.),(96,28.),(109,34.),(128,12.),(177,2.),(208,-14.),(240,5.))
        nod=key(f,(1,13.),(54,23.),(84,9.),(114,-4.),(153,17.),(198,13.),(240,9.))
        cant=-3.+3.1*sin(f*.065)
        lean=12.+1.75*cos(u)
    else:
        look=key(f,(1,-4.),(33,-7.),(71,5.),(94,22.),(109,16.),(129,0.),(158,-44.),(182,-58.),(202,-35.),(235,-4.))
        nod=key(f,(1,4.),(67,11.),(103,4.),(131,-6.),(148,14.),(197,6.),(240,-7.))
        cant=key(f,(1,6.),(42,9.),(97,6.),(118,-3.),(180,3.),(219,7.))
        lean=4.+3.4*cos(f*.073)
        chest+=key(f,(1,-6.),(77,6.),(104,28.),(132,53.),(155,9.),(211,-6.),(240,3.))
        hips+=key(f,(1,0.),(82,4.),(133,14.),(168,4.),(218,-2.))
    return dict(seat=V((xhip,y,seat)),hips=(hips,2.83,tilt),shoulders=(chest,lean+1.27*sin(2*u-.58),-.6*tilt),
                look=(look,nod+sin(2*u-.72)*amp,cant),feet=feet)


def cassette(f):
    ref=stride(0,f)
    u=TAU*steps(0,f)
    v=1.-smooth(155,186,f)
    az=key(f,(1,-21.),(59,-43.),(116,-16.),(159,-26.),(169,-11.),(188,6.),(203,-5.),(224,16.),(240,7.))
    elev=key(f,(1,-9.),(129,-4.),(164,-34.),(182,-26.),(203,-64.),(223,-37.),(240,-33.))
    twist=key(f,(1,23.),(49,19.),(141,31.),(162,14.),(179,-6.),(193,8.),(229,-3.),(240,-7.))
    r=rz(az+v*6.*sin(u+.8))@rx(elev+v*6.*cos(u))@ry(twist+v*4.*sin(u))
    pos=ref["seat"]+path(f,(1,(-.096,-.338,.21)),(84,(-.121,-.324,.166)),
        (134,(-.087,-.345,.152)),(154,(-.086,-.33,.207)),(171,(-.021,-.364,.289)),
        (185,(.004,-.41,.361)),(202,(.041,-.337,.267)),(218,(.076,-.481,.485)),
        (224,(.049,-.483,.533)),(240,(.081,-.468,.482)))
    pos+=V((.015*sin(u+.5),.025*cos(u),.017*sin(2*u+.2)))*v
    return pos,r


def swing_arm(k,side,f,loc):
    # Forward foot to opposite arm. Keep a shorter return on the backward
    # stride as she navigates the trailing wire.
    sign=1 if side=="Left" else -1
    u=TAU*steps(k,f)
    speed=min(1.,abs(aisle(k,f+5)-aisle(k,f-5))/(.26 if k==0 else .192))
    y=sign*cos(u+.109)*.209*speed
    return (loc[side+"UpLeg"]+V((sign*(.216+.025*cos(u)),y-.058,.034+.134*abs(y))),
        V((.047*sign,1.52*y-.28,-1.)),V((sign,-.41,.02)))


def courier(side,f,loc,rot):
    sign=1 if side=="Left" else -1
    p,r=cassette(f)
    a=p+r@V((sign*.136,.0984,-.007))
    d=r@V((-.052*sign,-.989,-.137))
    n=r@V((sign*.993,-.065,.096))
    t=1.
    if sign==1:
        t=smooth(144,169,f)
        arm,aim,face=swing_arm(0,side,f,loc)
        a=arm.lerp(a,t)+V((.044,-.13,-.004))*sin(t*pi)
        d=aim.lerp(d,t)
        n=face.lerp(n,t)
    return dict(to=a,direction=d,normal=n,pole=(.417*sign,.61,-1.12),lift=(0,-.025-.033*t*smooth(202,219,f),.012),bend=82.)


def push(side,f,loc,rot):
    s=1. if side=="Left" else -1.
    a=V((PORTER+s*.204,bed_y(f)+1.049,1.035))
    return dict(to=a,direction=(-s*.17,-.983,.064),normal=(s*.076,.052,.996),pole=(s*.53,.412,-.89),lift=(0,-.051,-.019),bend=74.)


def handset(f,loc,rot):
    # Ear pad rests on the pinna until the last audible exchange at 03:22.
    b=loc["Head"]
    h=rot["Head"]
    p=b+h@V((.147,-.082,.007))
    r=h@rz(-90.)@ry(-38.)
    u=smooth(107,130,f)
    to=rz(-90.)@ry(-3.)
    q=r.to_quaternion().slerp(to.to_quaternion(),u)
    p=p.lerp(HOOK,u)+V((.022,-.115,.064))*sin(pi*u)
    return p,q.to_matrix()


def phone_hand(side,f,loc,rot):
    sign=-1 if side=="Right" else 1
    a,d,n=swing_arm(2,side,f,loc)
    pole=V((sign*.737,.445,-.823))
    if sign>0:
        p,r=handset(f,loc,rot)
        t=1.-smooth(132,158,f)
        a=a.lerp(p+r@V((-.0804,.040,-.002-.039*smooth(109,122,f))),t)
        a+=V((-.106,-.022,.015))*sin(t*pi)
        d=d.lerp(r@V((.964,-.026,.264)),t)
        n=n.lerp(r@V((.027,1.,-.002)),t)
        pole=V((.264,.117,-1.)).lerp(V((-.036,.361,-1.)),smooth(35,76,f)).lerp(V((.077,.466,-.911)),smooth(85,125,f))
        if f>=131:pole=pole.lerp(V((.737,.445,-.823)),smooth(131,156,f))
        line.location=p
        line.rotation_mode="QUATERNION"
        q=r.to_quaternion()
        if f>1 and q.dot(line.rotation_quaternion)<0:q.negate()
        line.rotation_quaternion=q
        line.keyframe_insert("location",frame=f)
        line.keyframe_insert("rotation_quaternion",frame=f)
        cord_points.append(p+r@V((0,0,-.112)))
    relax=1.-smooth(107,126,f) if sign>0 else 0.
    return dict(to=a,direction=d,normal=n,pole=pole,lift=(0,-.016+.036*relax,-.028*relax),bend=82.)


def coil(points):
    # True continuous sprung spiral, hanging in a U from the lower ear cap.
    # Keep the tight coils on the vertical stretches with an even centreline
    # under the grip. Separate keys every 3 frames suffice for the stretch.
    hook=V((1.715,-.392,1.272))
    def shape(f):
        p=points[f-1]
        u=p.lerp(hook,.5)
        length=(hook-p).length
        down=V((-.041,-.073,-max(.352,1.74-.64*length)))
        axis=V((.937,.316,0.))
        q=[]
        for i in range(325):
            t=i/324.
            a=t*TAU*36
            pt=p.lerp(hook,t)+down*(2*t*(1-t))
            v=(hook-p+down*(2-4*t)).normalized()
            h=v.cross(axis).normalized()
            k=h.cross(v)
            pt+=.0091*(sin(a)*h+cos(a)*k)
            q.append(pt)
        return q
    o=hose("Phone flex",matte,.0029,shape(1),False)
    o.data.bevel_resolution=1
    o.shape_key_add(name="First call")
    for f in range(4,135,3):
        s=o.shape_key_add(name="Travel %03d"%f)
        for pt,loc in zip(s.data,shape(f)):pt.co=loc
        animate(s,"value",[(f-3,0.),(f,1.)]+([(f+3,0.)] if f<133 else []))


def key_and_tape(a,n):
    g,cuff,thread=dangling
    key=bpy.data.objects["Loose key"]
    drift,vel=V((-1.,-.6,-1.)).normalized(),V((0.,0.,0.))
    deck.rotation_mode="QUATERNION"
    thread.rotation_mode="QUATERNION"
    cuff.rotation_mode="QUATERNION"
    for f in range(1,n+1):
        p,r=cassette(f)
        deck.location=p
        deck.rotation_quaternion=r.to_quaternion()
        limb=V(a["bp"]["RightHand"][f-1])
        elbow=V(a["bp"]["RightForeArm"][f-1])
        leg=(elbow-limb).normalized()
        cuff.location=limb+leg*.047
        cuff.rotation_quaternion=leg.to_track_quat("Z","Y")
        down=V((-.627,-.337,-1.))
        pull=(down-leg*leg.dot(down)).normalized()
        eye=cuff.location+.035*pull
        acc=(V((-.26+.14*cos(f*.19),-.55+.22*sin(f*.127),-1.)).normalized()-drift)*.061
        if f>2:
            acc-=13*(eye-2*prev+prior)
        vel=(vel+acc)*.849
        drift=(drift+vel).normalized()
        prior=prev.copy() if f>1 else eye.copy()
        prev=eye.copy()
        thread.location=eye
        thread.rotation_quaternion=drift.to_track_quat("Z","Y")
        thread.scale=(1.,1.,.081)
        g.location=eye+drift*.081
        g.rotation_euler=(.14*drift.y+.12,.038-.163*drift.x,.155+.378*sin(f*.137)+.375*cos(f*.246))
        key.rotation_euler=(.155*sin(f*.276),.312+.238*sin(f*.331),-.45+.39*sin(f*.194+.416))
        for ob in (deck,thread,cuff,g,key):
            if ob!=key:ob.keyframe_insert("location",frame=f)
            ob.keyframe_insert("rotation_euler" if ob in (g,key) else "rotation_quaternion",frame=f)


def direct(tid,spec,scene,actors,n):
    global cord_points
    cord_points=[]
    for k,(name,arms) in enumerate([("patient",courier),("extra0",push),("extra1",phone_hand)]):
        move(actors[name],n,lambda f:stride(k,f),arms,"On her way out" if k==0 else "On their way in")
    coil(cord_points)
    key_and_tape(actors["patient"],n)
    op_camera(scene,n,[(1,(.677,-4.421,2.513),(-.135,.242,.011))],22.4,0.,7.4,roll=1.63)
    scene.view_settings.exposure=.27


def postcast(tid,spec,scene,actors,n):
    import modern8_costume as costume
    costume.day_shift(actors["patient"])
    costume.office(actors["extra0"])
    import wardrobe8 as W
    for ob in actors["extra1"]["meshes"]:ob.hide_render=True
    for side in ("Right","Left"):
        W.trousers(actors["extra1"],side,twine,M.powder,M.rusted,M.gasket)
    # Shoulder seam is fitted closer on the standing courier.
    a=actors["patient"]
    for ob in list(scene.objects):
        if ob.parent!=a["arm"] or not ob.name.startswith(("Binding","Sleeve")):continue
        for pt in ob.data.vertices:
            z=pt.co.z*a["scale"]
            amount=max(0.,min(1.,(1.388-z)/.166))
            pt.co.x*=1.-.117*amount
            pt.co.z+=.024*amount*amount/a["scale"]
        ob.data.update()

