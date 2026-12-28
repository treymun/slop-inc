"""A votes handbill changes hands under the sash. Boston, late summer."""
from mathutils import Euler
from period8_tools import *
import tape_sets_hist_1919 as decor
from period8_street import bank_front, traffic, menswear, outfit
from period8_serge import patron, walking

BILL=V((-3.521,2.946,1.239))


def prepare(s):
    o=s["set_opts"]
    for k in ("carried","clones","crowd"):
        o.pop(k,None)
    o.update(y0=-6.,y1=43.,sun=3.7,sun_rot=[49,0,19],sun_soft=7.,fill=714,
             end_h=7.71,ambient=.631,sky_e=1.337,
             mist=dict(h=9.,d=.014,c=(.873,.844,.784)))
    s.update(ambient_scale=.793,light_scale=.783)
    # The editor pauses on a face in the crowd. The card passes to the
    # right of the lead marcher and stays with the spectator in the cut.
    ex=s["extras"]
    s["extras"]=ex[0:3]+[ex[4],ex[5]]
    for j,a in enumerate([s]+s['extras']):
        a.pop('reach',None)
        if j==5:
            menswear(a,.106)
        else:
            patron(a,[.682,.441,.599,.566,.147][j])
        actor(a,[7,2,15,3,12,17][j],["speak","calm","calm","speak","weak","still"][j],
              [(1,.16),(14+j,.446),(32-j,.127),(53+j,.438),(60,.297),
               (78,.168),(89,.381),(104,.09),(122,.112),(148,.312),(174,.121)],
              [(1,.017,.067),(17,-.407,.14),(44,.01,.067),(57,-.68,-.011),
               (72,-.816,-.166),(98,-.631,-.219),(116,-.644,.14),(136,.23,.119)],
              [16+j*5,39+j*3,79-j*4,103+j*9,153+j*4],hair=False,hat=True,tight_collar=True,
              lod="support" if j in (2,3,5) else "featured",
              gripR=[(1,.17),(75,.23),(128,.146)],gripL=[(1,.113),(41,.332),(129,.137)])
    a,b,c,d,r=s['extras']
    s.update(pos=[-2.989,7.,.004])
    a.update(pos=[.157,7.065,.006])
    b.update(pos=[-2.198,8.437,.003])
    c.update(pos=[-.694,8.768,.005])
    c["clips"][0]["from"]=5.27
    b["clips"][0]["from"]=2.648
    d.update(pos=[-4.087,2.877,.143],yaw=88)
    r.update(pos=[-4.851,8.865,.14],yaw=99)
    # Slightly open the gap beneath the pole as she turns out of line.
    for k,(p,side,sign) in enumerate(((s,"Left",1),(a,"Right",-1))):
        reach=[[f,dict(bone="Spine02",off=[sign*x,y,z]),1.] for f,x,y,z in
            [(1,.219,-.28,.034),(43,.256,-.316,.113),(72,.213,-.297,.096),
             (104,.26,-.349,.067),(132,.213,-.271,.03),(178,.234,-.301,.073)]]
        p["reach"]=[dict(bone=side+"ForeArm",keys=reach)]
        p["acting"]["grip"+side[0]]=[(1,.875),(59,.943),(122,.833),(178,.916)]
    bend(s,pose("Head","y",(1,3),(37,12),(52,-9),(72,-33),(91,-44),(115,-18),(144,19)),
         pose("Head","x",(1,-6),(32,0),(59,-5),(87,8),(104,13),(141,-8)),
         pose("Spine01","y",(1,0),(55,-4),(79,-13),(96,-17),(122,3)))
    bend(a,pose("Head","y",(1,-21),(27,-28),(56,4),(90,25),(147,0)))
    bend(b,pose("Head","y",(1,27),(46,-15),(77,-36),(112,-19),(133,6)))
    bend(c,pose("Head","x",(1,-7),(54,-2),(91,-18),(139,4),(180,-11)))
    bend(d,pose("Head","y",(1,34),(34,24),(57,16),(89,1),(113,-18),(126,-27),
               (143,-11),(160,0),(180,1)),
         pose("Head","x",(1,-11),(48,-5),(88,8),(117,-8),(140,1),(166,21),(180,12)),
         pose("Spine01","x",(1,-2),(78,11),(92,13),(106,7),(134,-4),(180,5)))
    bend(r,pose("Head","y",(1,39),(76,11),(106,-19),(141,-27),(162,9)))
    d["acting"].update(gaze=[(1,.761,.25),(42,.542,.36),(62,.311,.018),(91,.121,-.419),
                (113,-.61,.11),(132,-.601,.163),(143,-.17,-.069),(158,-.11,-.593),(173,.02,-.48)],
                beats=[(1,.111),(73,.211),(96,.12),(117,.019),(151,.44),(166,.611),(180,.347)],
                blink=[28,63,102,137,166],gripL=[(1,.08),(78,.027),(91,.021),(94,.083),(141,.066),(171,.053)])
    s["acting"]["gripR"]=[(1,.067),(86,.073),(95,.061),(101,.012),(115,.043),(136,.231)]
    def anchor(side):
        return list(BILL+V((side*.18,.057,-.003)))
    s['reach'].append(dict(bone="RightForeArm",keys=[
        [1,dict(bone="Spine02",off=[-.241,-.221,-.119]),.947],
        [33,dict(bone="Spine02",off=[-.219,-.247,-.154]),1.],
        [53,dict(bone="Spine02",off=[-.263,-.247,-.102]),1.],
        [68,dict(bone="Spine02",off=[-.326,-.303,.069]),1.],
        [78,dict(bone="Spine02",off=[-.427,-.258,.121]),1.],
        [89,anchor(1),1.],[98,anchor(1),1.],
        [104,dict(bone="Spine02",off=[-.369,.214,-.027]),1.],
        [111,dict(bone="Spine02",off=[-.321,.064,-.198]),.866],
        [127,dict(bone="Spine02",off=[-.251,-.1,-.277]),0.]]))
    d['reach']=[dict(bone="LeftForeArm",keys=[
        [1,[-4.15,3.081,1.104],0.],[54,[-4.019,3.078,1.047],.27],
        [72,[-3.811,3.142,1.107],.924],[85,[-3.744,3.053,1.201],1.],
        [92,anchor(-1),1.],[101,anchor(-1),1.],
        [120,[-3.829,2.973,1.132],.994],[131,[-3.861,2.983,1.113],1.],
        [148,[-3.808,2.934,1.307],1.],[159,[-3.748,2.947,1.373],1.],
        [172,[-3.742,2.951,1.391],1.],[180,[-3.791,2.955,1.356],1.]])]
    d["reach"].append(dict(bone="RightForeArm",keys=[
        [1,[-3.926,2.634,1.046],1.],[83,[-3.969,2.608,1.011],1.],
        [121,[-3.942,2.621,1.039],1.],[148,[-3.913,2.632,1.059],1.],
        [173,[-3.818,2.708,1.161],1.],[180,[-3.769,2.737,1.18],1.]]))
    directions(s,"A campaign filmer at the kerb abandons the view up the column for a handbill and stays with the woman who receives it.",
        [(1,"voices on brick and a measured double stamp of heels"),
         (18,"oak staffs tap as the silk catches a crosswind"),(39,"the first row calls out together"),
         (61,"the woman nearest the lens calls once to the woman on the kerb"),
         (77,"a sheet crackles in the wind"),(92,"fingers crease the handbill"),
         (100,"the first hand lets go"),(120,"a dress sweeps past the operator"),
         (142,"a held breath, voices moving past and behind"),(155,"reading the twice-folded sheet in silence")],
        cuts=[64,119],wear=.773,dye="amber")


