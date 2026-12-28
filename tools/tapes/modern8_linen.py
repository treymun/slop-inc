"""The house after midnight. Furniture, an oil-rubbed clock radio, soft
volume recovered from the actual sleeping and sitting poses in the bed.
"""
import numpy as np
from modern8_bed import *


def in_print(ob,start,end):
    key(ob,"hide_render",[(0,True),(start,False),(end+1,True)])
    return ob


def baffle(top,iron=False):
    """Same house plan, two different beds. Upholstered sprung double or
    brass bedstead. Wear and loop stitching run around the mattress."""
    hide("dpillow","duvet","dbed_mattress","dbed_head","bpaint")
    ticking=W.cloth("8 Damask",(.26,.222,.164),(.501,.469,.411),thread=.006)
    piping=W.cloth("8 Piping",(.121,.106,.082),(.212,.186,.131))
    beech=M("8 Beech",tex="wood.png",tile=.6,rough=.368)
    brass=M("8 Lacquered",(.281,.179,.052),metal=.743,rough=.221)
    box("8 Coutil",(1.531,1.947,.176),(0,1.19,top-.097),ticking,.054)
    def quilted(u,v):
        x,y=(u-.5)*1.539,(v-.5)*1.957
        edge=max(abs(u-.5),abs(v-.5))*2.
        d=sqrt(.45*x*x+(y+.911)**2)
        z=top+.007-.016*edge**19
        z+=.002*cos(x*41+y*24)+.0016*cos(x*17.-y*46.)+.003*cos(x*10.)*sin(y*9.)
        z-=.044*exp(-((d/.229)**2))
        return x,y+1.191,z
    profile("Ticking",ticking,quilted,108,139,None,.021)
    for z in (top-.023,top-.155):
        path=[]
        for i in range(120):
            def roundoff(t):return abs(t)**.085*(1. if t>0 else -1.)
            p=(.762*roundoff(cos(tau*i/120.)),1.194+.972*roundoff(sin(tau*i/120.)),z+.003*cos(.32*i))
            path.append(p)
        wire("8 Welt",path,.0054,piping,None,False,True)
    if not iron:
        # Buttoned velvet and the worn centres just below the pillow.
        walnut=W.cloth("8 Headboard",(.053,.024,.019),(.167,.084,.052),thread=.003)
        box("8 Carcase",(1.691,.104,1.011),(0,2.138,.682),beech,.041)
        def pad(u,v):
            x=(u-.5)*1.521
            z=.512+v*.601
            r=cos(u*pi*6)*cos(v*pi*2)
            seam=.051*max(0.,r)**2
            return x,2.02-.003*cos(78.*u-39.*v)*r+.057*max(abs(u-.5)*2.,abs(v-.5)*2.)**12+seam,z
        profile("Backing",walnut,pad,121,81,None,.027)
        for k in range(3):
            p=V(pad((k*2+1)/6.,.50))
            sphere("8 Brass tack",p,.022,brass,(1.,.78,1.))
        for sign in (-1,1):
            x=.79*sign
            rod("8 Post",(x,2.111,.21),(x,2.111,1.21),.036,beech)
            sphere("8 Acorn",(x,2.111,1.233),.051,beech,(1.,1.,1.51))
        ring("8 Hanging frame",(0,2.161,1.698),.207,.018,brass,V((0,1.,0)),facets=54)
        portrait=M("8 Reflection",(.138,.142,.124),metal=.771,rough=.121)
        rod("8 Looking glass",(0,2.177,1.698),(0,2.161,1.698),.207,portrait,55)
    else:
        ironwork=M("8 Tubular iron",(.052,.044,.029),metal=.614,rough=.373)
        for k in range(-5,6):
            x=k*.154
            h=1.39-.19*(x/.77)**2
            rod("8 Brass rail",(x,2.121,.254),(x,2.121,h),.012 if abs(k)<5 else .019,ironwork)
            sphere("8 Brass cap",(x,2.121,h),.03,brass,(1.,1.,1.71))
            if abs(k)<5:
                for j in (-1,1):
                    wire("8 Flourish",[(x,2.12,.789),(x+.061*j,2.118,.937),(x+.043*j,2.12,1.111),(x,2.12,1.05)],.007,ironwork)
        rod("8 Trestle",(-.77,2.12,.807),(.77,2.12,.807),.016,brass)
        wire("8 Arch",[(k*.154,2.12,1.391-.19*(k*.2)**2) for k in range(-5,6)],.018,ironwork)


