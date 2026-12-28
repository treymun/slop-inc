"""August in Spain. Someone holds out their cardboard finder. As the
eclipsed disc slides across the glass the lamps begin to show in town,
and the crowd discovers it's dark enough to see stars.
"""
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble


def prepare(tid,s):
    slate(s,"phone","Under a low evening sun. A cardboard finder sweeps into frame, disappears into a long zoom, and falls away as the lights come up below.",
          [(1,"distant voices in square, light breeze"),(7,"folded paper rubs"),
           (11,"finder nudged by thumb"),(24,"wind brushes mic"),(37,"sharp intake of breath"),
           (48,"small ripples in the crowd"),(59,"voices die away"),
           (69,"a near breath held"),(73,"one whistle cuts silence"),(79,"surprise and delight"),
           (92,"card falls back against sleeve"),(101,"applause behind"),
           (111,"church bell tolls"),(129,"low voices cheer over shutter snaps"),
           (149,"second bell toll"),(169,"distant scooter passes")])
    o=gallery(s,1)
    o.update(sun_s=31.,sun_deg=.413,bead_s=32.,glare_s=.28,glow=.332,
       hglow=.761,amb=.531,glare_size=6.5,n_houses=192,hglow_w=.157,glare_hole=.169,
       sky_stops=[(.0,(1.,.31,.093)),(.071,(.96,.397,.201)),(.16,(.693,.234,.184)),
         (.264,(.23,.159,.343)),(.474,(.064,.091,.286)),(1.,(.013,.033,.119))],
       sky_stops2=[(.0,(.446,.172,.113)),(.103,(.134,.067,.171)),(.21,(.056,.064,.219)),
                      (.367,(.014,.034,.137)),(1.,(.011,.021,.074))],
       hglow_col=(1.,.38,.149),glow_col=(1.,.574,.161),lamp_s=6.31)
    s.update(fx={},props={},light_scale=.814,ambient_scale=.614,yaw=162.,pos=(.718,-2.42,30.))
    s["scan8"].update(flare=69,handset=23,wear=.641,pickup=1.047)
    act(s,10,"calm",[(1,.21),(14,.359),(62,.19),(76,.67),(108,.4),(142,.78),(172,.29)],
         [(1,.317,.4),(26,.226,-.61),(41,-.318,.26),(75,.17,.391),(133,.473,.43),(153,.41,.203)],
         cut="short02",shirt="linen",lived=True,tuck=True,wear=.633,
         gripL=[(1,.447),(31,.496),(81,.489),(96,.557),(117,.489),(159,.522)],
         blink=[13,33,69,76,97,112,146,157])
    p=s["extras"][0]
    p.update(pos=(-.569,-1.34,30.),yaw=192.)
    act(p,6,"calm",[(1,.13),(65,.2),(89,.74),(113,.121),(139,.733),(169,.319)],
        [(1,.48,.167),(76,.04,.321),(124,-.271,.627),(139,.32,.28),(164,.19,.58)],
        cut="ponytail01",outfit="zipper",dye=3,blink=[41,59,88,125,152],
        gripR=[(1,.14),(61,.26),(84,.111),(138,.163),(152,.077),(176,.316)])
    for a,sign in ((p,1),(s,-1)):
        pose(a,"Head","x",[(1,-13),(21,-6),(44,-17),(75,-12),(106,-23),(128,-14),(157,-26),(171,-17)])
        pose(a,"Head","y",[(1,7*sign),(31,26*sign),(63,-9*sign),(111,5*sign),
              (129,36*sign),(161,-4*sign),(180,7*sign)])
    # The narrow portion of this zoom covers just under eight degrees.
    # Follow the last crescent into the middle of the sensor, overshooting
    # into the sky for a moment at totality.
    marks=[]
    for f,x,h in [(1,.062,.182),(9,.031,.17),(18,-.019,.173),(28,.009,.169),
         (41,.009,.178),(54,.0004,.177),(65,.003,.173),(72,-.0023,.169),
         (77,-.0063,.174),(84,-.002,.18),(92,-.011,.199),(98,-.014,.132),
         (116,-.074,.017),(133,-.103,.036),(146,-.084,.053),(165,-.026,.014),(180,.003,.037)]:
        u=H.keyed([(1,.0),(92,.0),(112,.31),(152,.846),(180,1.)],f)
        pos=(.3+.01*sin(.051*f)-.081*u,-3.001+.021*sin(.036*f)-1.162*u,31.7+.003*cos(.156*f)+.174*u)
        marks.append((f,pos,(pos[0]+21*x,pos[1]+21,pos[2]+21*h)))
    mark(s,marks,[(1,37),(13,44),(23,51),(38,138),(58,303),(71,331),
         (82,282),(89,153),(97,54),(109,29),(127,26),(151,31),(172,34),(180,32)],.0011,.773,329)


