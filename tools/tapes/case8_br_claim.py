"""ANOTHER LAP • São Paulo baggage office, belt two.

Two camera heads on a common claim feed. The little ID photographs are
projected from the performer's actual head at two ages, down to the blink
that foils every school photograph. No separate photograph files needed.
"""
from case8_visual import *
from random import Random
from math import exp,atan2,sqrt
import numpy as np

BIA=6
CUT="ponytail01"


def portrait(older):
    """Soft-flash, depth-tested ID print. Rasterise the face, brows, lashes
    and hair against a mottled studio roll. Use the same topology and
    closure on both prints to retain the asymmetrical eyes and smile."""
    import cast8 as C
    import cast_geo8 as G
    actor=BIA
    ethnic,age,face,amount,jaw,_,_,_=G.CAST[actor]
    raw,skin,*_=G.shape(actor,True)
    if older:
        # Apply the matching age morph, preserving jaw, iris and face choices.
        base="macrodetails/"+ethnic+"-female-"
        raw=raw+(.99-age)*(G.target(base+"old")-G.target(base+"young"))
        skin=G.texture("skins/old_"+ethnic+"_female")
    raw=raw+C.unit("eye-*-closure")*1.06+C.unit("mouth-open")*.012
    center=G.point(raw,"head")
    basis=np.array(ry(-4.)@rz(6.))
    w,h=320,384
    yy,xx=np.mgrid[:h,:w]
    u=(xx-w/2)/w;v=(yy-h*.5)/h
    d=np.full((h,w),-np.inf)
    img=np.zeros((h,w,4),dtype=np.float32)
    img[:,:,:3]=np.array([.137,.286,.389])*(1.3-(u*u+v*v))[:,:,None]
    img[:,:,3]=1
    def stamp(xyz,faces,uv,texture,layer):
        # Per-corner UVs, per-vertex normals, nearest depth. Work at
        # twice the largest projected footprint on the conveyor camera.
        coords=xyz@basis.T
        nrm=np.zeros_like(coords)
        loops=[];tri=[];k=0
        for face in faces:
            for i in range(1,len(face)-1):
                tri.append((face[0],face[i],face[i+1]))
                loops.append((k,k+i,k+i+1))
            k+=len(face)
        tri=np.array(tri);loops=np.array(loops)
        a,b,c=coords[tri].transpose(1,0,2)
        normal=np.cross(b-a,c-a)
        for side in range(3):np.add.at(nrm,tri[:,side],normal)
        nrm/=np.maximum(1e-9,np.linalg.norm(nrm,axis=1))[:,None]
        px=np.column_stack((coords[:,0]*w/.253+w*.5,coords[:,2]*w/.253+h*.467,-coords[:,1]))
        uv=np.asarray(uv)
        tex=bpy.data.images.load(texture,check_existing=True)
        tw,th=tex.size[:]
        values=np.empty(tw*th*4,dtype=np.float32)
        tex.pixels.foreach_get(values)
        if not tex.users:bpy.data.images.remove(tex)
        values=values.reshape((th,tw,4))
        screen=px[tri]
        lo=np.floor(screen[:,:,:2].min(axis=1)).astype(int)
        hi=np.ceil(screen[:,:,:2].max(axis=1)).astype(int)
        lo=np.maximum(lo,0);hi=np.minimum(hi,np.array((w,h)))
        span=np.maximum(0,hi-lo)
        count=span[:,0]*span[:,1]
        # Vectorised barycentrics over small batches of triangles.
        for start in range(0,len(tri),3072):
            interval=np.arange(start,min(start+3072,len(tri)))
            index=np.repeat(interval,count[interval])
            off=np.arange(len(index))-np.repeat(np.cumsum(count[interval])-count[interval],count[interval])
            x=lo[index,0]+off%span[index,0]
            y=lo[index,1]+off//span[index,0]
            p,q,r=screen[index].transpose(1,0,2)
            dx=x-p[:,0];dy=y-p[:,1]
            ax=q[:,0]-p[:,0];ay=q[:,1]-p[:,1]
            bx=r[:,0]-p[:,0];by=r[:,1]-p[:,1]
            det=ax*by-ay*bx
            det[abs(det)<1.e-10]=1.e-10
            b=(dx*by-dy*bx)/det;c=(ax*dy-ay*dx)/det;a=1-b-c
            inside=(np.minimum(np.minimum(b,c),a)>=-1.e-7)
            bary=np.column_stack((a,b,c))[inside]
            x=x[inside];y=y[inside];index=index[inside]
            if len(x)==0:continue
            z=(screen[index,:,2]*bary).sum(axis=1)
            coords_uv=(uv[loops[index]]*bary[:,:,None]).sum(axis=1)
            colors=values[np.clip((coords_uv[:,1]*th).astype(int),0,th-1),np.clip((coords_uv[:,0]*tw).astype(int),0,tw-1)]
            norm=(nrm[tri[index]]*bary[:,:,None]).sum(axis=1)
            lit=np.maximum(0.,norm@np.array((-.327,-.832,.433)))
            edge=np.maximum(0.,norm@np.array((.741,.566,.311)))
            flash=.409+lit*.921+edge*.31
            rgb=colors[:,:3]
            if layer=="hair":
                grey=(np.maximum(0,rgb.mean(axis=1))**.47)[:,None]
                rgb=(grey*.427+.102)*np.array([1.,1.,.951]) if older else rgb*np.array([.231,.149,.133])
            elif layer in ("brow","lash"):
                rgb=rgb*(.395 if older else .106)
            else:
                rgb=rgb*np.array([.989,.725,.543])
                if older:rgb=rgb*.773+.011
            rgb=rgb*flash[:,None]
            valid=(z>=d[y,x])&(colors[:,3]>.29)
            order=np.where(valid)[0]
            order=order[np.argsort(z[order])]
            img[y[order],x[order],:3]=rgb[order]
            d[y[order],x[order]]=z[order]
    vtx=G.xyz(raw-center)
    front=np.zeros(len(vtx),dtype=bool)
    front[G.GROUP["body"]]=True
    front&=(vtx[:,2]>-.18)&(np.linalg.norm(vtx[:,:2],axis=1)<.222)
    ids,faces,uv=G.subset(front)
    stamp(vtx[ids],faces,uv,skin,"skin")
    for layer,kind,name in (("brow","eyebrows","eyebrow003"),("lash","eyelashes","eyelashes01"),("hair","hair",CUT)):
        name=kind+"/"+name
        fit,faces,uv=G.piece(name+"/"+name.split("/")[-1])
        stamp(G.xyz(fit(raw)-center),faces,uv,G.texture(name),layer)
    # Same dark blouse collar and warm white photo border on each pass.
    blouse=v<(-.291-.049*np.abs(u)-.09*np.exp(-(u/.21)**2))
    img[blouse,:3]=np.array([.011,.027,.061])
    trim=blouse&(v>(-.3-.049*np.abs(u)-.09*np.exp(-(u/.21)**2)))
    img[trim,:3]=np.array([.791,.712,.436])
    img[:,:,:3]=np.clip(np.maximum(.001,img[:,:,:3])**1.29*.752+.002+np.random.default_rng(4176).normal(0.,.0042,(h,w,1)),0.,1.)
    out=bpy.data.images.new("Claim print • "+("second" if older else "first"),width=w,height=h,alpha=True,float_buffer=True)
    out.pixels.foreach_set(img.ravel())
    out.update()
    return out


