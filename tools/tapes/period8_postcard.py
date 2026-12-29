"""All well. A message home, left unsigned beside the candle."""
from period8_tools import *
from period8_billet import underground,boxroom,desk,stool,taper,shirt,writing,typeon
import math


STROKE=[(0.,.0),(.9,2.6),(2.6,6.7),(4.6,5.7),(6.3,2.1),(6.3,4.2),(7.1,6.9),
 (8.9,5.7),(11.9,.4),(10.4,.3),(10.,2.3),(12.3,3.2),(15.2,2.6),(17.9,.5),
 (18.,1.9),(15.2,4.),(15.6,6.4),(18.1,6.8),(22.1,4.),(25.7,-3.3),
 (25.6,-5.4),(23.6,-4.8),(22.6,1.),(22.7,5.4),(24.4,6.7),(29.7,.4),
 (32.3,-4.3),(31.4,-5.6),(29.2,-2.1),(28.7,5.3),(30.4,7.1),(35.6,5.3)]
CARD=(-.161,.157,.7214)
D=(.39,-.8,-.295)
TH=(.77,-.018,1.)
OFFSET=V((.12601635,-.10529776,-.10523766))
SHAFT=V((-.323381,.63061309,.70551531)).normalized()


def point(f):
    x,y=STROKE[min(f,len(STROKE))-1]
    return V((-.141-.00126*x,.168+.00131*y,.7223))


def slide(f):
    return value([(1,(.0,.0,.0)),(101,(.0,.0,.0)),(106,(.034,-.032,2.3)),
                 (111,(.101,-.109,8.4)),(115,(.116,-.13,9.7)),(144,(.116,-.13,9.7))],f)


def prepare(s):
    underground(s,522,.063)
    s["fx"].pop("lumps",None)
    s.update(pos=[-.311,.25,.0],yaw=0.)
    actor(s,1,"pain",[(1,.076),(22,.111),(32,.276),(40,.463),(55,.827),(71,.679),
        (86,.419),(98,.63),(109,.37),(125,.264),(147,.113)],
        [(1,.067,-.78),(13,.018,-.762),(28,-.031,-.774),(35,-.241,-.711),
         (52,-.657,-.314),(64,-.731,-.193),(76,-.329,-.211),(87,.347,-.221),
         (101,.31,-.769),(121,.417,-.681),(138,-.69,.154),(147,-.511,-.317)],
        [18,37,47,62,91,118,134,141],hat=False,cut="short04",tight_collar=False,
        gripL=[(1,.054),(28,.094),(41,.118),(61,.113),(93,.067),(115,.047),(129,.188),(149,.591)],
        gripR=[(1,2./3.),(34,2./3.),(39,.143),(46,.177),(54,.826),(65,.49),
          (78,.731),(94,.36),(113,.337),(128,.307),(149,.417)],
        lids=[(1,.316),(32,.333),(47,.583),(55,.829),(66,.481),(70,.069),(83,.193),(99,.349),
           (117,.371),(134,.227),(150,.531)])
    bend(s,pose("Head","x",(1,36),(18,34),(31,37),(43,29),(53,20),(69,29),
           (79,17),(91,9),(101,31),(117,33),(137,11),(150,23)),
        pose("Head","y",(1,8),(18,4),(31,1),(43,-34),(54,-51),(63,-48),(76,-40),
           (87,-12),(99,13),(116,14),(133,-11),(149,-9)),
        pose("Spine02","x",(1,9),(21,11),(31,9),(39,6),(52,-7),(62,-16),
            (72,-20),(84,-34),(99,-29),(111,-21),(126,-38),(140,-41),(150,-39)),
        pose("Spine","x",(1,4),(26,3),(39,1),(47,-4),(65,-17),(76,-19),
           (96,-13),(112,-11),(121,-13),(137,-18),(150,-17)))
    right=[[f,list(point(f)-OFFSET),1.] for f in range(1,33)]
    left=[]
    for f in [1,22,31,42,53,61,69,77,87,91,97]+list(range(101,116)):
        x,y,turn=slide(f)
        z=value([(1,.77),(22,.774),(42,.778),(57,.779),(77,.775),(101,.77),(115,.775)],f)
        left.append([f,[.023+x,.271+y+.00061*turn,z],1.])
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.618,.411,.227),pole_angle=-48,keys=right+[
        [34,[-.316,.286,.844],1.],[37,[-.341,.317,.899],1.],
        [42,[-.417,.386,.933],1.],[48,[-.452,.348,.957],1.],
        [57,[-.486,.264,.957],1.],[63,[-.526,.253,.956],1.],
        [68,[-.558,.242,.971],.99],[79,[-.521,.261,1.025],1.],
        [87,[-.497,.272,1.041],.991],[99,[-.469,.344,.997],1.],
        [111,[-.513,.411,.913],1.],[119,[-.59,.389,.861],1.],
        [127,[-.6,.338,.828],1.],[141,[-.584,.269,.806],1.],
        [150,[-.58,.254,.804],1.]]),
      dict(bone="LeftForeArm",pole=(1.514,.29,.174),pole_angle=-136,keys=left+[
        [127,[.039,.191,.864],1.],[137,[.036,.407,.876],1.],
        [144,[.0,.487,.824],1.],[150,[-.027,.533,.699],1.]])]
    directions(s,"A postcard written by candlelight. The man has just written the word ‘well’. As the pencil escapes he examines the swelling under his wristband. He pushes the card away, unsigned.",
       [(1,"graphite scratching over paper, stair draught"),(33,"buckle against the table edge"),
        (41,"wooden pencil drops, skittering"),(55,"a gasp"),(57,"final tick of the pencil"),
        (66,"horn button at a cuff"),(79,"shirt pulling tight"),(95,"rough breath"),
        (101,"paper against rough planks"),(115,"paper stops"),(129,"a draught, candle gutters")],
        cuts=[43,98],dye="amber",edge_flare=.447,wear=.916)


