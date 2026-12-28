"""No more visits. She leaves the monitor dark and takes the near corner
of the linen. A small bedside light, three pulses and a cloth finding its
weight over a fully clothed adult. The green reflection dies with the last.
"""
from modern8_bed import *
import numpy as np


def prepare(tid,s):
    slate(s,"vhs","The nurse lets go and watches the monitor. Three notes, a long silence, a single red word on the glass, then the drawn sheet.",
          [(1,"slow breathing in a small room"),(14,"first soft bedside tone"),
           (27,"chair fabric shifts as the operator stands"),(47,"second tone"),
           (68,"caught breath"),(85,"third quieter tone"),(90,"unsteady last breath out"),
           (102,"sustained flat monitor tone"),(109,"nurse inhales"),
           (126,"relay bounces and recorder motor"),(149,"cuff passes rail"),
           (155,"hard click, immediate end of tone"),(163,"breath and foot steps"),
           (172,"nurse takes edge of sheet"),(181,"fabric rising and air"),
           (193,"sheet falls against pillow"),(207,"very quiet clock, nurse breath")])
    s.update(fx={},props={},ambient_scale=.046,light_scale=.267)
    s["scan8"].update(grab=108,wear=1.073,pickup=.784)
    s["set_opts"].update(bed_top=.62,tube_e=7.,dead_b=True,mon_glow=3.,mon_red=3.,
        rlight=.42,rlight_face=.19)
    s["pos"]=[.301,1.106,.631]
    act(s,16,"weak",[(1,.317),(18,.477),(34,.323),(46,.711),(57,.411),
           (75,.342),(86,.968),(93,.621),(99,.479),(209,.479)],
        [(1,.134,.367),(18,.176,.331),(31,.189,.148),(42,.166,.263),(78,.102,.34),
         (82,.072,.359),(88,.179,.294),(90,.013,.467),(94,.173,.463),(209,.173,.463)],
        outfit="ward",cut="ponytail01",standing=True,tight_collar=True,blink=[],
        lids=[(1,.64),(14,.419),(32,.732),(45,.676),(53,.389),(62,.723),(78,.611),
         (86,.561),(92,.917),(98,1.),(209,1.)],gripR=[(1,.18),(46,.43),(83,.521),(94,.26),(209,.26)],
        gripL=[(1,.29),(43,.41),(82,.691),(99,.338),(209,.338)])
    pose(s,"Head","z",[(1,-19),(31,-18),(47,-14),(72,-11),(84,-6),(91,-1),(99,-27),(209,-27)])
    pose(s,"Head","x",[(1,2),(18,4),(46,-1),(77,3),(85,-3),(92,2),(99,6),(209,6)])
    pose(s,"Spine","x",[(1,.0),(14,-2.7),(38,1),(46,-3.7),(66,1.),(85,-3.4),(93,1),(209,1)])
    nurse=s["extras"][0]
    nurse.update(pos=(1.019,1.284,.0),yaw=-138,path=[(1,(.0,.0,.0)),(112,(.0,.0,.0)),
                  (137,(.111,.161,.013)),(154,(.117,.17,.018)),(169,(-.024,.016,.0)),
                  (191,(-.064,.253,.0)),(208,(-.073,.317,.0))])
    for k in ("coat","trousers","reach","pose_add"):nurse.pop(k,None)
    act(nurse,4,"dread",[(1,.179),(21,.137),(47,.237),(68,.394),(89,.477),(106,.739),
         (113,.651),(142,.392),(151,.231),(158,.173),(176,.378),(194,.239),(210,.286)],
        [(1,-.451,-.351),(31,-.437,-.413),(48,.247,.314),(58,-.461,-.217),
         (78,-.388,-.417),(91,-.533,-.29),(106,.561,.471),(127,.461,.196),
         (155,.277,.31),(161,-.469,-.681),(179,-.361,-.379),(194,-.131,-.423),(206,-.216,-.61)],
        cut="ponytail01",outfit="zipper",dye=3,blink=[13,36,48,69,94,104,109,131,153,159,162,189,201,205],
        gripR=[(1,.267),(91,.289),(121,.298),(143,.279),(153,.204),(161,.261),(186,.254),(209,.299)],
        gripL=[(1,.257),(56,.477),(98,.211),(138,.186),(164,.086),(172,.39),(177,.723),
           (191,.736),(199,.471),(204,.231),(209,.183)])
    pose(nurse,"Head","x",[(1,26),(48,17),(59,26),(90,24),(111,-13),(132,-11),
            (155,-8),(167,26),(186,19),(205,32)])
    pose(nurse,"Head","y",[(1,28),(52,12),(73,14),(94,11),(111,-28),(150,-33),
            (166,33),(176,27),(194,12),(209,7)])
    pose(nurse,"Spine02","x",[(1,17),(66,19),(105,12),(134,-4),(153,-6),
            (171,21),(192,26),(205,31)])
    mark(s,[(1,(-1.337,-.862,1.016),(.219,1.148,1.086)),
        (14,(-1.291,-.723,1.142),(.357,1.34,1.102)),
        (31,(-1.186,-.318,1.414),(.444,1.316,1.021)),
        (48,(-1.04,.187,1.512),(.502,1.367,.993)),
        (64,(-.907,.571,1.477),(.327,1.528,.961)),
        (81,(-.742,.911,1.389),(.327,1.617,.907)),
        (92,(-.71,.916,1.343),(.347,1.629,.884)),
        (101,(-.726,.786,1.37),(.336,1.617,.904)),
        (110,(-.709,.479,1.394),(.89,1.68,1.409)),
        (119,(-.564,.312,1.551),(1.151,1.889,1.766)),
        (133,(-.418,.251,1.577),(1.19,1.881,1.79)),
        (149,(-.38,.264,1.619),(1.199,1.914,1.781)),
        (157,(-.369,.291,1.633),(1.227,1.926,1.768)),
        (167,(-.429,.423,1.579),(.88,1.571,1.264)),
        (174,(-.469,.532,1.484),(.583,1.382,.994)),
        (189,(-.496,.651,1.461),(.464,1.564,.941)),
        (207,(-.537,.762,1.46),(.427,1.682,.927)),
        (210,(-.546,.762,1.473),(.41,1.689,.91))],
        [(1,29),(16,32),(36,36),(53,41),(72,52),(86,62),(97,59),
         (109,41),(126,67),(139,82),(156,74),(165,41),(177,37),(201,47),(210,51)],.0031,.731,347)