BELT=.552
OFFSET=-.352
ROOF=.268


def prepare(tid,s):
    who=dict(identity=BIA,outfit="cardigan",cut=CUT,dye=1,tight_collar=True,
        expression="dread",beats=[[1,.166],[18,.235],[39,.249],[59,.495],[76,.52],[120,.284],
            [134,.67],[151,.841],[186,.79],[237,.64],[269,.772],[282,.64]],
        gaze=[[1,-.739,-.245],[21,-.431,-.486],[39,-.103,-.67],[56,-.043,-.63],[110,.211,-.717],
           [133,.535,-.144],[139,.595,-.22],[146,-.56,.07],[155,-.52,.22],[204,-.39,-.3],[265,.05,-.73]],
        blink=[14,34,53,77,113,128,149,189,208,244,268],
        gripL=[[1,.18],[54,.31],[112,.11],[144,.39],[164,.22],[251,.23]],
        gripR=[[1,.148],[23,.21],[38,.155],[43,.667],[59,.667],[70,.322],[91,.145],
          [117,.266],[135,.078],[150,.05],[166,.163],[248,.25]])
    cues=[[1,"Belt two, baggage plates clattering, arrivals concourse"],[13,"Roller squeak"],
       [31,"Soft case brushes guide"],[43,"Webbing catches in Bia's hand"],[60,"Belt slows at scan head"],
       [63,"Under the document lamp"],[94,"Tag taps the zip pull"],[115,"Belt starts up"],
       [126,"Back in the hall, Bia's sharp breath"],[139,"Case drifts away"],
       [159,"Second circuit, baggage camera"],[174,"Tagged telephone buzzes against the yellow case"],
       [194,"Second ring, close against fabric"],[221,"Fluorescent lamp contact"],
       [236,"Phone buzzes again"],[271,"Metal belt clacks, no answer before cut"]]
    set_up(s,stage,"home",who,"cctv","Two passes at São Paulo arrivals. The belt camera reads GRU 4176 twice. Bia blinks through each print.",
       cues,camera="GRU  /  02",cuts=[63,126,159],packet=158,wear=.57,pickup=.86,date=s["case8"]["date"])
    s["vhs"].update(violence=.097)


