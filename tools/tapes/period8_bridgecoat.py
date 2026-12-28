"""Bridge coat cut all the way from the shoulder. The post-war service
uniform is built on the field rig. No tunic, webbing or rifle remains."""
import bmesh
from period8_tools import *
from period8_serge import sew


def clear(a,h):
    arm=a["arm"]
    for m in a['meshes']:
        if m.type!="MESH":
            continue
        bm=bmesh.new()
        bm.from_mesh(m.data)
        basis=Matrix.Scale(arm.matrix_local.to_scale().x,4)@arm.matrix_world.inverted()@m.matrix_world
        # Remove the old belt pouches as well as the military coat.
        remove=[]
        for v in bm.verts:
            x,y,z=basis@v.co
            if z>h or z>.719 and y<-.151 or z>.541 and abs(x)>.204:
                remove.append(v)
        bmesh.ops.delete(bm,geom=remove,context="VERTS")
        bm.to_mesh(m.data)
        bm.free()
        m.data.update()


def sleeve(a,side,serge,tape,gilt,width=1.,trim=True):
    arm=a["arm"]
    cap,elbow,wrist=[arm.data.bones[side+bone].head_local*arm.matrix_local.to_scale().x
                     for bone in ("Arm","ForeArm","Hand")]
    top=(elbow-cap)
    cuff=(wrist-elbow)
    outer=1 if side=="Left" else -1
    prof=[(-.258,.001),(-.246,.023),(-.24,.039),(-.19,.063),(-.153,.074),(-.13,.081),(-.071,.089),(-.014,.094),
         (.089,.092),(.14,.094),(.224,.091),(.381,.084),(.471,.079),(.657,.081),(.794,.069),
         (.83,.071),(.875,.07),(.92,.072),(.988,.071),(1.052,.067),(1.098,.069),(1.122,.071),
         (1.189,.068),(1.314,.063),(1.522,.059),(1.651,.057),(1.873,.055),(1.954,.052),(1.98,.037)]
    def pt(i,j):
        u,r=prof[i]
        q=cap+u*top if u<=1. else elbow+(u-1.)*cuff
        blend=max(0.,min(1.,(u-.73)/.602))
        axis=top.lerp(cuff,blend).normalized()
        dir=V((.0,1.,.0))
        x=dir.cross(axis).normalized()
        y=axis.cross(x).normalized()
        t=tau*j/32.
        crease=exp(-17.3*(u-.91)**2)
        w=r*width+.003*sin(7*t+5*u)+.002*sin(13*t)*sin(19*u)+.0033*crease*sin(4*t+23*u)
        return q+(x*cos(t)+y*sin(t))*w
    rows=[[pt(i,j) for j in range(32)] for i in range(len(prof))]
    sleeve=skin("Soft serge",rows,serge,loop=True)
    sleeve.parent=a["root"]
    names=["Spine",side+"Shoulder",side+"Arm",side+"ForeArm"]
    groups=[sleeve.vertex_groups.new(name=k) for k in names]
    for i,(u,r) in enumerate(prof):
        s=max(0.,min(.948,(.184-u)*2.818))
        f=max(0.,min(1.,(u-.783)/.441))
        for g,t in zip(groups,(s*.471,s*.529,1.-s-f,f)):
            if t>.0001:
                g.add(list(range(i*32,(i+1)*32)),t,"REPLACE")
    m=sleeve.modifiers.new("Arm","ARMATURE")
    m.object=arm
    m.use_deform_preserve_volume=True
    smooth=sleeve.modifiers.new("Nap","SUBSURF")
    smooth.render_levels=1
    root=bind(a,side+"ForeArm","Sleeve stand",wrist)
    anchor=prop(pivot("Cuff around wrist",(0,0,0)),root)
    anchor.rotation_mode="QUATERNION"
    anchor.rotation_quaternion=cuff.to_track_quat("Z","Y")
    rings("Turnback",[(.051,.052,-.104),(.061,.063,-.102),(.061,.06,-.093),
            (.058,.058,-.052),(.057,.057,-.033),(.057,.056,-.025),(.056,.056,.0),
            (.054,.054,.003),(.027,.029,.001),(.022,.028,-.013)],serge,anchor,44)
    if trim:
        for z in (-.081,-.066):
            rings("Cuff braid",[(.059,.061,z),(.062,.062,z+.003),(.061,.062,z+.009)],tape,anchor,38)
    for z in (-.026,-.049):
        prop(L.cyl("Button",.008,.006,(outer*.057,0.,z),gilt,12,(0.,90.,0.)),anchor)


