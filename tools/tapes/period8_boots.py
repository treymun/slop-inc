"""The waiting boots. January, first night in the iron hut."""
from period8_tools import *
from period8_billet import shirt
from period8_station import hurricane
from period8_tunic import dress
import period8_ward as W

Z=.537


def boot(x,y,r,sign):
    """A pair of lace-up boots, wet to the welt, left at the bedside."""
    sole=W.tint("Shoe black",(.004,.003,.004),(.044,.033,.021),.011,.414)
    heel=W.tint("Rubber",(.011,.009,.007),(.074,.047,.023),.023,.727)
    oily=W.tint("Oilskin",(.021,.014,.009),(.126,.084,.039),.007,.314)
    felt=W.tint("Worn lining",(.019,.019,.017),(.093,.083,.077),.017,.831)
    metal=W.brass()
    dark=W.rivet()
    flax=W.tint("Leather string",(.009,.006,.003),(.134,.073,.026),.004,.636)
    root=pivot("Left behind",(x,y,.0),r)
    def form(p,t,i):
        dx,dy,z=p
        return dx-.008*sign*sin(t),dy-.061,z+.015*max(.0,sin(t))
    rings("Sole",[(.003,.003,.002),(.047,.146,.001),(.058,.158,.007),
           (.057,.161,.016),(.054,.151,.021)],heel,root,62,form)
    rings("Welt",[(.058,.159,.014),(.059,.16,.016),(.054,.159,.022)],sole,root,62,form)
    box("Heel",(.094,.083,.024),(.0,.054,.013),sole,root,edge=.013)
    for t in (i*tau/56 for i in range(56)):
        if sin(t)>.37:
            continue
        p=form((.0571*cos(t),.1581*sin(t),.019),t,0)
        prop(L.ball("Stitch",.0014,p,flax,1),root)
    sections=[(-.217,.0,.023,.018),(-.212,.027,.043,.011),
       (-.196,.044,.057,.01),(-.164,.051,.061,.011),(-.136,.053,.067,.011),
       (-.109,.054,.07,.013),(-.084,.053,.083,.014),(-.06,.052,.097,.017),
       (-.039,.051,.137,.023),(.014,.051,.164,.024),
       (.047,.049,.129,.026),(.083,.044,.099,.027),(.091,.039,.073,.026),(.096,.0,.044,.024)]
    upper=[]
    for j,(yy,w,h,base) in enumerate(sections):
        row=[]
        for k in range(31):
            t=pi*k/30.
            p=.0014*sin(3*t+4*j)
            row.append(((w+p)*cos(t)-.006*sign*sin(17.*yy),yy,
                base+h*max(.0,sin(t))**.491+.0017*cos(t*3.+j)))
        upper.append(row)
    skin("Toe",upper,oily,root)
    for j in (4,5,10,11):
        prop(rope("Run",[V(p)+V((.0,.0,.001)) for p in upper[j]],sole,.0013),root)
    def collar(t,z,w):
        d=.0037*sin(7*t+49*z)
        return (.011*sign*(z/.26)**2+(w+d)*sin(t),.017+.017*z-(w+.013+d)*cos(t),
                z+(.009*sin(t)+.014*cos(t*3))*max(.0,(z-.119)*8.))
    rows=[[collar(i*tau/48,z,w) for i in range(48)] for z,w in
          ((.054,.051),(.109,.054),(.135,.054),(.146,.048),
          (.167,.051),(.19,.053),(.209,.051),(.24,.053),(.253,.059),
          (.25,.053),(.231,.049),(.214,.047),(.154,.041))]
    upper0=skin("Ankle",rows,oily,root,loop=True)
    upper0.data.materials.append(felt)
    for p in upper0.data.polygons:
        p.material_index=int(p.index//48>=9)
    for i in (6,8,9):
        prop(rope("Piping",rows[i]+[rows[i][0]],sole,.0021),root)
    # The top two laces have been pulled free.
    tongue=skin("Tongue",[[(-.029+.014*k,-.089+.021*j/9.,.091+.142*j/9.)
             for k in range(5)] for j in range(10)],sole,root)
    tongue.modifiers.new("Roll","SOLIDIFY").thickness=.004
    for s in (-1.,1.):
        path=[]
        for j in range(8):
            pos=V(((.021+.004*sin(1.71*j))*s*(-1.)**j,
                   -.054-.069*exp(-.73*j),.087+.021*j))
            prop(L.cyl("Eyelet",.0041,.014,pos,metal,18,(90,0,0)),root)
            prop(L.cyl("Recess",.0027,.016,pos,dark,12,(90,0,0)),root)
            if j<6:
                if path:
                    path.append((.0,pos.y-.033,pos.z-.009+s*.002))
                path.append(tuple(pos))
        p=path[-1]
        path.extend([(-.049*s,-.113,.164),(-.073*s,-.096,.124),
             (-.079*s,-.081,.076),(-.084*s,-.083,.049)])
        prop(rope("Loose",path,flax,.0024),root)
        prop(rod("End",path[-1],(-.084*s,-.081,.031),.0028,metal),root)
    return root


def pair():
    b=boot(-.147,-.093,-9.,1)
    boot(.097,-.057,24.,-1)
    water=L.mat("Drips",(.091,.146,.156),rough=.069,metal=.691)
    for j in (13,24):
        drip=prop(L.ball("Drip",.003,(.084,-.081,.031),water,3),b)
        for f in range(j-7,j+2):
            v=value([(j-7,.0),(j-2,1.),(j,1.),(j+1,.0)],f)
            d=max(.0,(f-j+2.)/30.)
            key(drip,f,(.084,-.081,.027-4.905*d*d),scale=(v,v,v*1.67))
        pulse=prop(rope("Drop",[(cos(t),sin(t),.0) for t in (i*tau/18 for i in range(19))],
                      water,.037),b)
        for k in range(9):
            v=.007*k
            key(pulse,j+k,(.084,-.081,.004 if k<8 else -.004),scale=(v,v,v))
    prop(L.cyl("Wet",.073,.002,(.084,-.081,.001),water,49),b)
    ground_contact([(-.151,-.139,.003,.091,.163,-9.),(.119,-.11,.003,.081,.159,24.)],.914)

