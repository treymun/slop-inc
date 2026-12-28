"""Period crowds. Farther than the cast aisle, real clothed figures
turn, applaud and keep step. All silhouettes are modelled in three axes.
Small faces use the same CC0 MakeHuman data as the principals."""
import math
import random
import numpy as np
from period8_tools import *

Z=V((0.,0.,1.))
X=V((1.,0.,0.))
Y=V((0.,1.,0.))
O=V((0.,0.,0.))


def rot(yaw):
    return Matrix.Rotation(yaw,3,"Z")


def scale(c,f):
    return tuple(x*f for x in c)


class Cloth:
    """A complete outfit shares vertex order through the steps. Write all
    the parts into one mesh before building the intermediate postures."""
    def __init__(self,first=True):
        self.v=[]
        self.f=[]
        self.m=[]
        self.first=first

    def strip(self,k,rows,loop=True):
        b=len(self.v)
        w=len(rows[0])
        for row in rows:
            self.v.extend(row)
        if not self.first:
            return
        for j in range(1,len(rows)):
            for i in range(w if loop else w-1):
                t=b+(j-1)*w
                u=t+i
                v=t+(i+1)%w
                self.f.append((u,v,v+w,u+w))
                self.m.append(k)

    def tube(self,k,root,profile,steps=10,basis=None):
        g=[]
        for a in profile:
            r,d,h,*off=a
            dx=off[0] if len(off)>0 else 0.
            dy=off[1] if len(off)>1 else 0.
            row=[]
            for j in range(steps):
                t=j*tau/steps
                q=V((dx+r*sin(t),dy-d*cos(t),h))
                row.append(root+(basis@q if basis else q))
            g.append(row)
        self.strip(k,g)

    def limb(self,k,a,b,prof,steps=8):
        norm=b-a
        self.tube(k,a,[(r,r,t*norm.length) for t,r in prof],steps,norm.to_track_quat("Z","X").to_matrix())

    def round(self,k,p,w,d,h,N=7):
        self.tube(k,p,[(w*sc,d*sc,h*z) for sc,z in ((.1,-1),(.83,-.57),(1.,.17),(.73,.69),(.04,1))],N)

    def make(self,name,materials):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in materials:
            me.materials.append(m)
        me.update()
        me.polygons.foreach_set("material_index",self.m)
        me.polygons.foreach_set("use_smooth",[True]*len(self.f))
        return me


