"""A small semi. Everything moves in the draft from the opening over the sink."""
from modern8_bed import *


def garden(outlet,span,height,day=1.,bearing=0.,summer=False,late=False):
    # Remove actual set wall and patch around the sill. Outside the room
    # a low bank of trees occludes a directional source as the wind lifts it.
    x,y,z=outlet
    shell=bpy.data.objects["wall_back"]
    cx,cy,cz=shell.location
    dx,dy,dz=shell.dimensions*.5
    m=shell.active_material
    hide("wall_back")
    l,r=x-span*.5,x+span*.5
    b,t=z-height*.5,z+height*.5
    for a,c,h,g in ((cx-dx,l,cz-dz,cz+dz),(r,cx+dx,cz-dz,cz+dz),(l,r,cz-dz,b),(l,r,t,cz+dz)):
        box("8 Render",(c-a+.003,2*dy,g-h+.003),((a+c)*.5,cy,(h+g)*.5),m,0.)
    # Outside flashing overlaps the film set's seams right through the lintel.
    box("8 Lintel",(2*dx+.32,.132,.37),(cx,cy+.061,cz+dz-.124),m,0.)
    for off in (-1,1):
        box("8 Flashing",(.193,.149,2*dz+.25),(cx+off*(dx-.054),cy+.068,cz),m,0.)
    sky=M("8 Sky",(.72,.843,.976),emit=(.73,.837,1.) if not late else (.14,.193,.39),
          emit_strength=day*4.9)
    box("8 Beyond the garden",(82,.02,53),(x,y+7.8,z),sky,0.)
    palette=[(.171,.265,.053),(.287,.398,.103),(.478,.415,.071),(.16,.219,.093),(.31,.31,.042)]
    mats=[M("8 Willow "+str(j),v,emit=v,emit_strength=day*.52) for j,v in enumerate(palette)]
    bark=M("8 Smooth bark",(.068,.041,.025),rough=.674)
    rng=Random(8711)
    for j in range(9):
        angle=1 if j&1 else -1
        d=.861+.29*j
        bottom=V((x+(1.+.081*j)*angle-bearing*d,y+d,z-1.9))
        root=empty("8 Branch",bottom)
        phase=rng.random()*tau
        ampl=(.11 if summer else .031)*rng.uniform(.55,1.3)
        key(root,"rotation_euler",[(f,(.02*cos(phase+f*.083),
            ampl*(.58*sin(f*.067+phase)+.24*sin(f*.156+phase)+.3*cos(f*.09)),0)) for f in range(1,225,5)])
        tip=-angle*rng.uniform(.26,2.1)
        crown=V((tip,.11,rng.uniform(1.7,2.67)))
        out=V((-angle*.74,-.53,.37))
        arm=lambda t:crown*t+out*(sin(pi*t)*.49)
        wire("8 Fork",[arm(k/8) for k in range(9)],.013,bark,root)
        verts,faces,colors=[],[],[]
        for k in range(13):
            stem=arm(.49+.5*k/13)
            delta=V((rng.uniform(-.68,.68),rng.uniform(-.54,.54),rng.uniform(-.21,.53)))
            arc=lambda p:stem+delta*p+V((.04*sin(p*7),0,.062*sin(pi*p)))
            wire("8 Spur",[arc(m/7) for m in range(8)],.0033,bark,root)
            for m in range(19):
                a=rng.random()*tau
                sprig=arc((m+1)/19)
                reach=rng.uniform(.085,.166)
                q=V((cos(a),sin(a),rng.uniform(-1.,.324))).normalized()*reach
                right=q.cross(U).normalized()*reach*.23
                p=len(verts)
                verts.extend([sprig,sprig+q*.32-right,sprig+q*.4+U*.014,sprig+q*.42+right,
                              sprig+q*.79+right*.61,sprig+q-U*.02,sprig+q*.76-right*.53])
                faces.extend([tuple(p+v for v in face) for face in ((0,1,2),(0,2,3),(1,6,5,2),(2,5,4,3))])
                colors.extend([rng.randrange(5)]*4)
        bush=H.mesh_from("Willow",verts,faces,mats[0],True)
        bush.parent=root
        for m in mats[1:]:bush.data.materials.append(m)
        bush.data.polygons.foreach_set("material_index",colors)


