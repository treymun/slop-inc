"""Small original loft cast. Soft contour, double wing bars,
twelve steering feathers and ten overlapping primary vanes.
The wings fold against the flanks and flex about a separate carpal joint.
The initial jump starts at the feet before the first downstroke.
"""
from period8_tools import *
from mathutils import Euler
from math import sqrt
import random


def feather(name,root,a,b,w,material,twist=.0,ridged=False,detail=None):
    a,b=V(a),V(b)
    d=b-a
    u=V((-d.y,d.x,.0)).normalized()
    profile=[(.0,.14),(.24,.82),(.59,1.),(.868,.836),(.968,.477),(1.,.096)]
    rows=[]
    for t,q in profile:
        p=a+t*d+V((.0,.0,.0017*sin(pi*t)))
        row=[]
        for v in (-1.,.0,1.):
            s=(v+.11*t)*q
            vtx=p+u*w*s
            vtx.z+=w*(twist*v*t*t+.101*(1-abs(v)))
            row.append(vtx)
        rows.append(row)
    ob=skin(name,rows,material,root)
    if ridged:
        prop(rope("Shaft",[row[1]+V((.0,.0,.00031)) for row in rows[:-1]],detail,.00041),root)


def cover(root,side,tones):
    """The dark folded primaries vanish into two bands of slate
    and a teardrop of overlapping mantle feathers at rest."""
    body,neck,blue,quill,band,shaft,under=tones
    state=prop(pivot("Furled",(.043*side,-.043,.108)),root)
    plate=prop(pivot("Fold",(.0,.0,.0)),state)
    plate.scale.x=side
    rows=[]
    path=[(.0,.0,.0,.004,.007),(.006,.017,.0,.011,.026),
          (.01,.046,.0,.013,.037),(.01,.087,.0,.012,.031),
          (.0,.129,-.009,.011,.022),(-.014,.154,-.013,.006,.015),
          (-.031,.197,-.019,.004,.004)]
    def flap(x,y,z,w,h):
        return [(x+w*cos(t),y,z+h*sin(t)) for t in (tau*j/27 for j in range(27))]
    for section in path:
        rows.append(flap(*section))
    ob=skin("Greater wing",rows,blue,plate,True)
    ob.data.flip_normals()
    ob.modifiers.new("Fold","SUBSURF").render_levels=1
    for off,width in ((.081,.01),(.117,.009)):
        lines=[]
        for k in range(4):
            line=[]
            for i in range(19):
                t=1.-i*.111
                y=off+t*.017+width*k/3.
                q=value([(v[1],(v[0],v[2],v[3],v[4])) for v in path],y,smooth=False)
                x=q[0]+q[2]*sqrt(max(.0,1-t*t))+.0014
                z=q[1]+q[3]*t
                line.append((x,y,z))
            lines.append(line)
        skin("Folded bar",lines,band,plate)
    for j in range(4):
        prop(rod("Quill",(.016,.105,-.022+.009*j),(-.028,.197-.003*j,-.021+.004*j),
                 .0043,quill,.0019),plate)
    return state

def wing(root,side,tones,fine):
    body,neck,blue,quill,band,shaft,under=tones
    pivot_at=prop(pivot("Wing base",(.042*side,-.031,.113)),root)
    pivot_at.scale.x=side
    arm=prop(pivot("Wing",(.0,.0,.0)),pivot_at)
    wrist=prop(pivot("Wrist",(.12,.0,.0)),arm)
    # The patagium leads. The long feathers tip upward in recovery.
    upper=[(-.019,.024,.014),(.01,.037,.02),(.043,.039,.021),
           (.083,.031,.016),(.12,.025,.009),(.128,.018,.007)]
    rows=[]
    for x,y,z in upper:
        rows.append([(x,y*cos(t),z*sin(t)) for t in (i*tau/18 for i in range(18))])
    ob=skin("Shoulder",rows,blue,arm,True)
    for j in range(10):
        t=j/9.
        angle=-.139+t*1.607
        lead=.016+.037*(1.-t)
        p=(lead*(1.-t),t*.031,.002-.0012*j)
        q=(.174*cos(angle),.147*sin(angle)+.011,.011-.0016*j)
        feather("Primary",wrist,p,q,.0163 if j>0 else .0117,
                band if j%3==1 else quill,.173,fine and j%2==1,shaft)
        if j<8:
            feather("Hand",wrist,(.0,.003,.006),(.079*cos(angle),.071*sin(angle),.003-.0012*j),
                   .0116,blue,.089)
    for j in range(11):
        x=.126-.0116*j
        y=.136-.00197*j
        z=.0041-.00112*j
        feather("Secondary",arm,(x,.007,z),(.016+x,y,z-.009),.0127,quill,.12)
        feather("Greater covert",arm,(x,.0,z+.006),(.007+x,y*.79,z-.001),.0131,blue,.117)
        for k in range(2):
            dy=.079-.031*k
            a=(x+.003,dy-.014,z+.007+.003*k)
            b=(x+.007,dy,z+.006+.003*k)
            feather("Blue bar",arm,a,b,.0093,band,.07)
            feather("Scapular",arm,(x,-.012,z+.014+.002*k),
                    (x+.003,dy-.011,z+.008+.003*k),.0115,body,.07)
    return arm,wrist