def finder(a,n):
    from modern8_watch import align
    from modern8_contact import plant
    card=empty("8 Solar viewer")
    red=M("8 Red board",(.541,.047,.012),rough=.594)
    ivory=M("8 Legend",(.963,.783,.411),rough=.673)
    black=M("8 Ribbed plastic",(.013,.024,.039),rough=.373)
    for i in (-1,1):
        box("8 End",(.051,.113,.003),(.068*i,.0,.0),red,.001,(90,0,0),card)
        box("8 Stripe",(.085,.032,.003),(.0,.0,.0405*i),red,.001,(90,0,0),card)
        box("8 Black",(.006,.004,.051),(.045*i,.0,.0),black,.001,parent=card)
        box("8 Black",(.09,.004,.004),(.0,.0,.026*i),black,.001,parent=card)
    ring("8 Totality",(-.067,-.002,.0),.015,.002,ivory,(0.,-1.,.0),card)
    sphere("8 Star",(-.054,-.002,.008),.0054,ivory,(1.,.21,1.),card)
    print_on("8 Eclipse","ECLIPSE",(.0,-.002,.042),.016,ivory,parent=card)
    print_on("8 Date","12   VIII    2026",(.0,-.002,-.041),.0114,ivory,parent=card)
    for z in (-.033,.029):
        box("8 Binding",(.031,.032,.009),(.094,.0,z),black,.001,parent=card)
    rod("8 Grip",(.103,.0,-.117),(.103,.0,.056),.01386,black,24,parent=card)
    for j in range(9):
        ring("8 Ridge",(.103,.0,-.089+j*.015),.01371,.00087,red,parent=card)
    tint,nt,out=H.node_mat("8 Filter","BLENDED")
    tr=nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value=(.162,.24,.238,1.)
    nt.links.new(tr.outputs[0],out.inputs["Surface"])
    profile("Glass",tint,lambda u,v:(.096*(u-.5),.0,.061*(v-.5)),2,2,card)
    frames=[]
    for f in range(1,n+1):
        u=H.keyed([(1,.44),(8,.016),(13,-.037),(22,.0),(76,.0),(84,.124),(98,.91),(123,1.)],f)
        pos=V((.3+.009*sin(.051*f)+.106*u+.003*cos(f*.191),
               -2.547+.011*sin(.036*f)+.319*u,31.779+.003*sin(.259*f)-.419*u))
        roll=.09+.047*sin(.283*f)+.58*u
        turn=.031+.033*sin(.193*f)-1.183*u
        axis=Quaternion(U,turn)@Quaternion((0.,1.,.0),roll)@Quaternion((1.,.0,.0),.157+.43*u)
        frames.append(Matrix.Translation(pos)@axis.to_matrix().to_4x4())
    fasten(card,frames,(0.,0.,0.))
    mat=Matrix(((-1.,.0,.0),(.0,.0,1.),(.0,1.,.0))).to_quaternion()
    # The thumb stays on the rubber grip just outside the glass.
    from mathutils import Euler
    mat=Euler((-.0121,.0552,-.0307)).to_quaternion()@mat
    pts=[(f,m@V((.192845,-.041733,-.057886)),1.)for f,m in enumerate(frames,1)]
    plant(a,"Left",pts,[(1,(.49,-2.532,31.264)),(13,(.622,-2.599,31.501)),
              (79,(.597,-2.61,31.509)),(114,(.513,-2.184,31.137)),(n,(.573,-2.293,31.073))])
    align(a,"Left",lambda f:frames[f-1].to_quaternion()@mat)



