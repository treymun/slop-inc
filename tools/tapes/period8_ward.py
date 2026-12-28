"""The fourteen beds. A demobilised iron hut in the line of the trees.
The daylight changes direction with the season. The louvre runs loose.
"""
from period8_tools import *
from period8_traverse import S,dust
from period8_billet import typeon
import random


def clear(s,seed,exposure=.179):
    s["set_opts"]=dict(seed=seed,dress=False,lantern_e=.0,lantern2_e=.0,
             ambient=.219,fill=.0)
    s.update(light_scale=.889,ambient_scale=exposure,collar_bone="Spine")
    s.pop("props",None)
    s.pop("fx",None)


def wipe():
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith(("str_","trestle","rap_","screen","dt_leg","blanket_on",
                               "dress_table","basin","bottle","bandages","roof")) or \
                     ob.name.split(".")[0] in ("floor","back","left","right"):
            ob.hide_render=True


def tint(name,a,b,bump=.019,rough=.716,metal=0.):
    return layered(name,a,b,11,bump,rough,metal)


def wood():
    return tint("Scrubbed elm",(.071,.043,.021),(.347,.241,.127),.017,.693)


def brown():
    return tint("Walnut",(.013,.009,.006),(.119,.071,.034),.023,.736)


def tin():
    return tint("Galvanized",(.036,.041,.039),(.217,.203,.17),.011,.417,.576)


def rivet():
    return tint("Sussex iron",(.011,.007,.004),(.081,.069,.061),.018,.541,.634)


def brass():
    return tint("Mess brass",(.09,.046,.019),(.497,.277,.071),.013,.31,.771)


def whitened():
    return tint("Limewash",(.097,.116,.131),(.361,.394,.327),.017,.839)


def duck():
    return tint("Sailcloth",(.214,.189,.149),(.539,.491,.316),.019,.891)


def glazed():
    return tint("Bone glaze",(.497,.449,.39),(.843,.813,.76),.007,.211)


def floor(seed,oak,dark,iron):
    # Individual boards, staggered joints and nail holes at the two
    # crossings. Strip of linoleum for the night watch to walk along.
    rng=random.Random(seed)
    box("Tar paper",(4.97,8.916,.041),(.0,.129,-.067),dark)
    middle=tint("Red boards",(.034,.017,.011),(.227,.119,.071))
    for i in range(22):
        x=(i-10.5)*.221
        joint=rng.uniform(-1.371,1.741)
        for p,q in ((-4.177,joint),(joint+.003,4.421)):
            ob=box("Tenon",(.2185,q-p,.051),(x,.5*(p+q),-.0267),
                rng.choice((oak,oak,oak,dark,middle)),edge=.0021)
            ob.location.z+=rng.uniform(-.0011,.0013)
            for j in (-1,1):
                L.cyl("Tack",.0041,.0037,(x+.064*j,p+.031,.0),iron,9)
    # Avoid regular shapes that look like a tessellated tile on film.
    for i in range(31):
        x=rng.uniform(-2.19,2.19)
        y=rng.uniform(-2.514,3.413)
        line=[(x+rng.uniform(-.004,.004),y+.034*j,.0004) for j in range(rng.randint(2,7))]
        rope("Score",line,dark,.00083)