def hall(rng):
    global TRACK
    terrazzo=noise_mat("Airport marble",(.289,.297,.266),(.656,.693,.731),21,.246,.134,(1.,.57,1.),.00044)
    seat=noise_mat("Blue steel",(.03,.064,.149),(.073,.218,.379),26,.34,.62,(.48,1,1),.00019)
    dark=solid("Overhead",(.004,.012,.022),.339,.16)
    yellow=lamp("Sign amber",(.877,.541,.082),1.45)
    glass=lamp("Glass facade",(.281,.492,.584),1.38)
    box("Concourse",(19.,22.,.167),(0,4.,-.0835),terrazzo,.01)
    box("Sky",(21.,.153,7.),(.0,7.512,3.),glass,.009)
    for i in range(-7,8):
        x=i*1.031
        box("Return pier",(.071,.249,5.),(x,6.984,2.498),M.brushed,.008)
        box("Apron joint",(.006,11.47,.002),(x+.321,4.878,.0),M.powder,0)
    for z in (.95,1.83,2.71):
        box("Mullion",(19.,.263,.061),(0.,6.96,z),M.brushed,.011)
    for i in range(10):
        x=(i-4)*.557+.053
        box("Waiting seat",(.542,.459,.069),(x,2.764,.476),seat,.034)
        box("Seat back",(.542,.08,.519),(x,2.989,.721),seat,.034,(-11,0,0))
        rod("Cantilever",(x,2.84,.01),(x,2.655,.471),.028,M.brushed)
        rod("Armrest",(x-.264,2.535,.671),(x-.264,2.969,.671),.023,M.chrome)
        rod("Foot",(x,2.55,.042),(x,3.084,.042),.027,M.chrome)
    for x in (-1.997,1.813):
        rod("Column",(x,2.1,0),(x,2.1,3.87),.212,M.brushed,32)
        rod("Painted band",(x,2.1,1.1),(x,2.1,1.26),.216,M.ochre,32)
        rod("Canopy lamp",(x,2.1,2.881),(x,2.1,2.983),.251,M.pale,32)
    for i in range(4):
        y=.715+i*1.674
        box("Luminaire",(6.324,.334,.082),(.19,y,2.611),M.tube,.019)
        box("Coaming",(6.792,.361,.07),(.111,y,2.679),M.brushed,.013)
    for x in (-1.133,-.441):
        rod("Hanger",(x,.819,1.769),(x,.819,2.81),.016,M.brushed)
    # Only the number and the bilingual belt label need to read beyond the glass.
    box("Indicator",(.976,.094,.359),(-.777,.807,1.713),dark,.021)
    box("Bay",(.261,.014,.298),(-1.112,.751,1.713),yellow,.006)
    text("2",(-1.112,.742,1.713),.409,M.black,(90,0,0),"Barlow-Bold")
    text("BAGAGEM",(-.632,.755,1.769),.158,M.pale,(90,0,0),"Barlow-Bold")
    text("BAGGAGE",(-.646,.755,1.632),.114,yellow,(90,0,0),"Barlow-Medium")
    for x in (1.111,2.309):
        rod("Queue",(x,1.324,0.),(x,1.324,1.148),.025,M.chrome)
        sphere("Cap",(x,1.324,1.149),(.037,.037,.04),M.brass)
        rod("Base",(x,1.324,.003),(x,1.324,.061),.139,M.gasket,32)
    hose("Velvet cord",M.red,.019,[(1.111,1.324,1.073),(1.705,1.324,.952),(2.309,1.324,1.073)])
    # A low apron beyond the exit windows, in a different plane
    # than the passenger seating.
    distant=lamp("Apron haze",(.104,.222,.28),1.11)
    rim=lamp("Horizon edge",(.207,.274,.305),.96)
    for x in (-4.633,-3.287,-1.866,1.658,3.076,4.676):
        height=1.022+abs(.491*sin(x*1.48))
        box("Terminal",(1.349,.317,height),(x,7.278,height*.5),distant,.024)
        box("Eaves",(1.373,.362,.066),(x,7.267,height+.014),rim,.008)
        for j in range(7):
            tint=(M.pale if j%2 else M.amber) if rng.random()<.19 else rim
            box("Service window",(.117,.018,.212),(x+(j-3)*.161,7.109,height-.219),tint,.006)
    for x,h in ((-2.382,2.311),(2.27,2.046),(4.13,2.214)):
        rod("Apron pole",(x,7.119,.0),(x,7.119,h),.021,distant)
        box("Apron rail",(.526,.078,.038),(x,7.1,h),distant,.006)
        for j in range(3):box("Morning lights",(.077,.042,.061),(x+(j-1)*.177,7.078,h-.046),M.pale,.006)
    # Conveyor segments, edge wear, individual bolts and direction arrow.
    box("Machine",(7.911,.711,.547),(.0,OFFSET,.27),M.deep,.021)
    for y in (-.692,-.012):
        box("Guide rail",(7.838,.071,.086),(0,y,.546),M.brushed,.01)
        box("Warning",(7.844,.027,.007),(0,y,.591),M.ochre,.002)
        for j in range(23):
            x=-1.34+j*.127
            rod("Socket",(x,y-.021,.585),(x,y-.021,.591),.006,M.gasket,8)
    TRACK=dress("Rubber slats")
    rubber=noise_mat("Slat rubber",(.009,.017,.023),(.039,.051,.057),17,.547,.163,(.41,11.,.53),.00039)
    for i in range(36):
        x=(i-18)*.164
        mount(TRACK,box("Slat",(.161,.613,.05),(x,OFFSET,BELT-.025),rubber,.005),
             box("Metal edge",(.014,.603,.003),(x+.069,OFFSET,BELT),M.brushed,.001))
        for y in (-.277,.277):
            mount(TRACK,rod("Fastener",(x+.069,OFFSET+y,BELT),(x+.069,OFFSET+y,BELT+.002),.004,M.gasket,8))