def vesper(n):
    # Angular masonry and two bronze bells just left of the sun.
    stone=M("8 Rose stone",(.349,.239,.181),tex="concrete.png",tile=2.7)
    old=M("8 Aged sandstone",(.226,.13,.072),tex="concrete.png",tile=1.617)
    metal=M("8 Bronze",(.117,.071,.046),metal=.419,rough=.766)
    tile=M("8 Roof tile",(.239,.061,.029),rough=.913)
    x,y=-11.267,45.37
    box("8 Church",(7.1,14.,17.),(x,y,26.5),stone,.03)
    for z,w,h in ((33.47,7.17,.31),(34.74,7.21,.13),(35.,7.49,.376),(35.21,7.743,.117)):
        box("8 Cornice",(w,14.69,h),(x,y,z),old,.041)
    for j in (-1,0,1):
        box("8 Rib",(.746,6.71,3.569),(x+2.78*j,y-3.182,37.013),stone,.021)
    for z,w,h in ((38.644,7.192,.23),(38.84,7.481,.217),(39.,7.716,.21)):
        box("8 Eave",(w,w,h),(x,y-3.18,z),old,.047)
    rod("8 Belfry",(x,y-3.18,39.06),(x,y-3.18,43.827),5.412,tile,4,.073).rotation_euler.z=pi/4
    rod("8 Cap",(x,y-3.18,43.8),(x,y-3.18,45.061),.081,metal)
    rod("8 Bar",(x-.537,y-3.18,44.593),(x+.537,y-3.18,44.593),.064,metal)
    for j in (-1,1):
        cx=x+j*1.39
        for t in (y-6.29,y-.116):
            wire("8 Arch",[(cx+1.107*cos(pi*k/16),t,37.49+1.125*sin(pi*k/16))
                 for k in range(17)],.241,stone)
        mount=empty("8 Swing",(cx,y-3.146,37.493))
        rod("8 Bell",(0,0,.0),(0,0,-1.34),.293,metal,32,.621,mount)
        rod("8 Lip",(0,0,-1.253),(0,0,-1.416),.573,metal,32,.741,mount)
        rod("8 Clapper",(0,0,-1.37),(0,0,-1.626),.1,metal,10,.181,mount)
        rod("8 Beam",(cx-1.46,y-3.146,37.543),(cx+1.46,y-3.146,37.543),.136,old)
        if j<0:
            key(mount,"rotation_euler",[(96,(0,0,0))]+[(f,(.0,.91*sin((f-97)*pi/38),.0)) for f in range(97,n+1)])
    lamp_=lamp("8 Belfry light","AREA",(x,y-8.131,33.238),(1.,.574,.237),.0,3.123)
    lamp_.rotation_euler=(V((x,y-5.731,38.319))-lamp_.location).to_track_quat("-Z","Y").to_euler()
    intensity(lamp_,[(1,.0),(98,.0),(101,616.),(103,76.),(107,912.),(126,1261.)])
    for i in range(7):
        sphere("8 Cypress",(-5.313-i*1.729,18.73,29.37),.667,metal,(1.,1.,4.+1.734*sin(i*.68)))
    # A real catenary on the overlook. First one side then the other.
    cord=rubber()
    light=M("8 Frost",(.53,.426,.254),emit=(1.,.439,.097),emit_strength=.0)
    glow(light,[(1,.0),(91,.0),(94,2.727),(97,.863),(103,4.339)])
    for x in (-4.,4.,.0):
        rod("8 Post",(x,1.733,30.93),(x,1.733,31.437),.026,metal)
        sphere("8 Knob",(x,1.733,31.451),.039,metal)
    for side in (-1,1):
        cordpts=[(side*i/4,1.713,31.426-.229*(1.-((i-8)/8)**2))for i in range(17)]
        wire("8 Cord",cordpts,.008,cord)
        for x,y,z in cordpts[1::2]:
            rod("8 Holder",(x,y,z),(x,y,z-.037),.019,metal,10)
            sphere("8 Lamp",(x,y,z-.06),.028,light,(1.,1.,1.19))