def contour(root,tones):
    body,neck,blue,quill,band,shaft,under=tones
    rows=[]
    profile=[(-.102,.103,.002,.002),(-.095,.107,.024,.021),(-.081,.108,.037,.037),
             (-.046,.101,.049,.054),(-.007,.095,.052,.059),(.036,.093,.049,.052),
             (.073,.097,.044,.038),(.108,.093,.033,.024),(.137,.089,.016,.012),
             (.145,.088,.001,.001)]
    for y,z,w,h in profile:
        rows.append([(w*cos(t),y,z+h*sin(t)) for t in (tau*j/29 for j in range(29))])
    ob=skin("Crop",rows,body,root,True)
    ob.data.flip_normals()
    ob.modifiers.new("Outline","SUBSURF").render_levels=1
    tail=prop(pivot("Tail",(.0,.057,.092)),root)
    for j in range(12):
        v=(j-5.5)/5.5
        x=.049*v
        y=.163-.0091*v*v
        feather("Steering",tail,(.01*v,.009,.0),(x,y,.0),.0131,quill,-.27*v)
        feather("Tail band",tail,(x*.52,.076,.0017),(x*.98,y-.005,.0019),.0123,band,-.217*v)
        feather("Rump",tail,(.017*v,.006,.016),(x*.797,y-.039,.006),.013,blue,-.114*v)
    return tail


def head(root,tones,seed):
    body,neck,blue,quill,band,shaft,under=tones
    ivory=L.mat("Cere",(.58,.509,.416),rough=.739)
    eye=L.mat("Pigeon eye",(.249,.078,.013),rough=.211,metal=.277)
    pupil=L.mat("Pupil",(.004,.003,.002),rough=.108)
    pink=L.mat("Eye ring",(.216,.093,.058),rough=.633)
    point=L.mat("Sky",(.413,.399,.361),rough=.087,emit=(1.,.891,.727),emit_strength=.69)
    g=prop(pivot("Gorget",(.0,-.051,.113)),root)
    collar=[(.034,.034,-.022),(.043,.041,-.009),(.041,.034,.017),
            (.034,.031,.043),(.025,.024,.071),(.019,.021,.081)]
    o=rings("Neck",collar,neck,g,36,lambda p,t,i:(p[0],p[1]-.005*i,p[2]+.006*sin(t)))
    o.modifiers.new("Neck","SUBSURF").render_levels=1
    rng=random.Random(seed+3)
    for a in (.0,.011,.024):
        r=.035-a*.193
        rows=[]
        for z in (-.007,.0,.0027):
            rows.append([(r*cos(t)*(1.-1.98*z),.97*r*sin(t)-.011-a*.43,
                a+z+.009*sin(t)+.0019*sin(17*t+seed+a*.341)) for t in (j*tau/53 for j in range(53))])
        skin("Hackles",rows,neck if a else body,g,True)
    h=prop(pivot("Cap",(.0,-.031,.067)),g)
    prop(L.ball("Head",.029,(.0,.0,.0),blue,4,(.844,1.133,.967)),h)
    prop(L.ball("Forehead",.023,(.0,-.014,-.004),blue,3,(.84,1.114,.861)),h)
    profile=[(-.019,.01,.008),(-.031,.009,.006),(-.041,.006,.005),
        (-.053,.003,.003),(-.059,.00041,.001)]
    for sign in (1.,-1.):
        rows=[]
        for j,(y,w,z) in enumerate(profile):
            rows.append([(w*cos(t),y,z*sign*(.5+.5*sin(t))-.007-.00147*j-.00021*j*j)
                 for t in (tau*k/15 for k in range(15))])
        skin("Bill",rows,band if sign<0 else quill,h,True)
    for side in (1,-1):
        prop(L.ball("Cere",.0054,(side*.0037,-.035,-.0038),ivory,3,(.917,1.426,.841)),h)
        for m,r,x in ((pink,.0073,.0223),(eye,.0063,.0231),(pupil,.0043,.0257)):
            prop(L.ball("Iris",r,(side*x,-.007,.0037),m,3,(.391,1.,.97)),h)
        prop(L.ball("Light",.00086,(side*.0274,-.009,.0048),point,2),h)
    return g,h


