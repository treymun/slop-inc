"""Crossing the median. The last emergency wagon goes under the footbridge
and keeps going, past the only person left on the carriageway.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","On the bridge a torn scarf stirs in the draft. A lone walker turns and waves. The ambulance passes without stopping, off towards three smoking towers.",
         [(1,"wind tugs a scarf on the bridge"),(13,"railing shivers against microphone"),
          (28,"far motel transformer buzz"),(39,"a deep thump from city centre"),
          (60,"engine grows under the wind and a muted siren"),
          (75,"vehicle passes under bridge, sudden drop in pitch"),
          (84,"burst of air against railing"),(99,"zoom motor runs"),
          (114,"fast tyres recede, thin tail of siren"),(127,"metal bangs on far side"),
          (141,"a distant shout almost lost in wind"),(156,"foot scuff"),
          (162,"single horn chirp"),(177,"wind and camera whine")])
    s.update(props={},fx={},ambient_scale=.117,light_scale=.413,
      set_opts=dict(smokes=[],sodium_e=7141.,dusk_e=1.1,fill_e=.317,
       sky_emit=.631,cars=[(5.6,16),(9.2,22),(2.4,27),(5.4,35),(8.8,41),
       (2.0,48),(6.2,57),(9.6,64),(3.0,78),(7.0,86),(4.8,99),(8.6,112),
       (2.6,121),(6.4,136),(-9.33,27),(-2.52,43),(-10.13,68),(-2.239,89),
       (5.0,150),(8.0,168),(3.4,182),(6.8,200)]),pos=(-8.437,50.671,.0))
    s["scan8"].update(wear=.872,pickup=1.041,grab=84,strain=163)
    s.pop("coat",None)
    act(s,13,"fear",[(1,.11),(76,.16),(103,.31),(126,.623),(141,.89),(163,.582),(179,.434)],
      [(1,.0,-.177),(88,-.06,-.22),(111,.674,-.097),(132,.731,.139),(157,.167,-.028),(178,.176,-.283)],
      cut="short04",shirt="evening",lived=True,wear=.73,tie=False,tuck=True,
      blink=[19,42,69,81,86,112,119,123,142,157,163],gripR=[(1,.266),(91,.371),(106,.287),
          (114,.063),(147,.051),(174,.477)])
    pose(s,"Head","y",[(1,6),(77,-3),(93,-12),(117,51),(139,48),(151,39),(166,-2),(178,-17)])
    pose(s,"Spine01","z",[(1,-6),(83,-4),(123,33),(152,38),(167,16),(179,2)])
    pose(s,"Head","x",[(1,6),(81,11),(141,-9),(155,-5),(178,14)])
    mark(s,[(1,(-6.941,-2.294,7.56),(-8.212,-.989,7.433)),
        (13,(-6.727,-2.227,7.581),(-10.413,8.799,8.324)),
        (27,(-6.472,-2.147,7.741),(-14.7,36.733,9.742)),
        (46,(-6.339,-2.042,7.879),(-6.346,38.447,9.231)),
        (62,(-6.107,-1.881,7.841),(2.116,45.318,6.183)),
        (73,(-6.064,-1.569,7.772),(3.817,39.614,2.813)),
        (85,(-6.013,-1.314,7.814),(-.341,31.416,2.174)),
        (94,(-5.973,-1.281,7.826),(-3.881,26.228,.794)),
        (107,(-5.984,-1.194,7.724),(-5.473,34.724,1.267)),
        (118,(-6.107,-1.143,7.766),(-6.299,44.377,1.013)),
        (132,(-6.159,-1.281,7.752),(-6.636,52.317,1.229)),
        (145,(-6.141,-1.342,7.881),(-7.514,52.246,1.137)),
        (154,(-6.141,-1.367,7.868),(-7.881,53.613,1.244)),
        (166,(-6.216,-1.434,7.843),(-8.497,54.137,.973)),
        (180,(-6.201,-1.344,7.797),(-8.336,54.076,.868))],
       [(1,29),(18,31),(35,38),(58,29),(77,32),(89,38),(103,56),
        (121,102),(134,204),(153,271),(168,314),(180,328)],.00141,.817,2079)


def soot(name,base,h,width,wind,phase,heat=1.,rate=.005,density=1.):
    """Rising, widening air column. A sheared 3D noise field rolls away
    from the source, breaks into curls, then dissipates above the site."""
    m,nt,out=H.node_mat("8 "+name)
    make=nt.nodes.new
    link=nt.links.new
    def math(op,a,b):
        return H.math_node(nt,op,a,b)
    tex=make("ShaderNodeTexCoord")
    sep=make("ShaderNodeSeparateXYZ")
    link(tex.outputs["Generated"],sep.inputs[0])
    x,y,z=sep.outputs
    t=H.time_node(nt,-rate)
    windz=math("MULTIPLY",z,.463*wind)
    cx=math("SUBTRACT",math("SUBTRACT",x,.5-.234*wind),windz)
    cy=math("SUBTRACT",y,.5)
    offset=make("ShaderNodeCombineXYZ")
    link(math("ADD",phase,math("MULTIPLY",cx,2.3)),offset.inputs[0])
    link(math("MULTIPLY",cy,1.9),offset.inputs[1])
    link(math("ADD",math("MULTIPLY",z,1.49),t),offset.inputs[2])
    no=make("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value=3.34
    no.inputs["Roughness"].default_value=.694
    no.inputs["Detail"].default_value=3.
    link(offset.outputs[0],no.inputs["Vector"])
    vector=make("ShaderNodeSeparateXYZ")
    link(no.outputs["Color"],vector.inputs[0])
    amp=math("ADD",.083,math("MULTIPLY",z,.287))
    def axis(d,off):
        p=math("ADD",d,math("MULTIPLY",amp,math("SUBTRACT",off,.5)))
        return math("MULTIPLY",p,p)
    lens=math("SQRT",math("ADD",axis(cx,vector.outputs[0]),axis(cy,vector.outputs[1])),.0)
    radial=math("DIVIDE",lens,math("ADD",.067,math("MULTIPLY",.239,z)))
    fade=math("MINIMUM",1.,math("MULTIPLY",math("SUBTRACT",1.,z),4.41))
    d=math("MAXIMUM",.0,math("SUBTRACT",no.outputs["Fac"],math("MULTIPLY",radial,.517)))
    d=math("MULTIPLY",math("MULTIPLY",fade,d),density*41./h)
    fire=math("MAXIMUM",.0,math("SUBTRACT",.29,math("ADD",z,math("MULTIPLY",radial,.319))))
    fire=math("MULTIPLY",fire,math("ADD",no.outputs["Fac"],.231))
    pv=make("ShaderNodeVolumePrincipled")
    pv.inputs["Density Attribute"].default_value=""
    pv.inputs["Color"].default_value=(.059,.043,.038,1.)
    pv.inputs["Emission Color"].default_value=(1.,.156,.003,1.)
    pv.inputs["Anisotropy"].default_value=.176
    link(d,pv.inputs["Density"])
    link(math("MULTIPLY",math("MULTIPLY",d,fire),heat*5.37),pv.inputs["Emission Strength"])
    link(pv.outputs[0],out.inputs["Volume"])
    return box("8 "+name,(width,width*.641,h),(base[0]+width*.234*wind,base[1],base[2]+h*.5),m,.0)


def evening(scene):
    hide("ev_skyline","ev_sky_l","ev_sky_r")
    H.sky_world([(.0,(.592,.181,.063)),(.042,(.474,.123,.061)),
            (.117,(.296,.093,.079)),(.161,(.237,.091,.13)),
            (.371,(.036,.052,.147)),(.91,(.014,.024,.071))],
            light=(.267,.281,.417),light_strength=.116,glow_dir=(-.647,1.,.011),
            glow_col=(1.,.363,.069),glow_pow=27.,glow_strength=.412,ground=(.042,.023,.013))
    H.volume_range(353.,19.,"4",53)
    scene.eevee.use_volume_custom_range=True
    scene.eevee.volumetric_sample_distribution=.537
    scene.eevee.use_volumetric_shadows=True
    scene.eevee.volumetric_shadow_samples=4
    soot("South tower",(-36.,278.,4.7),68.,61.,.336,1.26,density=1.43)
    soot("Mill",(48.,303.,7.1),119.,172.,.617,2.3,density=1.23)
    soot("Hangar",(87.,238.,1.9),37.,87.,.76,.34,density=.76,heat=2.717)
    soot("Tyres",(10.,30.,.73),10.,10.,.541,3.13,heat=1.37,rate=.0113,density=1.88)
    yellow=M("8 Amber",(.771,.434,.233),emit=(1.,.413,.146),emit_strength=2.73)
    metal=M("8 Steel",(.094,.083,.069),metal=.571,rough=.481)
    paint=M("8 Eaves",(.147,.131,.119),rough=.774)
    blind=M("8 Glass",(.078,.11,.149),rough=.227,spec=.63)
    plate=M("8 Dusk",(.044,.047,.061),emit=(.077,.051,.049),emit_strength=.411,rough=.613)
    rng=Random(891)
    # Three storeys on the frontage road. Most of the balcony lights
    # have been cut, except a run of rooms on the lobby circuit.
    salmon=M("8 Pebbledash",(.294,.182,.126),rough=.862)
    tile=M("8 Fascia",(.342,.027,.024),rough=.391)
    blue=M("8 Unit six",(.024,.061,.087),emit=(.061,.183,.277),emit_strength=.74)
    glow(blue,[(1,.491),(6,.247),(9,1.246),(14,.211),(33,1.411),(51,.147)])
    for storey in range(3):
        z=storey*2.94
        box("8 Motor court",(10.41,41.49,2.94),(-32.6,44.,z+1.47),salmon,.0)
        box("8 Walk",(13.48,42.1,.164),(-31.54,44.,z+.071),paint,.0)
        box("8 Border",(.149,42.1,.243),(-24.739,44.,z+.061),tile,.0)
        box("8 Rail",(.061,42.11,.066),(-24.907,44.,z+1.293),metal,.0)
        for j in range(10):
            y=25.17+4.14*j
            box("8 Door",(.113,.94,2.1),(-27.34,y+1.,z+1.189),blind,.0)
            fill=blue if (storey,j)==(1,3) else yellow if (storey,j) in ((1,6),(0,3),(0,5),(1,8)) else blind
            box("8 Unit",(.124,1.841,1.179),(-27.341,y-.647,z+1.533),fill,.0)
            box("8 Room",(.161,.127,1.223),(-27.322,y-.359,z+1.53),paint,.0)
            box("8 Louvres",(.463,1.196,.448),(-27.17,y-.313,z+.472),paint,.0)
            box("8 Column",(.166,.193,2.96),(-24.957,y-1.911,z+1.47),paint,.0)
        if storey:
            for j in range(5):
                box("8 Street glass",(1.342,.181,1.291),(-36.+1.913*j,23.231,z+1.48),blind,.0)
    for i in range(5):
        box("8 Front window",(1.127,.137,1.71),(-36.+1.913*i,23.214,1.417),
            yellow if i<2 else blind,.0)
    box("8 Hood",(13.733,42.86,.377),(-31.64,44.,9.014),tile,.0)
    for x in (-34.,-30.,-25.97):
        for y in (31.,36.,43.,56.3):
            box("8 Air",(.891,1.342,.781),(x,y,9.502),blind,.0)
    bounce((-24.17,38.,7.61),(-27.414,37.137,3.678),(1.,.386,.174),1787.,2.141)
    bounce((-23.617,27.849,4.83),(-28.417,33.941,3.747),(.181,.46,.979),971.,3.451)
    for k,(x,y) in enumerate([(-65.,18.),(-84.,33.),(-103.,71.),(-109.,93.),(-67.,97.),
             (-34.,106.),(-21.,146.),(32.,131.),(50.,86.),(31.,51.),(52.,37.)]):
        h=rng.uniform(5.,14.)
        box("8 Shed",(14.,24.,h),(x,y,h*.5),plate,.0)
        box("8 Cap",(14.7,24.9,.961),(x,y,h),blind,.0)
        for u in range(4):
            box("8 Bay",(2.661,.132,3.741),(x-4.5+3.*u,y-12.,1.871),paint,.0)
            box("8 Exit",(.633,.181,.169),(x-4.5+3.*u,y-12.,3.914),yellow if (k+u)%7==0 else metal,.0)
        if k%3==0:
            rod("8 Hopper",(x+2.,y-5.,h),(x+2.,y-5.,h+4.617),2.912,paint)
            rod("8 Hopper",(x+2.,y-5.,h+4.616),(x+2.,y-5.,h+5.777),3.043,plate,14,.3)
    for i in (-1,1):
        for j in range(7):
            x,y=16.31*i,9.+24.*j
            rod("8 Post",(x,y,.0),(x,y,6.87),.121,metal,9,.073)
            rod("8 Beam",(x-1.,y,6.67),(x+1.,y,6.67),.103,metal,7)
            for u in (-.861,.864):
                wire("8 Power",[(x+u,y+6.*k,6.7-.731*sin(k*pi*.25))for k in range(5)],.024,metal)
    rng.seed(891)
    # The outbound lanes fall behind a low hill of roofs, a final run
    # of small sodium lamps going up into the distant part of town.
    far=M("8 Far shore",(.093,.053,.071),rough=.821,emit=(.096,.049,.046),emit_strength=.47)
    prng=Random(347)
    for i in range(37):
        x=(i-18)*6.7
        h=prng.uniform(5.,19.)+6.*cos(i*.793)
        h=max(4.847,h)
        y=prng.uniform(373.,426.)
        box("8 House",(8.41,9.,h),(x,y,h*.5),far,.0)
        if i%3:
            for j in range(3):
                box("8 Dot",(.614,.14,.49),(x+1.3*j-2.71,y-4.683,h-2.1),yellow,.0)
    for k in range(23):
        side=1 if k%2 else -1
        x=(22.+rng.random()*96.)*side
        y=rng.uniform(157.,331.)
        h=rng.uniform(4.,28.)
        dx=rng.uniform(8.,23.)
        box("8 Factory",(dx,14.,h),(x,y,h*.5),plate,.0)
        if k%3==0:rod("8 Stack",(x,y,h),(x,y,h+8.),1.36,metal,8,1.14)
        for j in range(2):
            for i in range(4):
                box("8 Light",(.163*dx,.06,1.),(x+dx*(.23*i-.361),y-7.047,h-2.1*j-1.3),
                  yellow if rng.random()<.173 else blind,.0)
    # Painted lane reflectors pick out the empty side of the carriageway.
    for x in (-11.131,-7.4,-3.7,-1.07,1.07,7.4,11.131):
        for j in range(14):
            y=2.91+7.5*j
            box("8 Stud",(.157,.087,.044),(x,y,.022),yellow if j%4==0 else paint,.009)
    for j in range(9):
        x=4.5+(j-4)*1.04
        y=72.+(4.5-x)*.531
        box("8 Strip",(.428,.1,.086),(x,y,.896),yellow,.009,(0,0,-28))
    for x,y in ((-8.291,21.1),(-1.839,36.4),(7.639,32.1)):
        red=M("8 Warning",(.82,.061,.003),emit=(1.,.031,.0),emit_strength=2.4)
        triangle=[(x-.39,y,.068),(x+.39,y,.068),(x,y,.737)]
        wire("8 Warning",triangle,.049,red,None,False,True)
        rod("8 Foot",(x,y-.146,.046),(x,y+.146,.046),.038,metal)
    f=M("8 Mechanical",(.031,.037,.041),metal=.431,rough=.386)
    for x in (-10.731,-11.16,-11.59):
        y=55.86+sin(17.71*x)
        box("8 Trunk",(.382,.61,.347),(x,y,.183),f,.017,(0,0,x*47))
    bounce((-8.643,55.81,4.446),(-8.476,53.416,1.267),(.919,.641,.391),283.,1.534,True)
    bounce((-7.351,51.149,4.419),(-8.476,53.416,1.261),(.397,.569,.871),139.,2.711)



def ambulance(n):
    white=M("8 Enamel",(.726,.687,.581),metal=.276,rough=.313)
    red=M("8 Band",(.61,.037,.021),metal=.301,rough=.311)
    steel_m=steel()
    dark=rubber()
    glass=M("8 Window",(.026,.039,.044),metal=.217,rough=.129,spec=.791)
    tail=M("8 Tail",(.761,.018,.003),emit=(1.,.014,.003),emit_strength=4.)
    boxcar=empty("8 Last ambulance")
    # The rear of the vehicle is in full view passing the walker. Raised
    # roof, asymmetric rear doors, hand grips and a sinking rear axle.
    box("8 Chassis",(1.914,5.071,.329),(.0,.0,.475),dark,.113,parent=boxcar)
    box("8 Body",(2.041,4.153,1.941),(.0,-.526,1.406),white,.134,parent=boxcar)
    box("8 Roof",(1.981,4.256,.41),(.0,-.56,2.377),white,.206,parent=boxcar)
    box("8 Front",(2.014,1.731,.69),(.0,1.751,.834),white,.116,parent=boxcar)
    box("8 Glass",(1.961,.783,.844),(.0,1.427,1.578),glass,.1,(21,0,0),boxcar)
    box("8 Lip",(2.071,.131,.153),(.0,-2.68,.524),steel_m,.031,parent=boxcar)
    box("8 Step",(1.421,.397,.083),(.0,-2.753,.409),dark,.016,parent=boxcar)
    box("8 Plate",(.462,.028,.149),(.0,-2.714,.586),white,.009,parent=boxcar)
    print_on("8 Code","23  /  15",(.0,-2.73,.584),.101,dark,parent=boxcar)
    for s in (-1,1):
        x=s*.461
        box("8 Rim",(.826,.054,1.67),(s*.418,-2.611,1.443),dark,.047,parent=boxcar)
        box("8 Door",(.791,.043,1.636),(s*.418,-2.635,1.441),white,.026,parent=boxcar)
        box("8 Frosted",(.647,.02,.547),(s*.418,-2.657,1.871),glass,.017,parent=boxcar)
        box("8 Band",(.812,.021,.131),(s*.418,-2.654,1.248),red,.004,parent=boxcar)
        box("8 Stripe",(.023,4.494,.141),(s*1.021,-.368,1.248),red,.002,parent=boxcar)
        box("8 Panel",(.033,1.161,.54),(s*1.001,.0,1.833),glass,.009,parent=boxcar)
        wire("8 Pull",[(s*.131,-2.652,.858),(s*.131,-2.696,.903),
            (s*.131,-2.697,1.067),(s*.131,-2.653,1.074)],.02,dark,boxcar)
        for i in range(3):
            box("8 Hinge",(.106,.067,.06),(s*.849,-2.657,.743+i*.71),steel_m,.011,parent=boxcar)
            box("8 Rear light",(.124,.074,.147),(s*.909,-2.618,.764+i*.166),tail if i!=1 else dark,.024,parent=boxcar)
        for y in (-1.664,1.737):
            wheel=empty("8 Hub",(s*.967,y,.378))
            wheel.parent=boxcar
            rod("8 Wheel",(-.151,.0,.0),(.151,.0,.0),.379,dark,33,parent=wheel)
            rod("8 Hub",(.153*s,.0,.0),(.159*s,.0,.0),.211,steel_m,21,parent=wheel)
            for i in range(6):
                t=i*tau/6.
                rod("8 Nut",(.151*s,.163*cos(t),.163*sin(t)),(.173*s,.163*cos(t),.163*sin(t)),
                     .024,dark,7,parent=wheel)
            key(wheel,"rotation_euler",[(1,(.0,.0,.0)),(180,(-299.,.0,.0))])
        colour=(1.,.017,.003) if s<0 else (.019,.174,1.)
        siren=M("8 Roof lens "+str(s),colour,emit=colour,emit_strength=.311)
        box("8 Roof light",(.549,.321,.187),(s*.683,-2.327,2.572),siren,.069,parent=boxcar)
        box("8 Light",(.207,.08,.116),(s*.874,-2.609,2.217),siren,.024,parent=boxcar)
        pulses=[(f,.14+13.1*max(.0,s*cos(f*.411))**4)for f in range(1,n+1)]
        glow(siren,pulses)
        beacon=lamp("8 Beacon","POINT",(s*.817,-2.873,2.466),colour,17.,.311)
        beacon.parent=boxcar
        beacon.data.use_shadow=False
        intensity(beacon,[(f,4.+z*31.)for f,z in pulses])
        spill=lamp("8 Lights","SPOT",(s*.741,2.611,.827),(1.,.746,.417),1121.,.21,spot=54.)
        spill.rotation_euler=V((.139*s,3.,-.47)).to_track_quat("-Z","Y").to_euler()
        spill.parent=boxcar
        spill.data.use_shadow=False
    print_on("8 EMS","AMBULANCE",(.0,-2.664,1.446),.19,red,parent=boxcar)
    print_on("8 EMS","21",(.0,-1.423,2.59),1.174,dark,(0,0,0),boxcar)
    key(boxcar,"location",[(f,(-5.389+.246*sin(.043*f),.672*(f-75),.004+.007*sin(.703*f)))
                  for f in range(1,n+1,2)])
    key(boxcar,"rotation_euler",[(f,(.006*sin(.26*f),.004*sin(.37*f),-.021*cos(.043*f)))
                  for f in range(1,n+1,2)])


def scarf(n):
    red=W.cloth("8 Railing",(.391,.046,.021),(.573,.089,.027),thread=.0051)
    white=cotton("White",True)
    def fold(u,v,f):
        a=2.*u-1.
        t=2.*v-1.
        flap=t*t*sin(f*.161+v*6.881+u*.23)
        x=-8.144+.177*a-.196*t*t+.147*flap
        y=-.951+.089*t+.044*sin(4*t+.23*u)+.017*sin(23*u-1.3*t)*sin(5*t+u*.47)
        z=7.413-.557*abs(t)**1.74+.016*cos(u*21-3.41*t)+.093*flap
        return x,y,z
    cloth=profile("Wool",red,lambda u,v:fold(u,v,1),22,44,None,.004)
    cloth.data.materials.append(white)
    for p in cloth.data.polygons:
        if p.index//22 in [2,4,38,39,41]:p.material_index=1
    cloth.shape_key_add(name="Original")
    frames=[1,5,9,13,17,21,25,29,33,37,41]
    for i,f in enumerate(frames[1:],1):
        shape=cloth.shape_key_add(name="Breeze")
        for k,p in enumerate(shape.data):
            j,x=divmod(k,23)
            p.co=fold(x/22,j/44,f)
        keys=[(frames[i-1],.0),(f,1.)]
        if i<len(frames)-1:keys.append((frames[i+1],.0))
        key(shape,"value",keys)
    bounce((-7.471,-2.617,8.247),(-8.145,-.989,7.114),(.737,.437,.216),27.,.813)


def direct(tid,s,scene,actors,n):
    evening(scene)
    ambulance(n)
    scarf(n)
    focus(scene,[(1,1.783),(8,1.817),(13,2.382),(19,24.),(28,49.),(53,83.),(73,52.),
        (94,21.4),(107,19.7),(116,26.1),(127,43.4),(138,49.),(147,54.51),(179,55.44)],6.71)
    exposure(scene,[(1,.271),(15,.167),(33,-.247),(67,-.061),(91,.189),
              (123,.321),(137,.09),(156,-.059),(179,.127)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    a=actors["patient"]
    collar_fit(a,-.005)
    path=[]
    guides=[]
    for i,shoulder in enumerate(a["bp"]["RightArm"]):
        f=i+1
        wave=H.keyed([(1,.0),(88,.0),(99,.237),(117,.94),(123,.871),(131,1.),
                 (139,.877),(144,.956),(151,1.),(159,.777),(167,.371),(175,.0)],f)
        delta=V((.267+.146*cos(.216*f),-.167,-.217+.619*wave))
        path.append((f,tuple(shoulder+delta),min(1.,wave*1.83)))
        guides.append((f,tuple(shoulder+V((.249,-.191,.017)))))
    plant(a,"Right",path,guides)