def bill(a,d,n):
    corner=pivot("Open letter",BILL)
    ivory=layered("Newsprint",(.519,.426,.288),(.89,.762,.518),9,.008,.891)
    ink=L.mat("Printer's black",(.031,.013,.01),rough=.847)
    def p(x,z):
        return (x,.0024*sin(x*27+.76)+.001*abs(x*8.3),z)
    sheet=skin("Handbill",[[p((i-11)*.01,(k-8)*.009) for i in range(23)] for k in range(17)],ivory,corner)
    sheet.modifiers.new("Fibre","SOLIDIFY").thickness=.001
    # Stamp the same legend carried by the procession, then the
    # short rules of the local committee notice, on the curved sheet.
    for side in (-1,1):
        piece=skin("Handbill masthead",[[V(p(side*(i-11)*.008,.017+k*.051))+V((0,-.0022*side,0))
                   for i in range(23)] for k in (0,1)],decor.M_card("h19_banner_votes.png"),corner)
        uv(piece,23,2)
        for k in range(9):
            z=.013-.0083*k
            w=.094 if k in (0,8) else .076-.004*sin(k)
            for kx in (-1,1):
                if k in (0,8):
                    dashes=[V(p(kx*(.006+w*.89*i/8),z))+V((0,-.002*side,0)) for i in range(9)]
                    prop(rope("Rules",dashes,ink,.00057),corner)
                    continue
                # Broken lines of set type rather than parallel rules.
                for i in range(25):
                    seed=i*421+k*953+kx*4139
                    if seed%11<2 or (k==7 and i>12):
                        continue
                    x=kx*(.008+.0033*i)
                    y=p(x,z)[1]-.002*side
                    box("Type",(.0023+(seed%5)*.00018,.00038,.0031+(seed%7)*.00016),(x,y,z),ink,corner,edge=0.)
    angles=[]
    for f in range(1,n+1):
        theta,r,t=value([(1,(-14,14,-31)),(28,(-22,19,-19)),(54,(-11,16,-25)),
             (67,(-18,8,-12)),(79,(3,1,1)),(89,(0,1,0)),(96,(1,-3,0)),(100,(0,0,0)),
             (118,(4,-8,-24)),(131,(9,-7,-19)),(149,(4,4,-28)),(164,(-13,4,-58)),
             (177,(-6,3,-46))],f)
        theta+=1.679*sin(.686*f)
        matrix=Euler(tuple(map(radians,(theta,r,t)))).to_matrix()
        angles.append((f,matrix))
        # Both IK solvers share this anchor for seven frames. Beyond
        # either side of that interval the bill belongs to one hand.
        start=a["bp"]["RightHand"][f-1]+matrix@V((-.18,-.057,.003))
        end=d["bp"]["LeftHand"][f-1]+matrix@V((.18,-.057,.003))
        q=focus(start,end,min(1.,max(0.,(f-92)/6.)))
        key(corner,f,q,(theta,r,t))
    giver=[(f,1.,tuple(-frame.col[0]),tuple(frame.col[2])) for f,frame in angles if f<=98]
    giver.extend([(104,.94,(-.856,.161,-.386),(.104,.023,1.)),
                 (119,.68,(-.513,.251,-.741),(.023,-.132,1)),(132,0.,(-.291,-.227,-.952),(.112,-.09,1))])
    palm(a,"Right",giver)
    take=[(58,0.,(1.,-.04,-.17),(.03,.082,1.)),(81,.87,(1.,.02,.13),(.01,.097,1.))]
    take.extend([(f,1.,tuple(frame.col[0]),tuple(frame.col[2])) for f,frame in angles if f>=88])
    palm(d,"Left",take)
    return corner


