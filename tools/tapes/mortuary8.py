"""Berlin B wing • stainless receiving room, camera-facing detail.
Built for the lens path in morgue8. All text and furnishings are original.
"""
from math import cos, sin, radians, pi, exp, sqrt
from pathlib import Path
import random
import bpy
import numpy as np
from mathutils import Vector, Quaternion, Matrix, Euler
import tape_lib as L
from performance8 import key, smooth, path, TOTAL
from wardrobe8 import solid, cloth

ROOT=Path(__file__).resolve().parents[2]
TAU=pi*2


def noise_mat(name,c0,c1,scale=10,rough=.6,metal=0.,streak=(1,1,1),grain=.0001):
    m=solid(name,c0,rough,metal)
    nt=m.node_tree
    bs=nt.nodes.get("Principled BSDF")
    add=nt.nodes.new
    link=nt.links.new
    tc=add("ShaderNodeTexCoord")
    mult=add("ShaderNodeVectorMath")
    mult.operation="MULTIPLY"
    mult.inputs[1].default_value=streak
    link(tc.outputs["Object"],mult.inputs[0])
    worn=add("ShaderNodeTexNoise")
    worn.inputs["Scale"].default_value=scale
    worn.inputs["Detail"].default_value=5.
    worn.inputs["Roughness"].default_value=.64
    link(mult.outputs[0],worn.inputs[0])
    mix=add("ShaderNodeValToRGB")
    a,b=mix.color_ramp.elements
    a.color=(*c0,1)
    a.position=.26
    b.color=(*c1,1)
    b.position=.73
    link(worn.outputs[0],mix.inputs[0])
    link(mix.outputs[0],bs.inputs[0])
    r=add("ShaderNodeMapRange")
    r.inputs["To Min"].default_value=max(.045,rough-.21)
    r.inputs["To Max"].default_value=min(.97,rough+.15)
    link(worn.outputs[0],r.inputs[0])
    link(r.outputs[0],bs.inputs["Roughness"])
    bump=add("ShaderNodeBump")
    bump.inputs["Distance"].default_value=grain
    bump.inputs["Strength"].default_value=.4
    link(worn.outputs[0],bump.inputs["Height"])
    link(bump.outputs[0],bs.inputs["Normal"])
    return m


def metalwork():
    global brushed,rusted,chrome,powder,white,black,deep,cream,gasket,card,brass,ochre,red,green,pilot,amber,pale,tube,tile,paper,shade,glass
    brushed=noise_mat("Satined steel",(.19,.235,.22),(.52,.57,.62),21,.36,.75,(.53,1.,18.),.0004)
    rusted=noise_mat("Old fittings",(.044,.032,.017),(.39,.29,.19),8,.51,.68,(2.,1.,13.),.0007)
    chrome=noise_mat("Chrome",(.32,.36,.37),(.72,.75,.71),14,.20,.89,(4,1,1),.00009)
    powder=noise_mat("Tea green enamel",(.045,.124,.115),(.105,.23,.22),9,.41,.17)
    white=noise_mat("Old enamel",(.322,.38,.34),(.62,.65,.55),22,.368,.25)
    black=solid("Black ink",(.008,.012,.015))
    deep=noise_mat("Cold recess",(.008,.013,.013),(.032,.049,.06),5,.75,.21)
    cream=solid("Bone white",(.63,.676,.58))
    gasket=solid("Rubber gasket",(.013,.019,.019),.77)
    card=noise_mat("Buff card",(.32,.26,.139),(.65,.62,.41),61,.84,0.)
    brass=noise_mat("Handling brass",(.14,.066,.014),(.58,.37,.113),27,.38,.68,(1.,4.,2.),.00035)
    ochre=solid("Screen print • warning",(.685,.37,.034))
    red=solid("Blood red enamel",(.29,.017,.009),.33)
    green=L.mat("Lit • No access",(.022,.18,.157),emit=(.12,.75,.54),emit_strength=1.7)
    pilot=L.mat("Lamp • red",(.88,.03,.01),emit=(1.,.015,.006),emit_strength=5)
    amber=L.mat("Lamp • amber",(.96,.50,.19),emit=(1.,.40,.057),emit_strength=4.2)
    pale=L.mat("Low glare",(.61,.7,.72),emit=(.67,.94,1.),emit_strength=1.05)
    tube=L.mat("Cold tubes",(.72,.93,.95),emit=(.61,.97,1.),emit_strength=5.2)
    paper=noise_mat("Duplicate",(.56,.57,.45),(.79,.72,.56),47,.82)
    shade=cloth("Bier cloth",(.20,.26,.27),(.56,.56,.49))
    glass=L.mat("Wired glass",(.29,.41,.46),rough=.39,alpha=.20)


def mesh(name,verts,faces,m):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.materials.append(m)
    me.update()
    ob=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def ease_edges(o,w=.004,rings=2):
    mod=o.modifiers.new("Rolled edge","BEVEL")
    mod.width=w
    mod.segments=rings
    mod.harden_normals=True
    return o


def box(name,size,p,m,w=.003,rot=(0,0,0)):
    o=L.box(name,size,p,m,rot=rot)
    if w:
        ease_edges(o,min(w,min(size)*.45))
    return o