def shell(n,seed,oak,dark,metal,iron):
    zinc=tint("Corrugated galvanised iron",(.071,.077,.081),(.241,.217,.19),.018,.634,.279)
    # Lap joints run across the hut. The ribbing is a true profile so
    # it takes a travelling shadow between the overhead trusses.
    def arch(t,dist):
        return (dist*sin(t),.576+dist*cos(t))
    for j in range(7):
        y0=-4.063+j*1.177
        grid=[]
        for i in range(75):
            x,z=arch((i-37)*1.472/37,2.444)
            v=V((x,.0,z-.576)).normalized()
            row=[]
            for m in range(89):
                u=m/88.
                d=.0137*cos(11*tau*u)
                row.append(V((x,y0+1.179*u,z))+d*v)
            grid.append(row)
        skin("Ridging",grid,zinc)
        if j%2==0:
            for y,r in ((y0,.019),(y0+.051,.037)):
                rope("Rafter",[(arch(t,2.389)[0],y,arch(t,2.389)[1]) for t in
                   ((i-36)*1.477/36 for i in range(73))],iron,r)
            for side in (-1.,1.):
                rod("Knee brace",(2.34*side,y0,1.019),(1.279*side,y0,2.544),.016,iron)
            rod("Tie beam",(-1.54,y0,2.411),(1.54,y0,2.411),.027,metal)
            rod("Dropper",(.0,y0,2.411),(.0,y0,3.016),.017,iron)
    for sign in (-1,1):
        x=2.346*sign
        box("Return",(.123,8.237,.941),(x,-.01,.461),dark,edge=.009)
        for h in (.147,.712,.833):
            box("Guard rail",(.124,8.241,.079),(x-.051*sign,-.011,h),oak,edge=.009)
        for j in range(8):
            y=-3.773+j*1.117
            box("Stile",(.087,.094,1.31),(x-.12*sign,y,.639),dark,edge=.007)
            box("Mending plate",(.016,.069,.173),(x-.17*sign,y,.807),metal)
        for h in (1.061,1.116,1.14):
            rod("Duct",(2.197*sign,-4.,h),(2.197*sign,3.987,h),.011,iron)
    for x in (-.079,.094):
        path=[]
        for j in range(91):
            p=j/90.
            path.append((x+.031*sin(j*.39),-4.066+p*8.213,
                2.587-.243*abs(sin(4*pi*p))-.063*sin(j*.307)))
        rope("Bell wire",path,iron,.0041)
    # Back wall gives a view into the next bay past the roof arch.
    box("Gable",(4.741,.173,3.471),(.0,-4.166,1.741),dark)