def claim(g):
    global PHOTOS
    card=dress("Claim sleeve",(-.019,-.039,ROOF+.006),(0,0,-4))
    mount(g,card)
    ink=solid("Thermal ink",(.007,.014,.027),.65)
    maroon=solid("Claim red",(.395,.027,.011),.546)
    white=noise_mat("Claim stock",(.587,.566,.469),(.899,.879,.811),71,.741,0.,(1,1,1),.00014)
    mount(card,box("Leather tab",(.246,.173,.006),(0,0,0),M.deep,.003),
           box("Counterfoil",(.233,.16,.002),(0,0,.0037),white,.00083),
           box("Photo edge",(.114,.135,.001),(-.052,-.002,.0049),ink,.00025))
    PHOTOS=[]
    for lap in (0,1):
        m=solid("First circuit" if not lap else "Second circuit",(.5,.5,.5),.49)
        im=portrait(lap)
        nt=m.node_tree
        tex=nt.nodes.new("ShaderNodeTexImage")
        tex.image=im
        bs=nt.nodes.get("Principled BSDF")
        nt.links.new(tex.outputs["Color"],bs.inputs["Base Color"])
        image=mesh("Claim photograph",[(-.054,-.0648,0),(.054,-.0648,0),(.054,.0648,0),(-.054,.0648,0)],[(0,1,2,3)],m)
        uv=image.data.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv",np.array([0.,0.,1.,0.,1.,1.,0.,1.],dtype=np.float32))
        image.location=(-.052,-.002,.00554)
        mount(card,image)
        PHOTOS.append(image)
    print_on(card,"GRU",.058,.048,.0054,.039,ink)
    print_on(card,"4176",.058,.018,.0054,.047,ink)
    print_on(card,"B. LIMA",.058,-.011,.0054,.019,maroon)
    print_on(card,"02     /    GRU",.058,-.058,.0054,.012,ink)
    for i in range(24):
        mount(card,box("Barcode",(.0016+.0014*(i%2),.023,.0006),(.015+.00363*i,-.034,.0052),ink,.0002))
    # Physical claim attachment incl. a stitched D-ring on the webbing.
    mount(card,ring("Lanyard",(-.119,.057,.009),.006,.0019,M.brass,"XY"),
        hose("Twist",M.gasket,.0016,[(-.119,.057,.009),(-.163,.094,.002),(-.186,.112,.002),
              (-.157,.126,.011),(-.121,.057,.008)]))


