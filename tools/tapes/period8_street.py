"""The three street reportages share a costumier and a building gang."""
from period8_tools import *
from period8_tailor import fit
import random


def felt(a,style,colour=.087,tip=-4,tilt=2,bow=0):
    """Size a brim round the new head postures. Felt tape, turned
    hem, band and trim carry the identity of each hat."""
    rig=a["arm"]
    top=rig.data.bones['Head'].head_local*rig.matrix_local.to_scale().x
    pivot_z={"boater":.161,"cloche":.149,"wide":.166,"cap":.157}.get(style,.162)
    root=bind(a,"Head","Milliner",top+V((0,-.027 if a['spec']['char']=='home' else -.057,pivot_z)))
    seat=prop(pivot("Brim",(0,0,0)),root)
    seat.rotation_euler=(radians(tip),radians(tilt),0)
    cream=style in ("boater","wide")
    warm=.88 if style=="homburg" else .96
    shade=(.852,.716,.51) if cream else (colour,colour*warm,colour*warm*.92)
    mat=layered("Felt "+style+str(colour),tuple(x*.51 for x in shade),shade,7,.008,.847,0.,.227)
    faced=layered("Band "+style+str(bow),(.013,.011,.009),(.116,.059,.023) if bow else (.029,.028,.023),5,.011,.439)
    thread=L.mat("Hat silk",(.321,.217,.102),rough=.49)
    seat.scale=(1.071,1.088,1.049)
    if style=="cap":
        rings("Peak band",[(.089,.102,-.013),(.097,.112,-.009),(.098,.114,.019),(.09,.107,.026)],mat,seat,48)
        rings("Tweed",[(.097,.113,.014),(.123,.14,.023),(.123,.143,.047),(.102,.12,.065),
            (.067,.084,.083),(.031,.045,.089),(.0,.0,.093)],mat,seat,48,
            lambda p,t,i:(p[0],p[1]-.039*sin(i*pi/7),p[2]+.01*sin(t+.18)))
        peak=skin("Peak",[[(.093*cos(t),-.103*sin(t),.0),(.1*cos(t),-.031-.101*sin(t),-.005),
            (.099*cos(t),-.058-.12*sin(t),-.021)] for t in (i*pi/28 for i in range(29))],faced,seat)
        peak.modifiers.new("Straw","SOLIDIFY").thickness=.005
        prop(L.ball("Clasp",.007,(0,-.005,.091),faced,2,(1.,1.,.6)),seat)
        return
    if style=="peaked":
        from period8_tunic import _cap
        cap=prop(pivot("Sergeant",(0,0,-.067)),seat)
        _cap(cap,6,mat)
        return
    radius={"homburg":.166,"bowler":.139,"cloche":.141,"boater":.162,"wide":.213}.get(style,.152)
    if style=="cloche":
        profile=[(.132,.148,-.023),(.118,.13,-.013),(.109,.123,.026),(.098,.113,.049),
            (.095,.101,.071),(.073,.084,.089),(.042,.046,.104),(.001,.001,.109)]
    elif style=="boater":
        profile=[(.098,.112,-.007),(.1,.114,.011),(.1,.114,.068),(.097,.112,.074),(.088,.101,.078),(.0,.0,.078)]
    elif style=="homburg":
        profile=[(.089,.109,-.006),(.104,.119,.017),(.094,.111,.085),(.089,.103,.096),
            (.076,.091,.093),(.055,.069,.088),(.0,.0,.076)]
    else:
        profile=[(.088,.102,-.003),(.102,.119,.016),(.101,.115,.053),(.093,.107,.079),
            (.076,.089,.094),(.054,.061,.106),(.03,.035,.11),(.001,.001,.112)]
    def turn(p,t,i):
        r=p[0]*p[0]+p[1]*p[1]
        if style=="cloche":
            return p[0],p[1],p[2]+.019*sin(2*t+.5)*max(0,1.-i*.25)+.013*max(0,-sin(t))*min(1.,r*196)
        if style=="homburg" and i>1:
            return p[0],p[1],p[2]-.026*pow(max(0.,-sin(t)),3.)*min(.95,3*r*29)
        return p
    rings("Crown",profile,mat,seat,56,turn)
    def curl(p,t,i):
        u=i/6.
        drop=.016 if style=="wide" else .026
        fold=(.024 if style in ("bowler","homburg") else .009)*u*u*cos(t)**2
        return p[0],p[1],-.002+fold+.019*u*sin(t+.2)*drop/.024
    if style!="cloche":
        rows=[(.088+(radius-.088)*j/6,.103+(radius-.087)*j/6,0) for j in range(7)]
        rim=rings("Brim",rows,mat,seat,60,curl)
        rim.modifiers.new("Stiffener","SOLIDIFY").thickness=.004
        prop(rope("Turned edge",[curl((radius*cos(t),(radius+.016)*sin(t),0),t,6)
            for t in (j*tau/60 for j in range(61))],faced if not cream else thread,.003),seat)
    bands=[(.106,.122,.001),(.106,.122,.006),(.103,.118,.029),(.101,.115,.032)]
    if style=="cloche":
        bands=[(.124,.136,.003),(.121,.131,.008),(.113,.126,.032),(.11,.124,.034)]
    rings("Hatband",bands,faced,seat,48)
    if style in ("cloche","wide","boater") or bow:
        side=1 if bow in (1,3) else -1
        for k in range(4):
            t=tau*k/4
            leaf=prop(L.ball("Rosette",.018,(side*.115,.017*sin(t),.021+.013*cos(t)),faced,2,(.47,.83,1.43)),seat)
            leaf.rotation_euler.x=t
        prop(L.ball("Pin",.009,(side*.124,0,.02),thread,3),seat)