def window(n,seed,day,cloud,oak,dark,iron,metal):
    rng=random.Random(seed)
    paint=whitened()
    lime=tint("Putty",(.241,.193,.116),(.436,.381,.287),.018,.714)
    # Two hopper windows over the sleeper's end. A half-open door
    # reveals a colder passage and the shadow of a second ward.
    y=3.187
    for i in range(24):
        x=-2.3+.2*i
        ranges=[(.0,3.11)]
        if -.99<x<.81:
            ranges=[(.0,1.28),(2.28,3.11)]
        elif 1.<x<2.:
            ranges=[(2.111,3.11)]
        for lo,hi in ranges:
            h=hi-lo
            box("Tongue and groove",(.198,.039,h),(x,y+.016,.5*(lo+hi)),
                    paint if lo>=1.71 or h>1.71 else dark,edge=.003)
    for z in (.121,.883,1.217):
        box("Salvaged trim",(3.41,.091,.091),(-.711,y-.031,z),oak,edge=.006)
        for x in (-2.03,-1.013,.071,.719):
            L.cyl("Head",.009,.007,(x,y-.074,z),iron,12,(90.,.0,.0))
    for x in (-1.027,.831):
        box("Reveal",(.085,.116,1.121),(x,y,1.781),dark,edge=.003)
    for z in (1.271,2.287):
        box("Sill",(1.947,.223,.069),(-.1,y-.016,z),oak,edge=.009)
    for j in range(7):
        x=-1.+.3*j
        box("Mullion",(.031,.061,1.041),(x,y-.014,1.774),oak,edge=.003)
    for z in (1.317,1.769,2.241):
        box("Transom",(1.837,.069,.033),(-.103,y-.031,z),dark,edge=.003)
    pane=L.mat("Wired glass",(.289,.379,.457),rough=.311,alpha=.179)
    for i in range(6):
        for j in range(2):
            x=-.85+.3*i
            z=1.539+.471*j
            box("Wire panel",(.281,.004,.441),(x,y,z),pane,edge=.0)
            for side in (-.137,.137):
                box("Putty",(.009,.016,.441),(x+side,y-.013,z),lime)
            if i%2==0:
                for k in (-1,1):
                    rod("Wire",(x+.139*k,y-.009,z-.217),(x-.139*k,y-.009,z+.217),.0009,iron)
    for x in (.991,2.016):
        box("Portal",(.096,.163,2.147),(x,y-.034,1.041),dark,edge=.007)
    box("Overhead",(1.146,.139,.073),(1.507,y-.037,2.096),oak,edge=.006)
    shutter=pivot("Door",(2.007,y-.121,.0))
    for j in range(5):
        box("Door plank",(.194,.071,2.003),(-.103-.197*j,.0,1.011),paint,shutter,edge=.003)
    for z in (.211,1.637):
        box("Latch",(1.016,.034,.081),(-.501,-.04,z),iron,shutter)
    box("Latch handle",(.041,.106,.019),(-.894,-.061,1.057),iron,shutter)
    prop(L.ball("Knob",.039,(-.903,-.116,1.051),metal,3),shutter)
    for f in range(1,n+1,4):
        key(shutter,f,angles=(.0,.0,13.+1.4*sin(.069*f)+3.67*damp(f,seed%57+11,31.,29.)))
    # Swaying bare branches rake the windows. Their light is motivated
    # by a brighter strip of sky through the upper half of the room.
    sky=L.mat("Outside",(.347,.416,.453),rough=.94,emit=cloud,emit_strength=day*1.3)
    box("Sky",(11.,.21,6.6),(.0,6.44,1.343),sky)
    for j in range(3):
        tree=pivot("Bare branches",(-1.781+1.764*j,4.11+.619*j,.0))
        prop(rod("Trunk",(.0,.0,.0),(.29,.0,3.711),.109,dark,.033),tree)
        for i in range(14):
            z=rng.uniform(.417,3.93)
            r=.933 if i%2 else -.847
            p=V((.083*z,.0,z))
            for k in range(3):
                q=p+V((r*rng.uniform(.247,.541),rng.uniform(-.247,.173),rng.uniform(.067,.416)))
                prop(rod("Limb",p,q,.028-.008*k,dark,.02-.008*k),tree)
                side=V((.237*r,.0,rng.uniform(-.073,.247)))
                prop(rod("Twig",q,q+side,.007,dark,.001),tree)
                p=q
        for f in range(1,n+1,5):
            angle=2.97*sin(f*.073+2.19*j)+3.11*damp(f,31+7*j,47.,31.)
            key(tree,f,angles=(.0,angle,.0))
    panel((-.121,2.963,1.877),(.0,.0,.734),117.*day,1.347,cloud,True,.714)
    panel((1.49,2.891,1.643),(-.221,.19,.881),51.*day,.374,cloud,True,1.337)
    return shutter


def hall(s,n,seed,day=.61,cloud=(.721,.87,1.),mist=.027):
    wipe()
    oak,dark,iron,metal=wood(),brown(),rivet(),tin()
    floor(seed,oak,dark,iron)
    shell(n,seed,oak,dark,metal,iron)
    shutter=window(n,seed,day,cloud,oak,dark,iron,metal)
    S.mist((-2.357,2.357,-3.611,3.711,.031,2.913),mist,(.719,.669,.591))
    for at in (-7,26,61,121):
        dust(at,(.013+.71*sin(seed+at),1.771,.97+.661*cos(seed+at)),
            (.419,-.693,-.23),13,seed+73,.097,89,17)
    return shutter