def foot(root,side,tag):
    pink=L.mat("Foot",(.313,.074,.034),rough=.613)
    steel=L.mat("Nail",(.041,.031,.027),rough=.317)
    brass=L.mat("Light alloy",(.517,.403,.206),rough=.359,metal=.71)
    f=prop(pivot("Hock",(.021*side,.014,.041)),root)
    prop(rod("Leg",(.0,.0,.0),(.0,-.013,-.036),.0041,pink,.0031),f)
    if side<0 and tag:
        prop(rod("Anklet",(.0,-.004,-.006),(.0,-.008,-.018),.0064,brass),f)
        prop(rod("Dispatch case",(-.006,.003,-.002),(-.006,-.008,-.027),.0056,brass),f)
    for j in (0,1,2,3):
        end=V((.013*(j-1) if j<3 else .003*side,
              -.041+.005*(j-1)**2 if j<3 else .006,-.038))
        prop(rod("Toe",(.0,-.013,-.036),end,.002,pink,.0013),f)
        prop(rod("Claw",end,end+V((end.x*.39,.004 if j==3 else -.006,-.003)),.00149,steel,.0003),f)
    return f


def colours(style):
    # Let pale, dark and pied birds read as individuals even through a
    # monochrome print, with two bars on the folded wing.
    b,c,k,m=[((.156,.168,.173),(.382,.383,.394),(.041,.067,.059),(.221,.237,.246)),
          ((.373,.341,.294),(.761,.724,.643),(.146,.168,.144),(.491,.486,.431)),
          ((.049,.043,.039),(.214,.151,.104),(.037,.042,.033),(.127,.091,.063)),
          ((.062,.067,.087),(.121,.139,.153),(.013,.017,.021),(.089,.103,.119))][style%4]
    tag=str(style%4)
    body=layered("Pigeon"+tag,b,c,32,.018,.781,.0,.29)
    bib=layered("Gorget"+tag,k,m,28,.013,.427,.262,.33)
    blue=layered("Slate"+tag,b,m,31,.016,.641,.113,.23)
    quill=layered("Quill"+tag,(.04,.031,.023),m,41,.013,.76,.0,.2)
    band=layered("Band"+tag,(.016,.016,.014),(.081,.074,.061),52,.017,.74)
    shaft=L.mat("Shaft",(.316,.276,.219),rough=.818)
    return body,bib,blue,quill,band,shaft,body


def curve(path,f):
    # Catmull-Rom interpolation with time-aware tangents, no start-stop
    # as the bird crosses staging marks in mid-air.
    if f<=path[0][0]:
        return path[0][1]
    if f>=path[-1][0]:
        return path[-1][1]
    for i in range(1,len(path)):
        start,a=path[i-1]
        end,b=path[i]
        if f>end:
            continue
        t=(f-start)/(end-start)
        prev,c=path[max(i-2,0)]
        after,d=path[min(i+1,len(path)-1)]
        v1=(end-start)/(end-prev)
        v2=(end-start)/(after-start)
        return [(1-3*t*t+2*t**3)*x+(3*t*t-2*t**3)*y+
                v1*t*(1-t)**2*(y-z)+v2*t*t*(t-1)*(w-x)
                for x,y,z,w in zip(a,b,c,d)]


