"""The victory dance. The paper that crosses the street is a second
copy of the order that faces us when the shutter opens.
"""
from period8_tools import *
from period8_tumble import typeon
from period8_street import bank_front
from period8_traverse import S
import period8_ward as W
import random

FLIGHT=[(1,(.0,6.41,.017,0.,4.,33.)),(57,(.0,6.41,.029,-1.,-3.,27.)),
        (71,(-.149,5.414,.31,39.,-31.,14.)),(82,(-.347,4.274,.39,77.,-9.,-.71)),
        (91,(-.437,3.441,.217,151.,27.,17.)),(96,(-.467,2.871,.093,191.,19.,31.)),
        (104,(-.319,1.914,.36,259.,-33.,47.)),(112,(-.213,1.231,.041,359.,-7.,57.)),
        (117,(-.093,.937,.167,387.,19.,53.)),(124,(.019,.571,.446,423.,39.,19.)),
        (131,(.141,.047,.743,456.,31.,7.)),(135,(.096,-.413,.871,477.,-21.,-9.)),
        (139,(-.173,-.914,.717,501.,-11.,-47.)),(146,(-.541,-1.61,.319,551.,19.,-87.)),
        (156,(-.591,-2.17,.041,541.,1.,-91.))]


def prepare(s):
    # Preserve the market street winding away past the draper's. Set
    # the cart down on the right, so a loose sheet can come by the axle.
    s["set_opts"].update(gas_lamp=(2.43,1.717),cart=(.761,6.137,11.),poster_scale=1.17,
         mist=.047,haze=.021,sun=1.561,ambient=.377,fill=91.,sky_e=1.547,
         gas_light=51.,gas_e=.191,mantle_e=3.11)
    directions(s,"The victory dance. At the wall, three notices. A shutter swings. A duplicate of the order comes down the lane.",
          [(1,"air around the chimneys"),(4,"bell over the roofs"),(24,"loose corner snaps"),
           (59,"rattle of a shop canopy"),(71,"gas hiss and one thin knock against the frame"),
           (94,"cart axle creaks as a sheet passes the wheel"),
           (112,"paper slides on wet cobbles"),(134,"paper brushes by the lens"),
           (158,"the lit lantern still hissing in an empty street")],
          cuts=[93,138],dye="sepia",wear=1.17,edge_flare=.91)