def bedside():
    hide("ev_sheet","curtain","dm_grape","chair","bed_chart","iv_bag","iv_line","bed_rail","bed_handset",
       "dm_callpendant","dm_callcord")
    frame=bed_frame(dict(bed=(.3,1.15),bed_top=.62),seat=False,foot=False)
    chart((.514,.119,.846),unit="WARD  C     1")
    cream=cotton("Envelope",True)
    fabric=W.cloth("8 Chair",(.071,.1,.092),(.089,.164,.163),thread=.003)
    red=W.cloth("8 Visitor",(.227,.071,.074),(.321,.113,.086),thread=.005)
    black=M("8 Feet",(.027,.021,.019),rough=.651)
    chair=empty("8 Empty place",(-.832,-.043,.0))
    chair.rotation_euler.z=-2.631
    for i in (-1,1):
        wire("8 Chair",[(i*.221,-.206,.0),(i*.229,-.196,.409),(i*.227,.181,.431),
             (i*.227,.221,.91),(i*.221,.29,.437),(i*.219,.242,.0)],.017,steel(),chair)
    box("8 Seat",(.448,.429,.091),(.0,.0,.439),fabric,.037,parent=chair)
    box("8 Back",(.467,.116,.483),(.0,.24,.749),fabric,.042,(0,-2,0),chair)
    def drape(u,v):
        y=.213-.111*cos(pi*v)
        z=.59+.436*(1.-abs(2.*v-1.)**1.84)+.016*sin(9*v+8*u)-.033*sin(u*18+v*1.4)
        return -.17+.263*u+.062*sin(v*4.11),y+.011*sin(u*31.+v),z
    profile("Visitor shawl",red,drape,46,46,chair,.006)
    for i in range(3):piping("Stripe",cream,drape,[(.066+i*.059,j/40)for j in range(41)],.0026,chair)
    for x in (-.178,.126):
        sphere("8 Fern",(x,2.092,1.107),.031,fabric,(1.,1.,.479))
    # Pale blue privacy curtain parked behind the drip stand.
    rod("8 Track",(-1.362,2.17,2.371),(-1.362,-2.816,2.371),.018,steel())
    screen=ruffle("8 Screen",-1.362,1.182,2.267,1.741,2.123,fabric,15,.019,.206,4)
    screen.rotation_euler.z=-pi*.5
    for i in range(13):
        ring("8 Runner",(-1.362,.392+i*.134,2.284),.098,.004,black,V((0.,1.,0.)))
    return frame