def bird(n,perch,yaw,style,seed,leap=None,motion=None,size=1.,tag=False,
         look=None,rich=False):
    tones=colours(style)
    roost=pivot("Carrier",perch,yaw)
    roost.scale=(size,)*3
    body=prop(pivot("Pigeon",(0,0,0)),roost)
    tail=contour(body,tones)
    neck,headturn=head(body,tones,seed)
    folded=[]
    wings=[]
    feet=[]
    for side in (1,-1):
        folded.append(cover(body,side,tones))
        wings.append(wing(body,side,tones,rich))
        feet.append(foot(roost,side,tag))
        prop(L.ball("Thigh",.017,(side*.021,.016,.061),tones[0],2,(1.,1.51,1.574)),body)
    takeoff=leap if leap else n+233
    if leap and n>leap+motion[-1][0]+2:
        key(roost,leap+motion[-1][0]+2,scale=size)
    path=[(takeoff,(*perch,yaw,0.,0.))]+[(takeoff+dt,p) for dt,p in motion or []]
    rng=random.Random(seed+81)
    beat=rng.uniform(5.93,7.49)
    if look is None:
        look=[(f,(rng.uniform(-7,28),rng.uniform(-7,4),rng.uniform(-64,67)))
              for f in range(-1,n+22,11)]
    eyes={}
    # Keep the feet on their mark during preload. The breast tilts as
    # weight transfers forward. The first fully spread wing is a few
    # exposures before the push against the floor.
    for f in range(1,n+1):
        dt=f-takeoff
        if f>path[-1][0]+3 and leap:
            break
        x,y,z,w,pitch,bank=curve(path,f)
        travel=V((x,y,z))
        if leap and f>=path[-1][0]:
            k=(f-path[-1][0])/max(1,path[-1][0]-path[-2][0])
            travel+=(travel-V(path[-2][1][:3]))*k
            if f==path[-1][0]+3:
                key(roost,f,scale=.001)
        if dt>=0:
            key(roost,f,travel,(pitch,bank,w))
        period=tau*(dt+.611)/beat
        flight=value([(-6,.0),(-3,.491),(1,1.)],dt)
        lift=value([(-8,.0),(-4,-.019),(0,.006),(5,.0)],dt)
        height=lift+.0031*cos(.182*f+seed)+.0054*flight*cos(period+.814)
        if f%3==1 or dt>=-9:
            key(body,f,(.0,.0,height),angles=(12*min(lift,.0)*-38,0.,.0))
        if leap:
            # Long outer feathers trail the arm at the top of a stroke.
            if -9<=dt:
                for j,(arm,wrist) in enumerate(wings):
                    phase=period+.057*j
                    down=sin(phase)
                    flat=sin(phase+.81)
                    beat_y=cos(phase)
                    elevated=flight*(49.*beat_y+8.-4.*j)
                    key(folded[j],f,angles=(.0,(1.-j*2)*-21.*flight,.0),scale=max(.001,1.-1.49*flight))
                    key(arm,f,angles=(-71.+flight*(79.+11.*down),4.-elevated,
                        73.-flight*(65.+7.*flat)),scale=(.07+.93*flight,.149+.851*flight,.33+.67*flight))
                    key(wrist,f,angles=(flight*(-13.*down-6.),
                        flight*(21.*sin(phase-.561)+11.*down),flight*(18.-16.*flat)))
                for j,foot0 in enumerate(feet):
                    tuck=value([(0,.0),(3,.197),(9,1.)],dt)
                    key(foot0,f,angles=(113*tuck,-11*tuck,7*j*tuck))
        if f==1 and dt<-9:
            for arm,wrist in wings:
                key(arm,f,angles=(-71.,4.,73.),scale=(.07,.149,.33))
        p,t,r=value(look,f)
        post=value([(0,.0),(8,1.)],dt)
        p=p*(1.-post)+(11.-pitch*.71)*post
        r=r*(1.-post)+4.*sin(.157*f)*post
        z0=-.048+.011*cos(f*.347+seed)-.043*post
        if f%2==1 or dt>=-9:
            key(neck,f,(.0,z0,.113),angles=(p*.671+.0,t*.19,r*.167))
            key(headturn,f,angles=(p*.31-pitch*.39,t*.89,-.042+r*.821))
            key(tail,f,angles=(-7.+5.*sin(.173*f+seed)+flight*(-12.+5.*cos(period)),
                   .7*bank,6.*sin(f*.218+seed)),scale=(.87+.414*flight,.979,1.))
        m=Euler(tuple(map(radians,(pitch,bank,w)))).to_matrix()
        eyes[f]=travel+m@V((0,z0-.042,.171+height))*size
    return eyes