def phone(g):
    global PHONE,CALL
    PHONE=p=dress("Bia's telephone",(.164,-.011,ROOF+.012),(0,0,8))
    mount(g,p)
    mount(p,box("Leather case",(.093,.179,.017),(0,0,0),M.black,.007),
        box("Rose bezel",(.089,.175,.015),(0,0,.002),M.brass,.005),
        box("Screen",(.086,.17,.005),(0,0,.008),M.black,.002))
    mount(p,box("Earpiece",(.021,.0017,.00054),(0.,.0815,.01061),M.brushed,.00026),
          rod("Camera",(-.023,.0815,.0101),(-.023,.0815,.01096),.00177,M.powder),
          box("Rocker",(.0035,.024,.007),(-.047,.032,.004),M.brushed,.0014),
          box("Power",(.0035,.017,.007),(.047,.034,.004),M.brushed,.0014))
    CALL=dress("Familiar ringtone")
    mount(p,CALL)
    lit=lamp("Phone screen",(.041,.158,.193),1.119)
    mint=lamp("Warm pickup",(.068,.779,.36),1.121)
    mount(CALL,box("Incoming",(.079,.154,.00051),(0,0,.0107),lit,.00023),
          rod("Pick up",(-.018,-.051,.011),(-.018,-.051,.0114),.011,mint,32),
          rod("Hang up",(.018,-.051,.011),(.018,-.051,.0114),.011,M.pilot,32),
          ring("Caller",(.0,.025,.01121),.016,.0011,M.pale,"XY"),
          rod("Head",(.0,.03,.011),(.0,.03,.0114),.005,M.pale,32),
          rod("Shoulders",(-.008,.019,.0115),(.008,.019,.0115),.0027,M.pale,18))
    for j in range(3):
        mount(CALL,box("Signal",(.0016,.0019+.0016*j,.00043),(-.033+.0026*j,.07+.0008*j,.0114),M.pale,.00018))
    mount(CALL,box("Battery",(.006,.0034,.00064),(.031,.071,.0116),M.pale,.00015))
    print_on(CALL,"GRU 4176",0.,-.009,.0112,.014,M.pale)
    print_on(CALL,"CHAMADA",0.,.058,.0112,.011,M.pale)