def faces(age,woman,style,tone,skin,hat,band,black):
    import cast_geo8 as G
    ethnic,maturity,outline,amount,jaw,*wear=G.CAST[age%len(G.CAST)]
    group="macrodetails/"+ethnic+("-female-" if woman else "-male-")
    raw=G.V+G.target(group+"young")*(1-maturity)+G.target(group+"old")*maturity
    raw+=G.target("head/head-"+outline)*amount
    raw+=G.target("chin/chin-width-"+("incr" if jaw>0 else "decr"))*abs(jaw)
    v=G.xyz(raw)
    v-=G.point(v,"head")
    body=np.zeros(len(v),bool)
    body[G.GROUP["body"]]=True
    ids,fs,_=G.subset((v[:,2]>-.065)&(np.linalg.norm(v[:,:2],axis=1)<.208)&body)
    pts=v[ids]
    head=Cloth()
    head.v=list(pts)
    head.f.extend(fs)
    head.m=[0]*len(fs)
    dark=3
    for eye in ("eye.L","eye.R"):
        p=V(G.point(v,eye))-.003*Y
        head.round(4,p,.0148,.014,.0148)
        head.round(dark,p-.0132*Y,.006,.004,.006)
        head.round(dark,p-.012*Y+.019*Z,.022,.004,.0031)
    # A soft hair edge and ear shadow are especially visible against
    # the bright white parade cloth.
    for side in (-1,1):
        head.round(dark,V((side*.066,.024,.057)),.019,.059,.044)
        if woman:
            head.round(dark,V((side*.066,.005,.055)),.018,.064,.053)
    head.round(dark,V((0,.057,.069)),.077,.044,.077)
    if woman:
        head.round(dark,V((0,.106,.016)),.069,.036,.038)
    root=O+Z*(.119+.009*sin(age))-.009*Y
    w=.195 if style=="broad" else (.121 if style=="cap" else .145)
    d=.022 if style=="cap" else .009
    if style=="steel":
        head.tube(1,root,[(.136,.153,-.016),(.162,.174,-.015),(.159,.169,-.006),
            (.104,.113,.026),(.093,.102,.068),(.063,.076,.097),(.011,.014,.113)],18)
        head.round(2,root+.112*Z,.011,.011,.007)
    elif style=="owner":
        head.tube(1,root,[(.108,.124,-.017),(.14,.154,-.034),(.136,.15,-.026),
            (.111,.126,.023),(.099,.116,.064),(.073,.091,.084),(.04,.051,.094),(.0,.0,.097)],15)
        head.tube(2,root,[(.113,.128,.021),(.107,.123,.034)],15)
    else:
        head.tube(1,root,[(.069,.077,-.006),(w,w+.019,-.005,0,-d),
            (w,w+.017,.001,0,-d),(.105,.116,.005),(.101,.112,.057,0,-d*.81),
            (.085,.098,.092 if style!="cap" else .077),(.012,.016,.096)],15)
        head.tube(2,root,[(.108,.121,.002),(.108,.121,.023,0,-d*.12)],15)
    if woman:
        head.round(2,root+.109*X+.017*Z,.016,.031,.024)
    return head.make("Balcony head",[skin,hat,band,black,L.mat("Catch",(.386,.318,.233),rough=.811)])