def uv(piece,cols,rows):
    me=piece.data
    layer=me.uv_layers.new(name="Register")
    for loop in me.loops:
        j=loop.vertex_index
        layer.data[loop.index].uv=((j%cols)/(cols-1),(j//cols)/(rows-1))


def carry(a,b,n):
    """Hand centres at the two grips drive the poles and the actual
    ends of the fabric. The lettered centre has an independent ripple."""
    silk=decor.M_card("h19_banner_votes.png")
    lining=layered("Heading tape",(.182,.094,.034),(.423,.229,.071),5,.017,.691)
    wood=layered("Ash rods",(.117,.06,.014),(.434,.226,.079),7,.014,.764)
    brass=L.mat("Finials",(.443,.211,.063),rough=.377,metal=.85)
    ends=[]
    for i,(p,hand,off) in enumerate(((a,"LeftHand",-.043),(b,"RightHand",.043))):
        holder=pivot("Banner staff",(0,0,0))
        prop(rod("Long stave",(0,0,-.472),(0,0,1.583),.0157,wood),holder)
        for z in (-.462,.847,1.494,1.56):
            prop(L.cyl("Brass band",.019,.046,(0,0,z),brass,14),holder)
        prop(L.ball("Acorn",.036,(0,0,1.611),brass,2,(.938,.938,1.491)),holder)
        tip=[]
        for f in range(1,n+1):
            wrist=p["bp"][hand][f-1]+V((off,-.095,0))
            x,y=2.46*sin(.208*f+i*.921)+1.37,.83*cos(.102*f-1.93*i)-.18
            key(holder,f,wrist,(x,y,0.))
            tip.append(wrist+Matrix.Rotation(radians(y),3,"Y") @
                       Matrix.Rotation(radians(x),3,"X") @ V((0,0,1.477)))
        ends.append(tip)
    def wind(f):
        grid=[]
        for j in range(13):
            h=1.-j/12.
            row=[]
            for i in range(41):
                u=i/40
                p=ends[0][f-1].lerp(ends[1][f-1],u)
                p.z-=.594*h+.113*sin(pi*u)+.019*h*sin(7*pi*u-f*.139)
                p.y-=.213*sin(pi*u)*(.782+.321*sin(u*tau+f*.187))-.061*sin(17*u+.13*f+h)*h
                row.append(p)
            grid.append(row)
        return grid
    sheet=skin("Carry the claim",wind(1),silk)
    sheet.data.materials.append(lining)
    for polygon in sheet.data.polygons:
        if polygon.index//40 in (0,11):
            polygon.material_index=1
    uv(sheet,41,13)
    sheet.shape_key_add(name="Still")
    steps=list(range(1,n,3))+[n]
    for k in range(1,len(steps)):
        f=steps[k]
        shape=sheet.shape_key_add(name="Gust",from_mix=False)
        shape.data.foreach_set("co",[t for row in wind(f) for v in row for t in v])
        for t,v in ((steps[k-1],0),(f,1),(f+3,0)):
            shape.value=v
            shape.keyframe_insert("value",frame=t)
    sheet.modifiers.new("Edge","SOLIDIFY").thickness=.002

def vista(half,end,london):
    """Finish both shop levels, dormers and the factory across the
    junction. All pediments and reveals stand clear of the glass."""
    stone=layered("Front lintel",(.136,.113,.084),(.409,.368,.332),7,.017,.841)
    iron=L.mat("Blue stone",(.057,.063,.069),rough=.713)
    grime=layered("Gutter stains",(.053,.039,.031),(.189,.147,.096),7,.024,.731)
    gold=L.mat("Old lettering",(.561,.417,.206),rough=.46,metal=.49)
    wall=decor.M_card("h19_sash.png")
    for side in (-1,1):
        x=(half-.1)*side
        for j in range(9):
            y=-1.917+4.289*j
            if side<0 and y<8.5:
                continue
            for m in (-1,1):
                box("Pier",(.349,.219,3.851),(x,y+m*2.049,1.92),stone,edge=.02)
            box("Cornice",(.491,4.328,.167),(x-.069*side,y,3.32),stone)
            box("Fascia",(.243,4.14,.783),(x,y,2.963),grime)
            for q in (2.716,3.184):
                box("Lining",(.258,4.018,.024),(x-.064*side,y,q),gold)
            for i in range(-2,3):
                yc=y+i*.764
                box("Recess",(.114,.761,2.481),(x,yc,1.367),iron)
                decor.quad("Reflected window",.706,2.117,(x-.103*side,yc,1.467),wall,
                    rot=(90,0,-90*side))
            if j%3:
                box("Awning",(.894,4.112,.104),(x-.372*side,y,2.553),stone,rot=(0,-17*side,0))
                box("Dentils",(.089,4.117,.107),(x-.804*side,y,2.35),grime)
    for i in range(-4,5):
        for h in (1.953,4.617,7.116):
            decor.quad("Factory",1.161,1.887,(i*1.99,end-.017,h),wall,rot=(90,0,0))
    for h in (3.12,5.732,8.289):
        box("Copping",(17.813,.577,.223),(0,end-.123,h),stone,edge=.014)
    for j,x in enumerate((4.62,-1.176,-6.472)):
        y=end-6.21
        high=10.113+j*2.918
        L.cyl("Flue",.674,high,(x,y,high/2),grime,24,r2=.456)
        for h in (high-.528,high-.31):
            L.cyl("Flue band",.529,.15,(x,y,h),stone,24)
    if not london:
        for ob in bpy.context.scene.objects:
            if ob.name.startswith("sign_h19_sign_bank"):
                ob.location.x=-half+.363
                ob.location.z=3.18

def cut(s,scene,actors,n):
    a,b,d=[actors[k] for k in ("patient","extra0","extra3")]
    for who,side in ((a,"Left"),(b,"Right")):
        palm(who,side,[(1,1.,(0,-1,0),(0,0,1)),(n,1.,(0,-1,0),(0,0,1))])
    bill(a,d,n)
    for j,name in enumerate(("patient","extra0","extra1","extra2","extra3")):
        walking(actors[name],n,j,[(.794,.736,.617),(.591,.53,.482),(.714,.597,.431),
            (.436,.359,.286),(.137,.111,.093)][j],
            ("wide","cloche","boater","wide","cloche")[j],
            [(.373,.171,.044),(.155,.076,.011),(.437,.286,.063),(.237,.114,.041),False][j],
            (.239,.179,.151,.193,.184)[j])
        if j<4:
            principal(actors[name],j,scene,n)
    outfit(actors["extra4"],"boater",.106,3)
    traffic(723,4,43)
    bank_front(-7,5.971,3.821,-1)
    bank_front(-7,1.519,4.018,-1)
    palm(d,"Right",[(1,.92,(.37,.037,-.923),(.79,-.131,.321)),(83,.982,(.223,.031,-.908),(.98,-.21,.28)),
            (141,.976,(.417,.035,-.92),(.917,-.17,.39)),(174,.975,(.891,.236,.39),(-.121,-.123,.912))])
    carry(a,b,n)
    vista(7.,43.,False)
    panel((-2.194,-.07,2.173),(-2.81,3.124,1.491),73,2.41,(.974,.877,.686))
    panel((-4.945,.691,3.78),(-4.124,3.21,1.16),191,1.92,(1.,.831,.54))
    panel((-2.936,4.518,2.715),(-3.488,2.921,1.218),73,1.761,(.69,.821,1.))
    panel((-3.193,1.853,1.584),(-4.074,2.932,1.629),39,1.132,(1.,.837,.711))
    scene.view_settings.exposure=-.132
    def curb(f):
        if f<64:
            pos=value([(1,(-.989,-.819,1.019)),(63,(-1.436,-.931,1.195))],f)
            aim=value([(1,(-1.378,6.865,1.567)),(42,(-1.516,5.216,1.453)),(63,(-1.782,4.08,1.363))],f)
            return pos,aim,39 if f<30 else 39-(f-30)*.091,-.71+f*.011,a["bp"]["Head"][f-1]
        if f<119:
            pos=value([(64,(-2.908,1.32,1.23)),(118,(-3.05,1.409,1.167))],f)
            aim=value([(64,(-3.324,3.722,1.313)),(80,(-3.481,3.122,1.229)),
                       (96,tuple(BILL)),(118,(-3.563,2.871,1.24))],f)
            return pos,aim,48,-1.321,BILL
        pos=value([(119,(-2.681,1.186,1.425)),(166,(-2.937,1.462,1.514))],f)
        aim=value([(119,(-3.767,2.9,1.465)),(134,(-4.089,2.98,1.604)),(157,(-4.13,2.929,1.546)),
                   (180,(-4.097,2.991,1.581))],f)
        return pos,aim,53,.551,d["bp"]["Head"][f-1]
    operate(scene,n,curb,4.27,.711)


ROLL={"hi_suffrage":(prepare,cut)}

def support(rings,feet,margin):
    """Let each calf push out a broad fold of the cloth. In the
    march past, one toe rises nearly as high as the opposite calf.
    A circle about the ankle misses both the toe and its leading shin.
    Work on each side of the hem separately. Spread each displacement
    across neighbouring rows to retain the weight of the cloth."""
    import numpy as np
    before=rings.copy()
    for i,row in enumerate(rings):
        h=row[:,2].mean()
        if h>.817:
            continue
        q=np.clip((.827-h)/.477,.0,1.)
        row[:,0]+=(row[:,0]-row[:,0].mean())*.126*q
        # The angle at the knee travels faster than the interpolated
        # fabric. Fit a generous envelope, including the surrounding rows.
        p=feet[np.abs(feet[:,2]-h)<.109]
        if not len(p):
            continue
        cy=row[:,1].mean()
        cx=row[:,0].mean()
        for sign in (-1.,1.):
            use=(row[:,1]-cy)*sign>0.
            if use.sum()<3:
                continue
            xx,yy=(row[use,0]-cx),(row[use,1]-cy)*sign
            order=np.argsort(xx)
            px=p[:,0]-cx
            dy=(p[:,1]-cy)*sign-np.interp(px,xx[order],yy[order])
            peak=dy+margin
            active=peak>0.
            if not active.any():
                continue
            apart=np.abs(xx[:,None]-px[None,active])
            q=np.max(peak[active]*(np.clip(1.09-6.3*apart**2-.39*apart,0.,1.)),axis=1)
            row[use,1]+=sign*q*np.clip(yy/.118,.0,1.)
    d=rings-before
    d[1:-1]= .093*d[:-2]+.814*d[1:-1]+.093*d[2:]
    rings[:]=before+d


def principal(a,j,scene,n):
    import numpy as np
    skirt=bpy.data.objects["Pleated skirt"+(".%03d"%j if j else "")]
    graph=bpy.context.evaluated_depsgraph_get()
    def shoes(m):
        ob=m.evaluated_get(graph)
        coords=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
        ob.data.vertices.foreach_get("co",coords)
        matrix=np.array(ob.matrix_world)
        return coords.reshape(-1,3) @ matrix[:3,:3].T+matrix[:3,3]
    keys=skirt.data.shape_keys
    for i,k in enumerate(keys.key_blocks):
        f=min(n,i*5+1)
        if f>71:
            break
        samples=[]
        for u in range(max(1,f-3),f+4):
            scene.frame_set(u)
            # Evaluate motion relative to the centre of the pleats.
            shift=a["bp"]["Hips"][f-1]-a["bp"]["Hips"][u-1]
            samples.extend(shoes(m)+np.array(shift) for m in a["meshes"]
                    if m.type=="MESH" and len(m.data.vertices))
        feet=np.concatenate(samples)
        vals=np.empty(len(k.data)*3,dtype=np.float32)
        k.data.foreach_get("co",vals)
        support(vals.reshape(-1,48,3),feet,.046)
        k.data.foreach_set("co",vals)
    # The root moves continuously under the pleats, so interpolate the
    # position linearly as well as gathering and relaxing the folds.
    for curve in L._fcurves(keys.animation_data.action):
        for p in curve.keyframe_points:
            if p.co.x<66:
                p.interpolation="LINEAR"


def ranks():
    import numpy as np
    # In the long shot the following ranks are instanced walking cycles.
    # Drape their dresses across the same moving envelope as the leads.
    for ob in bpy.context.scene.objects:
        if not ob.name.startswith("In the ranks"):
            continue
        poses=[]
        for k in ob.data.shape_keys.key_blocks:
            vals=np.empty(len(k.data)*3,dtype=np.float32)
            k.data.foreach_get("co",vals)
            poses.append(vals.reshape(-1,3)[:308])
        for i,k in enumerate(ob.data.shape_keys.key_blocks):
            vals=np.empty(len(k.data)*3,dtype=np.float32)
            k.data.foreach_get("co",vals)
            p=vals.reshape(-1,3)
            # Two shoes, stockings and shins, then the ten rings from
            # hem to waist and a second two-ring strip of braid.
            cloth=p[308:508].reshape(10,20,3)
            support(cloth,np.vstack([poses[(i+j)%len(poses)] for j in (-1,0,1)]),.061)
            p[508:548]=cloth[1:3].reshape(-1,3)
            k.data.foreach_set("co",vals)

