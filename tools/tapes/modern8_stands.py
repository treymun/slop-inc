"""Ensemble blocking for the distant, unidentifiable spectators on the
historical phone films. A jointed, lit, shadow-casting cast with staggered
beats, varied silhouettes and independent eye-lines. Batch the FK samples
into one animated mesh per gallery, instead of hundreds of rig evaluations.
"""
import numpy as np
from modern8_practical import *


def gallery(s,extras=0):
    s["extras"]=s["extras"][:extras]
    for a in [s]+s["extras"]:
        for k in ("path","role","reach","pose_add","head_track","fidgets"):
            a.pop(k,None)
    o=s.setdefault("set_opts",{})
    o.update(recolor={},round_crowd=False,glasses=[],glasses_off={},phones=[],masks=[])
    H.mission_crowd=H.press_crowd=lambda *_: None
    def save(spec,frames,spots,*_,**kw):
        spec.setdefault("_places",[]).extend(spots)
        return {},{}
    H.rig_crowd=save
    return o


def spectator(p,yaw=180,mode="watch",at=70,seated=False,rise=False,tilt=.04,h=1.,team=-1):
    return dict(p=p,yaw=yaw,mode=mode,at=at,seated=seated,rise=rise,tilt=tilt,h=h,team=team)


SKIN=[(.537,.248,.112),(.36,.199,.087),(.61,.36,.201),(.46,.281,.159),(.187,.068,.032),(.089,.041,.023)]
TOP=[(.127,.069,.098),(.58,.687,.714),(.109,.162,.241),(.116,.144,.119),(.344,.398,.442),
     (.326,.197,.086),(.093,.048,.071),(.037,.048,.093),(.060,.094,.144),(.253,.039,.011),
     (.082,.134,.181),(.176,.191,.249),(.117,.37,.338),(.32,.211,.117),(.586,.418,.24)]
BOTTOM=[(.056,.038,.022),(.011,.027,.031),(.048,.097,.123),(.117,.1,.091),(.067,.079,.13),
        (.197,.184,.161),(.019,.013,.016)]
HAIR=[(.032,.016,.012),(.012,.014,.018),(.239,.126,.042),(.161,.091,.054),(.118,.071,.027),
      (.073,.027,.018),(.039,.021,.01),(.419,.387,.316),(.27,.16,.033)]


