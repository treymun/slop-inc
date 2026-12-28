"""Small creatures in the store-room.
Coordinates along +X, sole at ground height. Hind feet and forefeet have
different placement and phases, and the tail follows the moving pelvis.
"""
from modern8_bed import *
from modern8_inpatient import lead


def animate(ob,f,position=None,rotation=None,size=None):
    if position is not None:
        ob.location=position
        ob.keyframe_insert("location",frame=f)
    if rotation is not None:
        ob.rotation_euler=rotation
        ob.keyframe_insert("rotation_euler",frame=f)
    if size is not None:
        ob.scale=size
        ob.keyframe_insert("scale",frame=f)


def pelt(rows,fur,parent,seed,number,dark):
    # Tessellate the coat along cross sections and comb a second layer
    # of longer guard hairs towards the rump.
    shell=rail("8 Mousy back",[(-z,0.,x,h,w) for x,z,w,h in rows],fur,22)
    shell.parent=parent
    shell.rotation_euler.y=pi*.5
    m=shell.modifiers.new("8 Skin","SUBSURF")
    m.levels=m.render_levels=1
    rng=Random(seed)
    verts=[]
    for k in range(number):
        i=rng.randrange(len(rows)-1)
        t=rng.random()
        x,z,w,h=[a+(b-a)*t for a,b in zip(rows[i],rows[i+1])]
        theta=rng.uniform(-2.195,2.195)
        d=V((0.,cos(theta),-sin(theta)))*rng.uniform(.00013,.00063)
        normal=V((0.,sin(theta),cos(theta)))
        p=V((x,w*sin(theta),z+h*cos(theta)))-.0007*normal
        shift=rng.uniform(-.003,.002)
        length=.008 if number>850 else .004
        vertex=p+V((-length,shift,shift))+rng.uniform(.001,.003)*normal
        verts.extend([p-d,p+d,vertex])
    stray=H.mesh_from("8 Guard coat",verts,[(i,i+1,i+2)for i in range(0,len(verts),3)],dark,False)
    stray.parent=parent