def direct(tid,s,scene,actors,n):
    actors["patient"]["bed8"]=bedside()
    # The reset is under the first two fingertips. Only the projecting
    # face of the switch moves, on a two millimetre spring.
    knob=scene.objects["ev_mon_knob"]
    knob.location.z-=.022
    knob.location.x-=.009
    knob.location.y+=.002
    knob.modifiers.new("8 Push","BEVEL").width=.002
    pt=knob.location.copy()
    key(knob,"location",[(1,tuple(pt)),(154,tuple(pt)),
        (155,tuple(pt+V((.0005,.002,.0)))),(157,tuple(pt))])
    mint=(.176,.83,.519)
    bounce((.392,1.788,1.642),(.347,1.573,.891),(1.,.647,.327),5.171,.398,True)
    bounce((1.397,1.013,1.798),(.421,1.551,.823),(.217,.393,.619),21.,.713,True)
    bounce((-.371,.721,1.217),(.391,1.614,.961),(.267,.417,.716),6.79,.524)
    bounce((-.727,-.446,1.503),(-.569,.0,.689),(.13,.357,.581),9.331,.491)
    bounce((.651,1.094,1.54),(.913,1.472,1.219),(.691,.474,.267),4.227,.441)
    # Bounce off the glass reaches her face and his pillow. Keep the pool
    # of bedside tungsten after she kills the alarm.
    bounce((1.138,1.671,1.603),(.349,1.496,.887),mint,
        [(1,12.),(13,13.),(14,32.),(20,12.),(44,11.),(47,33.),(54,12.),
         (83,11.),(85,34.),(92,11.),(101,9.),(103,1.317),(155,1.4),(156,.0)],.456,True)
    bounce((1.179,1.563,1.821),(.627,1.05,1.311),(1.,.066,.006),
        [(1,0.)]+[(f+offset,e)for f in (102,122,142)for offset,e in
          ((-1,0.),(0,17.),(7,18.),(10,.2),(16,.0))],.247)
    focus(scene,[(1,.911),(13,1.164),(24,2.411),(37,2.22),(55,1.768),
            (82,1.338),(103,1.36),(116,2.211),(133,2.273),(155,2.286),
            (167,1.69),(177,1.373),(194,1.421),(209,1.386)],4.713)
    exposure(scene,[(1,.094),(24,.23),(46,-.031),(65,-.244),(88,-.386),(109,-.57),
                    (132,-.917),(153,-.834),(159,-.42),(171,.119),(191,.371),(207,.147)])



def align(actor,side,callback,envelope=None):
    ctrl=empty("8 Wrist")
    ctrl.rotation_mode="QUATERNION"
    c=actor["arm"].pose.bones[side+"Hand"].constraints.new("COPY_ROTATION")
    c.target=ctrl
    c.owner_space=c.target_space="WORLD"
    if envelope:key(c,"influence",envelope)
    result=[]
    for j,m in enumerate(glove_space(actor,side)):
        f=j+1
        axis=callback(f)
        q=axis@m.to_quaternion().inverted()@actor["mats"][side+"Hand"][j].to_quaternion()
        if ctrl.rotation_quaternion.dot(q)<0.:q.negate()
        ctrl.rotation_quaternion=q
        ctrl.keyframe_insert("rotation_quaternion",frame=f)
        result.append(Matrix.Translation(m.translation)@axis.to_matrix().to_4x4())
    return result