def ensemble(spots,n,seed=1,stride=3,dress=TOP,masked=False,lit=1.,limit=112,individual=False):
    if not spots:return
    if len(spots)>limit:
        for j in range(0,len(spots),limit):
            ensemble(spots[j:j+limit],n,seed+j,stride,dress,masked,lit,limit,individual)
        return
    rng=np.random.default_rng(seed)
    N=len(spots)
    def array(k):return np.asarray([i[k]for i in spots])[:,None]
    def rnd(lo,hi):return rng.uniform(lo,hi,(N,1))
    def color(p):return np.asarray(p)[rng.integers(0,len(p),N)]
    def unit(p):return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),.00001)
    def ramp(x):
        z=np.clip(x,0.,1.)
        return z*z*(3-2*z)
    def mix(a,b,t): return a+(b-a)*t

    X,Y,Z=np.eye(3)
    base=np.asarray([(*s["p"],0)[:3] for s in spots])
    yaw=array("yaw")*pi/180
    R=-np.cos(yaw)*X-np.sin(yaw)*Y
    F=np.sin(yaw)*X-np.cos(yaw)*Y
    size=rnd(.932,1.047)*array("h")
    trw=rnd(.937,1.1)
    mode=array("mode")
    sit=array("seated")
    rise=array("rise")
    pitch=array("tilt")
    start=array("at")
    skin,hair,coat,pants=color(SKIN),color(HAIR),color(dress),color(BOTTOM)
    gear=np.ones_like(coat)*[.012,.016,.019]
    eyes=gear*.4
    cap=rnd(0,1)
    mane=rnd(0,1)
    shag=(mane<.31)
    phase=rnd(0,6.28)
    speed=rnd(.079,.141)
    phase2=rnd(0,6.28)
    speed2=rnd(.406,.652)
    hip=rnd(-.041,.041)
    slouch=rnd(-.048,.021)
    shift=rnd(-.041,.053)
    look=rnd(-.17,.18)
    pitch=pitch+rnd(-.087,.077)
    spread=rnd(.121,.217)
    fav=np.where(phase>2.4,1.,-1.)
    breath=rnd(.0015,.0061)
    tilt=rnd(-.09,.09)
    late=rnd(2.,7.)
    joins=rnd(.0,1.)
    open_=(mode=="cheer")|(mode=="jump")
    phone=mode=="phone"
    camera=mode=="camera"
    handout=mode=="point"
    claps=(mode=="clap")
    sports=(mode=="jump")
    screens=np.where(phone,lit*np.array([.943,.467,.217]),.039)
    shore=individual and any("evac" in s for s in spots)
    if shore:
        event=np.array([s.get("evac","") for s in spots])[:,None]
        books=(event=="read")
        points_out=(event=="point")
        turns=(event=="pack")
        braces=(event=="brace")
        hoods=(event=="cover")
        spread=np.where(books|turns,.115,np.where(braces,.214,spread))
    if individual:
        # Additional silhouettes only when the audience is close.
        long=phase<2.071
        shag=long|(mane<.29)
        sunhat=(~long)&(mane>.663)
        crown=np.where(sunhat,1.,.0)
        flowing=np.where(long,1.,.0)
        narrow=np.where(long,.911,1.)
        trw*=narrow
        size*=np.where(long,.959,1.)
        hat=np.where(hair<.111,coat+np.array([.186,.149,.133]),gear*2.416)
        backs=phase2<2.221
        pack=np.where(backs,1.,.0)
        if shore:
            pack=np.where(turns|books,1.,np.where(braces,.0,pack))
            crown=np.where(turns,1.,crown)
            flowing=np.where(turns,.0,flowing)
            shag=shag&~turns
        sack=color(BOTTOM)*1.379
        hair=hair*np.where(long,.507,1.)
        length=rnd(.157,.372)
    fac=8
    angles=tau*np.arange(fac)/fac
    ca,sa=np.cos(angles)[None,:,None],np.sin(angles)[None,:,None]
    faces=[]
    colors=[]
    limit=0

    def pose(f,first):
        nonlocal limit
        points=[]
        def loft(nodes,mat,axis=X,side=None):
            nonlocal limit
            # End to end rings follow the bone axis, with a shared tangent
            # on either side of each elbow. End caps inside the joints.
            b=unit(nodes[-1][0]-nodes[0][0]) if side is None else None
            v=unit(np.cross(b,axis)) if side is None else side
            u=np.cross(v,b) if side is None else axis
            if len(u.shape)==1:u=np.broadcast_to(u,(N,3))
            if len(v.shape)==1:v=np.broadcast_to(v,(N,3))
            startv=limit
            for i,entry in enumerate(nodes):
                pos,w,d=entry[:3]
                tint=entry[3]if len(entry)>3 else 1.
                verts=(pos[:,None,:]+ca*(u*w)[:,None,:]+sa*(v*d)[:,None,:])
                points.append(verts.reshape((-1,3)))
                if not first:continue
                colors.append(np.repeat(mat*tint,fac,axis=0))
                a=np.arange(N*fac).reshape((N,fac))+limit
                if i:
                    q=np.roll(a,-1,axis=1)
                    faces.append(np.stack((a-N*fac,q-N*fac,q,a),axis=2).reshape((-1,4)))
                if i==0 or i==len(nodes)-1:
                    rim=a[:,::-1] if i==0 else a
                    for j in range(1,fac-1,2):
                        faces.append(rim[:,[0,j,j+1,j+2]])
                limit+=N*fac
        t=f-start
        a=f*speed+phase
        beat=np.sin(f*speed2+phase2)
        shiftx=.019*np.sin(a*.73)+hip
        react=ramp(t/13.)
        up=ramp((t-2)/16.)*rise
        seated=sit*(1.-up)
        step=ramp((t-20)/10.)*(sports|(open_&(joins<.37)))*(1.-ramp((t-66)/12.))
        hop=.096*step*np.maximum(0.,np.sin(t*.401+phase2))
        bend=.026*step*np.maximum(0.,-np.sin(t*.401+phase2))
        headturn=look+.122*np.sin(a*.61)+.43*fav*np.sin(react*pi)*joins
        dip=np.sin(pi*up)
        tiltup=pitch+.034*np.sin(a)+.049*react+.043*beat*react*open_
        lifting=ramp((t-late)/11.)
        active=react*(1.-ramp((t-71-late)/17.)*.7)
        clap=np.maximum(0.,beat)*.117+.018
        q=shiftx*X+(.023*np.sin(a*.43)+seated*(-.309)-.079*rise*up)*Y
        pelvis=q+Z*(.892-.294*seated-bend+hop)
        chest=pelvis+X*(.023*np.cos(a)+.049*dip)+(slouch+.037*seated+.131*dip+.011*np.cos(a))*Y+(.491+breath*np.sin(a)-.03*dip)*Z
        if shore:
            read=books*ramp((f-117)/19.)
            stoop=braces*(.117+.453*ramp((f-70)/26.)+.43*ramp((f-131)/14.))
            cover=hoods*(.413+.587*ramp((f-108)/19.))
            bend=stoop+.36*turns+.354*cover+.281*read
            call=turns*ramp((f-107)/35.)
            offset=-.102*stoop*Y-.129*stoop*Z-.047*turns*X+.044*read*X
            pelvis=pelvis+offset
            chest=chest+offset+.318*bend*Y-.126*bend*bend*Z-.116*read*X+.074*call*X
            tiltup=tiltup-.66*stoop-.55*read-.39*cover+.074*turns
            headturn=headturn-.821*call+.452*read+.416*stoop
        top=chest+.072*Z
        neck=top+.048*Z+Y*(.014+dip*.036)
        head=neck+.102*Z+Y*(.032-.071*tiltup)
        side=np.cos(headturn)*X+np.sin(headturn)*Y
        front=(np.cos(headturn)*Y-np.sin(headturn)*X)*np.cos(tiltup)+np.sin(tiltup)*Z
        back=np.cross(side,front)
        # Collar, shoulder yoke, jacket hem, trouser seat and neck.
        loft([(pelvis-.093*Z,trw*.161,.11,.66),(pelvis,trw*.179,.127,.9),
          (mix(pelvis,chest,.234),trw*.152,.124,.76),(mix(pelvis,chest,.66),trw*.175,.136),
          (chest,trw*.206,.112),(top-.027*Z,trw*.164,.093,1.07),(top+.023*Z,.073,.078,.82)],coat,X,Y)
        loft([(pelvis-.113*Z,.139,.079),(pelvis-.067*Z,.171,.113),(pelvis+.021*Z,.164,.12)],pants,X,Y)
        loft([(top,.084,.078),(neck,.066,.064),(head,.071,.071)],skin,X,Y)
        loft([(top-.009*Z,.095,.09),(neck-.017*Z,.081,.086)],coat*1.35,X,Y)
        def at(dx=0.,dy=0.,dz=0.):return head+dx*side+front*dy+back*dz
        loft([(at(0,.023,-.103),.036,.051,.67),(at(0,.015,-.076),.064,.076,.72),
              (at(0,.009,-.032),.081,.099),(at(0,0,.013),.084,.099),
              (at(0,-.008,.081),.079,.085),(at(0,-.019,.118),.028,.045)],skin,side,front)
        loft([(at(0,-.053,-.041-.157*shag),.066+shag*.031,.057,.71),
           (at(0,-.027,.033),.088+shag*.01,.083),
           (at(0,-.016,.074),.093+shag*.009,.107,1.1),
           (at(0,-.018,.117+.016*cap),.069,.072,1.06),
           (at(0,-.009,.134+.023*cap),.009,.021,.88)],hair,side,front)
        if individual:
            # Loose lengths, bill, cap seams and a strap across the shoulder.
            sway=shiftx*.614+np.sin(a)*.026
            low=head-.148*Y-length*Z+sway*X
            loft([(low,.042*flowing,.013*flowing,.76),
                (low+.047*Z-.017*Y,.066*flowing,.027*flowing,.91),
                (mix(low,at(0,-.111,-.047),.471),.097*flowing,.057*flowing,.81),
                (at(0,-.067,-.061),.11*flowing,.084*flowing),
                (at(0,-.043,.073),.099*flowing,.083*flowing,1.17)],hair,side,front)
            loft([(at(0,-.007,.043),.109*crown,.129*crown,.69),
                (at(0,-.006,.057),.111*crown,.127*crown),
                (at(0,-.013,.128),.088*crown,.091*crown,1.13),
                (at(0,-.013,.157),.026*crown,.023*crown,1.31)],hat,side,front)
            brim=np.where(cap>.51,1.,-1.)*.111
            loft([(at(0,brim,.039),.091*crown,.088*crown,.49),
                (at(0,brim,.047),.097*crown,.089*crown,.73)],hat,side,front)
            loft([(at(0,0,.153),.018*crown,.018*crown,.49),
                (at(0,0,.171),.012*crown,.013*crown)],hat,side,front)
            loft([(pelvis-.178*Y+.01*Z,.121*pack,.071*pack,.58),
                (pelvis-.173*Y+.043*Z,.174*pack,.121*pack,.87),
                (chest-.184*Y-.059*Z,.15*pack,.132*pack),
                (chest-.147*Y+.017*Z,.11*pack,.081*pack,1.17)],sack,X,Y)
            loft([(pelvis-.257*Y+.07*Z,.141*pack,.047*pack),
                (pelvis-.273*Y+.164*Z,.144*pack,.043*pack),
                (pelvis-.271*Y+.179*Z,.141*pack,.033*pack,2.14)],sack,X,Y)
            for sign in (-1,1):
                pt=chest+.118*sign*X
                loft([(pt+.092*Y-.103*Z,.033*pack,.016*pack),
                    (pt+.07*Y+.043*Z,.027*pack,.018*pack),
                    (pt+.057*Z,.034*pack,.018*pack,1.19),
                    (pt-.076*Y+.052*Z,.026*pack,.021*pack),
                    (pt-.183*Y-.061*Z,.029*pack,.017*pack,.83)],sack,X)
        loft([(at(0,.098,-.046),.014,.017),(at(0,.103,-.029),.018,.02),
              (at(0,.096,.012),.007,.009)],skin,side,front)
        if masked:
            loft([(at(0,.071,-.105),.051,.029),(at(0,.071,-.067),.081,.067),
                (at(0,.074,-.009),.071,.051)],np.ones_like(coat)*(.368,.471,.529),side,front)
        for sign in (-1,1):
            loft([(at(.034*sign,.098,.009),.013,.006),(at(.034*sign,.098,.016),.017,.006)],eyes,side,front)
            loft([(at(.081*sign,-.001,-.039),.014,.014),(at(.082*sign,.008,.019),.012,.018)],skin,side,front)
            # Knee and elbow circles maintain limb lengths at every beat.
            root=pelvis+X*(sign*.097)
            foot=Z*(.081+hop)+X*(sign*spread)+(.043*sign*fav-.103*rise*up)*Y
            if shore:
                foot+=sign*Y*(.169*turns-.113*books-.094*braces)
            knee=joint(root,foot,.411,.409,Y+.18*sign*X)
            loft([(foot-.037*Z,.079,.077,.67),(foot+.083*Z,.062,.071),(mix(foot,knee,.89),.065,.078),
                  (knee,.072,.081),(mix(knee,root,.61),.086,.091),(root,.092,.096)],pants,X,Y)
            loft([(foot-.079*Z+.061*Y,.079,.136,.6),(foot-.029*Z+.061*Y,.078,.143),
                (foot+.014*Z,.067,.081)],gear,X,Y)
            arm=chest+X*sign*(.184*trw)
            rest=arm+X*(.059*sign)+Y*(.061+.039*np.sin(a+sign))-.553*Z
            lap=pelvis+X*(.138*sign)+Y*.28+Z*(.087+.02*np.cos(a))
            initial=mix(rest,lap,seated)
            high=arm+X*(sign*(.189+.104*np.cos(a)))+Y*(.094+.017*np.sin(a))+Z*(.446+.087*beat)
            palms=chest+Y*.421+X*sign*clap+Z*(.011+.082*np.sin(a))
            phonehand=arm+X*(sign*.012)+Y*(.379+.013*np.sin(a))+Z*(.241+.022*np.cos(a))
            camerahand=chest+X*(sign*.061)+Y*.358+Z*(.172+.013*np.sin(a))
            point=arm+.09*X*sign+.479*Y+Z*(.24+.023*np.sin(a))
            wrist=mix(initial,high,lifting*open_)
            wrist=mix(wrist,palms,active*claps)
            wrist=mix(wrist,phonehand,lifting*phone*(sign==fav))
            wrist=mix(wrist,camerahand,lifting*camera)
            wrist=mix(wrist,point,lifting*handout*(sign==fav))
            if shore:
                wrist=mix(wrist,chest+X*(sign*.143)+Y*.351-Z*.089,read)
                wrist=mix(wrist,arm+Y*.474-.109*Z+.036*X,points_out*(sign==fav)*ramp((f-126)/18.))
                wrist=mix(wrist,top+X*(sign*.113)+Y*.146+.131*Z,cover)
                if sign==-1:
                    wrist=mix(wrist,top+X*.021+Y*.236+.072*Z,stoop)
                    wrist=mix(wrist,top-X*.198+Y*.149-.172*Z,1.*turns)
                else:
                    wrist=mix(wrist,pelvis+X*.126+Y*.294-.127*Z,stoop)
                    wrist=mix(wrist,arm+X*.089+Y*.373+Z*(.189+.077*np.sin(a)),call)
            elbow=joint(arm,wrist,.294,.274,X*(.43*sign)-Z-.41*Y)
            loft([(arm+.04*Z,.061,.056),(arm,.084,.081),(mix(arm,elbow,.74),.065,.065),
               (elbow,.063,.064),(mix(elbow,wrist,.43),.058,.064),
               (wrist+.017*unit(elbow-wrist),.047,.042,.86)],coat,Y)
            end=wrist+unit(wrist-elbow)*.137
            loft([(wrist-.023*unit(wrist-elbow),.039,.034),(mix(wrist,end,.5),.043,.036),
               (end,.025,.02,.84)],skin,Y)
            if np.any(phone|camera):
                hp=(phone&(fav==sign))|(camera&(sign==1))
                scale=.0001+hp*.99
                ph=mix(mix(wrist,end,.65)+Y*.02,camerahand-.061*X,lifting*camera)
                hw=.042*scale
                hh=.081*scale
                loft([(ph-Z*hh,hw,.016*scale),(ph+Z*hh,hw,.016*scale)],gear,X,Y)
                loft([(ph-Z*.86*hh-Y*.014,.92*hw,.007*scale),(ph+Z*.86*hh-Y*.014,.92*hw,.007*scale)],screens,X,Y)
        q=np.stack([p.reshape((N,fac,3)) for p in points])
        val=base+size*(q[...,0].swapaxes(1,2)[...,None]*R+q[...,1].swapaxes(1,2)[...,None]*F+
                        q[...,2].swapaxes(1,2)[...,None]*Z)
        return np.ascontiguousarray(val.swapaxes(1,2).reshape((-1,3)),dtype='f')
    def joint(a,b,l1,l2,pole):
        u=unit(b-a)
        v=unit(pole-(pole*u).sum(axis=-1,keepdims=True)*u)
        d=np.maximum(.001,np.linalg.norm(b-a,axis=-1,keepdims=True))
        e=(d*d+l1*l1-l2*l2)/2/d
        return a+e*u+v*np.sqrt(np.maximum(.0,l1*l1-e*e))

    data=pose(1,True)
    m=M("8 Gallery",(.273,.338,.341),rough=.78)
    nt=m.node_tree
    attr=nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name="weave"
    bs=nt.nodes.get("Principled BSDF")
    nt.links.new(attr.outputs["Color"],bs.inputs["Base Color"])
    bs.inputs["Specular IOR Level"].default_value=.216
    ob=H.mesh_from("8 Tier",data,np.vstack(faces),m,True)
    col=np.column_stack((np.vstack(colors),np.ones(len(data))))
    attr=ob.data.color_attributes.new(name="weave",type="FLOAT_COLOR",domain="POINT")
    attr.data.foreach_set("color",col.astype('f').ravel())
    ob.shape_key_add(name="Block")
    for f in range(1+stride,n+stride,stride):
        shape=ob.shape_key_add(name=str(f),from_mix=False)
        shape.data.foreach_set("co",pose(f,False).ravel())
        shape.value=0.
        shape.keyframe_insert(data_path="value",frame=f-stride)
        shape.value=1.
        shape.keyframe_insert(data_path="value",frame=f)
        shape.value=0.
        shape.keyframe_insert(data_path="value",frame=f+stride)
    H._interp(ob.data.shape_keys,"LINEAR")
    return ob