def pillows(top,knees=False):
    slip=W.cloth("8 Old ivory",(.563,.538,.426),(.719,.68,.59),thread=.003)
    printline=W.cloth("8 Herringbone",(.18,.142,.099),thread=.004)
    for j in (0,1):
        anchor=empty("8 Duck down",(-.034 if j==0 else -.512,1.766 if j==0 else 1.751,top+.048))
        anchor.rotation_euler=(.037 if not j else .249,.0 if not j else .191,-.108 if not j else .263)
        if j:anchor.location.z+=.05
        if knees and not j:anchor.location.x=.353
        if not knees:
            key(anchor,"location",[(1,(-.037 if not j else -.512,1.764 if not j else 1.754,top+.048+.051*j)),
                   (80,(-.037 if not j else -.512,1.766 if not j else 1.754,top+.048+.051*j)),
                   (81,(.131 if not j else -.43,1.827 if not j else 1.812,top+.038+.037*j)),
                   (150,(.146 if not j else -.43,1.813 if not j else 1.813,top+.028+.038*j)),
                   (151,(.37 if not j else -.412,1.753 if not j else 1.833,top+.05+.041*j))])
        def surface(u,v):
            q,w=(u-.5)*2.,(v-.5)*2.
            angle=q*17.-w*3.
            edge=(1.-q**4)*(1.-w**4)
            pinch=exp(-((q+.011)**2/.214+(w+.027)**2/.311))
            z=(.09 if j else .096)*edge**.642
            z+=.0028*sin(angle*2.6)*cos(w*11.)+.004*sin(9*q+w*3.)+.0091*sin(11*w)
            if not knees and not j:z-=.057*pinch
            return (.327*q-.014*cos(6*w+1.81*q),.223*w+.004*cos(angle),z-.019)
        topcase=profile("Feather pillow",slip,surface,88,60,anchor,.019)
        def hem(u,v):
            p=V(surface(.813+.033*u,v))
            p.z+=.0017
            return p
        profile("Tape stripe",printline,hem,4,62,anchor)
        lower=profile("Feather pillow",slip,lambda u,v: (surface(u,v)[0],surface(u,v)[1],
             -.017-.064*((1.-(u*2.-1.)**4)*(1.-(v*2.-1.)**4))**.68),62,58,anchor,.014)
        for k in (0,1):
            wire("8 Cord",[surface(k,j/49.) for j in range(50)],.0039,printline,anchor)
            wire("8 Cord",[surface(j/49.,k) for j in range(50)],.0039,printline,anchor)