def support(a):
    from modern8_contact import plant
    # Overhead knob, then arm drops back behind the patient.
    swivel=[(1,(.813,1.613,.94),.2),(98,(.809,1.662,1.031),.31),
           (127,(1.286,1.687,1.11),.571),(140,(1.36,1.567,1.389),1.),
           (149,(1.351,1.613,1.585),1.),(153,(1.353,1.643,1.659),1.),
           (155,(1.355,1.672,1.66),1.),(158,(1.353,1.634,1.65),1.),
           (164,(1.257,1.634,1.233),1.),(172,(.861,1.572,.974),1.),
           (191,(.778,1.812,.988),.923),(205,(.782,1.981,.87),.87)]
    plant(a,"Right",swivel,[(1,(1.079,1.723,1.1)),(137,(1.421,1.477,1.291)),
          (153,(1.403,1.441,1.423)),(177,(1.032,1.73,1.016)),(201,(1.052,1.867,1.063))])
    def switch(f):
        return Quaternion(U,1.692)@Quaternion((0.,1.,0.),-.279)@Quaternion((1.,.0,.0),-.137)
    align(a,"Right",switch,[(1,0.),(137,0.),(147,1.),(158,1.),(166,.0)])
    # She lets go before turning up to the annunciator. Note the reticent
    # movement on her return, letting her fingers hover above the fold.
    path=[(1,(.692,1.148,.975),1.),(24,(.658,1.117,.96),1.),
           (56,(.638,1.107,.967),1.),(92,(.657,1.098,.952),1.),
           (101,(.696,1.096,.994),1.),(112,(.73,1.128,1.034),.871),
           (129,(.789,1.141,.948),.634),(151,(.861,1.146,.927),.663),
           (165,(.683,1.287,.991),1.),(173,(.669,1.297,.936),1.),
           (178,(.658,1.366,.987),1.),(185,(.649,1.597,1.048),1.),
           (192,(.637,1.759,.991),1.),(198,(.638,1.813,.926),1.),
           (201,(.643,1.801,.946),1.),(207,(.663,1.707,.959),1.),
           (210,(.683,1.668,.944),1.)]
    plant(a,"Left",path,[(1,(.806,1.021,1.091)),(87,(.867,1.042,1.114)),
         (145,(1.013,1.078,1.148)),(166,(.723,1.112,1.061)),(176,(.654,1.157,1.101)),
         (193,(.552,1.527,1.072)),(210,(.451,1.534,1.044))])
    def sweep(f):
        yaw=H.keyed([(1,3.133),(101,3.031),(141,2.869),(167,2.681),(173,2.689),
                     (182,2.191),(191,2.112),(201,2.243),(209,2.571)],f)
        pitch=H.keyed([(1,.519),(84,.553),(112,.489),(154,.782),(172,.413),
                     (183,.061),(193,.187),(201,.339),(209,.288)],f)
        return Quaternion(U,yaw)@Quaternion((0.,1.,0.),pitch)@Quaternion((1.,0.,0.),3.164)
    hand=align(a,"Left",sweep)
    return [m@V((.092,.002,.033)) for m in hand]