def outfit(a,style,tone,j):
    fit(a,tone,j)
    if style:
        felt(a,style,tone*.671,2-j%9,-2+j%6,j%4)


def menswear(c,shade):
    c["outfit"]=dict(paint=dict(arms=[shade,shade*.971,shade*.94],
        legs=[shade*.728,shade*.716,shade*.69],torso=[shade,shade*.928,shade*.83]))


def bank_front(x,y,width,side=1):
    """Add depth at street level. Separate transom panes look into
    a recessed shop. The sash, flagstone and printed name survive."""
    oak=layered("Varnished shop",(.026,.014,.008),(.163,.076,.028),7,.011,.492,.024)
    dark=layered("Chipped trim",(.016,.014,.012),(.078,.058,.033),5,.018,.721)
    pane=L.mat("Old plate glass",(.027,.034,.033),rough=.34,metal=.274)
    curtain=layered("Cotton shade",(.212,.193,.149),(.493,.438,.322),9,.018,.83)
    cast=layered("Brasswork",(.104,.067,.033),(.539,.312,.147),5,.022,.384,.79)
    stone=layered("Keystone",(.14,.126,.091),(.382,.324,.231),5,.02,.83)
    x=x-.144*side
    for k in range(4):
        y0=y+width*(k-1.5)/4
        w=width/4
        box("Door",(.082,w-.061,2.317),(x+.032*side,y0,1.312),oak,edge=.011)
        for t in (-.5,.5):
            box("Mullion",(.163,.111,2.241),(x,y0+w*t,1.317),dark,edge=.006)
        for z in (.427,2.391):
            box("Cill",(.146,w,.083),(x,y0,z),dark)
        for t in (-1,1):
            box("Transom",(.017,w*.383,.294),(x-.031*side,y0+w*.21*t,2.151),pane)
            box("Shade",(.012,w*.37,.093),(x-.048*side,y0+w*.21*t,2.259),curtain)
        box("Door light",(.026,w-.216,1.093),(x-.017*side,y0,1.43),pane)
        box("Door panel",(.021,w-.32,.288),(x-.037*side,y0,.675),dark)
        box("Door centre",(.021,w-.407,.213),(x-.048*side,y0,.676),oak)
        box("Glazing bar",(.042,.024,1.1),(x-.052*side,y0,1.44),dark)
        box("Glazing bar",(.042,w-.09,.031),(x-.057*side,y0,1.44),dark)
        if k in (1,2):
            p=V((x-.136*side,y0+(.38*w if k==1 else -.38*w),1.171))
            rod("Pull",p+V((0,0,-.114)),p+V((0,0,.114)),.018,cast)
            for v in (-.112,.112):
                rod("Brace",p+V((0,0,v)),p+V((.148*side,0,v)),.011,cast)
        else:
            box("Shade",(.024,w-.137,.358),(x-.07*side,y0,1.788),curtain)
    for d in (-1,1):
        q=y+d*(width/2+.131)
        box("Stone pier",(.436,.328,2.986),(x,q,1.633),stone,edge=.011)
        for k in range(8):
            box("Quoin",(.493,.359,.272),(x,q,.363+k*.347),stone,edge=.019)
    box("Lintel",(.511,width+.673,.16),(x,y,2.501),oak)
    box("Flashing",(.596,width+.837,.091),(x,y,2.581),stone)
    box("Sign fascia",(.107,width+.568,1.17),(x,y,3.157),dark)
    for h in (3.821,3.881):
        box("Moulding",(.62,width+.904,.072),(x,y,h),stone,edge=.013)
    for i in range(20):
        dy=width*(i-9.5)/19
        box("Dentil",(.366,.122,.093),(x-.146*side,y+dy,3.739),stone,edge=.012)