def trace(phase,marching,woman,soldier,gesture,twist,span,body=None):
    # Output the centre at the back of the jaw independently of the
    # cloth. Faces have a longer, unsynchronised look across the street.
    turn=.071*sin(phase)+twist
    h=.917 + (.024*sin(2*phase) if marching else .006*sin(phase))
    hips=V((.032*sin(phase-.36),.014*cos(phase),h))
    drape=rot(turn)
    shoulder=hips+V((.016*sin(phase+.37),-.018,.462+.014*sin(phase+.63)))
    jaw=shoulder+V((.012*sin(phase),-.029,.131))
    if body is None:
        return jaw
    B=body
    soles=[]
    knees=[]
    for side in (-1,1):
        u=(phase/tau+(.5 if side<0 else 0.))%1
        if marching:
            flip=max(0.,2.*u-1.)
            run=(u-.25) if u<.5 else (.25-.5*flip*flip*(3.-2.*flip))
            dy=run*span
            dz=.113*sin(flip*pi)
            tilt=-.331*sin(flip*pi*2.127)
        else:
            dy=twist*side*1.57
            dz=0.
            tilt=0.
        foot=V(((.092 if marching else .121)*side,dy,.058+dz))
        B.tube(4,foot,[(.049,.113,-.058,0,-.041),(.058,.136,-.052,0,-.059),
            (.056,.128,-.001,0,-.054),(.046,.072,.05,0,-.013),(.051,.055,.083)],10,
            Matrix.Rotation(tilt,3,"X"))
        start=hips+V((.092*side,0,-.054))
        v=foot-start
        # Enforce a constant thigh and shin, with the knee pointing
        # forward. Each foot stays planted for half a stride.
        forward=V((side*.07,-1.,0.))
        bend=(forward-v.normalized()*v.normalized().dot(forward)).normalized()
        knee=(foot+start)*.5+bend*math.sqrt(max(.0009,.44**2-v.length_squared*.25))
        B.limb(1,start,knee,[(-.09,.083),(.27,.089),(.685,.081),(1.05,.07)])
        B.limb(1 if not soldier else 3,knee,foot,[(-.147,.064),(.176,.079),(.812,.049),(1.,.047)])
        B.limb(4,foot,knee,[(-.026,.054),(.17,.064),(.251,.051),(.282,.059),(.34,.057)])
        soles.append(foot)
        knees.append(knee)
    if woman:
        pleats=[]
        for q in (0.,.03,.1,.24,.49,.691,.82,.93,.984,1.):
            ring=[]
            for j in range(20):
                t=tau*j/20.
                a=cos(t)
                stride=max(a*f.y*-1 for f in soles)
                depth=.149+.063*q+.823*max(0.,stride)*q+.041*sin(q*pi)
                w=(.184+.048*q+.027*sin(q*pi))*(1+.045*sin(9*t+q))
                p=V((sin(t)*w,-a*depth,.03-.761*q+.019*q*cos(t*4+phase)))
                ring.append(hips+drape@p)
            pleats.append(ring)
        B.strip(0,list(reversed(pleats)))
        B.strip(3,list(reversed(pleats[-3:-1])))
    g=.069 if soldier else .0
    B.tube(0,hips,[(.178,.149,-.246+g),(.199,.156,-.232+g),(.209,.158,-.121),
        (.18,.141,.003),(.158,.131,.084),(.17,.137,.183),
        (.192,.157,.296),(.195,.139,.39),(.186,.126,.445),(.133,.091,.491),(.059,.061,.511)],12,drape)
    B.tube(3,hips,[(.161,.137,.073),(.164,.139,.079),(.169,.139,.103),(.163,.133,.111)],12,drape)
    B.tube(3 if soldier else 2,shoulder,[(.083,.074,-.01),(.071,.079,.053),(.059,.063,.086)],10)
    B.tube(5,shoulder,[(.047,.046,.034,0,-.014),(.058,.038,.135,0,-.014)],8)
    # The V of the lapels, a diagonal sash, buttons and badge stand
    # clear at newspaper size. Contrasts vary with each uniform.
    for d in (-1,1):
        rows=[]
        for z,w,y in ((.226,.008,-.151),(.351,.079,-.159),(.426,.117,-.131),(.478,.087,-.109)):
            rows.append([hips+drape@V((d*r,y,z)) for r in (w*.48,w)])
        B.strip(3 if d>0 or soldier else 2,rows,False)
        if soldier:
            B.round(3,hips+drape@V((.087*d,-.142,.287)),.055,.031,.067)
            B.round(6,hips+drape@V((.087*d,-.169,.307)),.007,.006,.007,5)
            B.round(3,hips+drape@V((.114*d,-.129,.071)),.052,.049,.057)
    if woman and marching or soldier:
        u=.023 if soldier else .044
        B.limb(3 if soldier else 6,hips+drape@V((.16,-.119,-.058)),hips+drape@V((-.163,-.141,.438)),
               [(0.,u*.44),(.05,u),(.43,u*.936),(.977,u),(1.,u*.619)],7)
    for k in range(6):
        z=.319-k*.081
        B.round(6 if soldier else 2,hips+V((.019,-.16,z)),.009,.008,.008,5)
    for side in (-1,1):
        base=shoulder+drape@V((.186*side,0,-.049))
        if marching:
            arm=side*.262*sin(phase-.391)
            goal=V((side*.07,arm,-.531+.034*cos(2*phase)))
            if soldier and side==1:
                goal=V((.057,-.24-.014*cos(phase),-.193))
        elif gesture==1:
            goal=V((side*.13,-.394,.228+.053*sin(phase)))
            if side<0:
                goal=V((-.044,-.212,-.462))
        elif gesture==2:
            goal=V((side*(.141*sin(phase)-.021),-.373,-.11-.014*sin(phase)))
        elif gesture==3:
            goal=V((-.244*side,-.195,-.27+.014*cos(phase)+.041*side))
        else:
            goal=V((side*.077,-.092-.091*sin(phase-.47*side),-.537))
        fore=base+goal
        axis=V((side*.491,.741,-.882))
        plane=(axis-goal.normalized()*goal.normalized().dot(axis)).normalized()
        elbow=base+goal*.5+plane*math.sqrt(max(.001,.299**2-goal.length_squared*.25))
        B.limb(0,base,elbow,[(-.172,.041),(-.1,.079),(-.016,.082),(.432,.066),(1.166,.061)])
        B.limb(0,elbow,fore,[(-.14,.057),(.2,.062),(.892,.048),(1.,.052)])
        B.limb(3,elbow,fore,[(.811,.054),(.953,.055)])
        hand=fore+(fore-elbow).normalized()*.067
        B.limb(5,fore,hand,[(-.226,.029),(.234,.038),(.931,.039),(1.71,.028),(1.79,.013)])
        thumb=hand+.016*V((-side,-1,1))
        B.round(5,thumb-.014*Y,.031,.024,.013)
        for i in range(4):
            digit=hand+(.022-i*.013)*X+.048*(hand-fore).normalized()
            B.round(5,digit,.012,.023,.022-i*.001)
        if soldier and side>0:
            B.limb(4,hand-.39*Z,hand+1.003*Z,[(0.,.038),(.12,.04),(.24,.025),(.71,.022),(.714,.011),(1.,.009)])
        elif gesture==1 and side>0 and not marching:
            sheet=[]
            for j in range(7):
                z=.032-.043*j
                sheet.append([hand+V((k*.038+.037*j+.011*sin(phase*2-j+k),.013*cos(k+j+phase),z+.039*sin(j*.67+phase)))
                              for k in range(6)])
            B.strip(2,sheet,False)
    return jaw