def bedspread(scene,a,top,start,end,edge=1.138,slump=.0,sitting=False,colour=0):
    """Rest height map for each cut. Recover the top face of the deformed
    clothing in several poses and tension it along the warp and the weft.
    Pinching one side sweeps folds across both layers."""
    palette=[((.131,.164,.176),(.411,.428,.354)),((.319,.221,.109),(.493,.386,.266)),
             ((.094,.111,.203),(.218,.256,.373))]
    body=W.cloth("8 Quilt",*palette[colour],thread=.0078)
    trim=W.cloth("8 Damask trim",(.553,.479,.323),thread=.0041)
    low= .545 if sitting else .172
    xs,ys=98,85
    target=np.full((ys+1,xs+1),top+.018)
    if a and not sitting:
        reset=scene.frame_current
        for f in range(start,end+1,16):
            scene.frame_set(f)
            graph=bpy.context.evaluated_depsgraph_get()
            parts=[*a["meshes"],*[ob for ob in scene.objects if ob.parent==a["arm"] and ob.name.startswith(
                ("Welt","Dressing jacket","Yoke","Hem binding","Pullover","Cardigan","Top rib"))]]
            for part in parts:
                if part.type!="MESH" or part.hide_render:continue
                ev=part.evaluated_get(graph)
                verts=np.empty(3*len(ev.data.vertices),dtype=np.float32)
                ev.data.vertices.foreach_get("co",verts)
                mat=np.array(ev.matrix_world)
                world=verts.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
                xyz=world[(world[:,1]>low-.13)&(world[:,1]<edge+.114)&(world[:,2]>top)]
                if not len(xyz):continue
                ix=np.clip(((xyz[:,0]+.797)/1.594*xs).round().astype(int),0,xs)
                iy=np.clip(((xyz[:,1]-low)/(edge-low)*ys).round().astype(int),0,ys)
                np.maximum.at(target,(iy,ix),xyz[:,2]+.046)
        scene.frame_set(reset)
    for k in range(34):
        s=np.pad(target,1,mode="edge")
        target=np.maximum.reduce([target,s[1:-1,:-2]-.017,s[1:-1,2:]-.017,s[2:,1:-1]-.011,s[:-2,1:-1]-.011])
    for k in range(9):
        s=np.pad(target,1,mode="edge")
        target=.34*target+.165*(s[1:-1,:-2]+s[1:-1,2:]+s[2:,1:-1]+s[:-2,1:-1])
    def point(u,v):
        x=(u-.5)*1.594
        d=abs(x/.797)
        y=low+(edge-low)*v+.044*cos(7.*x)*v**2
        t=atan2(y-edge,x)
        radius=sqrt((y-edge)**2+(x*.67)**2)
        tooth=.004*cos(x*54.)*sin(22.*y)
        tooth+=.018*abs(sin(21.*x+2.*sin(5*y)))**9+.013*sin(13.*t+radius*19.)*exp(-3.7*radius)
        height=target[round(v*ys),round(u*xs)]
        height+=tooth+.038*exp(-((y-edge+.081)/.061)**2)+slump*.018*sin(y*16+u*9.1)
        return (x,y,height-.062*d**16)
    ob=profile("Double wedding ring",body,point,xs,ys,None,.029)
    ob.data.materials.append(trim)
    for p in ob.data.polygons:
        y=p.index//xs
        x=p.index%xs
        if y in (4,77,79) or x in (6,91):p.material_index=1
    ob.shape_key_add(name="Fibres")
    hand=ob.shape_key_add(name="Breathing")
    for v in hand.data:
        p=v.co
        k=exp(-((p.x+.064)**2/.226+(p.y-edge)**2/.123))
        p.z+=k*(.019+.005*cos(39.*p.x+p.y*12.))
        p.x+=.051*k
        p.y-=.014*k
    key(hand,"value",[(start,0.),(start+14,.38),(start+32,.19),(start+53,1.),(end,.31)] if end-start>=54 else [(start,0.),(end,.21)])
    in_print(ob,start,end)
    for sign in (-1.,1.):
        def skirt(u,v):
            x,y,z=point(.5+.5*sign,u)
            return x+.019*sign*(.64+sin(42.*u+.39*v))*v,y,z+.009-v*(.238+.053*sin(16.*u+slump))
        in_print(profile("Foldover",body,skirt,83,24,None,.005),start,end)
    if not sitting:
        def tail(u,v):
            x,y,z=point(u,.0)
            return x,y-.011*v-.024*v*cos(28.*u+.791*v),z+.006-v*(.195+.036*cos(8.*u))
        in_print(profile("Curtain",body,tail,98,17,None,.004),start,end)


def lap(a,x,y,z,start=1,end=241,shade=(.087,.091,.091)):
    """Drop run of a knitted throw where the sitter's knees form a ridge.
    Back support and the arch over her shoes remain separate."""
    cover=W.cloth("8 Wool throw",shade,tuple(t*1.713 for t in shade),thread=.0061)
    piping=W.cloth("8 Fringe thread",(.223,.167,.091),thread=.007)
    def hold(u,v):
        q=2.*u-1.
        d=max(0.,(v-.359)/.641)
        edge=abs(q)**4
        t=sin(17*q+.61*cos(v*17.))
        return (x+q*(.234+.029*v)-.016*sin(.021+v*13.),
             y-.397*sin(pi*.5*min(1.,v/.464))+.016*t+.089*edge+.038*d*cos(q*6.+.781),
             z+.017*cos(q*9.)-.137*edge*(1.-d)-.377*d+.006*cos(q*22.-v*7.))
    cloth=in_print(profile("Knee throw",cover,hold,82,67,None,.012),start,end)
    cloth.data.materials.append(piping)
    for poly in cloth.data.polygons:
        u,v=poly.index%82,poly.index//82
        if v in (59,61,64) or u in (3,5,76,78):poly.material_index=1