def baggage(rng):
    global CASE,HANDLE
    g=CASE=dress("Soft yellow case")
    cloth1=cloth("Waxed yellow fabric",(.426,.144,.004),(.916,.619,.087),thread=.0023)
    ochre=cloth("Amber webbing",(.397,.138,.006),(.844,.486,.037),thread=.0037)
    piping=solid("Dark ochre braid",(.271,.074,.004),.53)
    brown=solid("Maroon leather",(.069,.019,.011),.37)
    yellow=solid("Yellow tie",(.923,.475,.018),.43)
    # Uneven horizontal sections, soft tension folds between seams.
    def xy(a,t,w=.0):
        def sign(x):return abs(x)**.438*(1 if x>0 else -1)
        fold=.0048*sin(a*11.3+t*7)+.0021*cos(a*41.1-5*t)+.0033*sin(a*19.-12*t+.7)
        return (sign(cos(a))*(.296+fold+w),sign(sin(a))*(.201+fold+w))
    edges=[(.014,-.041),(.022,-.018),(.027,-.006),(.035,-.003),(.042,.0),(.07,.002),
           (.123,.0),(.146,.007),(.177,.005),(.209,-.001),(.222,-.001),
           (.234,.002),(.248,.001),(.259,-.011),(.265,-.029),(.268,-.073)]
    verts=[];faces=[];N=144
    for i,(z,w) in enumerate(edges):
        for j in range(N):
            a=TAU*j/N
            x,y=xy(a,z*4,w)
            zz=z+.0018*sin(a*14.)+.00082*cos(25*a-z*24) if i<len(edges)-1 else z
            verts.append((x,y,zz))
            if i:
                a=(i-1)*N+j;b=(i-1)*N+(j+1)%N
                faces.append((a,b,b+N,a+N))
    faces.extend((tuple(reversed(range(N))),tuple(range(len(verts)-N,len(verts)))))
    cover=mesh("Yellow cotton",verts,faces,cloth1)
    mount(g,cover)
    for f in cover.data.polygons:f.use_smooth=True
    # Dense native rings carry the wrinkles without subdivision or a dynamic cage.
    for z,w,r,m in ((.026,-.004,.004,brown),(.047,.002,.002,piping),(.207,.003,.0036,piping),
                    (.217,.003,.0044,brown),(.227,.004,.0025,M.brass),(.25,.0,.002,piping)):
        mount(g,hose("Piping",m,r,[(*xy(TAU*j/N,z*4,w),z+.0017*sin(TAU*14*j/N)) for j in range(N+1)],False))
    for x in (-.243,.243):
        for y in (-.16,.16):
            mount(g,rod("Plastic shoe",(x,y,.0),(x,y,.036),.023,M.black,20))
    for i,x in enumerate((-.213,.216)):
        mount(g,box("Webbing",(.046,.34,.003),(x,-.004,.266),ochre,.001))
        for y in (-.172,.172):
            mount(g,box("Buckle",(.053,.031,.006),(x,y,.263),brown,.002),
                box("Buckle plate",(.047,.024,.006),(x,y,.267),M.brass,.002),
                box("Slot",(.036,.01,.003),(x,y,.271),piping,.001))
        for side in (-1,1):
            mount(g,hose("Thread",piping,.00073,[(x+side*.019,y,.268) for y in (-.163,.169)],False))
    mount(g,box("Stitch saddle",(.026,.046,.005),(-.199,.085,.269),ochre,.002),
        ring("D-ring",(-.19,.092,.277),.014,.0023,M.brass,"XY"),
        rod("Attachment",(-.203,.076,.276),(-.204,.106,.276),.0023,M.brass))
    for y in (-.144,.112):
        mount(g,rod("Braid",(-.206,y,.268),(.208,y,.268),.0018,piping),
             rod("Hem",(-.206,y+.006,.268),(.208,y+.006,.268),.00077,ochre))
    # Upholstered outer pocket shear and pulls.
    mount(g,box("Outer gusset",(.384,.034,.128),(0,-.205,.128),ochre,.016),
          box("Pocket",(.363,.021,.111),(0,-.223,.124),cloth1,.009),
          rod("Zip",(-.188,-.231,.181),(.188,-.231,.181),.0031,M.brass))
    for x in (-.094,-.143):
        mount(g,ring("Pull tab",(x,-.238,.162),.016,.0025,M.brass),
              box("Slide",(.014,.017,.015),(x,-.234,.181),M.brushed,.003))
    # Yellow ribbon secured around a buckle.
    for d in (-1.,1.):
        mount(g,hose("Ribbon",yellow,.0052,[(-.222,-.171,.272),(-.22+.049*d,-.178,.29),
            (-.218+.058*d,-.196,.298),(-.224,-.176,.275),
            (-.217+.029*d,-.23,.247),(-.220+.064*d,-.241,.207)]))
    HANDLE=h=dress("Yellow strap")
    mount(g,h)
    for x in (-.16,.101):
        mount(g,box("Handle mount",(.049,.045,.008),(x,.151,.268),brown,.004),
             rod("Rivet",(x,.151,.271),(x,.151,.276),.007,M.brass,18))
        mount(h,hose("Handle riser",ochre,.012,[(x,.151,.27),(x,.166,.31),(x*.761,.179,.349)]))
    mount(h,rod("Hand grip",(-.123,.179,.349),(.079,.179,.349),.0116,ochre,28))
    for x in (-.109,.066):mount(h,ring("End stop",(x,.179,.349),.012,.003,piping,"YZ"))
    claim(g)
    phone(g)