def cap(a,serge,gilt):
    arm=a["arm"]
    h=arm.data.bones["Head"].head_local*arm.matrix_local.to_scale().x
    root=bind(a,"Head","Oilcloth cap",h+V((.0,-.037,.144)))
    hat=prop(pivot("Soft peaked cap",(.0,-.007,.001)),root)
    hat.scale=(1.132,1.069,1.021)
    hat.rotation_euler=(radians(-4.),radians(2.),radians(-1.))
    braid=layered("Cap braid",(.118,.077,.036),(.519,.366,.164),8,.022,.517,.627)
    hide=layered("Tarred peak",(.006,.007,.009),(.042,.048,.05),5,.004,.334,.109)
    rings("Peak lining",[(.072,.091,-.009),(.091,.102,-.011),(.097,.116,-.009),
              (.098,.114,.006),(.096,.114,.029),(.101,.121,.037)],hide,hat)
    rings("Storm crown",[(.101,.119,.028),(.114,.132,.039),(.131,.147,.051),(.134,.143,.063),
          (.132,.141,.072),(.128,.136,.076),(.113,.128,.081),(.054,.07,.086),(.02,.028,.089),
          (.001,.001,.086)],serge,hat,72,lambda p,t,j:
           (p[0]+.005*sin(j*pi/10),p[1]-.023*sin(j*pi/9),p[2]-.011*sin(t)*sin(j*pi/9)+.003*cos(4*t)*sin(j*pi/9)))
    prop(rope("Piping",[(.131*cos(t)+.004,.146*sin(t)-.021,.071-.01*sin(t)+.0027*cos(t*4))
               for t in (i*tau/72 for i in range(73))],hide,.0027),hat)
    edge=[]
    for i in range(31):
        u=pi*i/30
        edge.append([(.093*cos(u),-.011-.083*sin(u),-.003),(.104*cos(u),-.017-.141*sin(u),-.011),
                    (.101*cos(u),-.032-.147*sin(u),-.019)])
    peak=skin("Glazed peak",edge,hide,hat)
    peak.modifiers.new("Edge","SOLIDIFY").thickness=.004
    prop(rope("Reflecting rim",[row[-1] for row in edge],hide,.0029),hat)
    for j in (0,1):
        prop(rope("Braid",[(.098*cos(t),-.116*sin(t),.013+.004*cos(3*t)+.004*j)
                  for t in (i*pi/32 for i in range(33))],braid,.003),hat)
    for d in (-1,1):
        prop(L.cyl("Side button",.011,.008,(.099*d,-.011,.013),gilt,16,(0,90,0)),hat)
    prop(L.cyl("Enamel badge",.021,.013,(.0,-.167,.053),hide,24,(90,0,0)),hat)
    prop(rod("Badge pin",(.0,-.172,.037),(.0,-.172,.064),.0023,gilt),hat)
    prop(rod("Crosspiece",(-.008,-.172,.056),(.008,-.172,.056),.0018,gilt),hat)
    prop(rope("Anchor",[(.014*cos(t),-.172,.051-.013*sin(t)) for t in (i*pi/20 for i in range(21))],gilt,.0023),hat)
    hair=layered("Grey temples",(.024,.017,.013),(.117,.102,.091),12,.018,.711,0,.068)
    rings("Combed back",[(.051,.059,-.112),(.068,.08,-.094),(.078,.093,-.077),
          (.086,.098,-.013),(.083,.093,.026),(.067,.081,.041)],hair,root,56,
          lambda p,t,i:(p[0],p[1]+.009,p[2]+max(0.,-sin(t))**1.681*max(0.,.153-.034*i)))
    for d in (-1,1):
        for k in range(8):
            prop(rope("Side hair",[(d*(.079+.003*cos(t*pi)-.007*t),
                    -.031+.0021*k+.037*t,-.043*t-.012+.007*t*t) for t in (j/8 for j in range(9))],
                    hair,.0025),root)


