"""Watching through each other's screens on the promenade, July 4, 2026.
The near camera's fireworks use the identical burst positions and timings,
inside its own small moving viewfinder. The horizon hangs for a moment as
our friend pushes up on tiptoes and a final exposure run overwhelms us.
"""
import numpy as np
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble
from modern8_inlet import tide

ROUNDS=[
 (8,(-43,210,79),"gold","willow",51),
 (23,(51,240,98),"red","peony",51),
 (32,(-19,266,63),"blue","peony",42),
 (48,(-87,275,131),"white","ring",68),
 (57,(66,281,91),"silver","willow",69),
 (68,(18,270,135),"gold","peony",46),
 (75,(-23,210,113),"red","peony",59),
 (84,(-118,230,64),"gold","willow",52),
 (94,(84,246,64),"red","peony",35),
 (99,(36,210,95),"blue","ring",61),
 (111,(-43,268,113),"white","peony",48),
 (116,(11,252,111),"blue","willow",52),
 (121,(76,231,113),"red","peony",70),
 (125,(-124,294,109),"blue","peony",69),
 (132,(-21,213,114),"white","willow",82),
 (137,(-59,247,56),"red","ring",44),
 (138,(55,257,128),"white","peony",81),
 (141,(-7,283,87),"gold","peony",72)]


def prepare(tid,s):
    slate(s,"phone","The same gold shell in two viewfinders. The filmer lifts up above the crowd for a clear sight of the water, jostled in the final salute.",
      [(1,"distant horn and excited people by the water"),(9,"first cheers, quiet whistle from radio"),
       (18,"someone close says look"),(28,"plastic clack"),(31,"first shell report"),
       (41,"choppy water and motorboat"),(46,"second wider report"),(56,"third bang"),
       (63,"high crackling fading"),(72,"larger report"),(81,"silver shower and female whoop"),
       (91,"feet on the paving"),(100,"close shout, multiple reports"),(108,"palm strikes rail"),
       (118,"closer report"),(123,"big report"),(135,"big bang with rattle on rail"),
       (140,"triple boom"),(146,"very loud crack and phone overloaded")])
    o=gallery(s)
    o.update(amb=.063,glare_s=.264,glare_t=1.27,fw_light=1270000.,smoke_d=.00217,
             sky_emit=1.086,fw_w=1.412,shells=ROUNDS,n_pier=87,
             ships=[[-79,230,21,68],[37,202,-11,56],[158,397,25,69],[-6,320,18,56],
                    [-275,450,-27,74],[311,530,8,59]])
    # A submerged streak is not the reflection. Light up each facing crest.
    fire=H.fireworks_post
    def original(name,shells,frames,cmats,**opts):
        opts["reflect"]=None
        return fire(name,shells,frames,cmats,**opts)
    H.fireworks_post=original
    s.update(props={},fx={},ambient_scale=.117,light_scale=.941,pos=(.478,-2.053,.0),yaw=188.)
    s["scan8"].update(flare=134,handset=28,pickup=1.151,wear=.52)
    act(s,9,"calm",[(1,.17),(12,.311),(34,.74),(53,.483),(83,.273),(135,.747)],
        [(1,-.144,.061),(21,.193,.24),(33,-.283,.518),(51,.178,.456),
          (81,.043,.171),(130,-.099,.512)],blink=[18,28,62,87,135,149],
        shirt="linen",lived=True,wear=.66,tuck=True,cut="short02",
        gripL=[(1,.554),(17,.557),(24,.551),(33,.563),(74,.568),(121,.551),(138,.562)],
        gripR=[(1,.32),(36,.281),(68,.537),(92,.661),(131,.293)])
    pose(s,"Head","y",[(1,-9),(19,-14),(29,-7),(45,6),(94,-11),(138,4)])
    pose(s,"Head","x",[(1,-4),(16,1),(27,-14),(36,-22),(74,-11),(98,-21),(149,-29)])
    mark(s,[(1,(.017,-2.337,1.488),(.153,-1.873,1.545)),
      (10,(.02,-2.34,1.517),(.136,-1.843,1.546)),
      (17,(.033,-2.349,1.481),(.14,-1.831,1.564)),
      (26,(.016,-2.447,1.604),(.118,-1.794,1.789)),
      (33,(-.196,-2.647,1.863),(-.21,-1.83,1.971)),
      (41,(-.477,-2.577,2.019),(-.511,-1.27,2.21)),
      (55,(-.466,-2.419,2.083),(-.544,.53,2.716)),
      (67,(-.434,-2.261,2.136),(-.114,1.53,3.162)),
      (86,(-.384,-2.211,2.061),(-.91,2.046,3.393)),
      (94,(-.413,-2.116,2.116),(-.981,2.41,3.21)),
      (109,(-.261,-2.039,1.913),(.081,1.27,2.697)),
      (113,(-.241,-2.021,2.031),(.096,1.237,2.731)),
      (127,(-.172,-2.096,2.112),(.211,2.089,3.69)),
      (134,(-.213,-2.163,2.117),(-.517,2.169,3.818)),
      (149,(-.114,-2.262,2.047),(-.211,1.604,3.141))],
      [(1,57),(19,53),(26,37),(37,26),(47,24),(54,25),(81,27),(97,24),(120,25),(146,27)],
      .00377,-1.493,1766)