class Assembly:
    def __init__(self,n,seed):
        self.n=n
        self.rng=random.Random(seed)
        self.heads={}
        self.scene=bpy.context.scene
        self.cloth=[]
        for i,v in enumerate((.021,.044,.061,.083,.118,.168,.224,.315,.416,.521,.671,.778)):
            self.cloth.append(L.mat("Twills "+str(i),(v,.879*v,.747*v),rough=.868))
        self.face=[L.mat("From the back "+str(i),tone,rough=.689)
            for i,tone in enumerate(((.492,.249,.153),(.386,.186,.091),(.19,.083,.042),
                                   (.317,.129,.081),(.138,.061,.039),(.59,.364,.214)))]
        self.brass=L.mat("Button sticks",(.516,.308,.093),rough=.36,metal=.411)
        self.sash=L.mat("Gold suffrage stripe",(.406,.206,.031),rough=.536)
        self.dark=L.mat("Polish",(.019,.014,.011),rough=.514)

    def head(self,j,woman,style,hat,skin):
        key=j,woman,style,skin.name,hat.name
        if key not in self.heads:
            self.heads[key]=faces(j,woman,style,0.,skin,hat,self.cloth[2],self.dark)
        return self.heads[key]

    def place(self,x,y,yaw,woman=False,soldier=False,stride=0.,tall=1.,pavement=.143,phase=None,gesture=None):
        """Set each walker on its own path. 'stride' is metres/frame."""
        rng=self.rng
        march=bool(stride)
        if gesture is None:
            gesture=rng.choice((0,0,1,1,2,2,3))
        if phase is None:
            phase=rng.uniform(0,tau)
        twist=rng.uniform(-.057,.063)
        style="steel" if soldier else rng.choice(("broad","owner","boater")) if woman else rng.choice(("cap","boater","homburg"))
        index=rng.choice((2,3,4,5,6,7) if not march else (4,5,6) if soldier else (8,9,10,11))
        period=rng.uniform(29.,32.) if march else rng.uniform(68.,119.) if gesture!=2 else rng.uniform(13.,21.)
        w=rng.uniform(.923,1.117)
        age=rng.randint(0,17)
        skin=self.face[rng.choice((0,0,1,2,3,4,5,5))]
        if soldier:
            skin=self.face[(int(x*31)+age*2+int(y*16))%6]
            age=(age+int(x*23))%17
        tone=self.cloth[index]
        trim=self.cloth[rng.choice((0,1,2,3))]
        hat=self.cloth[rng.choice((8,10,11)) if style in ("broad","boater") else rng.choice((1,2,3,4))]
        kit=[tone,self.cloth[1 if soldier else rng.choice((0,1,2))],self.cloth[10],trim,self.dark,
             skin,self.brass if soldier else self.sash]
        def build(t,first):
            data=Cloth(first)
            jaw=trace(t,march,woman,soldier,gesture,twist,period*stride/tall,data)
            return data,jaw
        def link(name,data):
            ob=bpy.data.objects.new(name,data)
            self.scene.collection.objects.link(ob)
            return ob
        body,jaw=build(phase,True)
        ob=link("In the ranks" if march else "On the kerb",body.make("At the roadside",kit))
        ob.scale=(w,tall,tall)
        ob.rotation_euler.z=radians(yaw)
        if stride:
            key(ob,1,(x,y,pavement))
            key(ob,self.n,(x,y-stride*(self.n-1),pavement))
            for fc in L._fcurves(ob.animation_data.action):
                for p in fc.keyframe_points:
                    p.interpolation="LINEAR"
        else:
            ob.location=(x,y,pavement)
        head=link("Turn",self.head(age,woman,style,hat,skin))
        head.parent=ob
        head.scale=(tall/w,1,1)
        ob.shape_key_add(name="Stance")
        count=12 if march else 6
        span=period/count
        loops=math.ceil(self.n/period)+1
        # A neighbour of each keyed posture shares the interval.
        for i in range(1,count):
            data,_=build(phase+tau*i/count,False)
            step=ob.shape_key_add(name="Gait" if march else "Applause",from_mix=False)
            step.data.foreach_set("co",[q for p in data.v for q in p])
            for k in range(-1,loops):
                f=1.+k*period+i*span
                if f+span<0 or f-span>self.n+1:
                    continue
                for t,val in ((f-span,0.),(f,1.),(f+span,0.)):
                    step.value=val
                    step.keyframe_insert("value",frame=t)
        q=rng.uniform(-9.,9.)
        sweep=rng.uniform(-8.,9.) if march else rng.uniform(11.,27.)
        for frame in range(1,self.n+5,4 if march else 8):
            t=phase+(frame-1)*tau/period
            jaw=trace(t,march,woman,soldier,gesture,twist,period*stride/tall)
            turn=q+sweep*cos(phase*.419+frame*.027)
            key(head,frame,jaw,(q*.61+3.41*sin(t),2.31*cos(t*.69),turn))
        return ob