def clock_radio():
    # Three digits, a colon, four different readings from the source.
    hide("led_","dm_alarm","dm_pills","dm_brush","dm_box","dm_cream")
    radio=empty("8 Clock radio",(1.699,-.374,.861))
    radio.rotation_euler.z=-1.118
    charcoal=M("8 Graphite",(.014,.017,.021),rough=.303,spec=.416)
    disc=M("8 Black acrylic",(.003,.004,.006),rough=.169,spec=.486)
    lead=M("8 Wire",(.029,.029,.024))
    ivory=M("8 Dry transfer",(.42,.391,.359))
    sand=M("8 Rubber keys",(.074,.083,.094))
    box("8 Radio",(.358,.151,.162),(0.,0.,.079),charcoal,.013,parent=radio)
    box("8 Display",(.286,.014,.121),(-.014,-.076,.085),disc,.006,parent=radio)
    for x in (-.137,.137):
        for y in (.052,-.052):
            cylinder("8 Foot",.009,.012,(x,y,-.005),lead,14).parent=radio
    for j in range(8):
        z=.029+j*.016
        box("8 Grille",(.03,.011,.006),(.152,-.072,z),disc,.002,parent=radio)
    for i in range(27):
        box("8 Vent",(.004,.076,.002),(-.137+i*.0106,.022,.161),disc,.0006,parent=radio)
    for name,x in (("ALARM",-.132),("HOUR",-.084),("MIN",-.04),("SNOOZE",.071)):
        box("8 Key",(.131 if x>.02 else .038,.031,.011),(x,-.044,.163),sand,.004,parent=radio)
        print_on("8 Mark",name,(x,-.05,.169),.0076,ivory,(0,0,0),radio)
    print_on("8 Model","Q  U  A  R  T  Z    /    A L A R M",(-.019,-.0756,.014),.0082,ivory,parent=radio)
    # Dim, recessed segments remain faintly visible in the smoked lens.
    segment=[(0,.039,0),(.022,.02,1),(.022,-.02,1),(0,-.039,0),(-.022,-.02,1),
            (-.022,.02,1),(0,0,0)]
    digits=["abcdef","bc","abdeg","abcdg","bcfg","acdfg","acdefg","abc","abcdefg","abcdfg"]
    def led(name,x,z,w,h,seq):
        chip=M("8 LED "+name,(.062,.019,.016),rough=.26,emit=(.986,.374,.139),emit_strength=1.961)
        glow(chip,seq)
        box("8 Segment",(w,.0026,h),(x,-.084,z),chip,.0012,parent=radio)
    for i,x in enumerate((-.112,-.015,.056)):
        for j,(dx,dz,vertical) in enumerate(segment):
            seq=[]
            for (start,end),reading in zip([(1,80),(81,150),(151,209),(210,240)],("312","331","347","348")):
                on="abcdefg"[j] in digits[int(reading[i])]
                seq.extend([(start,3.7 if on else .013),(end,3.7 if on else .013)])
            led(str(i)+str(j),x+dx,.087+dz,.009 if vertical else .038,.033 if vertical else .009,seq)
    for i,z in enumerate((.072,.102)):
        led("colon"+str(i),-.061,z,.011,.009,[(f,2.64 if f%30<17 else .049)for f in range(1,242)])
    wire("8 Mains lead",[(1.748,-.271,.913),(1.878,-.243,.873),(1.897,-.196,.854),
         (1.924,-.096,.851),(1.894,-.018,.847),(1.903,.061,.749),(1.909,.026,.539)],.0042,lead)
    box("8 Book",(.249,.172,.027),(1.686,-.735,.866),M("8 Book",(.137,.073,.034)),.006,rot=(0,0,7))
    box("8 Pages",(.248,.173,.019),(1.685,-.735,.866),ivory,.003,rot=(0,0,7))
    print_on("8 Title","THE   SLEEP   BOOK",(1.675,-.719,.88),.018,ivory,(0,0,7))