def stage(options):
    rng=Random(4176)
    T.L.world((.201,.299,.363),.217)
    M.metalwork()
    hall(rng)
    baggage(rng)
    source("Sky reflection",(-1.136,.682,1.858),(.0,.13,1.143),61.,(.394,.648,.88),.841,1.168,False)
    source("Downlight",(.683,-.392,2.14),(.028,-.133,.887),17.,(.894,.814,.721),.69,.711)
    source("Return",(.474,.968,1.739),(.114,.162,1.237),36.,(.929,.698,.421),.68,.491,False)
    source("Office glass",(-.431,-.977,1.383),(.046,.087,1.271),11.,(.968,.597,.422),.736,.571)
    source("Bag scanner",(-.387,-.521,1.216),(.015,-.354,.822),2.61,(.531,.829,.865),.209,.507,False)
    source("Concourse",(-1.626,1.873,2.67),(.272,3.126,.694),118.,(.317,.61,.813),3.41,1.164,False)
    return {}


def route(f):
    # The second relay begins after the gap in the belt camera recording.
    if f<159:
        return key(f,(1,-.684),(21,-.481),(39,-.231),(62,-.059),(77,-.031),(102,.011),
            (114,.043),(126,.213),(140,.633),(151,1.12),(158,1.438))
    return key(f,(159,-.638),(169,-.276),(183,-.092),(203,-.052),(226,-.023),
            (253,.002),(272,.029),(282,.036))