def printed(name,w,h,mat,field,n):
    ob=skin(name,field(1),mat)
    uv=ob.data.uv_layers.new(name="Ink")
    for loop in ob.data.loops:
        k=loop.vertex_index
        uv.data[loop.index].uv=((k%w)/(w-1),(k//w)/(h-1))
    ob.shape_key_add(name="Still")
    for f in range(1,n+4,3):
        k=ob.shape_key_add(name="Lift",from_mix=False)
        k.data.foreach_set("co",[c for row in field(f) for point in row for c in point])
        for t,v in ((-3,.0),(0,1.),(3,.0)):
            k.value=v
            k.keyframe_insert("value",frame=f+t)
    return ob


def noticeboard(n):
    tack=W.rivet()
    for k,(x,y,z,w,h) in enumerate(((-3.471,-2.6,1.6,.8775,1.17),(-3.471,-1.547,1.55,.7254,1.0062),
                                  (-3.471,-3.5594,1.48,.702,.9126))):
        previous=bpy.data.objects.get("poster"+str(k))
        previous.hide_render=True
        m=previous.data.materials[0]
        def shape(f):
            grid=[]
            for i in range(37):
                v=i/36.
                row=[]
                for j in range(33):
                    u=j/32.
                    r=(1.-v)**3*(u if k==1 else 1.-u)**2
                    pull=tau*(f+9*k)/31.
                    snap=exp(-((f-24.+4*k)/5.)**2)
                    turn=.014+.093*(.71+.29*sin(pull))+.24*snap
                    ridge=(.007*sin(7*u+4*v)+.004*cos(29*u-11*v)+.003*sin(19*v))
                    dx=turn*r+ridge+.0041*(1.-v)*cos(pull+9*u+4*v)
                    fold=turn*r*(1.+.17*cos(11*u))
                    dy=(u-.5)*w+(.073 if k==1 else -.041)*(v-.5)
                    dz=(v-.5)*h+.017*(u-.5)+fold*.51
                    row.append((x+dx,y+dy,z+dz))
                grid.append(row)
            return grid
        printed("Bill",33,37,m,shape,79)
        for d in (-1.,1.):
            prop(L.cyl("Head",.011,.009,(x+.011,y+d*w*.43,z+h*.466),tack,11,(.0,90.,.0)))
    previous=bpy.data.objects.get("tumbling_paper")
    previous.hide_render=True
    def flight(f):
        grid=[]
        k=.091+.041*sin(f*.23)
        for i in range(28):
            t=i/27.
            row=[]
            for j in range(18):
                u=j/17.
                p=.027*cos(6*t+.173*f)+k*(u-.39)**2+.017*sin(4*t+3*u+.411*f)
                row.append(((u-.5)*.359,(t-.5)*.479,p))
            grid.append(row)
        return grid
    wind=printed("Order",18,28,bpy.data.objects.get("poster0").data.materials[0],flight,n)
    for f in range(1,n+1):
        trans=value(FLIGHT,f)
        rot=Matrix.Identity(3)
        for v,axis in zip(trans[3:],"XYZ"):
            rot=Matrix.Rotation(radians(v),3,axis)@rot
        low=min((rot@V(p)).z for row in flight(f)[::3] for p in row[::2])
        key(wind,f,(*trans[:2],max(trans[2],.011-low)),trans[3:])


def facade(n):
    dark=W.rivet()
    oak=W.brown()
    stone=W.whitened()
    brass=W.brass()
    brick=layered("Mortar",(.131,.097,.077),(.489,.367,.274),7,.013,.417)
    metal=layered("Rainwater",(.019,.023,.029),(.141,.124,.096),17,.009,.511,.476)
    # The poster wall has real projecting headers at the corner,
    # drains with rusting straps, and a flaking painted number plate.
    for wall in (-3.991,-.973):
        box("Pier",(.204,.214,2.817),(-3.501,wall,1.431),brick)
        for k in range(13):
            box("Header",(.216,.33,.111),(-3.493,wall,k*.203+.337),brick)
        box("Foot",(.294,.361,.279),(-3.47,wall,.283),stone)
    rod("Pipe",(-3.311,-.991,.379),(-3.311,-.991,6.471),.051,metal)
    for h in (.431,1.14,2.276,3.193,4.371,5.773):
        L.cyl("Socket",.063,.079,(-3.311,-.991,h),dark,16)
        box("Buckle",(.174,.034,.051),(-3.391,-.991,h),metal)
    rope("Foot", [(-3.311,-.991,.491),(-3.301,-.991,.274),(-3.241,-.991,.223),(-3.111,-.991,.217)],metal,.053)
    plate=pivot("Enamel",(-3.384,-2.519,2.37),90.)
    box("Enamel",(.966,.026,.141),(.0,.0,.0),dark,plate)
    typeon(plate,"M A R K E T    L A N E",(.0,-.017,.0),.073,stone,True)
    for k in range(3):
        box("Lintel",( .143,3.011,.057),(-3.484,-2.511,.431+.081*k),stone)
    for j in range(7):
        y=.76+4.7*j
        for sign in (-1,1):
            x=3.361*sign
            if j==0 and sign>0:
                continue
            rod("Downpipe",(x,y,.257),(x,y,6.917),.046,metal)
            for z in (.493,1.437,3.44,5.113,6.731):
                L.cyl("Collar",.057,.069,(x,y,z),metal,14)
            for z in (.347,.491,2.43,6.61):
                box("String course",(.141,4.74,.061),(sign*3.479,y+2.367,z),stone)
    for j,(x,y,side,label) in enumerate(((-3.251,2.431,-1,"HOLT  •  BAKER"),
             (3.311,-.937,1,"JAMES  •  DRAPER"),(3.221,8.673,1,"CLOSED"),(-3.276,12.311,-1,"BANK"))):
        bank_front(x,y,3.87,side)
        sign=pivot("Shutter",(x-.314*side,y,3.134),-90.*side)
        typeon(sign,label,(.0,-.037,.0),.37,stone,True)
        box("Brackets",(4.214,.227,.094),(.0,-.177,-.39),oak,sign)
        blind=prop(pivot("Damaged awning",(.0,-.211,-.391)),sign)
        w=4.073
        red=layered("Tick",(.139,.027,.016),(.417,.114,.066),13,.017,.931)
        for i in range(17):
            x0=(i-8)*w/17.
            m=red if (j+i)%2 else stone
            box("Canvas",(w/17.,.681,.026),(x0,-.351,.0),m,blind)
            box("Fringe",(w/17.,.029,.143),(x0,-.681,-.064),m,blind)
        for x0 in (-1.919,1.919):
            prop(rod("Stay",(x0,.0,-.614),(x0,-.674,-.05),.017,brass),blind)
        for f in range(1,n+2,2):
            key(blind,f,angles=(26.+1.137*cos(f*.19+j)+7.11*damp(f,57,11,9),.0,.0))
    for i in range(7):
        y=i*4.714+.407
        x=3.17 if i%2 else -3.17
        box("Doorstep",(.591,1.187,.173),(x,y,.217),brick,edge=.011)
    for i in range(3):
        y=4.137+9.93*i
        rod("Pole",(-2.47,y,.124),(-2.47,y,6.417),.073,oak)
        rod("Arm",(-3.14,y,6.347),(-1.83,y,6.347),.046,oak)
        if i:
            for j in range(4):
                rope("Wire",[(-1.943-j*.307,y-9.93*v,6.347-2.811*v*(1.-v))
                              for v in (k/27 for k in range(28))],dark,.011)
    # A broken light, rocking on two screws. At the back of the
    # terrace the hands stay at a little before six.
    lamp=pivot("Shade",(2.43,1.717,3.611))
    pane=L.mat("Old pane",(.19,.149,.101),rough=.231,alpha=.319,metal=.271)
    glass=skin("Pane",[[(-.126,-.179,.0),(.126,-.179,.0)],
                [(-.121,-.139,-.316),(.121,-.149,-.417)]],pane,lamp)
    for x in (-.131,.131):
        prop(rod("Binding",(x,-.179,.0),(x*.913,-.143,-.367),.009,dark),lamp)
    for f in range(1,n+2,2):
        k=17.+16.*sin(.213*f)+29.*damp(f,69,21,21)
        key(lamp,f,angles=(-k,.0,.0))
    q=pivot("Parish",(.0,31.907,14.))
    for i in range(12):
        a=tau*i/12
        box("Hour",(.043,.031,.166),(.731*sin(a),-.007,.731*cos(a)),dark,q,(.0,30.*i,.0))
    for a,r in ((-.31,.69),(pi-.079,.501)):
        prop(rod("Hand",(.0,-.03,.0),(r*sin(a),-.03,r*cos(a)),.031,dark),q)
    for d in (-1.,1.):
        box("Pier",(.461,.573,19.113),(2.137*d,31.973,9.553),brick)
        box("Belfry",(.721,.311,2.347),(d*1.231,31.931,16.779),metal)
    for h in (8.87,12.41,15.27,18.799):
        box("Cornice",(4.877,.661,.277),(.0,31.93,h),stone)


def direct(s,scene,actors,n):
    noticeboard(n)
    facade(n)


ROLL={"ev_half_dead":(prepare,direct)}