def direct(tid,s,scene,actors,n):
    vesper(n)
    silver(scene,"ec",72)
    for ob in scene.objects:
        if ob.type=="LIGHT" and ob.name.startswith("ec_lampl"):
            ob.data.use_shadow=False
        elif ob.type=="MESH" and ob.name.startswith("ec_lamp"):
            ob.scale=(.534,.534,.534)
    r=Random(109)
    spots=[]
    for i in range(-4,5):
        if i in (0,-1,1,2):continue
        spots.append(spectator((i*.671-.161,.961+.136*r.random(),30.),r.uniform(161,202),
                     r.choice(("camera","watch","point","cheer")),r.randint(66,94),tilt=.184))
    spots.append(spectator((1.052,.31,30.),172,"clap",87,tilt=.18))
    spots.append(spectator((-.057,.831,30.),171,"cheer",83,h=.931,tilt=.211))
    ensemble(spots,n,59)
    # The phone throws cool light onto the finder. The lighted doorway
    # reflects on the spectators only after the field iris has recovered.
    bounce((.373,-2.892,31.801),(.417,-2.38,31.733),(.26,.61,.97),
           [(1,1.014),(41,.599),(89,.26),(112,.13)],.135)
    bounce((.271,-4.517,32.264),(.361,-.529,31.449),(.331,.624,.921),
           [(1,11.),(41,9.),(71,3.1),(99,1.),(116,4.31),(161,4.73)],1.431)
    bounce((-1.916,-2.018,31.891),(.043,-1.146,31.514),(1.,.384,.101),
           [(1,.0),(91,.0),(102,13.71),(113,6.31),(122,13.4)],.526,True)
    bounce((1.791,-3.291,31.517),(.141,-2.481,31.623),(1.,.541,.226),
           [(1,.0),(97,.0),(105,4.57),(138,6.17),(152,5.34)],.439)
    bounce((.193,1.431,31.447),(-.141,-1.171,31.514),(1.,.401,.167),
           [(1,.0),(92,.0),(94,5.4),(98,1.97),(103,9.677)],1.716)
    exposure(scene,[(1,-.371),(11,-.371),(25,-.461),(38,-.09),(54,.076),
                  (67,.424),(72,.34),(78,.363),(86,.717),(99,-.18),(117,.073),(137,.236)])
    focus(scene,[(1,.42),(11,.449),(19,.46),(24,1.21),(29,31.),(36,6300.),
         (77,6391.),(89,411.),(99,2.679),(114,3.634),(129,1.743),(149,3.64),(169,4.619)],8.17)


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_watch import align
    a,b=actors["patient"],actors["extra0"]
    collar_fit(a,-.005)
    collar_fit(b,.102)
    finder(a,n)
    plant(b,"Right",[(1,(-.416,-1.133,31.154),.29),(72,(-.461,-1.091,31.411),.743),
         (88,(-.39,-1.049,31.774),1.),(97,(-.373,-.984,31.681),1.),
         (129,(-.212,-1.081,31.516),.947),(151,(-.149,-.944,31.733),1.),
         (176,(-.231,-1.066,31.694),1.)],
          [(1,(-.37,-1.201,31.176)),(82,(-.396,-1.279,31.494)),(158,(-.137,-1.166,31.463))])
    align(b,"Right",lambda f:Quaternion(U,1.671)@Quaternion((.0,1.,.0),-.81+.31*sin(f*.081))
            @Quaternion((1.,.0,.0),-1.427),[(1,.0),(59,.0),(86,1.),(n,1.)])