def body(f):
    x=key(f,(1,-.094),(32,-.121),(54,-.066),(86,.038),(126,.079),(146,.109),(179,.053),(232,.029),(276,.066))
    y=key(f,(1,.231),(27,.182),(44,.156),(72,.209),(134,.18),(167,.23),(209,.194),(257,.159))
    t=key(f,(1,-34),(31,-23),(44,-11),(58,1),(126,17),(138,22),(151,-8),(192,-31),(246,-9))
    lean=key(f,(1,7),(27,12),(41,21),(60,18),(80,11),(115,9),(128,13),(143,4),(157,8),(229,17),(275,24))
    look=key(f,(1,-8),(14,-13),(29,-4),(53,-2),(77,4),(132,14),(139,-6),(145,-21),(156,-23),(197,-9),(256,11))
    nod=key(f,(1,11),(39,14),(53,13),(111,17),(128,11),(141,-6),(154,-12),(181,4),(230,19))
    return bodypose(x,y,.761+.006*cos(.071*f),-5.,lean,t+5.,look,nod,4.*sin(f*.097),3.*sin(f*.06),(.026,.19))


def hands(side,f,loc,rot):
    if side=="Right":
        # The fingers close on the handle. The hand is empty on the next pass.
        st=path(f,(1,(-.296,.134,.891)),(24,(-.361,.049,1.003)),(38,(-.308,-.047,.965)),
           (64,(-.1,-.083,.965)),(83,(-.134,-.016,1.114)),(124,(-.051,-.042,1.166)),
           (140,(-.083,-.023,1.212)),(160,(-.171,-.014,1.167)),(225,(-.209,.072,.94)))
        t=smooth(27,42,f)*(1-smooth(60,75,f))
        p=st.lerp(V((route(f)-.024,OFFSET+.253,BELT+.383)),t)
        angle=key(f,(1,34),(38,0),(65,0),(104,129),(142,159),(159,136),(206,61))
        return dict(to=p,direction=(.041,-1.,-.023),normal=ry(-angle)@V((0,0,1)),
           pole=V((-.93,.513,-1.306)),lift=(0.,-.051,-.021),bend=88.)
    p=path(f,(1,(.134,.047,.832)),(39,(.154,.074,.921)),(86,(.223,.109,.967)),
        (123,(.316,.031,1.023)),(144,(.313,.069,.938)),(181,(.201,.08,.891)),(243,(.23,.101,.911)))
    return dict(to=p,direction=(.04,-.713,-.72),normal=(.87,-.23,.16),pole=(.751,.61,-1.17),bend=76.)


def direct(tid,s,scene,actors,n):
    scene.view_settings.exposure=-.746
    move(actors["patient"],n,body,hands,"Bia • strap")
    for f in range(1,n+1):
        x=route(f)
        phase=TAU*x/.164
        pose(CASE,f,(x,OFFSET,BELT+.00136*abs(sin(phase))),ry(.149*cos(phase))@rx(.173*sin(phase*.91)))
        pose(TRACK,f,(x,0.,0.))
        buzz=sum(exp(-max(0,f-at)*.103)*(f>=at) for at in (174,194,236))
        pose(PHONE,f,(.166+.0028*buzz*sin(f*2.446),-.011+.002*buzz*cos(f*2.12),ROOF+.012+.001*buzz),rz(8+1.8*buzz*cos(f*2.442)))
    for k,l in [(HANDLE,False),(PHOTOS[0],False),(PHOTOS[1],True),(CALL,True)]:
        switch=174 if k==CALL else (108 if k==HANDLE else 159)
        for f,on in ((1,not l),(switch,l)):
            # Keep all of the tag's printed and machined pieces together.
            k.scale=(1.,1.,1.) if on else (.002,.002,.002)
            k.keyframe_insert("scale",frame=f)
        for curve in T.L._fcurves(k.animation_data.action):
            for p in curve.keyframe_points:p.interpolation="CONSTANT"
    hallview=((-.172,-1.714,1.282),(-.069,-.11,1.037))
    scanview=((.012,-.471,1.382),(.012,-.38,.815))
    op_camera(scene,n,[(1,*hallview),(62,*hallview),(63,*scanview),(125,*scanview),
          (126,*hallview),(158,*hallview),(159,*scanview),(282,*scanview)],
          [(1,31.),(62,31.),(63,46.),(125,46.),(126,31.),(158,31.),(159,46.),(282,46.)])


def postcast(tid,s,scene,actors,n):
    tuck(actors["patient"])