def finder(body,n):
    rng=Random(861)
    border=M("8 Silicone",(.009,.013,.024),rough=.36)
    lcd=M("8 OLED",(.004,.009,.013),rough=.32,emit=(.029,.048,.11),emit_strength=.631)
    white=M("8 LED",(.376,.49,.623),emit=(.557,.68,1.),emit_strength=.639)
    red=M("8 Rec",(.701,.024,.016),emit=(1.,.037,.013),emit_strength=1.919)
    glow(red,[(f,.741+abs(sin(f*.157))*2.11)for f in range(1,n+1,4)])
    box("8 Case",(.165,.014,.081),(.0,.0,.0),border,.006,parent=body)
    box("8 Camera",(.154,.002,.073),(.0,-.007,.0),lcd,.0008,parent=body)
    print_on("8 Counter","REC",(-.054,-.009,.03),.0059,white,parent=body)
    rod("8 Rec",(-.067,-.008,.03),(-.067,-.0096,.03),.0029,red,14,parent=body)
    ring("8 Stop",(.066,-.009,.0),.0079,.00091,white,(.0,1.,.0),body)
    box("8 Pause",(.0074,.001,.0074),(.066,-.009,.0),red,.0004,parent=body)
    for i in range(61):
        x=rng.uniform(-.072,.072)
        box("8 Shore",(.00131,.00086,rng.uniform(.0007,.00174)),
            (x,-.00891,-.022+.0011*cos(x*361.)),white,0.,parent=body)
    for i in (0,1,2):
        for j in range(13):
            k=j/13
            x=[-.042,.021,-.004][i]-.008+.016*k
            z=-.021+.021*(.5-abs(k-.5))
            box("8 Boat",(.00091,.00091,.00091),(x,-.0091,z),white,.0,parent=body)
    # Miniature perspective projection, with a two-frame delay from readout.
    for i,(burst,at,col,kind,size) in enumerate(ROUNDS[:7]):
        shell=H.Firework(at,burst,col,kind,n=70 if kind=="ring"else 110,
                  life=60,launch=(at[0]+Random(i).uniform(-10,10),at[1],-2.5),seed=i,radius=size)
        rgb=H.FW_COLORS[col]
        spark=M("8 Cluster "+str(i),rgb,emit=rgb,emit_strength=2.7)
        glow(spark,[(1,.0),(burst+1,1.),(burst+2,9.2),(burst+6,4.1),
             (burst+13,2.731),(burst+33,1.611),(burst+50,.091)])
        def position(f):
            k=f-burst-2.
            pts=shell.pos(max(.0,k/30.))[::2]
            x=.113*pts[:,0]/pts[:,1]-.001*sin(f*.23)
            z=.104*pts[:,2]/pts[:,1]-.023-.00271*sin(f*.14)
            p=np.stack((x,np.full_like(x,-.0091),z),axis=1)
            r=np.where((abs(x)<.072)&(abs(z)<.034),.000683,.0)
            if k<0 or k>49:r*=.0
            r*=.7+.4*np.cos(k*.87+np.arange(len(x)))**2
            return (p[:,None,:]+r[:,None,None]*np.asarray([(-1,0,-1),(1,0,-1),
                    (1,0,1),(-1,0,1)])[None,:,:]).reshape((-1,3)).astype('f')
        verts=position(1)
        sparks=H.mesh_from("8 Cell",verts,np.arange(len(verts)).reshape((-1,4)),spark,False)
        sparks.parent=body
        sparks.shape_key_add(name="Off")
        for f in range(burst+2,burst+52,2):
            keypose=sparks.shape_key_add(name=str(f),from_mix=False)
            keypose.data.foreach_set("co",position(f).ravel())
            key(keypose,"value",[(f-2,.0),(f,1.),(f+2,.0)])
        H._interp(sparks.data.shape_keys,"LINEAR")
    return body