def cot(x,y,z,number="",support="iron",turn=0.,hang=True):
    """The head is at negative local X. z marks the loaded surface.
    The braided web sags beneath the tick. Use a timber bed with the
    same dimensions on the other side of the passage.
    """
    iron=rivet()
    brass0=brass()
    web=duck()
    oak=wood()
    pipe=tint("Enamelled frame",(.049,.047,.031),(.261,.237,.174),.011,.417,.413)
    root=pivot("Cot",(x,y,z),turn)
    color=pipe if support=="iron" else oak
    hoop=iron if support=="iron" else oak
    for sign in (-1.,1.):
        p=.071+sign*.931
        for k in (-1.,1.):
            px=p
            py=.417*k
            top=.381 if sign==-1. else .163
            if support=="iron":
                prop(rod("Leg",(px,py,-z+.039),(px,py,top),.023,pipe),root)
                prop(L.cyl("Socket",.027,.067,(px,py,-.126),iron,21),root)
                prop(L.ball("Cap",.028,(px,py,top),brass0,2),root)
                prop(L.cyl("Swivel",.04,.023,(px,py,-z+.041),iron,24,(90.,.0,.0)),root)
                prop(L.cyl("Hub",.014,.034,(px,py,-z+.041),brass0,18,(90.,.0,.0)),root)
            else:
                box("Trestle",(.063,.059,z+top),(px,py,(top-z)*.5),oak,root,edge=.009)
                box("Collar",(.071,.069,.074),(px,py,-.097),iron,root,edge=.007)
                prop(rod("Bolt",(px,py-.041,-.096),(px,py+.041,-.096),.011,brass0),root)
        for zz in (-.129,top-.021):
            prop(rod("End rail",(p,-.417,zz),(p,.417,zz),.019,hoop),root)
        for yy in (-.219,.0,.219):
            prop(rod("Spindle",(p,yy,-.117),(p,yy,top-.029),.011,color),root)
        if support=="iron":
            prop(rod("Bed rail",(-.847,.417*sign,-.137),(.991,.417*sign,-.137),.022,iron),root)
        else:
            box("Bed rail",(1.857,.041,.057),(.071,.417*sign,-.097),oak,root,edge=.006)
        prop(rod("Tie",(-.847,.341*sign,-.116),(.99,.341*sign,-.116),.013,oak),root)
        for k in range(24):
            u=-.819+k*.076
            # The doubled turn of each cord is visible from floor height.
            prop(rope("Lashing",[(u-.021,.343*sign,-.093),(u,.421*sign,-.097),
                     (u,.451*sign,-.123),(u,.447*sign,-.163),(u,.42*sign,-.174),
                     (u+.017,.341*sign,-.141)],web,.004),root)
    for i in range(13):
        u=-.791+i*.142
        prop(rope("Web",[(u,-.347,-.114),(u,-.179,-.141),(u,.0,-.164),
               (u,.179,-.141),(u,.347,-.114)],web,.007),root)
    cover=tint("Flecked cotton",(.181,.146,.091),(.529,.481,.373),.021,.911)
    straw=box("Palliasse",(1.824,.751,.144),(.067,.0,-.048),cover,root,edge=.057)
    for j in (-1.,1.):
        for h in (-.021,-.076):
            prop(rope("Seam",[(u,.376*j,h+.004*cos(u*23)) for u in
                  (-.777+.045*i for i in range(39))],web,.003),root)
        for u in (-.691,-.384,.071,.487,.831):
            prop(L.ball("Tuft",.009,(u,.374*j,-.047),web,2,(1.,.417,1.)),root)
    if number:
        plaque=prop(pivot("Number",(.964,-.429,.031)),root)
        box("Tablet",(.151,.009,.099),(.0,.0,.0),brass0,plaque,edge=.004)
        box("Paint",(.143,.004,.091),(.0,-.004,.0),glazed(),plaque,edge=.003)
        typeon(plaque,number,(.0,-.007,.0),.063,iron,True)
        for dx in (-.047,.047):
            prop(rod("Prong",(dx,.0,-.01),(.039,.01,.019),.0023,iron),plaque)
            prop(L.cyl("Nail",.003,.004,(dx,-.006,.026),brass0,18,(90.,.0,.0)),plaque)
    if hang:
        wool=tint("Discarded throw",(.041,.037,.024),(.161,.114,.046))
        grid=[]
        for k in range(32):
            v=k/31
            row=[]
            for j in range(24):
                u=j/23
                row.append((1.009-.051*cos(pi*v)+.011*cos(9*pi*u+.711*v),
                  -.139+.491*u,.189-.531*abs(2*v-1.)-.019*sin(7*u)-.031*cos(37*u)))
            grid.append(row)
        hem=skin("Throw",grid,wool,root)
        hem.modifiers.new("Braid","SOLIDIFY").thickness=.004
        prop(rope("Edge binding",grid[0],web,.0031),root)
    return root