def direct(s,scene,actors,n):
    a=actors["patient"]
    shirt(a,(.467,.418,.354),braces=False,open_top=False)
    palm(a,"Right",[(1,1.,D,TH),(34,1.,D,TH),
       (38,1.,(.227,-.914,-.213),(.716,-.141,.681)),
       (46,1.,(.621,-.621,.197),(.243,.671,.74)),
       (56,1.,(.677,-.39,.594),(.384,.731,.471)),
       (66,1.,(.311,-.43,.847),(.891,.37,.19)),
       (79,1.,(.571,-.138,.729),(.119,.97,-.171)),
       (93,1.,(.787,.019,.479),(-.113,.961,.114)),
       (105,1.,(.479,-.679,.367),(.391,.77,.49)),
       (119,1.,(.311,-.917,.011),(.737,.297,.317)),
       (137,1.,(.171,-.911,-.071),(.797,.171,.231)),
       (150,1.,(.311,-.934,-.061),(.714,.187,.339))])
    palm(a,"Left",[(1,1.,(-.66,-.726,.017),(-.717,.613,.217)),
       (57,1.,(-.693,-.697,.017),(-.706,.631,.149)),
       (98,1.,(-.66,-.726,.017),(-.717,.613,.217)),
       (115,1.,(-.642,-.719,.013),(-.749,.643,.179)),
       (127,1.,(-.791,-.479,-.219),(-.647,.649,.387)),
       (143,1.,(-.349,-.786,-.357),(-.583,.314,.811)),
       (150,1.,(-.413,-.41,-.671),(-.391,.173,.918))])
    boxroom(s,n,214)
    stool(-.216,.622,.489)
    desk(-.23,.032,.721,1.191,.609)
    taper((-.421,-.007,.721),n,73,4.71,129)
    # At this exact angle the wick passes between camera and hand.
    # A small silk screen softens its moving shadow at the cuff.
    wick=next(obj.data for obj in scene.objects if obj.type=="LIGHT" and obj.name.startswith("Candle"))
    for f,k in ((1,True),(43,False),(98,True)):
        wick.use_shadow=k
        wick.keyframe_insert("use_shadow",frame=f)
    letter(a)
    wristband()
    dress_table()
    expose(a,scene,n)