def direct(tid,s,scene,actors,n):
    hide("hb_water")
    harbour(s["set_opts"],n)
    watchers=[]
    rnd=Random(119)
    for pt in s["set_opts"]["_spots"]:
        x,y=pt["pos"][:2]
        if -.3>y and abs(x)<2.3:continue
        if y<2. and abs(x)<1.91:continue
        style=rnd.choice(("watch","cheer","clap","point","watch","phone"))
        watchers.append(spectator(pt["pos"],pt["yaw"],style,rnd.randint(4,119),tilt=.336))
    for x,y,mode,at in [(-1.218,-.946,"phone",27),(-2.31,-.74,"jump",93),(-1.76,.254,"clap",14),
          (.762,.164,"watch",32),(1.844,-.119,"cheer",68),(-.081,.027,"watch",67)]:
        watchers.append(spectator((x,y),180+rnd.uniform(-14,14),mode,at,tilt=.31,h=.931))
    ensemble(watchers,n,13,4,individual=True)
    # Each facing band receives the light from a sector of sky.
    highlights=[]
    for slope in (-.354,-.067,.281):
        for color,tones in [((1.,.373,.076),("gold","red")),((.274,.493,1.),("blue","white","silver"))]:
            shells=[(f,x/y,k)for f,(x,y,z),col,k,r in ROUNDS if col in tones]
            def streak(j):
                return .041+sum(exp(-(j-f)/13.-abs(slope-x)*9.118)*
                            (1.171 if k=="ring"else 2.483)for f,x,k in shells if f<=j)
            highlights.append((slope,.041,color,[(j,streak(j))for j in range(1,n+1,2)]))
    for x,y,az,l in s["set_opts"]["ships"]:
        highlights.append((x/y,.017,(1.,.83,.611),.621))
    tide("Harbour",-2.491,1.,n,False,highlights)
    H.volume_range(539.,135.,"4",47)
    scene.eevee.use_volume_custom_range=True
    find=lamp("8 LCD","POINT",(.247,-1.878,1.533),(.276,.413,.927),.183,.086)
    key(find,"location",[(i+1,tuple(m.translation+V((.0,-.121,.0))))for i,m in enumerate(framing(n))])
    intensity(find,[(1,.117),(9,.347),(24,.69),(32,.167),(59,.141),(98,.14),(136,.871)])
    find.data.use_shadow=False
    bounce((1.941,-2.347,3.71),(.463,-1.927,1.381),(1.,.537,.179),34.,1.371)
    bounce((-.919,-1.671,2.046),(.413,-2.,1.811),(.141,.344,.767),3.74,.571)
    for i,col in enumerate(((1.,.127,.019),(.16,.307,.911))):
        fire=[f for f,at,tone,style,r in ROUNDS if (tone in ("gold","red"))==(i==0)]
        bounce((-2.+4.*i,3.46,4.18),(.0,-1.,1.3),col,
          [(f,17.+321.*sum(exp((j-f)*.124) for j in fire if j<=f))for f in range(1,n+1,2)],2.271)
    exposure(scene,[(1,.291),(14,.047),(22,.116),(27,.376),(34,.921),(51,.086),
          (66,.297),(83,-.267),(92,.371),(109,.211),(120,.487),(131,.433),
          (135,1.259),(139,.974),(145,-.87),(149,-.333)])
    focus(scene,[(1,.529),(8,.51),(19,.527),(27,.681),(35,1.217),
          (40,119.),(53,193.),(76,119.),(110,11.37),(119,41.1),(135,164.),(149,93.)],3.727)