def rat(path,n,seed,size=1.,dark=False,primary=False):
    # Each mark = floor position at the mid-point, yaw and body tilt,
    # assisted head elevation, and an independent nose search.
    def sample(f):
        return H.keyed([(t,k) for t,*k in path],f)
    earthy=(.038,.028,.018) if dark else (.099,.071,.051)
    coat=W.cloth("8 Grizzled coat",earthy,tuple(v*2.37 for v in earthy),thread=.0013)
    soot=M("8 Guard",(.043,.031,.018),rough=.81)
    flesh=M("8 Bare ears",(.25,.131,.109),rough=.619)
    paw=M("8 Paws",(.364,.214,.157),rough=.517)
    warm=M("8 Nose",(.208,.093,.078),rough=.411)
    tailmat=W.cloth("8 Tapered tail",(.119,.072,.058),(.243,.139,.108),thread=.00066)
    black=M("8 Bead",(.004,.002,.001),rough=.082,spec=.863)
    glint=M("8 Catchlight",(.653,.556,.411),emit=(.819,.61,.439),emit_strength=.86)
    feelers=M("8 Whisker",(.318,.263,.193),rough=.439)
    spine=empty("8 Pelvis")
    spine.scale=(size,)*3
    back=empty("8 Breathing")
    back.parent=spine
    pelt([(-.099,.048,.0008,.001),(-.094,.053,.021,.024),(-.081,.058,.033,.034),
          (-.069,.059,.044,.043),(-.039,.059,.049,.054),(-.007,.054,.041,.052),
          (.018,.051,.038,.044),(.046,.049,.033,.034),(.062,.053,.029,.032),
          (.082,.059,.019,.022),(.089,.061,.001,.001)],coat,back,seed,1850 if primary else 945,soot)
    neck=empty("8 Alert",(.057,0.,.054))
    neck.parent=spine
    pelt([(-.021,.003,.004,.005),(-.013,.006,.018,.019),(.003,.006,.027,.028),
          (.018,.01,.029,.027),(.034,.008,.026,.024),(.049,.003,.021,.017),
          (.065,.002,.016,.014),(.081,.005,.011,.009),(.085,.006,.003,.003)],
          coat,neck,seed+78,820 if primary else 529,soot)
    nose=sphere("8 Sensitive nose",(.085,0.,.006),.0063,warm,(.897,1.341,1.),neck)
    ears=[]
    paws=[]
    rng=Random(seed)
    for side in (-1,1):
        snout=(.072,.007*side,.004)
        sphere("8 Muzzle",snout,.009,coat,(1.29,.823,.973),neck)
        sphere("8 Eye",(.037,.0221*side,.016),.0051,black,(.976,.833,1.),neck)
        sphere("8 Glint",(.039,.0256*side,.018),.00112,glint,parent=neck)
        sphere("8 Nostril",(.089,.0041*side,.008),.00173,soot,parent=neck)
        ear=empty("8 Ear",(.003,.0163*side,.022))
        ear.parent=neck
        ears.append((ear,side))
        sphere("8 Shell",(0.,0.,.009),.0126,flesh,(.33,.915,1.24),ear)
        sphere("8 Inner ear",(.0034,.0004,.01),.0095,warm,(.193,.978,1.303),ear)
        ring("8 Ear rim",(.001,0.,.01),.011,.00149,paw,V((1.,0.,0.)),ear,17)
        for k in range(9):
            dx=rng.uniform(-.039,.041)
            dy=rng.uniform(.024,.058)*side
            dz=rng.uniform(-.026,.018)
            wire("8 Whisker",[(.067+dx*t+.008*sin(pi*t),side*.012+dy*t,
                  .006+dz*t-.009*t*t) for t in (0.,.5,1.)],.00023,feelers,neck)
        for i in range(2):
            hip=empty("8 Rear" if i else "8 Fore",(-.061 if i else .047,.022*side,.052))
            hip.parent=spine
            sphere("8 Haunch",(.005,side*.006,-.012),.023 if i else .014,
                   coat,(.981,.73,1.225),hip)
            leg=empty("8 Hock")
            leg.parent=hip
            toe=empty("8 Ankle")
            toe.parent=hip
            rod("8 Shin",(0.,0.,.004),(0.,0.,-.041),.012 if i else .0083,coat,10,.0056,leg)
            sphere("8 Foot",(.008,0.,.001),.0057,paw,(2.,1.173,.742),toe)
            for j in range(4):
                at=(.011,side*(j-1.5)*.0022,.0006)
                wire("8 Claw",[at,(.016,.003*side*(j-1.5),.0008),
                     (.026-.002*abs(1.-j),.005*side*(j-1.5),-.0018)],.0015,paw,toe)
            paws.append((side,i,hip,leg,toe))
    trails=[[] for k in range(14)]
    old=[]
    phase=seed
    last=None
    for f in range(1,n+1):
        x,y,z,yaw,pitch,lift,sniff=sample(f)
        base=V((x,y,z))
        step=(base-last).length if last else 0.
        last=base
        speed=min(1.,step/(.028*size))
        phase+=step*tau/(.192*size)
        base.z+=size*(.0026+.0032*sin(phase*2.))*speed
        bend=.059*sin(phase)*speed
        quat=Quaternion(U,yaw+bend)@Quaternion(V((0.,1.,0.)),pitch)
        animate(spine,f,base,(0.,pitch,yaw+bend))
        animate(back,f,size=(1.-.047*speed*cos(phase),1.+.024*sin(f*1.31+seed),
                             1.+.024*sin(f*1.31+seed)+.068*speed*cos(phase)))
        animate(neck,f,rotation=(.041*cos(.31*f),-lift+.047*sin(1.487*f+seed),
                                   sniff+.048*sin(f*.83)))
        animate(nose,f,(.085+.0014*sin(f*2.1),.0008*cos(1.8*f),.006+.001*sin(f*2.031)))
        for ear,side in ears:
            flick=max(0.,sin(.43*f+seed+side))**20
            animate(ear,f,rotation=(-side*(.663+.137*sin(f*.29)+.179*flick),
                                     -.416-.147*cos(1.17*f)-.513*flick,side*.667))
        for side,i,hip,leg,toe in paws:
            stride=phase+(0. if i else pi*.963)+side*pi*.5
            air=sin(stride)
            rise=(max(0.,air)*.019)*speed
            foot=V((.018*speed*cos(stride)+(-.011 if i else .001),side*.009,
                    -.047+rise))
            end=hip.location+foot
            if z<.003:
                foot.z+=(.004+rise-(quat@end).z)*.91
            animate(toe,f,foot,(0.,-pitch-.134*air*speed,side*.183))
            animate(leg,f,rotation=tuple(foot.to_track_quat("-Z","Y").to_euler()),
                    size=(1.,1.,foot.length/.04))
        # Follow the previous tail, not the instantaneous heading of the
        # nose. Relax toward gravity at the tip, respecting the floor.
        tail=[]
        origin=base+size*(quat@V((-.089,0.,.047)))
        delta=quat@V((-1.,0.,-.32))
        for k,curve in enumerate(trails):
            if not k:
                point=origin.copy()
            else:
                amount=k/len(trails)
                wanted=quat@V((-1.,.364*sin(f*.217+seed+amount*4.69),
                               -.552*(1.-amount)-.073))
                if old:
                    resting=old[k]-tail[-1]
                    resting.z-=.0023
                    wanted=wanted.normalized().lerp(resting.normalized(),.741)
                delta=delta.normalized().lerp(wanted.normalized(),.417)
                point=tail[-1]+size*.0162*delta.normalized()
                if primary and f<80:
                    # Bend around the folded lip, then trail over its edge
                    # as the animal leaves. The last vertebra clears at f74.
                    if f<=63:
                        if point.y<.344:
                            delta=delta.lerp(V((-.81,.27,.02)),.717)
                            point=tail[-1]+size*.0162*delta.normalized()
                            point.y=max(point.y,.326)
                        point.z=max(.787,point.z)
                    elif point.y>.215 and point.x>.241:
                        height=.878-.071*exp(-((point.x-.644)/.087)**2)
                        if point.y>.36:height-=min(.072,1.11*(point.y-.36))
                        slope=min(1.,(point.y-.215)/.088)
                        point.z=max(point.z,point.z+(height-point.z)*slope)
                point.z=max(.003,point.z)
            curve.append(point)
            tail.append(point)
        old=tail
    tail=lead("8 Whip",trails,tailmat,.0063*size)
    for i,k in enumerate(tail.data.splines[0].points):
        k.radius=(1.-.067*i)
    return spine