def pea(a,base=(.041,.058,.076),double=True,hat=True):
    clear(a,.897)
    wool=layered("Oiled wool",tuple(q*.339 for q in base),base,8,.013,.764,0,.241)
    face=layered("Facings",tuple(q*.631 for q in base),tuple(q*1.391 for q in base),5,.009,.722,0,.214)
    gold=layered("Worn brass",(.107,.066,.033),(.517,.318,.129),14,.014,.416,.813)
    tape=layered("Beeswax braid",(.086,.051,.022),(.361,.238,.084),5,.017,.691,.216)
    knit=layered("Jersey",(.133,.122,.097),(.411,.368,.281),9,.041,.846,0,.219)
    profile=[(.617,.263,.196),(.622,.269,.199),(.639,.264,.198),(.701,.243,.183),
            (.781,.229,.173),(.857,.216,.164),(.95,.191,.156),(1.047,.177,.151),
            (1.127,.182,.154),(1.221,.194,.162),(1.293,.207,.153),(1.321,.201,.139),
            (1.363,.174,.128),(1.383,.146,.108),(1.402,.087,.086),(1.409,.06,.058)]
    weights=[("Hips",.954),("Spine02",1.065),("Spine01",1.183),("Spine",1.298),("neck",1.37)]
    def pt(h,t,d=0.):
        for (z,w,f),(z1,w1,f1) in zip(profile,profile[1:]):
            if h<=z1:
                u=max(0.,(h-z)/(z1-z))
                w+=(w1-w)*u
                f+=(f1-f)*u
                break
        f+=.006*sin(19*t+.117)*max(.21,1.524-h)+.004*sin(6*t+h*7.4)
        w+=.003*cos(t*9-14*h)+.003*cos(14*t+.186)
        y=.009*(h-1.)-.017
        return V((-.004+(w+d)*sin(t),y-(f+d)*cos(t),h))
    def part(label,rows,mat,closed=False):
        return sew(a,label,rows,mat,closed,weights,.0034)
    part("Seagoing coat",[[pt(h,i*tau/72) for i in range(72)] for h,r,d in profile],wool,True)
    part("Jersey top",[[(-.004+sin(t)*r,-.028-cos(t)*r,z-.009*cos(t)+.0017*sin(t*72))
             for t in (i*tau/96 for i in range(96))] for r,z in
                ((.136,1.343),(.123,1.399),(.114,1.429),(.111,1.443),(.112,1.451),(.105,1.458),(.086,1.463),(.064,1.461),(.045,1.441))],knit,True)
    for d in (-1.,1.):
        # Cut both edges of the turned lapel independently. The small
        # gap beside the notch and the double line of stitching catch light.
        border=[(1.091,.012,.079),(1.171,.094,.253),(1.279,.276,.746),
            (1.306,.318,.811),(1.328,.367,.564),(1.367,.393,.714),(1.404,.541,.943)]
        rows=[]
        for h,p,q in border:
            rows.append([pt(h,d*(p+(q-p)*i/14),.011+.007*sin(i*pi/14)) for i in range(15)])
        part("Lapels",rows,face)
        for i in range(5 if double else 4):
            t=d*(.371+.034*i) if double else .03
            if not double and d<0:
                break
            h=1.234-.093*i
            p=pt(h,t,.017)
            mat=Matrix.Rotation(t,3,"Z")
            part("Uniform studs",[[p+mat@V((r*cos(u),y,r*sin(u))) for u in (i*tau/20 for i in range(20))]
                 for r,y in ((.009,.007),(.013,.0),(.012,-.005),(.01,-.007),(.004,-.008),(.001,-.007))],gold,True)
        part("Pocket",[[pt(.913-.09*i/16+z,(.531+.613*i/16)*d,.011) for i in range(17)]
                for z in (-.013,.0,.009)],face)
        part("Seam",[[pt(h,pi+.018*d*i,.007) for i in range(2)] for h,r,v in profile],face)
        sleeve(a,"Left" if d>0 else "Right",wool,tape,gold,1.,trim=double)
        # Round over the set-in sleeve. Interpolate between the existing
        # shoulder and the padded arm on the turn and the upward pull.
        top=bind(a,("Left" if d>0 else "Right")+"Shoulder","Set in",(.159*d,.012,1.336))
        prop(L.ball("Padding",.088,(0,0,0),wool,3,(1.12,1.108,.808)),top)
        strap=prop(pivot("Shoulder board",(.001,0,.071)),top)
        strap.rotation_euler.y=d*.131
        box("Braid",(.124,.044,.008),(.0,.0,.0),face,strap,edge=.003)
        prop(L.cyl("Button",.008,.007,(-.041*d,.0,.006),gold,16),strap)
    back=[]
    for i in range(8):
        z=1.321+.12*i/7
        back.append([(-.004+(.128+.023*(1-i/7))*sin(t),
                      -.013-(.116+.014*(1-i/7))*cos(t),z-.021*cos(t)+.004*sin(8*t))
                    for t in (.711+j*(tau-1.422)/46 for j in range(47))])
    part("Collar",back,face)
    if hat:
        cap(a,wool,gold)
    return wool,face,gold