ROLL={"sy_cysts":(prepare,direct)}

def grip(a):
    """Oppose the thumb, index and middle finger against the three flats
    of the pencil, releasing across the same shape interval as the grip."""
    import cast8 as C
    import cast_geo8 as G
    import numpy as np
    ob=next(o for o in a["arm"].children if "Fingers" in o.name and "Right" in o.name)
    v=G.xyz(G.shape(1,False)[0])
    joint=lambda i,j:G.point(v,f"finger{i}-{j}.R")-G.point(v,"wrist.R")
    frame=G.basis(joint(3,1),joint(2,1)-joint(5,1))
    local=(v-G.point(v,"wrist.R"))@frame
    mask=np.zeros(len(v),dtype=bool)
    mask[G.GROUP["body"]]=True
    mask&=(local[:,0]>-.069)&(local[:,0]<.24)&(np.linalg.norm(local[:,1:],axis=1)<.115)
    ids,_,_=G.subset(mask)
    press=np.zeros_like(v)
    for digit,vector in enumerate([(.001,.0024,.0003),(-.0019,-.0042,-.0007),(.0011,.0074,-.0024)]):
        for j,k in ((1,.113),(2,.559),(3,1.13)):
            for i,w in G.WEIGHTS[f"finger{digit+1}-{j}.R"]:
                press[i]+=w*k*np.array(vector)
    flex=[
        [(1.,-.4,.0),(2.,1.,3.),(5.,3.,12.)],
        [(0.,0.,0.),(0.,0.,0.),(0.,0.,0.)],
        [(0.,0.,0.),(-1.,0.,-1.),(-4.,1.,-7.)],
        [(.0,1.,.0),(-2.,5.,-1.),(-7.,13.,-6.)],
        [(.0,3.,.0),(-3.,9.,-4.),(-11.,19.,-11.)]]
    for digit,delta in enumerate(flex):
        for j,offset in enumerate(delta):
            for i,w in G.WEIGHTS[f"finger{digit+1}-{j+1}.R"]:
                press[i]+=w*.001*np.array(offset)
    wrist=C.rest(a,"RightHand")
    basis=G.basis(wrist-C.rest(a,"RightForeArm"),np.array((0.,-1.,.13)))
    base,_,_,_=G.glove(1,False,"Right")
    C.keys(ob,base@basis.T+wrist,press[ids]@basis.T,a["scale"],"Lead",
        [(1,1.),(34,1.),(35,.743),(37,.0)])
    # A rounded welt starts beneath the wristband and pushes up the
    # back of the hand. Keep all of the pencil contact vertices clear.
    pos=np.array((.023,-.021,.021))
    d=np.linalg.norm((base-pos)/np.array((.028,.023,.024)),axis=1)
    swell=np.exp(-d**2.3)
    C.keys(ob,base@basis.T+wrist,(swell[:,None]*np.array((.0,-.009,.019)))@basis.T,a["scale"],"Welt",
        [(1,.636),(26,.736),(49,.974),(75,1.),(95,1.)])
    # The camera catches the back of his hand only for a second and
    # the projector is small. Carry the rise out of the rolled cuff,
    # with a darker lower edge and the crest catching the wick.
    surface=np.exp(-np.linalg.norm((base-np.array((.043,-.009,.014)))/
                np.array((.029,.021,.018)),axis=1)**2.63)
    push=surface[:,None]*np.array((.001,-.004,.034))
    C.keys(ob,base@basis.T+wrist,push@basis.T,a["scale"],"Knuckle",
         [(1,.0),(34,.0),(43,.894),(52,.98),(61,1.),(94,1.),(101,.0)])
    patch=ob.data.attributes.new("Warmth","FLOAT","POINT")
    patch.data.foreach_set("value",np.asarray(np.maximum(.81*swell,np.minimum(1.,1.41*surface)),dtype=np.float32))
    paint=ob.active_material=ob.active_material.copy()
    tree=paint.node_tree
    dest=tree.nodes.get("Principled BSDF").inputs["Base Color"]
    src=dest.links[0].from_socket
    attr=tree.nodes.new('ShaderNodeAttribute')
    attr.attribute_name="Warmth"
    tint=tree.nodes.new("ShaderNodeMixRGB")
    tint.blend_type="MULTIPLY"
    tint.inputs[2].default_value=(.659,.251,.147,1.)
    tree.links.new(attr.outputs["Fac"],tint.inputs[0])
    tree.links.new(src,tint.inputs[1])
    tree.links.new(tint.outputs[0],dest)
    # One more level only for this insert. In side profile the raised
    # tissue must maintain a rounded contour at cabinet scale.
    smooth=ob.modifiers.new("Hand insert","SUBSURF")
    smooth.render_levels=1
    smooth.levels=1
    for f,k in ((1,False),(43,True),(98,False)):
        smooth.show_render=k
        smooth.show_viewport=k
        smooth.keyframe_insert("show_render",frame=f)
        smooth.keyframe_insert("show_viewport",frame=f)