def silver(scene,prefix,contact):
    """Resolve the corona at the long end of the lens. Variable length
    streamers extend from a thin rim, obscured at centre by the actual
    moon. Give the last, much smaller bead a glancing diffraction spike."""
    import numpy as np
    cor=scene.objects[prefix+"_corona"]
    bead=scene.objects[prefix+"_bead"]
    for v in bead.data.vertices:
        v.co*=.314
    for i in range(4):
        prom=scene.objects[prefix+"_prom"+str(i)]
        for p in prom.data.vertices:
            p.co.x*=.446+.123*cos(i*4.)
            p.co.z*=.321+.148*sin(i*4.)
    def raster(name,n):
        img=bpy.data.images.new(name,n,n,alpha=True,float_buffer=True)
        img.colorspace_settings.name="Non-Color"
        img.alpha_mode="CHANNEL_PACKED"
        xy=np.linspace(-1.,1.,n,dtype=np.float32)
        x,y=np.meshgrid(xy,xy)
        a=np.arctan2(y,x)
        r=np.sqrt(x*x+y*y)
        return img,a,r
    def fill(img,pixels):
        img.pixels.foreach_set(np.stack(pixels,axis=2).astype('f').ravel())
        img.update()
    img,a,r=raster("8 Solar field",768)
    r=r*5
    u=np.maximum(.0,r-1.043)
    # Radial structure with two longer fans towards the equator,
    # widening as they run out. No black surround over the sky colour.
    bend=a+.147*np.sin(a*3.052)*np.minimum(1.,u)
    f1=.41+.19*np.cos(bend*2.-.641)+.08*np.sin(bend*5.81+.611)
    f2=.49+.21*np.sin(13*bend+.72)+.146*np.sin(18*bend+.987)
    beam=np.exp(-u/(.19+f1*(.12+f2**3*1.49)))
    chop=.5+.19*np.cos(94*bend+np.sin(31*bend))+.14*np.sin(bend*63.+.11)
    fine=.53+.11*np.sin(116*bend-.14)+.18*np.sin(bend*187.)
    length=(.097+f1*.413+.194*chop)
    flux=beam*(.123+.673*chop+.39*fine)+.14*np.exp(-u/length)
    flux+=.93*np.exp(-u/.123)
    bright=np.minimum(1.,flux)*np.maximum(.0,np.minimum(1.,4.891-r))
    tone=.761+.148*f2
    fill(img,[tone, .946+.151*chop,1.+.297*fine,bright])
    mat=cor.active_material
    node=next(k for k in mat.node_tree.nodes if k.type=="TEX_IMAGE")
    node.image=img
    em=next(k for k in mat.node_tree.nodes if k.type=="EMISSION")
    em.inputs["Strength"].default_value=3.67
    # A small optical star. This is fixed to the last visible sliver.
    img,a,r=raster("8 Diamond",384)
    cross=np.exp(-np.abs(np.sin((a+.34)*2.))*r*135.)
    cross+=.387*np.exp(-np.abs(np.sin((a-.441)*2.))*r*227.)
    s=np.minimum(1.,np.exp(-r*11.)+.37*np.exp(-r*3.21)*cross)
    s*=np.clip((.997-r)*3.,.0,1.)
    flat=np.full_like(s,1.)
    fill(img,[flat,.936*flat,.841*flat,s])
    mat=cor.active_material.copy()
    nt=mat.node_tree
    nt.animation_data_clear()
    node=next(k for k in nt.nodes if k.type=="TEX_IMAGE")
    node.image=img
    burst=next(k for k in nt.nodes if k.type=="EMISSION")
    burst.inputs["Strength"].default_value=14.
    amp=nt.nodes["corona_k"].outputs[0]
    for delta,value in ((-7,.0),(-5,.179),(-3,1.),(-1,.29),(1,.0)):
        amp.default_value=value
        amp.keyframe_insert("default_value",frame=contact+delta)
    star=H.disk("8 Last ray",cor.dimensions.x*.154,bead.location,mat,48)
    star.rotation_mode="QUATERNION"
    star.rotation_quaternion=cor.rotation_quaternion
    H.hide_keys(star,[(0,0),(contact-6,1),(contact+2,0)])