def cookery(tid):
    """Amber evening and nearly-blue breakfasts at the same sink."""
    late=tid=="sy_haem_shock"
    warm=tid=="sy_sweating"
    tap=tid=="tx_water"
    hide("kwin_glass","swan_tap","tap","spout","dm_net","dm_kettle","dm_teatowel","fridge_h","kclock",
         "cab_knob","fridge_note","cab_door_line")
    garden((-.3,1.9,1.55),1.,.8,.312 if late else 1.174,.57 if warm else -.29,False,late)
    agate=M("8 Cabinet",(.242,.116,.067),tex="wood.png",tile=.87,rough=.489)
    bronze=M("8 Fluted handle",(.36,.186,.049),metal=.794,rough=.306)
    lin=cotton("Starch",True)
    jam=W.cloth("8 Red ribbon",(.24,.023,.013))
    for count,y,z,step,x0 in [(2,1.537,1.8,.458,-1.65),(1,1.537,1.8,.626,.667),(5,1.288,.47,.577,-1.602)]:
        for k in range(count):
            x=x0+k*step
            box("8 Door",(step-.014,.028,.661),(x,y,z),agate,.0084)
            for off in (-1,1):
                box("8 Chamfer",(.024,.012,.526),(x+off*(step/2-.064),y-.018,z),agate,.0056)
                box("8 Chamfer",(step-.116,.012,.024),(x,y-.018,z+.264*off),agate,.0056)
            u=x+(-1 if k%2 else 1)*(step*.5-.064)
            v=z+(-.16 if z>1 else .175)
            if u<-1.332 and z<1:continue
            wire("8 Fluted handle",[(u,y-.023,v+a) for a in [-.071]]+
                 [(u,y-.056,v-.051),(u,y-.056,v+.051),(u,y-.023,v+.071)],.009,bronze)
    rod("8 Hook",(-1.361,1.222,.759),(-1.001,1.222,.759),.009,bronze)
    for px in [-1.361,-1.001]:
        rod("8 Hook",(px,1.222,.759),(px,1.286,.759),.0112,bronze)
    tea=ruffle("8 Dishcloth",-1.194,1.215,.769,.242,.46,lin,5,.011,.021,17)
    tea.data.materials.append(jam)
    for p in tea.data.polygons:
        if p.index//64 in (1,2,21,23):p.material_index=1
    key(tea,"rotation_euler",[(j,(-.038+.068*sin(j*.117)-.046*cos(j*.19),.01*sin(j*.13),0)) for j in range(1,218,4)])
    wire("8 Swans neck",[(-.30,1.773,.927),(-.30,1.773,1.147),(-.3,1.732,1.282),(-.30,1.607,1.32),
                           (-.3,1.496,1.29),(-.3,1.47,1.241)],.013,steel())
    for y,z,r,h in ((1.773,.959,.031,.062),(1.773,.998,.029,.014),(1.47,1.244,.017,.024)):
        cylinder("8 Tap",r,h,(-.30,y,z),steel(),28)
    rod("8 Handle",(-.30,1.77,.99),(-.218,1.753,1.024),.012,steel())
    rod("8 Grip",(-.21,1.75,.976),(-.218,1.753,1.072),.009,bronze)
    # A fridge marked in February, March and April. The departure date
    # gets crossed out. The same pair of tomatoes hold the cards down.
    card=M("8 Envelope",(.8,.694,.495),rough=.81)
    berry=M("8 Magnet",(.51,.014,.009),rough=.263)
    ink=M("8 Ink",(.022,.053,.114),rough=.72)
    if late or tap:
        box("8 April",(.002,.352,.282),(1.891,0,1.411),card,.0004)
        print_on("8 Calendar","A P R I L    1 9 9 7",(1.889,0,1.505),.022,berry,(90,0,-90))
        print_on("8 Calendar","       1     2     3     4     5     6\n7     8     9   10   11   12   13\n14   15   16   17   18   19   20\n21   22   23   24   25   26   27\n28   29   30                       ",(1.889,0,1.387),.021,ink,(90,0,-90))
        ring("8 Circle",(1.887,.08 if tap else -.118,1.437 if tap else 1.409),.019,.0012,berry,(1,0,0))
    wire("8 Pull",[(1.173,1.156,1.119),(1.173,1.084,1.094),(1.173,1.084,.786),(1.173,1.156,.759)],
         .015,steel())
    for j,(x,z,title) in enumerate([(1.597,1.484,"CANAL   •   ROUTE   6"),(1.619,.908,"POST OFFICE")]):
        root=empty("8 Note",(x,1.143,z))
        root.rotation_euler.y=-.166+.21*j
        box("8 Fold",(.242,.004,.144),(0,0,0),card,.0016,parent=root)
        print_on("8 Stationery",title,(0,-.0022,.038),.016,ink,parent=root)
        print_on("8 Schedule","THU    7.15\nFRI     1.30\nSUN   12.00" if not j else "19   M A R\n\n2   PACKETS",
                (0,-.0022,-.019),.014,ink,parent=root)
        if late or tap:
            rod("8 Postponed",(-.064,-.0026,-.046),(.053,-.0026,.007),.0014,berry,parent=root)
        sphere("8 Tomato",(-.088,-.012,.05),.023,berry,(1,.58,.96),root)
    # Soft fill and a moving shaft through the branches. The practical under
    # the counter gives the fall its only warm source.
    if late:
        bounce((-.304,1.793,1.642),(.357,.395,1.21),(.241,.419,1.),78.,.741,True)
        bounce((.685,1.412,1.416),(.31,.913,.98),(1.,.543,.219),35.,.462,True)
    else:
        tint=(1.,.674,.31) if warm else (1.,.816,.571)
        sun=bounce((-2.37 if warm else 1.73,5.594,2.907),
              (-.367,1.901,1.56),tint,3270. if warm else 2220.,.192,True)
        bounce((-.32,1.771,1.78),(.29,.31,1.03),(.645,.831,1.),48.,.642)
    if not tap:
        kettle()