def letter(a):
    paper=layered("Postcard",(.379,.273,.169),(.738,.641,.472),29,.009,.741)
    buff=layered("Folded stock",(.271,.139,.046),(.743,.523,.267),6,.017,.974)
    ink=L.mat("Printing",(.087,.051,.011),rough=.71)
    lead=L.mat("Graphite",(.023,.018,.017),rough=.54,metal=.27)
    shellac=layered("Stamped cedar",(.167,.031,.011),(.816,.497,.067),19,.009,.519)
    blue=L.mat("Blue cap",(.064,.114,.197),rough=.319)
    brass=L.mat("Ferrule",(.761,.511,.218),rough=.381,metal=.749)
    pad=pivot("Home",CARD)
    box("Postcard",(.211,.136,.00151),(.0,.0,.0),paper,pad,edge=.0004)
    writing(pad,["F I E L D     P O S T"],(.037,-.051,.00087),ink,.0091,.012,.0)
    writing(pad,["APR  1919"],(-.063,-.032,.00087),ink,.0067,.012,.0)
    writing(pad,["Dear Annie,","We move again."],(.071,-.034,.00087),lead,.0141,.019,.32)
    writing(pad,["All"],(.051,.015,.00087),lead,.018,.022,.29)
    for j in range(5):
        box("Faint rule",(.163,.00038,.00011),(.0,-.025+j*.0216,.000819),ink,pad,edge=.0)
    for i in range(1,len(STROKE)):
        p=V(CARD)
        trace=prop(rope("Nib",[point(i)-p,point(i+1)-p],lead,.000574),pad)
        # Each short segment appears under the moving point.
        trace.data.bevel_factor_end=.0
        trace.data.keyframe_insert("bevel_factor_end",frame=i)
        trace.data.bevel_factor_end=1.
        trace.data.keyframe_insert("bevel_factor_end",frame=i+1)
    for f in range(101,116):
        x,y,turn=slide(f)
        key(pad,f,(CARD[0]+x,CARD[1]+y,CARD[2]),(.0,.0,turn))
    # A carpenter's pencil, handled into a smooth oval near the tip.
    pencil=pivot("HB",point(1))
    profile=[(.00034,.00034,.0),(.00113,.00113,.0024),(.00127,.00127,.004)]
    rings("Point",profile,lead,pencil,19)
    rings("Cedar",[(.00126,.00126,.0039),(.0047,.0047,.0153)],buff,pencil,19)
    rings("Paint",[(.00473,.00473,.015),(.0048,.0048,.019),(.0049,.0049,.136)],shellac,pencil,6)
    rings("Ferrule",[(.0049,.0049,.135),(.005,.005,.141)],brass,pencil,18)
    rings("Blue dip",[(.00493,.00493,.14),(.00493,.00493,.151),(.0041,.0041,.152),(.0,.0,.152)],blue,pencil,18)
    # The shaft falls onto its side, checked momentarily by the stiff
    # edge of the letter. After a small rebound it rolls away from him.
    theta=math.degrees(math.atan2(SHAFT.y,SHAFT.x))
    phi=math.degrees(math.acos(SHAFT.z))
    pencil.rotation_mode='QUATERNION'
    def pose_at(f,p,roll,tilt,yaw):
        key(pencil,f,p)
        pencil.rotation_quaternion=(Quaternion((0,0,1),radians(yaw))@
            Quaternion((0,1,0),radians(tilt))@Quaternion((0,0,1),radians(roll)))
        pencil.keyframe_insert("rotation_quaternion",frame=f)
    for f in range(1,35):
        tip=point(f) if f<=32 else V(a["bp"]["RightHand"][f-1])+OFFSET
        pose_at(f,tip,.0,phi,theta)
    for f,x,y,z,tilt,yaw,roll in [
          (35,-.192,.176,.745,phi,theta,.0),(36,-.19,.168,.749,51.,122.,3.),
          (37,-.186,.158,.738,57.,131.,6.),(38,-.184,.149,.724,63.,137.,9.),
          (39,-.181,.143,.723,69.,143.,11.),(40,-.179,.138,.725,79.,149.,14.),
          (41,-.178,.136,.727,90.3,154.,21.),(42,-.177,.13,.727,87.4,157.,44.),
          (43,-.179,.122,.727,86.9,161.,99.),(44,-.18,.115,.727,88.1,164.,167.),
          (45,-.183,.108,.727,90.3,166.,223.),(47,-.186,.096,.727,89.9,167.,321.),
          (49,-.189,.088,.726,90.,169.,421.),(52,-.19,.076,.726,90.,171.,579.),
          (55,-.192,.067,.726,90.,171.,675.),(57,-.192,.063,.726,90.,171.,706.),
          (59,-.192,.065,.726,90.,171.,693.)]:
        pose_at(f,(x,y,z),roll,tilt,yaw)
    return pencil