def framing(n):
    frames=[]
    for f in range(1,n+1):
        up=H.keyed([(1,.0),(14,.09),(17,.0),(26,.67),(34,1.),(52,.871),
               (75,.95),(96,.716),(111,.62),(121,.718),(135,.987)],f)
        x=.157+.118*up+.014*sin(f*.119)
        y=-1.839+.017*cos(f*.163)+.09*up
        z=1.543+.257*up+.009*sin(f*.331)
        q=Quaternion(U,.121+.047*sin(f*.07)-.098*up)@Quaternion((1.,.0,.0),.114+.251*up)@Quaternion((.0,1.,.0),.043*sin(f*.239))
        frames.append(Matrix.Translation(V((x,y,z)))@q.to_matrix().to_4x4())
    return frames


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_watch import align
    a=actors["patient"]
    collar_fit(a,-.005)
    frames=framing(n)
    phone=finder(empty("8 Glass"),n)
    fasten(phone,frames,(.0,.0,.0))
    plant(a,"Left",[(i+1,tuple(m@V((-.12709,-.02519,-.11711))),1.)for i,m in enumerate(frames)],
         [(1,(.081,-2.014,1.311)),(24,(.131,-1.983,1.463)),(36,(.147,-1.96,1.559)),
              (66,(.171,-1.947,1.477)),(96,(.211,-1.993,1.47)),(150,(.124,-1.954,1.581))])
    # Finger pads catch on the back, thumb presses the lower left bezel.
    # Roll from the carrier's frame to the plane of the screen.
    axis=Matrix(((.0,.0,1.),(.0,-1.,.0),(1.,.0,.0))).to_quaternion()
    roll=Quaternion(U,-1.24894)@Quaternion((.0,1.,.0),-.33579)@Quaternion((1.,.0,.0),-.69547)
    align(a,"Left",lambda f:frames[f-1].to_quaternion()@roll@axis@Quaternion((.0,1.,.0),.271))


def harbour(o,n):
    """The clip opens on a miniature of topmast lights and signal lines.
    Resolve the pinpoints into a fleet at anchor, catching the bursts."""
    scene=bpy.context.scene
    iron=M("8 Painted jetty",(.037,.067,.079),rough=.44)
    wood=M("8 Timber",(.096,.076,.047),rough=.81)
    footlight=M("8 Lamp",(.316,.267,.121),emit=(1.,.64,.26),emit_strength=2.713)
    halyard=M("8 Halyard",(.189,.19,.171),rough=.63)
    for i in range(2):
        rr=scene.objects["hb_pier_rail"+(".001" if i else "")]
        for j in range(44):
            x=-63.+126.*j/43
            rod("8 Pier rail",(x,.0,-1.166),(x,.0,.061),.064,iron,parent=rr)
            if j%3==2:
                rod("8 Mooring",(x,.0,-4.161),(x,.0,-.789),.193,wood,parent=rr)
                rod("8 Bulwark",(x,.0,-.824),(x,.0,-.71),.197,footlight,parent=rr)
        rod("8 Pier rail",(-63.,.0,-.476),(63.,.0,-.476),.043,iron,parent=rr)
    for i,(x,y,yaw,L0) in enumerate(o["ships"]):
        ship=scene.objects["ts_s"+str(i)]
        sheet=M("8 Storm display",(.503,.541,.416),rough=.89,
            emit=(.817,.481,.24) if i%3==0 else (.373,.581,.883),emit_strength=.17)
        glow(sheet,[(f,.081+sum(.281*exp(-(f-at)/9.-abs(x/y-a/b)*1.457)
                    for at,(a,b,c),col,style,size in ROUNDS if f>=at))for f in range(1,n+1,3)])
        z=-2.5+.078*L0
        for k,(mx,h)in enumerate(((.278,.68),(.0,.75),(-.261,.68))):
            # Small triangular pennants stretched on the inner stays.
            rise=h*(.44+.17*(1. if k==1 else .0))
            def billow(u,v):
                w=u*(1.-v)
                xx=mx+.232*w+.017
                yy=-.013-.044*sin(pi*u)*sin(pi*v)-.004*sin(31.*v+u)
                zz=.114+.08*w+v*rise
                return L0*xx,L0*yy,L0*zz+z
            profile("Display",sheet,billow,11,17,ship)
            for v in (.0,1.):
                rod("8 Stay",billow(.0,v),(L0*mx,.0,z+L0*(.114+v*rise)),.046,halyard,parent=ship)
            rod("8 Stay",billow(1.,.0),(L0*(mx+.292),.0,z),.041,halyard,parent=ship)
            for j in range(-3,4):
                rod("8 Ladder",(L0*(mx+j*.018),-L0*.078,z),(L0*mx,-L0*.019,z+.313*L0),.041,halyard,parent=ship)