def traffic(seed,half,extent,clear=None):
    """Recut the skyline and window level beyond the moving crowd."""
    rng=random.Random(seed)
    washed=layered("Rustication",(.141,.119,.084),(.426,.388,.287),6,.013,.882)
    iron=layered("Gutter",(.014,.021,.023),(.084,.073,.046),4,.014,.64,.21)
    wire=L.mat("Black copper",(.024,.018,.011),rough=.613)
    trim=layered("War stock",(.049,.044,.034),(.302,.234,.173),5,.014,.821)
    for d in (-1,1):
        face=d*(half+3.)
        for i in range(4):
            y=.911+i*9.316+.527*d
            for z in (3.664,6.663):
                box("String course",(.132,9.32,.123),(face-.065*d,y,z),washed)
            x=face-.106*d
            if i==0:
                continue
            rod("Downpipe",(x,y,9.3),(x,y,.25),.044,iron)
            for z in (.59,1.732,3.191,5.534,8.022):
                L.cyl("Gully",.058,.071,(x,y,z),iron,18)
        for i in range(4):
            y=4.061+8.348*i+d*2.319
            if clear and clear[0]==d and clear[1] < y < clear[2]:
                continue
            x=(half+1.812)*d
            rod("Wire post",(x,y,.11),(x,y,6.117),.048,trim,.037)
            rod("Crosshead",(x-.54,y,5.731),(x+.54,y,5.731),.031,iron)
            for k in (-1,1):
                u=x+k*.46
                L.cyl("Insulator",.039,.167,(u,y,5.81),washed,16)
                line=[(u,y+t*8.348,5.864-.315*sin(t*pi)) for t in (a/18 for a in range(19))]
                rope("Wire",line,wire,.006)
    for j in range(7):
        p=(-3+j)*4.7+rng.uniform(-.35,.35)
        h=rng.uniform(7.5,16.)
        box("Background block",(4.96,9.,h),(p,extent+8.46+1.527*cos(j),h/2),trim if j%2 else washed)
        box("Coping",(5.117,9.091,.218),(p,extent+8.46+1.527*cos(j),h),washed)
        if j%2:
            L.cyl("Chimney",.341,rng.uniform(4.112,11.7),(p+.811,extent+7.36,h),trim,14)
    return washed,iron