def canopy(scene,a,marks):
    """Project the fully dressed performer into a cloth rest profile.
    Successive positions of the nurse's pinching fingers lift it by one
    corner. A wave runs diagonally to the free edge before settling.
    """
    nx,ny=72,133
    hold=scene.frame_current
    height=np.zeros((ny+1,nx+1))+.635
    grid_x=np.linspace(-.177,.777,nx+1)
    grid_y=np.linspace(.195,2.102,ny+1)
    X,Y=np.meshgrid(grid_x,grid_y)
    for f in (1,46,87,103,184):
        scene.frame_set(f)
        g=bpy.context.evaluated_depsgraph_get()
        for item in a["arm"].children:
            if item.type!="MESH" or item.hide_render:continue
            ob=item.evaluated_get(g)
            coords=np.empty(len(ob.data.vertices)*3,dtype="float32")
            ob.data.vertices.foreach_get("co",coords)
            mat=np.array(ob.matrix_world)
            p=coords.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
            x=np.clip(np.rint((p[:,0]+.177)/.954*nx).astype(int),0,nx)
            y=np.clip(np.rint((p[:,1]-.195)/1.907*ny).astype(int),0,ny)
            np.maximum.at(height,(y,x),p[:,2]+.018)
    height=np.maximum(height,.658+.061*np.exp(-((X-.3)/.21)**4-((Y-1.85)/.181)**4))
    for j in range(17):
        h=np.pad(height,1,mode="edge")
        height=np.maximum.reduce([height,h[1:-1,:-2]-.011,h[1:-1,2:]-.011,h[:-2,1:-1]-.012,h[2:,1:-1]-.012])
    for j in range(3):
        h=np.pad(height,1,mode="edge")
        height=.37*height+.1575*(h[1:-1,:-2]+h[1:-1,2:]+h[:-2,1:-1]+h[2:,1:-1])
    scene.frame_set(hold)
    u,v=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1))
    def at(f):
        hand=marks[f-1]
        tension=H.keyed([(1,.0),(169,.0),(173,.957),(178,1.),(196,1.),(201,.329),(205,.0)],f)
        open_=H.keyed([(1,0.),(172,.0),(178,.142),(184,.418),(191,.732),(198,.944),(204,1.)],f)
        run=4.*open_*(1.-open_)
        x=X-.037*run*np.sin(3.17*u+2*v)
        ridge=np.exp(-((x-.568)/.127)**2)
        y1=1.29+.708*open_-.107*run*(1.-u)
        y1+=.028*np.sin(7*u-1.157)+.014*np.cos(17*u+open_)
        y1+=tension*ridge*(hand.y-y1)
        y=.195+v*(y1-.195)
        ix=np.clip(np.rint((x+.177)/.954*nx).astype(int),0,nx)
        iy=np.clip(np.rint((y-.195)/1.907*ny).astype(int),0,ny)
        z=height[iy,ix]+.009
        z+=.009*np.cos(39*u+7*v+run)*np.cos(9*v-4*u)+.0041*np.sin(18*v+27*u+.9*np.sin(v*11))
        z+=.009*np.sin(u*57+v*14-.71*np.sin(v*11))*np.exp(-((v-.846)/.124)**2)
        z-=.179*np.abs(2*u-1)**13
        z+=run*.136*np.exp(-((v-.934)/.136)**2)*(.547+.781*u)
        z+=.022*np.exp(-((v-.952)/.024)**2)
        z+=tension*ridge*np.exp(-((v-1.)/.064)**2)*(hand.z-.017-z)
        return np.stack([x,y,z],axis=-1).reshape(-1,3)
    cloth=cotton("Top sheet",True)
    grey=cotton("Laundered")
    fold=W.cloth("8 Hem",(.112,.151,.136),thread=.0029)
    p=at(1)
    cover=profile("Shroud",cloth,lambda x,y:p[round(y*ny)*(nx+1)+round(x*nx)],nx,ny,None,.006)
    cover.data.materials.append(grey)
    cover.data.materials.append(fold)
    for poly in cover.data.polygons:
        j,i=divmod(poly.index,nx)
        if j==ny-7 or j==ny-10:poly.material_index=2
        elif j>ny-11 or i<2 or i>nx-3:poly.material_index=1
    cover.shape_key_add(name="Rest")
    breath=cover.shape_key_add(name="Lift")
    for pt in breath.data:
        x,y,z=pt.co
        pt.co.z+=.02*exp(-((x-.304)/.267)**2-((y-1.22)/.221)**2)
    key(breath,"value",[(1,.261),(15,.731),(31,.199),(47,.911),(69,.061),(85,1.),(93,.0)])
    frames=[168,171,173,176,179,182,185,188,191,194,197,200,203,207,210]
    for j,f in enumerate(frames[1:],1):
        shape=cover.shape_key_add(name="Lift %d"%f)
        shape.data.foreach_set("co",at(f).astype("float32").ravel())
        keys=[(frames[j-1],0.),(f,1.)]
        if j<len(frames)-1:keys.append((frames[j+1],.0))
        key(shape,"value",keys)


def postcast(tid,s,scene,actors,n):
    nurse=actors["extra0"]
    a=actors["patient"]
    collar_fit(nurse,.102)
    collar_fit(a)
    print_gown(a,"ice","dots")
    marks=support(nurse)
    canopy(scene,a,marks)