def line(n,peace=False):
    """Set walkers back from the featured group. Leave an aisle for
    the roving camera between characters and people on the pavement."""
    crew=Assembly(n,847 if peace else 803)
    r=crew.rng.uniform
    for j in range(9 if not peace else 11):
        if peace:
            row=[-2.918,-2.017,-1.116,-.214,.687,1.591]
        else:
            row=[-2.397,-1.456,-.523,.391] if j%3 else [-2.045,-.968,.024]
        for i,x in enumerate(row):
            yy=(13.473 if peace else 10.392)+j*(1.42 if peace else 1.167)
            step=r(.0456,.0469) if peace else r(.0422,.0436)
            crew.place(x+r(-.082,.081),yy+r(-.077,.073),r(-1.113,1.531),
                woman=not peace,soldier=peace,stride=step,tall=r(.931,1.049),pavement=.001,
                phase=r(.86,1.9)+.343*j if peace else None)
    for d in (-1,1):
        for i in range(29):
            y=(6.35 if d==1 else 6.091)+.967*i+r(-.134,.153)
            if peace and d==-1 and y<10.8:
                continue
            crew.place(d*r(4.251,4.588),y,-90*d+r(-21,32),woman=bool(crew.rng.randrange(2)),tall=r(.918,1.089))
            if i%3!=2 and i<=21:
                crew.place(d*r(5.172,5.46),y+r(.213,.721),-90*d+r(-21,23),
                     woman=(i%4<2),tall=r(.947,1.078),gesture=crew.rng.choice((0,0,1,3)))
    return crew