def wristband():
    sleeve=next(o for o in bpy.context.scene.objects if o.name.startswith("Turnback") and
                   o.parent.parent.parent_bone=="RightForeArm")
    cloth=sleeve.data.materials[0]
    thread=layered("Waxed cotton",(.106,.051,.029),(.331,.211,.087),6,.013,.571)
    parent=sleeve.parent
    parent.scale=(.891,.891,1.)
    def dome(phi,z):
        return exp(-((phi+2.219)/.471)**2-((z+.051)/.029)**2)
    for v in sleeve.data.vertices:
        x,y,z=v.co
        phi=math.atan2(y,x)
        f=dome(phi,z)
        q=.042*f+.0029*cos(16*phi-3*z)*(.13+f)
        v.co.x+=q*cos(phi)
        v.co.y+=q*sin(phi)
    sub=sleeve.modifiers.new("Pressed flannel","SUBSURF")
    sub.render_levels=1
    # A taut seam over the slowly rising welt. One loose end.
    for j in range(17):
        z=-.092+.0049*j
        pts=[]
        for i in range(4):
            h=z+.00118*i
            phi=-2.019+.015*sin(217*h)
            r=.0605+.042*dome(phi,h)+.0029*sin(pi*i/3)
            pts.append((r*cos(phi),r*sin(phi),h))
        prop(rope("Seam",pts,thread,.00063),parent)
    prop(rope("Loose end",[(-.028,-.053,-.019),(-.032,-.061,-.023),
         (-.036,-.062,-.026),(-.031,-.066,-.034)],thread,.0007),parent)