def cushion(root,n,depth=.094,strain=None):
    """The cheeks sit inside a depression in the cotton cover. As
    weight lifts, the pillow slowly recovers a little of its loft.
    """
    cover=tint("Linen",(.293,.254,.199),(.719,.711,.649),.016,.852)
    tape=tint("Herringbone",(.161,.134,.089),(.441,.391,.267),.019,.77)
    grid=[];dips=[]
    for i in range(39):
        v=i/19.-1.
        row=[]
        for j in range(35):
            u=j/17.-1.
            d=exp(-4.3*u*u-5.71*v*v)
            loft=depth*(1.-.41*abs(v)**4-.34*abs(u)**4)
            wrinkle=.0037*sin(27*v+4*u)*abs(u)**2+.0047*cos(23*u-5*v)*abs(v)**2
            row.append((-.569+.223*u+.006*cos(31*v),.311*v+.007*cos(13*u),
                max(.029,.017+loft+wrinkle-d*(depth-.017))))
            dips.append(d)
        grid.append(row)
    surface=skin("Pillow",grid,cover,root)
    if strain:
        surface.shape_key_add(name="Rest")
        rise=surface.shape_key_add(name="Yield")
        for j,d in enumerate(dips):
            rise.data[j].co.z+=depth*.577*d
        for f,w in strain:
            rise.value=w
            rise.keyframe_insert("value",frame=f)
    surface.modifiers.new("Down","SOLIDIFY").thickness=.054
    prop(rope("Side seam",grid[0],tape,.0026),root)
    for h in (3,5):
        prop(rope("Cord",[V(row[h])+V((.0,.0,.0017)) for row in grid],tape,.00167),root)
    return surface


def bedroll(root,n,left=.013,top=.326,colour=(.214,.187,.131),breath=None,contact=None,bulk=.0):
    """Wool follows the chest and the knees. Optional contact supplies
    x, y and z of a point on the upper surface in bed coordinates.
    """
    dark=tint("Khaki",tuple(x*.317 for x in colour),colour,.013,.931)
    edging=tint("Overlock",tuple(x*.467 for x in colour),tuple(x*1.733 for x in colour),.011,.917)
    grid=[];lifts=[];dips=[]
    for i in range(67):
        u=i/66.
        row=[]
        for j in range(61):
            v=j/30.-1.
            x=left+(.937-left)*u+.021*cos(9*v+4*u)+.017*sin(16*v-9*u)
            y=.411*(1.431*v-.431*v**3)+.021*abs(v)**4*sin(39*u+5*v)
            s=abs(y)
            chest=exp(-((x+.19)/.383)**2)
            hip=exp(-((x-.013)/.349)**2)
            knee=exp(-((x-.437)/.177)**2)
            toes=exp(-((x-.874)/.114)**2)
            hump=exp(-((s-.201)/.149)**2)
            # Two distinct legs, with a deeper fold between the boots.
            level=.163+.064*hump+.069*knee*hump+.097*toes*hump
            level=max(level,top*hip,(top+.08)*chest)
            level-=.076*abs(v)**2
            level+=.014*cos(17*v-8*x)+.0091*sin(31*x+8*v)+.0039*sin(39*v+17*x)
            level+=.023*exp(-((u-.027)/.026)**2)
            level+=bulk*exp(-((x-.171)/.193)**2-(s/.26)**4)
            drop=abs(v)**5
            z=level-(level+.271)*drop-.093*u**27
            if contact:
                px,py,pz=contact
                d=exp(-((x-px)/.123)**2-((y-py)/.083)**2)
                z=z*(1.-d)+pz*d
            else:
                d=0.
            row.append((x,y,z))
            lifts.append(chest*(1.-d)*(1.-drop))
            dips.append(d)
        grid.append(row)
    ob=skin("Khaki throw",grid,dark,root)
    ob.data.materials.append(edging)
    for p in ob.data.polygons:
        i,j=divmod(p.index,60)
        if i in (0,3,4,8) or j in (0,59):
            p.material_index=1
    ob.shape_key_add(name="Cradle")
    for name,points,rise,keys in (("Breath",lifts,.027,breath),("Pressure",dips,-.03,None)):
        shape=ob.shape_key_add(name=name,from_mix=False)
        for i,v in enumerate(points):
            shape.data[i].co.z+=rise*v
        if keys:
            shape.slider_min=-1.
            shape.slider_max=4.
            for f,w in keys:
                shape.value=w
                shape.keyframe_insert("value",frame=f)
    ob.modifiers.new("Tape","SOLIDIFY").thickness=.005
    return ob