def rod(name,p,q,r,m,seg=16):
    d=Vector(q)-Vector(p)
    o=L.cyl(name,r,d.length,(Vector(p)+Vector(q))*.5,m,seg=seg)
    o.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    return o


def hose(name,m,r,points,curved=True):
    data=bpy.data.curves.new(name,"CURVE")
    data.dimensions="3D"
    data.resolution_u=5
    data.bevel_depth=r
    data.bevel_resolution=2
    s=data.splines.new("BEZIER" if curved else "POLY")
    if curved:
        s.bezier_points.add(len(points)-1)
        for b,p in zip(s.bezier_points,points):
            b.co=p
            b.handle_left_type=b.handle_right_type="AUTO"
    else:
        s.points.add(len(points)-1)
        for b,p in zip(s.points,points):
            b.co=(*p,1.)
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    data.materials.append(m)
    return obj


def ring(name,p,r,t,m,plane="XZ",angle=0):
    arr=[]
    for i in range(41):
        u=TAU*i/40
        if plane=="XY":
            q=(r*cos(u),r*sin(u),0)
        elif plane=="YZ":
            q=(0,r*cos(u),r*sin(u))
        else:
            q=(r*cos(u)*cos(angle),r*cos(u)*sin(angle),r*sin(u))
        arr.append(Vector(p)+Vector(q))
    return hose(name,m,t,arr,False)


def text(message,p,size,m,rot=(90,0,0),font="IBMPlexMono-Medium",align="CENTER"):
    family=font+".ttf"
    f=bpy.data.fonts.get(family)
    if not f:
        f=bpy.data.fonts.load(str(ROOT/"assets/fonts"/family))
        f.name=family
    c=bpy.data.curves.new("Letterpress","FONT")
    c.body=message
    c.align_x=align
    c.align_y="CENTER"
    c.size=size
    c.font=f
    c.resolution_u=3
    c.materials.append(m)
    ob=bpy.data.objects.new(message[:22],c)
    bpy.context.scene.collection.objects.link(ob)
    ob.location=p
    ob.rotation_euler=tuple(radians(x) for x in rot)
    return ob


def anchor(name,p=(0,0,0)):
    o=bpy.data.objects.new(name,None)
    bpy.context.scene.collection.objects.link(o)
    o.location=p
    return o


def parent(group,items):
    for o in items:
        o.parent=group
    return group


def source(name,place,aim,power,color,size,b=0,shadow=True):
    o=L.light(name,"AREA",place,color,power,size=size,size_y=b if b else size,shadow=shadow)
    o.rotation_euler=(Vector(aim)-Vector(place)).to_track_quat("-Z","Y").to_euler()
    return o


def ceramic(name,origin,nx,ny,step,rotation,glazes,rng):
    # A continuous bed of dark grout, physically bevelled glazed tiles
    # and occasional mismatched repairs. No texture-based drawn grout.
    verts=[];fs=[];colors=[]
    for x in range(nx):
        for y in range(ny):
            u=x*step
            v=y*step
            gap=.0014+rng.random()*.00065
            z=.011+rng.uniform(-.001,.00075)
            pts=((u+gap,v+gap),(u+step-gap,v+gap),(u+step-gap,v+step-gap),(u+gap,v+step-gap))
            o=len(verts)
            verts.extend((a,b,h) for h in (0,z) for a,b in pts)
            fs.extend([(o+4,o+5,o+6,o+7),(o,o+1,o+5,o+4),(o+1,o+2,o+6,o+5),
                       (o+2,o+3,o+7,o+6),(o+3,o,o+4,o+7)])
            sel=3 if (len(glazes)>3 and y==6) else rng.choices([0,1,2],weights=(64,31,5))[0]
            colors.extend([sel]*5)
    cl=mesh(name,verts,fs,glazes[0])
    for m in glazes[1:]:
        cl.data.materials.append(m)
    cl.data.polygons.foreach_set("material_index",np.array(colors,dtype=np.int32))
    cl.location=origin
    cl.rotation_euler=tuple(radians(d) for d in rotation)
    ease_edges(cl,.0021,2)