def dress_table():
    paper=layered("Expense book",(.216,.177,.087),(.476,.431,.231),17,.013,.781)
    faded=layered("Old green boards",(.027,.038,.027),(.103,.14,.094),19,.011,.717,.0,.12)
    brass=layered("Nib case",(.184,.084,.047),(.467,.339,.163),13,.01,.384,.521)
    ash=L.mat("Dust",(.067,.041,.021),rough=.599)
    ink=L.mat("Imprint",(.081,.047,.023),rough=.717)
    book=pivot("Accounts",(.147,-.079,.721),-14.)
    box("Boards",(.163,.232,.024),(.0,.0,.013),faded,book,edge=.002)
    box("Leaves",(.161,.229,.019),(-.004,.0,.013),paper,book,edge=.002)
    box("Belly band",(.167,.047,.025),(.0,.007,.0135),paper,book,edge=.001)
    writing(book,["A C C O U N T S"],(.039,.007,.0261),ink,.011,.016,.0)
    pen=pivot("Pen tray",(-.615,.11,.724),-11.)
    box("Case",(.073,.223,.008),(.0,.0,.0),brass,pen,edge=.003)
    box("Bed",(.063,.216,.006),(.0,.0,.002),faded,pen,edge=.001)
    for x in (-.018,.0,.014):
        prop(rod("Old chalk",(x,.031,.009),(x-.003,.091,.009),.004,paper),pen)
    for i in range(17):
        x=-.338+.031*cos(4.73*i)
        y=.017+.039*sin(1.93*i)
        o=L.ball("Shaving",.00171,(x,y,.7221),paper if i%3 else ash,1,(1.611,.971,.474))
        o.rotation_euler.z=sin(7*i)
    ground_contact([(-.405,-.007,.7214,.189,.214,21),(.173,-.087,.7217,.187,.274,-14.)],.671)


def expose(a,scene,n):
    panel((-.011,1.131,1.617),(-.246,.301,.964),54.,.719,(.693,.823,1.))
    panel((-.761,.486,1.361),(-.349,.217,.921),9.7,.431,(.817,.923,1.))
    panel((.049,-.531,1.117),(-.169,.412,1.019),6.3,1.073,(.939,.763,.531),False)
    panel((.041,1.011,1.136),(.147,1.793,.9),8.1,.91,(1.,.684,.461))
    rim=panel((-.697,.51,1.357),(-.36,.317,1.114),.0,.117,(1.,.739,.471))
    key_power(rim,[(1,.0),(42,.0),(43,6.79),(53,8.161),(58,5.917),
                     (63,3.331),(67,.0),(99,.0)])
    scene.view_settings.exposure=-.563
    def dolly(f):
        if f<43:
            eye=value([(1,(.069,.367,1.127)),(19,(.069,.34,1.136)),(31,(.064,.319,1.162)),
                (42,(.054,.307,1.191))],f)
            aim=value([(1,(-.181,.193,.753)),(32,(-.202,.197,.761)),(42,(-.232,.157,.754))],f)
            pt=point(f)+V((-.023,.009,.026))
            return eye,aim,57,1.03-.42*damp(f,36,9.,11.),pt
        if f<98:
            eye=value([(43,(-.617,-.149,1.169)),(49,(-.664,-.157,1.119)),(62,(-.789,-.314,1.147)),
                 (75,(-.647,-.279,1.086)),(88,(-.543,-.326,1.05)),(97,(-.48,-.393,1.041))],f)
            face=V(a["bp"]["Head"][f-1])+V((-.063,-.109,.101))
            wrist=V(a["bp"]["RightHand"][f-1])+V((.014,-.019,.029))
            aim=focus(wrist,face,value([(43,.041),(49,.034),(53,.071),(61,.391),(73,.34),(91,.64),(97,.69)],f))
            sharp=focus(wrist,face,value([(43,.0),(53,.071),(62,.149),(77,.013),(91,.981)],f))
            return eye,aim,52,-.416+1.417*damp(f,54,16.,19.),sharp
        eye=value([(98,(.038,.394,1.216)),(117,(.071,.394,1.149)),(138,(.037,.316,1.104)),
              (150,(-.043,.276,1.053))],f)
        x,y,r=slide(f)
        focus_card=V(CARD)+V((x,y+.011,.0))
        aim=focus(focus_card,(-.249,.039,.79),value([(98,.023),(117,.161),(147,.066)],f))
        return eye,aim,54,2.17,focus_card
    operate(scene,n,dolly,6.617,.316)