def sister(a,n,tone=(.173,.234,.304)):
    """The night sister's drill dress, pinny and veil. The bib and
    its two straps have to follow the lean over the outer rail."""
    from period8_billet import shirt
    from period8_serge import sew
    from period8_bridgecoat import clear as trim
    a["tippet"]=True
    trim(a,.367)
    old=set(bpy.context.scene.objects)
    cloth,facing=shirt(a,tone,False)
    for ob in set(bpy.context.scene.objects)-old:
        if ob.name.partition(".")[0] in ("Button stand","Neckband","Fastener"):
            ob.hide_render=True
    linen=tint("Blue white cotton",(.377,.371,.309),(.819,.813,.713),.009,.826)
    shade=tint("Double hem",(.217,.223,.224),(.679,.667,.614),.012,.777)
    trim0=tint("Dark thread",(.014,.033,.041),(.093,.123,.166),.009,.764)
    w=[("Hips",.941),("Spine02",1.047),("Spine01",1.184),("Spine",1.307),("neck",1.398)]
    def panelled(name,rows,mat,closed=False,edge=.003):
        return sew(a,name,rows,mat,closed,w,edge)
    # Gather the pleats below the band. The full skirt is counterweighted
    # by the rise at the back as she leans over the side of the cot.
    def shape(t,z,edge=.0):
        h=max(.0,(1.007-z)/.783)
        r=.004*sin(t*7+3*z)+(.001+.019*h)*sin(t*17.+.3*sin(z*6.1)+.7*cos(3*t))
        r+=.0047*h*cos(t*21+.3*z)
        width=.217+.051*h+.053*h*h+edge+r
        depth=.163+.073*h+.027*h*h+edge+r
        return (-.004+width*sin(t),-.013+.037*h-depth*cos(t),z+(.004+.013*h)*cos(5*t))
    levels=[.179,.191,.199]+[.217+i*.786/21 for i in range(22)]
    panelled("Drill",[[shape(j*tau/88,z) for j in range(88)]
          for z in levels],cloth,True,.0041)
    panelled("Pinafore",[[shape((j-24.)*.037,z,.013) for j in range(49)]
          for z in levels[4:]],linen)
    panelled("Edge stitching",[[shape((j-24.)*.037,z,.017) for j in range(49)]
          for z in (.284,.29)],shade)
    for side in (-1.,1.):
        panelled("Braid",[[shape(side*(.867+k*.013),z,.016) for k in range(2)]
                 for z in levels[4:]],shade)
    panelled("Sash",[[(-.004+x*sin(t),-.017-y*cos(t),z+.004*sin(6*t)) for t in
                (j*tau/64. for j in range(64))]
          for z,x,y in ((.967,.231,.187),(.996,.234,.183),(1.019,.22,.172),
              (1.049,.201,.171),(1.061,.197,.171))],shade,True)
    # Fitted square bib over the button stand, then straps to shoulder.
    front=[(1.004,.199,.184,.653),(1.069,.207,.177,.663),
            (1.117,.217,.177,.671),(1.201,.226,.181,.697),
            (1.241,.227,.18,.704),(1.299,.223,.17,.731),(1.321,.221,.161,.743)]
    def bib(z,x,y,r,q):
        return (-.004+x*sin(r*q),-.017-y*cos(r*q)-.013*(1.-q*q)+
                .003*sin(11*q+3*z),z+.007*q*q)
    panelled("Bib",[[bib(*data,(i-15.)/15.) for i in range(31)] for data in front],linen)
    for side in (-1.,1.):
        rows=[]
        for data in front:
            rows.append([V(bib(*data,side*(.951+.173*j/8)))+V((.0,-.003,.0))
                    for j in range(9)])
        for j in range(1,22):
            t=j*pi/21
            rows.append([(.122*side+side*(.006+.044*k/8.)-.003,-.013-.137*cos(t),
                   1.32+.089*sin(t)-.013*sin(t)*k/8.) for k in range(9)])
        panelled("Strap",rows,linen)
    # Plum-coloured laundry mark hand-stitched near the pocket.
    for x in (-.139,-.108):
        panelled("Pen", [[(x+z0,-.159-.006*j,.973-.047*j)
                 for z0 in (.0,.003)] for j in (0.,1.)],trim0)
    # Standing collar. White edge, oxblood badge and central brass stud.
    panelled("Lawn collar",[[(-.004+rx*sin(t),-.011-ry*cos(t),z-.017*cos(t))
                   for t in (j*tau/64. for j in range(64))]
              for rx,ry,z in ((.127,.113,1.346),(.116,.123,1.37),(.097,.106,1.397),
                              (.088,.101,1.427),(.083,.089,1.447),(.077,.085,1.454),(.071,.078,1.458),(.044,.052,1.451))],linen,True)
    for sign in (-1.,1.):
        rows=[]
        for z,half,rx,ry in ((1.314,.21,.171,.182),(1.345,.63,.168,.162),
             (1.374,1.04,.134,.14),(1.391,1.43,.097,.117),(1.439,1.53,.093,.104)):
            rows.append([(-.004+sign*rx*sin(t),-.023-ry*cos(t),z+.014*sin(t))
                       for t in (.07+half*j/19 for j in range(20))])
        panelled("Badge collar",rows,linen)
    # Glass cabochon fastens the two collars. Distribute it over the same
    # bones as the placket so the lean never takes it through her blouse.
    panelled("Placket",[[(-.004+j*.008,y,z) for j in (-1.73,1.73)] for y,z in
                 ((-.19,1.304),(-.196,1.315),(-.176,1.346),(-.154,1.375),(-.131,1.392),(-.118,1.44))],shade)
    for rad,dy,surf in ((.016,.0,brass()),(.013,.003,trim0),(.006,.006,linen)):
        panelled("Badge",[[(-.004+r*sin(t),-.185+r*cos(t)*.62-dy-.001*offset,1.349+r*cos(t)*.86)
                        for t in (j*tau/36 for j in range(36))]
                     for offset,r in enumerate((rad,rad,.86*rad,.0001))],surf,True,.0017)
    veil(a,n,linen,shade)