def architecture(rng):
    wall=noise_mat("Grout",(.033,.045,.042),(.14,.18,.165),6,.85)
    glazes=[noise_mat("Celadon "+str(j),c,tuple(q*1.23 for q in c),7,.40,.02,(1.6,.75,1.),.00054)
        for j,c in enumerate([(.285,.36,.309),(.32,.39,.351),(.19,.251,.211),(.054,.14,.126)])]
    floor=[noise_mat("Terrazzo "+str(j),(.029,.042,.048),c,81,.36,.11,(1.,1.,1.),.00092)
            for j,c in enumerate([(.147,.169,.158),(.16,.185,.167),(.115,.144,.141)])]
    L.box("Slab floor",(7.,7.8,.1),(0,0,-.061),wall)
    L.box("Rear plaster",(6.8,.09,3.28),(0,3.445,1.64),wall)
    L.box("Receive wall",(.08,7.8,3.28),(-3.44,0.,1.64),wall)
    L.box("Service wall",(.08,7.8,3.28),(3.44,0.,1.64),wall)
    L.box("Access wall",(6.8,.1,3.28),(0,-3.52,1.64),powder)
    ceramic("Wall • unit B",(-3.4,3.4,0.),34,16,.2,(90,0,0),glazes,rng)
    ceramic("Tiles • left",(-3.4,-3.6,0.),35,16,.2,(90,0,90),glazes,rng)
    ceramic("Tiles • right",(3.4,3.4,0.),35,16,.2,(90,0,-90),glazes,rng)
    ceramic("B wing drain slope",(-3.4,-3.55,-.011),23,24,.3,(0,0,0),floor,rng)
    plaster=noise_mat("Flaking paint",(.117,.127,.119),(.38,.39,.38),1.8,.78)
    L.box("Soffit",(7.,7.,.12),(0,0,3.22),plaster)
    for i in range(-4,5):
        L.box("T bar",(.023,7.,.029),(i*.73,0.,3.14),white)
    for j in range(-4,5):
        L.box("T bar",(7.,.023,.029),(0.,j*.73,3.14),white)
    for idx,x in enumerate((-3.16,-3.,3.21,3.05)):
        rod("Water main",(x,-3.,2.94),(x,3.36,2.94),.048,powder if idx%2 else rusted)
        for y in (-2.8,-1.,.8,2.6):
            rod("Join",(x,y,2.94),(x,y+.071,2.94),.064,brushed)
    for i in range(3):
        rod("Vacuum line",(-3.32,3.19,2.67+.087*i),(3.29,3.19,2.67+.087*i),.032,rusted if i==0 else brushed)
    for x in (-2.74,-.76,1.4,2.88):
        box("Line clip",(.065,.052,.334),(x,3.14,2.76),rusted)
    for i in range(3):
        y=2.12-i*2.
        box("Ceiling tray",(1.55,.33,.075),(.13,y,3.087),gasket)
        for d in (-1,1):
            rod("Tube",(-.57,y+d*.09,3.02),(.83,y+d*.09,3.02),.023,tube if i==0 else white)
        for x in (-.604,.858):
            box("End cap",(.077,.33,.086),(x,y,3.031),powder)
    for x in (-3.28,3.28):
        for z in (.17,.62):
            rod("Crash rail",(x,-3.38,z),(x,3.36,z),.041,brushed)
    # Little hints of wet on the tiles near the scupper.
    wet=L.mat("Damp floor",(.043,.061,.06),rough=.084,metal=.24,spec=.52,alpha=.55)
    for i in range(9):
        x=rng.uniform(-1.33,.42)
        y=rng.uniform(-.88,.1)
        L.ball("Footprint",.13,(x,y,.003),wet,subdiv=2,scale=(rng.uniform(.29,.88),rng.uniform(.5,1.4),.015))
    for i in range(2):
        x=1.03+i*.19
        box("Drain",(.18,.26,.004),(x,-.035,.004),brushed)
        for j in range(9):
            box("Grate",(.009,.205,.004),(x-.067+j*.017,-.035,.006),black,0)


def bank():
    # Three distinct depths of drawer. One has been left open at the rear.
    box("Cold bank",(2.67,.56,2.28),(.025,3.1,1.25),deep,.047)
    box("Fridge trim",(2.75,.25,.105),(.025,2.82,2.39),brushed,.016)
    for col,x in enumerate((-.823,.025,.873)):
        for row,z in enumerate((.515,1.213,1.911)):
            num=9-3*row-2+col
            box("Gasket",(.841,.049,.695),(x,2.792,z),gasket,.021)
            angle=0.
            if num==6:
                angle=-66.
                box("Cold lining",(.761,.072,.626),(x,2.748,z),black,.02)
                for d in (-1,1):
                    box("Liner",(.026,.135,.58),(x+.35*d,2.662,z),brushed)
                box("Tray",(.684,.64,.037),(x,2.426,z-.231),brushed)
                box("Pale fold",(.431,.46,.066),(x-.064,2.43,z-.178),shade,.024)
                for i in range(6):
                    rod("Slide",(x-.29,2.19+i*.074,z-.266),(x+.29,2.19+i*.074,z-.266),.021,rusted,12)
            g=anchor("Door B-%02d"%num,(x+.4,2.752,z))
            g.rotation_euler.z=radians(-angle)
            items=[box("Door",(.799,.069,.655),(-.4,-.014,0.),brushed,.019),
                   box("Inset",(.723,.021,.576),(-.4,-.052,0.),powder if num==2 else brushed,.008),
                   box("Plate",(.233,.015,.112),(-.586,-.069,.176),gasket),
                   box("Card",(.218,.006,.099),(-.586,-.08,.176),card if num in (2,7,8) else white),
                   text("B  %02d"%num,(-.584,-.084,.173),.071,black,font="Barlow-Bold"),
                   box("Latch base",(.082,.027,.148),(-.684,-.079,-.022),chrome,.009),
                   rod("Pivot",(-.683,-.063,-.016),(-.683,-.138,-.016),.027,chrome),
                   rod("Handle",(-.685,-.132,-.016),(-.478,-.132,-.016),.018,chrome),
                   rod("Bakelite",(-.603,-.132,-.016),(-.484,-.132,-.016),.022,gasket)]
            for zz in (-.211,.198):
                items.extend([box("Hinge",(.082,.031,.115),(-.022,-.061,zz),rusted if num%3==0 else chrome),
                              rod("Pin",(.0,-.081,zz-.058),(.0,-.081,zz+.058),.014,brushed)])
            parent(g,items)
    for x in (-1.335,1.386):
        box("Cold trim",(.075,.225,2.32),(x,2.79,1.274),brushed)
    box("Regulator",(.387,.131,.172),(1.11,2.807,2.47),powder)
    box("Gauge glass",(.211,.028,.092),(1.087,2.73,2.466),black)
    text("+ 03.1",(1.079,2.712,2.47),.049,green)
    for j in range(2):
        rod("Lamp",(1.234,2.75,2.435+j*.058),(1.234,2.71,2.435+j*.058),.016,pilot if j else gasket)
    # Jurisdiction plate and light above the cold boxes.
    box("B sign",(1.21,.107,.26),(.13,2.8,2.524),powder)
    text("K Ü H L R A U M   B",(.13,2.743,2.518),.112,cream,font="Barlow-Bold")
    box("No. 4 seal",(.033,.006,.19),(-1.205,2.55,1.127),red)