def kettle():
    cast=M("8 Blue enamel",(.034,.134,.143),rough=.213,metal=.42)
    alloy=steel()
    x,y=.68,1.589
    root=empty("8 Kettle",(x,y,.93))
    body=rail("8 Enamel",[(0,0,z,r,r) for z,r in ((.001,.093),(.012,.107),(.039,.11),
              (.104,.094),(.118,.087),(.147,.068),(.151,.067))],cast,38)
    body.parent=root
    wire("8 Handle",[(-.091,0,.073),(-.105,0,.198),(-.052,0,.24),(.055,0,.24),(.105,0,.201),(.091,0,.073)],
         .013,rubber(),root)
    rod("8 Whistle",(0,-.08,.071),(0,-.155,.163),.027,alloy,20,.017,root)
    ring("8 Lip",(0,-.155,.163),.017,.0024,alloy,(0,-.75,.92),root)
    ring("8 Rim",(0,0,.027),.11,.003,alloy,parent=root)
    lid=empty("8 Boiling")
    lid.parent=root
    sphere("8 Lid",(0,0,.151),.067,alloy,(1,1,.224),lid)
    sphere("8 Handle",(0,0,.177),.019,rubber(),(1,1,.8),lid)
    key(lid,"location",[(f,(0,0,.0027*abs(sin(f*.785))*exp(-((f-36)/17.)**2))) for f in range(1,80)])