def veil(a,n,linen,shade):
    centre=V(a["arm"].data.bones["Head"].head_local)*a["arm"].matrix_local.to_scale().x+V((.0,-.018,.081))
    head=bind(a,"Head","Coif",centre)
    # Band cut higher over the brows and lower at the nape.
    def fold(p,t,i):
        x,y,z=p
        if i>=6:
            return x*.033,y*.033,z
        return x+.002*cos(9*t),y+.0019*cos(4*t),z-.024*sin(t)*(1.-i/8.)+.005*cos(2*t)
    rings("Veil",[(.095,.111,.039),(.097,.119,.048),(.097,.117,.077),
             (.096,.118,.113),(.081,.106,.134),(.055,.077,.149),(.001,.001,.155)],
             linen,head,64,fold)
    rings("Turned lawn",[(.096,.114,.039),(.099,.119,.042),(.102,.123,.063),
          (.099,.121,.066)],shade,head,64,fold)
    def tail():
        rows=[]
        for j in range(25):
            v=j/24.
            row=[]
            for k in range(73):
                t=(k-36.)/36.
                angle=t*(1.831+.123*sin(pi*v))
                d=.012*sin(17.*t+2.*v)+.009*cos(11.*t-1.7*v)
                width=.093+.043*v+d*v
                depth=.109+.051*v+.061*v**2+d*v
                s=.057+.033*abs(t)**2
                row.append((width*sin(angle),depth*cos(angle)+.081*v*v,
                   s-v*(.327+.057*cos(4.*t)+.014*cos(21.*t)+.039*t)))
            rows.append(row)
        return rows
    rows=tail()
    gauze=skin("Starched veil",rows,linen,head)
    gauze.data.materials.append(shade)
    for poly in gauze.data.polygons:
        j,k=divmod(poly.index,72)
        poly.material_index=int(j==23 or k==0 or k==71)
    gauze.shape_key_add(name="On duty")
    waves=gauze.shape_key_add(name="Wake")
    waves.slider_min=-1.
    for i,v in enumerate(waves.data):
        j,k=divmod(i,73)
        v.co+=V((.011*sin(11*k/73),.021,.013))*(j/24.)**2
    for f in range(1,n+1,3):
        waves.value=.57*sin(.084*f)+.39*cos(.141*f)
        waves.keyframe_insert("value",frame=f)
    # Keep the edge down when she turns. In the middle of the veil the
    # loose pleats slip further behind her shoulders, clearing the cap.
    rest=a["arm"].data.bones["Head"].matrix_local.inverted()
    for j in range(3):
        sag=gauze.shape_key_add(name="Gravity")
        sag.slider_min=-1.
        for i,p in enumerate(sag.data):
            v=(i//73)/24.
            p.co[j]+=.288*v**1.73
        for f in range(1,n+1,2):
            rot=(a["mats"]["Head"][f-1]@rest).to_quaternion()
            axis=rot.inverted()@V((.0,.0,-1.))
            fall=max(.0,min(1.,.62-1.03*axis.y-.17*abs(axis.x)))
            sag.value=axis[j]*(.20+.47*fall+.039*sin(f*.143))
            sag.keyframe_insert("value",frame=f)
    gauze.modifiers.new("Turn","SOLIDIFY").thickness=.0029
def throat(a):
    # Gown heads mount 33mm behind the soldier's. Catch the lower join
    # under the white lawn and keep an uninterrupted line to the jaw.
    ob=next((o for o in a["arm"].children if o.name.startswith("Portrait")),None)
    if not ob:
        return
    mesh=ob.data
    channels=[mesh.vertices]
    if mesh.shape_keys:
        channels.extend(k.data for k in mesh.shape_keys.key_blocks)
    for i,v in enumerate(mesh.vertices):
        x,y,z=v.co*a["scale"]
        if z>=1.469:
            continue
        t=min(1.,(1.469-z)/.019)
        d=V((x+.004,y+.019,.0))
        dest=V((-.004,.006,z))+d*(.045/max(.001,d.length))
        delta=(dest-v.co*a["scale"])*(t*(3.-2.*t)*t/a["scale"])
        for arr in channels:
            arr[i].co+=delta
    mesh.update()