def night_desk():
    # A door to the service corridor. Opaque striped glass, draught seal
    # and a warm fractured spill. The porter on duty has left the phone off the hook.
    cold=noise_mat("Painted door",(.021,.073,.059),(.057,.146,.151),26.,.55)
    x=-2.267
    box("Threshold",(1.46,.24,2.38),(x,3.243,1.19),brushed,.017)
    box("Door",(1.34,.063,2.3),(x,3.1,1.15),cold,.009)
    box("Vent",(1.13,.018,.36),(x,3.052,.39),gasket)
    for j in range(14):
        box("Louvre",(1.09,.036,.014),(x,3.033,.232+.024*j),powder,.002,rot=(21,0,0))
    box("Inspection glass",(1.026,.10,.916),(x,3.045,1.62),brushed)
    diffuse=L.mat("Beyond",(.612,.433,.186),emit=(1.,.44,.137),emit_strength=1.85)
    box("Off shift",(.943,.043,.845),(x,2.977,1.62),diffuse)
    for j in range(15):
        box("Damaged blind",(.969,.069,.026),(x,2.934,1.233+.054*j),
            gasket if j%2 else powder,.003,rot=(40,1.7 if j==7 else -.28,0))
    for dx in (-.38,.36):
        rod("Blind cord",(x+dx,2.887,1.166),(x+dx,2.887,2.059),.0039,card,8)
    box("Wayfinding",(1.21,.05,.248),(x,3.061,2.517),powder)
    text("AUSGANG",(x-.086,3.033,2.507),.152,green,font="Barlow-Bold")
    hose("Arrow",green,.011,[(x+.373,3.024,2.558),(x+.434,3.024,2.507),(x+.373,3.024,2.456)],False)
    rod("Arrow",(x+.275,3.024,2.507),(x+.429,3.024,2.507),.011,green)
    rod("Pushbar",(x-.61,2.93,.95),(x+.61,2.93,.95),.035,brushed)
    for d in (-1,1):
        rod("Hinge",(x+d*.57,3.068,.95),(x+d*.57,2.93,.95),.022,chrome)
    box("Lock",(.141,.04,.247),(x+.47,3.04,1.117),chrome)
    rod("Keyhole",(x+.47,3.02,1.14),(x+.47,2.989,1.14),.027,gasket)
    # High shelves and a wall phone.
    box("Service panel",(1.14,.09,.85),(2.212,3.302,1.745),powder)
    box("Noticeboard",(1.01,.037,.71),(2.212,3.248,1.745),deep)
    for i in range(4):
        u=1.884+(i%2)*.276
        z=1.549+(i//2)*.33
        box("Shift order",(.236,.016,.298),(u,3.213,z),paper if i%2 else card,.001)
        for j in range(9):
            box("Copy",(.178-.033*(j%2),.004,.005),(u,3.203,z+.053-.019*j),black,0)
        text(("17 / B","15.05.","NACHT","SCHICHT")[i],(u,3.201,z+.103),.036,black)
    box("Intercom",(.277,.11,.457),(2.528,3.182,1.76),cream,.017)
    for j in range(6):
        box("Baffle",(.124,.015,.011),(2.575,3.12,1.913-.021*j),gasket)
    for k in range(12):
        box("Keys",(.035,.021,.028),(2.54+k%3*.041,3.117,1.723-k//3*.046),black)
    box("Receiver",(.063,.089,.418),(2.333,3.009,1.029),cream,.031,rot=(10,4.,0))
    for z in (.835,1.223):
        rod("Receiver cap",(2.333,3.03,z),(2.333,2.926,z),.061,cream)
    curls=[(2.439+.009*cos(t*.73)-t*.00061,3.101+.01*sin(t*.73)-t*.00051,
            1.533-.00174*t) for t in range(174)]
    hose("Curled cable",black,.005,curls,False)
    # The periphery of a glazed glass clock. The second hand has stopped.
    x=1.952
    rod("Bakelite clock",(x,3.378,2.47),(x,3.275,2.47),.268,gasket,64)
    rod("Clock face",(x,3.273,2.47),(x,3.26,2.47),.243,card,64)
    for j in range(12):
        t=TAU*j/12
        rod("Tick",(x+.196*sin(t),3.247,2.47+.196*cos(t)),(x+.226*sin(t),3.247,2.47+.226*cos(t)),.0068,black,8)
    for a,r,color in ((2.44,.136,black),(4.6,.201,black),(1.25,.187,red)):
        rod("Hand",(x,3.238,2.47),(x+r*sin(a),3.238,2.47+r*cos(a)),.009,color,10)


def stretcher():
    for j,x in enumerate((-.745,.745)):
        box("Crossbar",(.115,.615,.086),(x,.55,.17),brushed,.021)
        for d in (-1,1):
            y=.55+.264*d
            rod("Wheel",(x,y-.03,.084),(x,y+.03,.084),.082,gasket,32)
            rod("Wheel hub",(x,y-.035,.084),(x,y+.035,.084),.052,brushed,24)
            rod("Pivot",(x,y,.084),(x,y,.219),.022,rusted)
            box("Brake",(.124,.07,.014),(x+.11,y,.118),red,.004,(0,-13,0))
            rod("Square push",(x,y,.558),(x,y,.681),.032,brushed)
            rod("Bed rail",(x,y,.594),(x-.12*(j*2-1),y,.541),.018,chrome)
    for dy in (-.15,.15):
        for sign in (-1.,1.):
            a=(.72*sign,.55+dy,.197)
            b=(-.72*sign,.55+dy,.629)
            rod("Lift",a,b,.044,powder)
        box("Lower crossbar",(1.5,.064,.071),(0,.55+dy,.2),brushed,.013)
    rod("Adjustment shaft",(0,.26,.414),(0,.84,.414),.055,brushed)
    for z in (.2,.415,.48,.53):
        rod("Pin",(0,.232,z),(0,.34,z),.04,chrome)
    box("Subframe",(1.97,.574,.104),(0,.55,.628),deep,.016)
    box("Stainless tray",(2.233,.752,.066),(0,.55,.694),brushed,.023)
    box("Pad",(2.108,.67,.013),(0,.55,.728),white,.006)
    for d in (-1,1):
        x=1.082*d
        box("Rolled return",(.057,.768,.074),(x,.55,.708),chrome,.025)
        box("End seal",(.025,.726,.034),(1.107*d,.55,.676),gasket,.008)
        hose("Trolley pull",chrome,.015,[(1.08*d,.326,.676),(1.19*d,.338,.747),(1.2*d,.49,.774),
              (1.2*d,.74,.774),(1.17*d,.792,.72),(1.07*d,.811,.676)])
    for y in (.18,.926):
        rod("Rolled lip",(-1.077,y,.727),(1.077,y,.727),.011,chrome,24)
        box("Impact rail",(2.056,.026,.034),(0.,y,.654),gasket,.011)
        for x in (-.974,-.539,.009,.49,.96):
            rod("Tray rivet",(x,y-.01,.691),(x,y+.01,.691),.01,chrome,12)
    box("Trolley ID",(.33,.008,.064),(.526,.17,.693),black)
    text("HAUS B   /   04",(.526,.165,.693),.031,cream)
    # A folded pad just under the occiput.
    o=box("Linen pillow",(.372,.42,.072),(-.757,.50,.766),shade,.034)
    o.modifiers[-1].segments=4
    for k in range(3):
        rod("Rolled corner",(-.91,.284+k*.01,.77),(-.66,.284+k*.01,.759),.009,shade)


def anonymous():
    # One other bed pushed against the far wall. Sewn, sagging linen drapes
    # over the near side. Keep the identity hidden.
    table=anchor("Second trolley",(1.926,1.942,0))
    table.rotation_euler.z=.97
    items=[box("Still bed",(2.05,.66,.068),(0,0,.79),brushed,.018)]
    for i in (-1,1):
        for j in (-1,1):
            x,y=.785*i,.244*j
            items.append(rod("Frame",(x,y,.14),(x,y,.758),.025,brushed))
            items.append(rod("Wheel",(x,y-.028,.083),(x,y+.028,.083),.081,gasket))
        items.append(rod("Brace",(-.86,i*.23,.21),(.86,i*.23,.21),.021,powder))
    verts=[];fs=[]
    # Cross sections interpolate the covered outline. Excess length pools
    # at either corner and folds sharply as it leaves the edge of the bed.
    for i in range(88):
        x=-1.021+2.04*i/87
        lift=.164+.076*cos(x*4.3)+.022*sin(x*7)
        lift+=.129*exp(-((x+.729)/.163)**2)
        lift+=.076*exp(-((x-.798)/.134)**2)
        w=.224+.079*cos((x+.11)*3.4)
        for j in range(49):
            t=(j-24)/24.
            y=t*.431
            fold=.009*sin(x*47+2*t)+.008*sin(x*29-t*4.7)+.014*sin(x*18+t)
            z=.831+lift*exp(-(y/w)**2)+.015*cos(x*8+t*3)+fold
            excess=max(0,abs(t)-.757)
            if excess:
                y=(.326+sqrt(excess)*.07+fold)*np.sign(t)
                z-=(1.28+.23*sin(5*x))*excess
            verts.append((x,y,z))
            if i and j:
                start=(i-1)*49+j-1
                fs.append((start,start+49,start+50,start+1))
    drape=mesh("Seamed shroud",verts,fs,shade)
    for f in drape.data.polygons:
        f.use_smooth=True
    # Something takes one breath under the cover. It starts well after
    # the first patient has moved, with the rest of the sheet still.
    drape.shape_key_add(name="Waiting")
    lift=drape.shape_key_add(name="Intake",from_mix=False)
    p=np.array(verts)
    x,y,z=p.T
    rise=np.exp(-((x+.33)/.26)**2-(y/.202)**2)
    tilt=np.exp(-((x+.71)/.15)**2-((y+.06)/.139)**2)
    p[:,2]+=.078*rise+.034*tilt
    p[:,1]-=.019*tilt
    lift.data.foreach_set("co",p.astype(np.float32).ravel())
    for f,val in ((1,0.),(136,0.),(143,.14),(159,1.),(168,.91),(176,.95),(193,.16),(203,0.),(330,0.)):
        lift.value=val
        lift.keyframe_insert("value",frame=f)
    items.append(drape)
    items.extend([hose("Tag string",cream,.0024,[(-.712,-.176,.97),(-.739,-.37,.811),(-.781,-.389,.738)]),
        box("Paper tie",(.097,.004,.144),(-.789,-.39,.666),card,0,rot=(0,-9,0)),
        text("017",(-.789,-.393,.672),.035,black,rot=(90,-9,0))])
    parent(table,items)


def pendant():
    # The lamp has a pivot. Move light, shade and bounce together and let
    # the arc settle. Its dimmer hunts once, without a white flash.
    base=(-1.22,.57,3.111)
    rod("Lamp foot",(-1.22,.57,3.0),(-1.22,.57,3.143),.201,white,32)
    rod("Stem",(-1.22,.57,2.39),(-1.22,.57,3.11),.043,chrome)
    rod("Upper arm",(-1.22,.57,2.405),(-.803,.424,2.331),.056,white)
    for p in ((-1.22,.57,2.405),(-.803,.424,2.331)):
        L.ball("Joint",.071,p,brushed,subdiv=2)
    pend=anchor("Loose fitting",(-.803,.424,2.331))
    bits=[rod("Spindle",(0,0,0),(0,0,-.35),.022,brushed),
        L.cyl("Lamp shade",.222,.118,(0,0,-.337),white,seg=52,r2=.143),
        L.cyl("Lip",.23,.029,(0,0,-.399),chrome,seg=52),
        L.cyl("Dark bowl",.217,.015,(0,0,-.42),deep,seg=52)]
    for i in range(7):
        x,y=(.138*sin(TAU*i/6),.138*cos(TAU*i/6)) if i<6 else (0,0)
        bits.extend([L.cyl("Lens ring",.06,.018,(x,y,-.43),brushed,seg=24),
                     L.ball("Glass optic",.05,(x,y,-.443),tube if i!=3 else white,subdiv=2,scale=(1.,1.,.41))])
    bits.extend([rod("Grip",(0,.075,-.42),(0,.075,-.54),.016,chrome),
                 rod("Grip",(0,-.075,-.42),(0,-.075,-.54),.016,chrome),
                 rod("Grip",(0,.075,-.54),(0,-.075,-.54),.021,white)])
    emit=L.light("Operating lamp","SPOT",(0,0,-.534),(.77,1.,.94),48,size=.205,spot=76)
    bits.append(emit)
    parent(pend,bits)
    for f in range(1,TOTAL+1):
        u=max(0.,f-95)
        wobble=exp(-u*.013)*sin(.114*u)
        pend.rotation_euler=(-.145-.107*wobble,-.292+.24*wobble,.024*sin(f*.045))
        pend.keyframe_insert("rotation_euler",frame=f)
        emit.data.energy=key(f,(1,49),(136,49),(144,34),(153,43),(211,43),(221,27),(236,42),(297,39),(313,12),(330,9))
        emit.data.keyframe_insert("energy",frame=f)
    hose("Power lead",gasket,.008,[(-1.19,.59,3.08),(-1.35,.58,2.29),(-1.074,.574,2.136),(-.82,.45,2.329)])


def equipment():
    # Tangled leads and a washable trolley. Small wheels, half-spent roll
    # and an instrument bag help separate the foreground from freezer doors.
    x=-1.603
    y=1.39
    for dx in (-.346,.346):
        for dy in (-.225,.225):
            rod("Upright",(x+dx,y+dy,.084),(x+dx,y+dy,1.18),.018,chrome)
            rod("Caster",(x+dx,y+dy-.022,.062),(x+dx,y+dy+.022,.062),.063,gasket,20)
    for h in (.211,.614,.994):
        box("Shelf",(.754,.495,.023),(x,y,h),brushed)
        rod("Front rail",(x-.364,y-.227,h+.055),(x+.364,y-.227,h+.055),.009,chrome)
    box("Recorder",(.43,.268,.286),(x-.088,y,1.153),white,.013)
    box("Glass",(.264,.03,.165),(x-.125,y-.133,1.16),black,.011)
    for k in range(4):
        rod("Dial",(x+.056,y-.146,1.239-.051*k),(x+.056,y-.17,1.239-.051*k),.016,gasket)
    for i,j in enumerate([.038,.032,.028]):
        L.cyl("Bottle",j,.156,(x+.161+.065*i,y-.011,1.083),powder if i==0 else white,seg=16)
        L.cyl("Cap",j*.83,.031,(x+.161+.065*i,y-.011,1.174),red if i==0 else gasket,seg=16)
    for i in range(4):
        box("Folded cloth",(.42,.24,.044),(x-.043+sin(i)*.012,y,.646+i*.042),shade,.019,(0,0,3*sin(i)))
    for i in range(4):
        hose("Lead",powder if i==1 else gasket,.0044,
             [(x-.263,y-.144,1.04),(x-.36+i*.05,y-.31,.48+i*.077),
              (x-.15,y-.274,.356+i*.045),(x+.11,y-.29,.87+i*.04)])
    rod("Hook",(x-.312,y+.22,1.106),(x-.312,y+.22,1.94),.012,brushed)
    hose("Bent hook",brushed,.009,[(x-.312,y+.22,1.93),(x-.231,y+.22,1.961),(x-.17,y+.22,1.911)])
    box("Cloth bag",(.165,.066,.278),(x-.167,y+.234,1.755),shade,.024)
    box("Ticket",(.124,.011,.084),(x-.167,y+.195,1.747),paper)



def inventory():
    # The key and the patient have the same number. Let the player learn
    # it long before the camera makes the connection.
    post=(-1.124,-1.526,1.353)
    x,y,z=post
    box("Sliding screen",(.086,.087,2.872),(x,y,1.436),powder,.007)
    box("Receiving glass",(1.424,.016,2.277),(x-.738,y,1.388),glass,.004)
    for i in range(14):
        rod("Safety wire",(x-.087-.092*i,y-.012,.42),(x-.087-.092*i,y-.012,2.56),.0017,brushed,7)
    for i in range(20):
        rod("Safety wire",(x-1.434,y-.012,.588+i*.09),(x-.04,y-.012,.588+i*.09),.0016,brushed,7)
    box("Latch plate",(.078,.008,.307),(x,y-.046,z+.055),brushed)
    box("Keeper",(.111,.029,.258),(x+.089,y-.012,z+.051),deep,.006)
    box("Lock brass",(.082,.022,.245),(x+.094,y-.032,z+.057),rusted,.009)
    for dz in (-.092,.092):
        rod("Flat head",(x+.096,y-.051,z+.055+dz),(x+.096,y-.042,z+.055+dz),.008,brass)
        box("Slot",(.01,.002,.002),(x+.096,y-.052,z+.055+dz),black,0)
    box("Don’t enter",(.477,.009,.17),(x-.298,y-.043,z+.161),white)
    text("ZUTRITT  VERBOTEN",(x-.298,y-.048,z+.185),.047,black,font="Barlow-Bold")
    text("NUR FÜR PERSONAL",(x-.298,y-.048,z+.13),.033,red)
    pivot=(x+.092,y-.093,z+.172)
    rod("Hook",(x+.092,y-.044,z+.172),pivot,.0068,brass)
    L.ball("Hook end",.011,pivot,brass,subdiv=2)
    g=anchor("Morgue B • key 417",pivot)
    items=[ring("Split ring",(0,0,-.021),.024,.0029,brass),
        ring("Tarnish",(0,-.002,-.022),.024,.0014,rusted,angle=-.16),
        box("Fob",(.098,.014,.145),(.008,0,-.108),gasket,.006),
        box("Cream field",(.083,.003,.119),(.008,-.008,-.113),card,.002),
        box("Red stripe",(.081,.001,.022),(.008,-.010,-.068),red),
        text("HAUS B",(.009,-.011,-.068),.018,paper,font="Barlow-Bold"),
        text("417",(.009,-.0103,-.112),.048,black,font="Barlow-Bold"),
        text("NACHT",(.009,-.0104,-.15),.017,black)]
    items.append(ring("Shackle",(-.022,-.016,-.033),.019,.0028,chrome,angle=.879))
    items.append(rod("Clasp",(-.013,-.011,-.033),(-.033,-.026,-.041),.0024,brass))
    hinge=anchor("Loose key",(-.034,-.024,-.036))
    hinge.parent=g
    parent(hinge,[ring("Bow",(0,0,-.02),.019,.005,brass),
        box("Ferrule",(.019,.009,.023),(0,0,-.043),brass),
        rod("Long key",(0,0,-.043),(0,0,-.177),.0054,brass),
        box("Bit",(.025,.01,.012),(.01,0,-.163),brass),
        box("Tooth",(.018,.008,.007),(.007,0,-.149),brass),
        box("Tooth",(.029,.009,.005),(.011,0,-.141),rusted)])
    parent(g,items)
    for f in range(1,TOTAL+1):
        u=max(0.,f-23)
        g.rotation_euler.y=.046+sin(u*.38)*.185*exp(-u*.035)
        g.rotation_euler.x=.01+sin(u*.40)*.248*exp(-u*.039)
        g.rotation_euler.z=.15+sin(u*.42)*.113*exp(-u*.033)
        g.keyframe_insert("rotation_euler",frame=f)
        hinge.rotation_euler.x=key(f,(1,0),(23,.016),(31,-.58),(39,.247),(42,-.23),(47,.27),(51,-.16),(55,.14),(61,-.04),(76,0))
        hinge.rotation_euler.y=.15+.36*sin(u*.392+.12)*exp(-u*.038)
        hinge.rotation_euler.z=-.19+.36*sin(u*.124)*exp(-u*.028)
        hinge.keyframe_insert("rotation_euler",frame=f)


def badge(a):
    # Keep the enamel clasp pinned above the left pocket. Drive the lower
    # badge with the torso and delayed acceleration in the plane of the cloth.
    ob=anchor("ID • ward order")
    bits=[
        box("Safety sleeve",(.112,.006,.078),(0.,0.,-.044),brushed,.002),
        box("Patient card",(.106,.003,.069),(0.,-.004,-.044),paper,.001),
        box("Print band",(.023,.002,.066),(-.04,-.006,-.044),powder,.0006),
        text("B",(-.04,-.0074,-.03),.026,cream,font="Barlow-Bold"),
        box("Plus",(.013,.0005,.003),(-.04,-.0075,-.056),cream,0),
        box("Plus",(.003,.0005,.013),(-.04,-.0075,-.056),cream,0),
        text("417",(.011,-.0063,-.034),.04,black,font="Barlow-Bold"),
        text("M. WEISS",(.011,-.0063,-.063),.013,black),
        box("Folded webbing",(.022,.031,.015),(0.,.014,-.008),powder,.003),
        box("Clip",(.024,.009,.026),(0.,-.006,-.004),chrome,.003),
        rod("Stud",(0.,-.009,0.),(0.,-.014,0.),.005,brushed),
    ]
    parent(ob,bits)
    bone=a["arm"].data.bones["Spine"]
    loc=Vector((.074,-.131,1.33))
    local=bone.matrix_local.inverted()@Matrix.Translation(loc/a["arm"].scale.x)
    ob.rotation_mode="QUATERNION"
    prev=None
    for f,mat in enumerate(a["mats"]["Spine"],1):
        m=mat@local
        ob.location=m.translation
        x=-.033+.028*sin(f*.245)*smooth(60,93,f)
        yaw=.21
        tilt=key(f,(1,-.11),(62,-.11),(103,.06),(112,-.03),(147,-.09),
            (194,.08),(227,.04),(244,-.12),(264,.11),(285,.025),(305,.06),(330,.014))
        q=m.to_quaternion() @ Euler((x,tilt,yaw),"XYZ").to_quaternion()
        if prev is not None and prev.dot(q)<0:
            q.negate()
        prev=q.copy()
        ob.rotation_quaternion=q
        ob.keyframe_insert("location",frame=f)
        ob.keyframe_insert("rotation_quaternion",frame=f)


def lights():
    L.world((.069,.108,.139),.109)
    # A cooler lane across the steel, a strip of tungsten from the hall,
    # then the recorder's on-board illuminator reflected from the tiles.
    source("Exit spill",(-2.22,2.86,1.81),(-.38,.27,1.21),112,(1.,.47,.16),.95,.64)
    source("Northern tube",(.17,2.11,2.91),(.14,1.88,.92),48,(.46,.84,1.),1.34,.22)
    source("Dead room bounce",(2.67,.10,2.2),(-.96,.8,1.18),34,(.46,.74,.69),1.65,shadow=False)
    source("Left bounce",(-2.04,-1.51,2.18),(.23,.326,1.1),24,(.79,1.,.938),1.52,.71)
    source("Clip catchlight",(.37,-2.36,1.46),(-.71,.27,1.3),11,(.79,.88,1.),.37,.15)
    source("Key light",(-1.33,-2.07,1.84),(-1.,-1.51,1.4),3.9,(.83,.95,.87),.38,.12)
    recovery=source("Hall sweep",(1.78,-2.48,1.97),(-1.49,.39,.82),12,(.54,.70,1.),.77,.18)
    for f,v in [(1,0),(130,0),(157,6),(165,11),(209,0),(253,0),(280,16),(295,24),(308,3),(330,1)]:
        recovery.data.energy=v
        recovery.data.keyframe_insert("energy",frame=f)
    L.light("Power", "POINT",(1.36,2.55,2.48),(1.,.051,.008),1.47,.11,shadow=False)


def stage(options):
    rng=random.Random(417)
    metalwork()
    architecture(rng)
    bank()
    night_desk()
    stretcher()
    anonymous()
    equipment()
    pendant()
    inventory()
    lights()
    return {"table_top":.735,"table":(0.,.55)}

