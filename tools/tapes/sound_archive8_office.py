"""Lamps and human marks. The clerk, the records room and the queues."""
import numpy as np
from field8 import SR, TAU, secs, band, edge
import sound_archive8_practical as p


def nib(m,first,last,db,pan,drift,*,send=.17,lead=.09,leadweight=.77):
    """One pen stroke. Fibres increasingly audible with distance on the page."""
    t=secs((last-first)/30.)
    x=t/t[-1]
    k=.76*np.sin(np.pi*(x**.733))**.71
    k+=.23*np.minimum(1.,x*27.)*np.clip((1.-x)*4.,0.,1.)
    paper=m.noise(t.size/SR,674,5548)*p.grain(m,t,.0021,.74)
    resistance=p.grain(m,t,.023,.79)
    speed=287.+811.*k*resistance
    cycle=TAU*np.cumsum(speed)/SR
    rasps=paper*np.maximum(.11,np.abs(np.cos(cycle))**4.)
    body=band(paper,173,711,n=3)
    y=(rasps+.57*body)*resistance*k
    loc=pan+x*drift
    y=y[:,None]*np.sqrt(np.stack((1-loc,1+loc),axis=1))
    m.add(first,edge(y,.004,.009),db-3.5,0.,send)
    p.pick(m,"writing",first+(last-first)*.57,db-4.,(2*pan+drift)*.5,2.775,.162,.159,.831,send,207,3811)
    p.hit(m,first,"click",db-3.,pan,leadweight,damp=.62,sharp=.36,send=send)
    p.pick(m,"writing",last,db-3.,pan+drift,3.065,lead,.063,1.093,send,189,4328)


def downpour(m,db):
    """Rain heard through a double layer of waxed canvas. Drops strike the
    eyepiece side a little later on a gust. A few hit a hollow guy ferrule."""
    t=m.clock
    for side,x,delay in ((0,-.49,0),(1,.45,6)):
        n=len(t)
        a=np.zeros(n)
        count=int(287*m.duration)
        pos=m.rng.integers(0,n,count)
        a[pos]=(m.rng.uniform(size=count)**3)*m.rng.choice([-1.,1.],size=count)
        u=secs(.023)
        # The canopy rattles for only a few milliseconds on each impact.
        ringing=np.sin(TAU*u*183*(1.166+side*.17))*np.exp(-u*172.)
        lit=m.noise(.023,316,2887)*np.exp(-u*331.)
        clap=band(np.convolve(a,.5*ringing+lit)[:n],162,2367)
        sheet=m.noise(m.duration,192,2381)*p.grain(m,t,.029,.63)
        dyn=p.level(t,[(1,0),(13+delay,-2),(36+delay,-4),(75,-8),
                       (96+delay,-1),(113+delay,-5),(151,-6),
                       (171,-13),(188,-10),(198+delay,0)])
        m.add(1,edge((clap+sheet*.33)*dyn,.018,.029),db,x,.14)
    p.hit(m,11,"tin",db-4.,-.49,.581,damp=.335,sharp=.29)
    p.hit(m,88,"tin",db-4.,-.4,.619,damp=.19,sharp=.38)


def ev_discovered(m):
    # The Thirty-First Entry. Two distinct pen strokes and two knocks
    # from outside. Low pressure continues while the room falls quiet.
    from sound_archive8_dugout import wick
    cuts=m.sl.get("scan8",{}).get("cuts",[42,71,119,163])
    p.booth(m,-26.,.912,.53,[(f,-27.) for f in cuts],width=2136,
            focus=[(1,-3),(56,-6),(98,-1),(132,0),(166,-7),(204,-5)])
    p.air(m,-22.,-.46,[(1,-2),(21,0),(48,-5),(70,-9),(89,-4),(116,-2),
            (141,-6),(158,-3),(169,-11),(190,-8),(199,-2),(205,-3)],top=257)
    downpour(m,-24.)
    wick(m,-24.,.43,[(1,-4),(55,-4),(72,0),(94,-1),(128,-6),(149,-5),
         (167,-9),(190,-6)],[(32,-2),(78,4),(87,1),(98,-2),(153,-1)])
    p.cloth(m,15,.397,-22.,-.53,"canvas",send=.49)
    p.creak(m,19,.216,-20.,-.38,172,247,grain_rate=.013,colour=1661,send=.47)
    p.pick(m,"croak",30,-16.,-.39,.85,.166,.247,.976,.6,181,2277)
    p.pick(m,"leather",44,-20.,.1,.345,.248,.31,.767,.24,133,2208)
    p.pick(m,"sleeve",48,-17.,.221,1.79,.226,.337,.873,.17)
    p.hit(m,62,"frame",-17.,-.046,1.119,damp=.56,sharp=.63,send=.19)
    p.hit(m,62.13,"brass",-21.,-.052,.807,damp=.41,sharp=.34,send=.27)
    p.pick(m,"china",62.19,-20.,-.052,3.06,.089,.19,.719,.28,331,3811)
    m.modal(62.3,1456,.157,-22.,-.05,.34,(1.,1.053,1.419,2.557),.28)
    p.pick(m,"writing",68,-20.,.17,2.775,.107,.125,.764,.17,493,3191)
    p.creak(m,73,.393,-20.,-.03,186,231,grain_rate=.018,colour=1626)
    p.pick(m,"twill",83,-22.,-.13,.76,.133,.15,.78,.2,104,1344)
    p.pick(m,"signalman",91,-20.,-.184,13.075,.227,.367,.849,.23,175,1816)
    p.pick(m,"croak",110,-19.,-.43,1.195,.137,.39,.829,.75,168,1575)
    p.cloth(m,121,.356,-21.,.04,"linen",fold=.41)
    p.hit(m,128,"frame",-16.,-.24,.779,damp=.72,sharp=.33,send=.19)
    m.modal(128.31,1458,.126,-21.,-.24,.29,(1.,1.053,1.419,2.557),.21)
    for f,k in [(129.,0),(130.95,-2),(132.18,-5),(132.94,-7)]:
        x=-.24+.019*(f-129.)
        p.hit(m,f,"click",-17.+k,x,1.127,damp=.66,sharp=.62,send=.19)
        p.hit(m,f+.111,"rail",-19.+k,x,.963,damp=.224,sharp=.47,send=.14)
    p.pick(m,"pen",138,-19.,.16,3.98,.085,.092,.837,.23,364,3264)
    nib(m,142,148,-14.,.142,-.071,lead=.051,leadweight=.97)
    p.pick(m,"writing",151,-21.,-.116,1.815,.135,.163,.846,.149,236,3736)
    p.pick(m,"signalman",156,-22.,.13,14.329,.22,.248,.979,.153,139,2361)
    p.pick(m,"twill",168,-20.,.34,.76,.241,.182,1.17,.16)
    nib(m,172,186,-12.,-.27,.62,lead=.123)
    p.pick(m,"pen",188,-16.,.34,.73,.053,.156,.91,.21,370,4932)
    for f,x,q in [(193,-.43,1.),(200,-.38,.79)]:
        p.cloth(m,f-1.67,.256,-17.,x,"canvas",fold=.4,send=.27)
        p.hit(m,f,"hide",-18.,x,q,damp=1.08,sharp=.38,send=.34)
        p.hit(m,f+.24,"frame",-19.,x,q*.627,damp=.86,sharp=.31,send=.33)
    m.space(.414,.013,.33,2331)


def numberer(m,first,rebound,db,x,mark=3.357):
    """Foot of a clerk's self-inking stamp. One wheel advances on return,
    held square by an off-centre tongue and spring."""
    span=(rebound-first)/30.
    t=secs(span+.349)
    # Dry lateral scrape of the two feet in the handles, then the
    # shallow plunger moving on its guide.
    push=np.minimum(np.clip((t-.034)*18.,0.,1.),np.clip((span-t)*13.,0.,1.))
    pull=np.exp(-((t-span-.09)/.058)**2)
    rubbed=m.noise(t.size/SR,246,3484)*p.grain(m,t,.0029,.88)
    m.add(first-3.71,edge(rubbed*(.39*push+pull),.037,.11),db-16.,x,.21)
    p.pick(m,"envelope",first-2.31,db-8.,x-.013,3.325,.058,.081,.69,.23,260,3536)
    p.pick(m,"stamp",first,db,x,mark,.111,.218,.811,.47,81,3143)
    p.hit(m,first+.33,"panel",db-4.,x,.842,damp=.921,sharp=.61,send=.43)
    p.hit(m,first+.49,"frame",db-5.,x,1.134,damp=.82,sharp=.48,send=.49)
    p.hit(m,first+.76,"click",db-6.,x+.018,.719,damp=.427,sharp=.49,send=.33)
    # Rubber briefly catches the paper.
    p.pick(m,"writing",rebound-.5,db-11.,x,7.605,.049,.083,1.144,.28,447,4029)
    p.hit(m,rebound,"click",db-4.,x,1.209,damp=.846,sharp=.56,send=.36)
    p.hit(m,rebound+.42,"rail",db-10.,x,1.063,damp=.346,sharp=.46,send=.29)
    p.hit(m,rebound+1.94,"frame",db-9.,x,.916,damp=.438,sharp=.49,send=.37)
    p.hit(m,rebound+2.24,"click",db-6.,x+.021,.83,damp=.62,sharp=.33,send=.29)
    p.pick(m,"envelope",rebound+.26,db-5.,x,3.76,.047,.117,.854,.31,118,3698)


def register(m,strike,rest,db,left,right):
    """A leather daybook. Fore edge first, then the boards settle unevenly.
    Raised stitching on the spine chatters as the weight moves over oak.
    """
    d=(rest-strike-4.)/30.
    t=secs(d)
    q=t/d
    travel=1.-np.power(1.-q,1.313)
    x=left+(right-left)*travel
    stiffness=np.interp(q,[0.,.07,.121,.286,.681,.92,1.],[.05,.74,.93,.53,.87,.71,.08])
    grain=p.grain(m,t,.041,.433)*p.grain(m,t,.008,.481)
    rough=m.noise(d,109,557)*.63+m.noise(d,442,2847)*.71
    # Track length against time, so the last rib takes longest to come free.
    src=np.arange(t.size)
    y=np.interp(travel*(t.size-1),src,rough)
    cycle=np.cumsum((1.-q)**.537*123.*p.grain(m,t,.006,.44))/SR
    trace=np.sin(TAU*cycle)+.36*np.sin(TAU*cycle*2.013)
    rubber=(y+.217*trace)*grain*stiffness
    direct=rubber[:,None]*np.sqrt(np.stack((1.-x,1.+x),axis=1))
    m.add(strike+4.,edge(direct,.027,.054),db-6.,0.,.183)
    p.pick(m,"satchel",strike,db,left,.255,.119,.246,.827,.29,93,2864)
    p.hit(m,strike+.18,"panel",db-1.,left,.762,damp=.767,sharp=.326,send=.43)
    p.hit(m,strike+1.28,"hide",db-2.,left+.017,.643,damp=.866,sharp=.42,send=.22)
    p.pick(m,"envelope",strike+1.96,db-4.,left,.762,.057,.212,.687,.22,221,3761)
    p.pick(m,"leather",strike+8.638,db-6.,.61*left+.39*right,.545,.218,.287,.738,.23,138,2634)
    p.pick(m,"writing",rest,db-10.,right,3.065,.197,.127,.714,.29,218,2715)
    p.hit(m,rest+.29,"hide",db-8.,right,.994,damp=.612,sharp=.31,send=.32)


def ev_research(m):
    # First Receipt. The queue and snatches of a second conversation
    # live behind the screen. Only one numbered slip crosses the counter.
    from sound_archive8_last import line_bell
    cuts=m.sl.get("scan8",{}).get("cuts",[44,77,99,128])
    p.booth(m,-28.,1.028,-.31,[(f,-27.) for f in cuts],width=2146,
            focus=[(1,-1),(41,0),(83,-4),(116,-6),(137,-3),(155,0)])
    p.hall(m,1,m.duration,-21.,-.42,.74,tone=.828,bounds=(146,1473),send=.74,
           focus=[(1,-2),(17,0),(38,-1),(57,-5),(91,-2),(104,-10),(148,-4)],rise=.028)
    p.hall(m,11,3.91,-23.,.46,10.8,tone=1.073,bounds=(491,1692),send=.158,
           focus=[(11,-2),(24,0),(36,-4),(44,-19),(58,-21),(66,1),(77,-2),
                  (81,-19),(83,-23),(91,-5),(95,-4),(119,-11),(128,-8)])
    p.air(m,-27.,.42,[(1,-5),(21,-2),(55,-1),(83,-5),(114,-9),(145,0)],top=221,wash=1184)
    line_bell(m,6,12.5,-21.,.39)
    p.pick(m,"dial",18,-22.,.385,.565,.098,.183,.781,.38,154,1672)
    p.arc(m,19,.279,-27.,.443,449,2528,136,send=.12)
    p.pick(m,"sleeve",24,-21.,-.3,2.115,.159,.237,.767,.33)
    p.pick(m,"leather",32,-18.,-.36,.345,.112,.168,.791,.23,103,3071)
    p.creak(m,29,.269,-21.,-.31,191,276,grain_rate=.019,colour=1721,send=.22)
    p.cloth(m,39,.286,-20.,-.29,"twill",fold=.44,send=.21)
    register(m,47,71,-14.5,-.42,.216)
    m.modal(47.58,277.36,.426,-24.,.26,.34,(1.,1.509,1.92,2.846),.28)
    p.pick(m,"twill",74,-21.,.329,.185,.116,.153,.847,.33)
    p.hit(m,81,"frame",-18.,.318,1.12,damp=.416,sharp=.32,send=.23)
    p.pick(m,"writing",82,-20.,.319,7.605,.128,.206,.862,.24,327,3226)
    p.pick(m,"sleeve",88,-19.,.213,1.035,.11,.23,.904,.26)
    p.pick(m,"envelope",94,-17.,.257,3.325,.069,.123,1.128,.27,198,4541)
    p.hit(m,95.41,"rail",-20.,.249,.967,damp=.37,sharp=.43,send=.24)
    p.pick(m,"coat",104,-21.,.1,.34,.12,.186,.879,.27)
    numberer(m,111,117,-11.,.04)
    p.pick(m,"pen",119,-21.,.32,.995,.078,.156,.949,.39,266,3257)
    p.pick(m,"writing",128,-19.,.12,2.775,.147,.11,.931,.22)
    p.pick(m,"oldporter",129,-19.,-.321,7.901,.116,.263,1.032,.44,166,978)
    p.hit(m,139,"frame",-16.,-.125,.912,damp=.748,sharp=.45,send=.37)
    for f,k in [(139.31,0),(140.21,-2),(141.49,-4),(143.59,-7)]:
        p.hit(m,f,"click",-16.+k,-.139,1.171,damp=.671,sharp=.58,send=.32)
        p.hit(m,f+.23,"rail",-21.+k,-.14,1.248,damp=.313,sharp=.52,send=.36)
    m.space(.801,.019,.473,3154)


def nave(m,depth,wet):
    """One aisle of a church laid out for sleepers. Long low returns
    carry over the open arches. Sheets take the edge off the upper bands.
    """
    span=3.71
    t=secs(span)
    n=1<<(len(t)+len(m.send)-1).bit_length()
    direct=np.fft.rfft(m.send,n)
    # Paths to piers, sloping roof, far end wall. Each return is wider
    # than the one before it. The second row begins under a side arch.
    paths=((3.6,.483),(7.2,-.278),(8.1,.216),(12.7,-.216),(17.4,.24),
           (19.7,-.17),(31.7,.157),(36.8,-.128),(42.1,.11),(68.4,-.09))
    tails=np.zeros_like(m.track)
    for side in (0,1):
        ir=np.zeros_like(t)
        for i,(distance,weight) in enumerate(paths):
            direction=(1-2*side)*(1-2*(i%2))
            diff=distance+depth+.391*direction+m.rng.uniform(-.167,.167)
            start=round(SR*diff/343.)
            count=2+(i//2)**2
            for j in range(count):
                u=round(start+m.rng.exponential(.063*start)*j/count)
                ir[u]+=weight*(.847 if not j else m.rng.uniform(-1.,1.)/count**.5)
        ir=band(ir,153.,3548.)
        # Late reflections have different lifetimes as they come back
        # over stone, plaster and the high concave woodwork.
        attack=.037+depth/471.
        diffuse=np.clip((t-attack)*10.,0.,1.)**.67
        for lo,hi,life,k in ((181,417,3.69,.243),(429,1427,3.15,.735),(1547,4016,1.74,.491)):
            stream=m.noise(span,lo,hi)*diffuse*np.exp(-(t-attack)*6.908/life)
            ir+=stream*k/np.linalg.norm(stream)
        tails[:,side]=np.fft.irfft(np.fft.rfft(ir,n)*direct,n)[:len(m.send)]*wet
    # Keep a share of the vault common to both sides for mono playback.
    m.track+=tails*.67+np.mean(tails,axis=1,keepdims=True)*.33


def ev_hospitals(m):
    # Behind the limestone pier the direct sounds are occluded. The last
    # thing the camera sees is a loose leaf turning on the lectern.
    p.hall(m,1,m.duration,-28.,.25,10.56,tone=.916,send=.82,bounds=(233,1729),
           focus=[(1,-2),(51,0),(80,-4),(119,-2),(138,-7),(149,-5)])
    p.pick(m,"wardbreaths",14,-14.,-.42,4.325,.166,.207,.831,.597,201,2991)
    p.pick(m,"throat",50,-17.,.61,.47,.245,.205,1.073,.713,171,2511)
    p.pick(m,"wearyworker",72,-16.,.43,5.18,.185,.263,.824,.73,118,1971)
    p.pick(m,"signalman",90,-17.,-.43,4.175,.199,.289,1.043,.87,231,1798)
    p.pick(m,"chair",96,-18.,-.53,1.245,.31,.25,.69,.73,73,1857)
    p.capsule(m,"catch",122,-19.,.54,.265,.142,.223,.953,.78,119,1971,channel=1)
    nave(m,7.3,1.03)
    m.send.fill(0.)
    for f,pan,hit,k,db in [(10,-.03,1.15,.763,-16.),(31,.13,1.63,.793,-16.),
            (51,-.11,2.27,.861,-17.),(72,.07,3.35,.873,-16.),
            (93,-.04,4.515,.901,-15.),(113,.15,5.555,.795,-19.),(134,-.03,6.61,.763,-18.)]:
        p.pick(m,"passingsteps",f,db-2.,pan,hit,.137,.249,k,.69,132,2498)
        p.hit(m,f+.23,"stone",db-5.,pan,.717,damp=.83,sharp=.47,send=.67)
    p.cloth(m,28,.379,-20.,-.23,"wool",send=.38)
    p.cloth(m,67,.341,-20.,-.27,"linen",send=.21)
    p.creak(m,94,.521,-19.,-.48,241,329,grain_rate=.014,send=.67)
    p.pick(m,"twill",105,-21.,-.28,.185,.135,.366,.927,.33)
    p.pick(m,"envelope",108,-18.,.133,1.9,.125,.198,.849,.21,317,3096)
    p.cloth(m,109,.381,-20.,.026,"linen",fold=.286,send=.18)
    p.paper(m,119,-17.,-.161,.781,fold=3,send=.27)
    p.hit(m,122.37,"hide",-22.,-.14,1.43,damp=.32,sharp=.28,send=.167)
    p.creak(m,140,.284,-19.,.259,367,461,grain_rate=.016,colour=1886,send=.682)
    p.hit(m,143.62,"rail",-23.,.277,1.157,damp=.32,sharp=.289,send=.649)
    nave(m,1.3,.864)
    opening=p.level(m.clock,[(1,-7),(27,-5),(39,-2),(52,0),(117,-1),(145,0)])[:,None]
    m.track=m.track*opening+.38*band(m.track,101,751)*(1.-opening)
    p.booth(m,-32.,.776,.33,width=2013)


def ev_anarchy(m):
    # The cry begins at the front of the crowd. After the glass bursts
    # through the frame, the same demand comes up again behind the lens.
    p.booth(m,-26.,1.014,-.34,[(8,-18.),(98,-24.),(106,-17.)],width=2770)
    p.hall(m,1,m.duration,-16.,-.31,2.61,tone=.904,bounds=(99,2254),send=.78,
           focus=[(1,-2),(19,0),(43,-3),(48,-8),(71,-1),(100,-4),(105,-9),(124,0),(149,-4)],rise=.047)
    p.air(m,-21.,.37,[(1,0),(11,-4),(22,-8),(91,-9),(102,0),(133,-4)],top=290,wash=958)
    p.arc(m,1,1.276,-21.,.37,269,2758,83,send=.58)
    p.hit(m,8,"panel",-15.,-.31,.71,damp=.66,sharp=.21,send=.61)
    p.draught(m,8,.611,-13.,-.32,306,1234,drag=.71,send=.5)
    p.arc(m,8.8,.73,-19.,-.26,760,5142,246,send=.42)
    # Timber and canvas, two hoists. No offscreen gunshot.
    p.cloth(m,11,.29,-16.,.07,"canvas",fold=.541,send=.33)
    p.pick(m,"passingsteps",20,-15.,-.21,15.25,.216,.269,.89,.36,86,2409)
    p.hit(m,23,"frame",-15.,-.13,.831,damp=.38,sharp=.47)
    p.pick(m,"crowd",24,-13.,-.25,3.212,.226,.898,.867,.48,176,2580)
    p.pick(m,"satchel",35,-15.,.03,.255,.127,.19,1.13,.38,110,3117)
    p.pick(m,"yardcalls",49,-11.5,-.11,1.13,.161,.443,.836,.56,133,2486)
    p.pick(m,"passingsteps",55,-14.,.04,16.165,.165,.56,1.121,.28)
    p.hit(m,56,"panel",-15.,-.26,1.163,sharp=.54,send=.62)
    p.pick(m,"bleachers",66,-18.,.47,3.61,.098,.361,.781,.71,823,3431)
    p.pick(m,"strap",69,-17.,.07,.63,.116,.43,.861,.45)
    p.pick(m,"passingsteps",79,-17.,.09,12.275,.189,.92,.687,.34)
    p.cloth(m,84,.384,-16.,-.11,"canvas",send=.33)
    p.creak(m,88.7,.299,-14.,.39,206,374,grain_rate=.011,send=.56)
    p.hit(m,98,"frame",-12.,.43,.913,sharp=.82,send=.46)
    p.pick(m,"glassdrop",98.27,-10.5,.41,.493,.051,.815,.924,.41,109,5883)
    p.arc(m,99,.576,-17.,.32,376,4864,258,send=.49,shade=.77)
    p.spill(m,101,.521,73,-17.,.28,383,2079,material="chips",width=.33)
    p.pick(m,"brazier",103,-14.,.38,9.57,.224,.492,1.109,.54,59,1475)
    p.hit(m,106,"plank",-12.,-.06,.756,damp=.71,sharp=.51)
    p.pick(m,"coat",106,-13.,-.19,2.54,.194,.268,1.147,.23)
    p.pick(m,"wearyworker",109,-15.,-.17,7.05,.098,.284,.89,.28,173,1943)
    p.cloth(m,115,.28,-16.,-.19,"twill",send=.21)
    p.pick(m,"bleachers",118,-12.,.23,5.691,.269,.941,.747,.69,151,1706)
    p.pick(m,"crowd",121,-16.,-.39,3.771,.183,.893,.97,.52,259,2461)
    p.hit(m,124,"plank",-15.,-.17,.713,sharp=.48)
    p.pick(m,"passingsteps",132,-15.,-.21,17.345,.19,.49,1.031,.29)
    p.cloth(m,145,.342,-19.,.28,"twill")
    p.arc(m,140.3,.211,-16.,.06,549,4966,96,send=.12)
    p.spill(m,141,.24,26,-19.,-.09,480,2861,width=.42,send=.15)
    m.space(.78,.038,.43,2666)


def graphite(m,f,end,db,left,right,head,pitch):
    """A diagonal. The pressure eases a little where the strokes cross.
    The corner of the paper moves more on the return stroke."""
    from field8 import take,mono,speed
    t=secs((end-f)/30.)
    x=t/t[-1]
    n=t.size
    start=round(SR*head)
    drag=mono(speed(take("writing")[start:start+round(n*pitch)+4],pitch))[:n]
    drag=band(drag,369,3520,n=3.5)
    paper=m.noise(t.size/SR,867,4267)
    pressure=np.interp(x,[0.,.11,.29,.44,.54,.65,.83,.95,1.],[.07,.64,.77,.91,.58,.73,1.,.56,0.])
    fibre=p.grain(m,t,.0027,.77)*p.grain(m,t,.032,.43)
    y=(drag+.00374*paper*fibre)*pressure
    loc=left+(right-left)*np.sin(x*np.pi*.5)**1.47
    y=y[:,None]*np.sqrt(np.stack((1-loc,1+loc),axis=1))
    m.add(f,edge(y,.004,.011),db,0.,.14)
    p.hit(m,f,"frame",db-4.,left,1.312,damp=.37,sharp=.53,send=.17)
    p.hit(m,f+.19,"click",db-6.,left,.846,damp=.29,sharp=.36,send=.16)
    p.pick(m,"writing",end,db-5.,right,1.815,.054,.093,1.17,.15,322,3844)


def ev_cure_half(m):
    # The classroom. A short pencil on a piece of cotton string. A tick
    # carries through the held breath between touching paper and signing.
    cuts=m.sl.get("scan8",{}).get("cuts",[39,81,138])
    p.booth(m,-26.,.897,-.41,[(f,-29.) for f in cuts],width=1962,
            focus=[(1,-1),(49,0),(87,-4),(129,-7),(164,-3)])
    p.hall(m,1,m.duration,-21.,.31,.273,tone=.946,send=.57,bounds=(156,1931),
           focus=[(1,-1),(20,-1),(42,-5),(56,-11),(79,-8),(94,-9),(120,-11),(136,-8),(155,-1)])
    p.air(m,-28.,-.51,[(1,-1),(39,-3),(67,-7),(91,-5),(129,-7),(146,-3),(165,0)],top=241,wash=856)
    for i,(frame,level) in enumerate([(9,-18.),(39,-19.),(69,-19.),(99,-21.),(129,-23.),(159,-18.)]):
        ratio=(.848,1.102)[i%2]
        p.hit(m,frame,"click",level,.41,ratio,damp=.88,sharp=.59,send=.63)
        p.hit(m,frame+.216,"frame",level-1.,.424,ratio*1.184,damp=.43,sharp=.53,send=.58)
        p.hit(m,frame+.49,"rail",level-6.,.418,1.057,damp=.22,sharp=.41,send=.64)
    p.pick(m,"sleeve",16,-21.,-.16,1.79,.129,.231,.811,.28,226,2698)
    p.pick(m,"passingsteps",27,-23.,.37,3.35,.217,.371,.862,.57)
    p.cloth(m,27.45,.216,-22.,-.141,"hemp",fold=.32,send=.211)
    p.pick(m,"sleeve",36,-19.,.21,2.115,.137,.198,.844,.33)
    # The teacher's hand rests lightly on the serge. The chair holds
    # its voice until the seated man has signed.
    p.cloth(m,39,.308,-22.,.29,"wool",fold=.472,send=.17)
    p.hit(m,47,"hide",-20.,.32,.883,damp=.53,sharp=.131,send=.21)
    p.pick(m,"coat",47.39,-18.,.324,2.54,.194,.141,.897,.234,129,2475)
    p.pick(m,"quiet",67,-20.,-.066,.24,.178,.3,.989,.17,121,2466)
    p.pick(m,"sleeve",77,-19.,.301,1.035,.173,.247,.867,.246)
    p.cloth(m,80,.328,-20.,-.34,"hemp",fold=.43,send=.189)
    p.creak(m,83,.152,-22.,-.362,542,678,grain_rate=.007,send=.211,colour=1446)
    p.pick(m,"writing",89,-20.,.052,.855,.177,.158,.907,.22)
    p.hit(m,94,"frame",-19.,.051,1.071,damp=.52,sharp=.43,send=.26)
    p.hit(m,94.18,"click",-21.,.045,.917,damp=.382,sharp=.57)
    p.pick(m,"wearyworker",98,-18.,.024,5.535,.087,.121,.873,.19,184,2331)
    graphite(m,104,113,-14.,.037,.169,5.441,.876)
    graphite(m,118,129,-14.,.166,.018,.217,1.087)
    p.pick(m,"chair",134,-18.,-.06,1.245,.061,.193,.943,.31,137,2032)
    p.hit(m,134.16,"frame",-20.,-.11,.921,damp=.76,sharp=.331)
    p.pick(m,"coat",139,-21.,.061,1.26,.197,.153,.888,.38,114,1875)
    p.cloth(m,143,.196,-21.,-.312,"hemp",fold=.39,send=.23)
    p.pick(m,"pen",146,-20.,-.293,.995,.079,.122,.976,.236,263,3186)
    p.creak(m,148,.47,-17.,.44,236,117,grain_rate=.018,colour=1646,send=.59)
    p.pick(m,"chair",151,-19.,.411,1.071,.209,.25,.799,.61,141,2048)
    p.pick(m,"passingsteps",155,-26.,.302,1.63,.137,.237,.919,.58,117,2039)
    p.pick(m,"envelope",157,-18.,.338,1.9,.153,.186,.827,.48,341,2867)
    p.pick(m,"passingsteps",162,-23.,.114,4.515,.132,.28,.911,.53,133,2045)
    m.space(.863,.021,.47,3226)


def sparrow(m,f,span,db,pan,size):
    """A brief scrappy call from the tents, with a breath through each end."""
    t=secs(span)
    q=t/span
    pitch=np.interp(q,[0.,.153,.223,.394,.483,.687,.871,1.],
                    [2201.,3175.,3733.,3297.,3591.,2810.,3055.,1820.])
    breath=m.noise(span,1811,4704)
    jitter=m.noise(span,104,669)
    phase=TAU*np.cumsum(size*(pitch+157.*jitter+91.*breath))/SR
    pressure=np.interp(q,[0.,.13,.21,.48,.6,.72,.91,1.],[.037,.81,1.,.74,.29,.61,.21,.003])
    air=p.grain(m,t,.003,.473)
    rasp=np.sin(phase)+.43*np.sin(phase*.5+.61)+.32*np.sin(phase*1.451+.31)
    y=pressure*(rasp*air+.91*breath*(1.45-pressure))
    m.add(f,edge(band(y,1297,4373),.003,.013),db,pan,.64)


def ev_cure(m):
    # Opening Time. A chain lifts one link at a time. A catch drops.
    # Two rhythms start across the gravel. A paper ticket above the queue.
    cuts=m.sl.get("scan8",{}).get("cuts",[28,73,101,135])
    p.booth(m,-27.,.814,-.51,[(f,-28.) for f in cuts],width=2216)
    p.air(m,-22.,.43,[(1,-2),(28,-5),(44,-6),(80,-3),(96,-1),(135,-4),(149,-2)],
          top=263,wash=941)
    p.hall(m,1,m.duration,-18.,.04,5.182,tone=1.093,send=.52,bounds=(121,2643),
           focus=[(1,-3),(22,0),(40,-4),(71,-9),(93,-4),(112,-2),(134,.5),(148,2)],rise=.047)
    p.pick(m,"tins",4,-18.,.49,1.08,.107,.224,.914,.63,187,2315)
    p.cloth(m,8,.391,-23.,.41,"canvas",fold=.447,send=.46)
    sparrow(m,6.72,.121,-30.,-.41,.925)
    sparrow(m,15.17,.137,-33.,-.481,1.018)
    p.pick(m,"coat",18,-18.,.23,.34,.23,.199,1.039,.25)
    p.pick(m,"shudder",26,-21.,-.08,1.75,.182,.254,.931,.21,156,1872)
    p.pick(m,"chain",33,-16.,.26,3.155,.155,.288,1.134,.34,113,4149)
    p.hit(m,33.42,"rail",-21.,.197,.97,damp=.34,sharp=.53)
    p.pick(m,"twill",41,-19.,.13,.185,.181,.213,.91,.22)
    p.creak(m,47,.543,-20.,.14,228,361,grain_rate=.018,colour=1698)
    for f,i,k in [(47.,0.,.831),(49.,-2.,.894),(53.,-4.,.832),
                  (61.,1.,.774),(64.,-2.,.86),(66.5,-3.,.812)]:
        p.hit(m,f,"click",-18.+i,.22,k,damp=.728,sharp=.37,send=.23)
        p.hit(m,f+.23,"rail",-21.+i,.229,k*1.426,damp=.312,sharp=.41,send=.346)
    p.pick(m,"chain",62,-17.,.197,4.431,.111,.201,.936,.41,377,3726)
    for f,i in [(68.,0.),(79.,-5.)]:
        p.hit(m,f,"frame",-14.+i,.213,.773,damp=.816,sharp=.468,send=.49)
        p.hit(m,f+.18,"panel",-17.+i,.217,1.14,damp=.747,sharp=.333,send=.47)
        p.pick(m,"knock",f+.328,-18.+i,.216,.305,.08,.164,1.249,.37)
    p.pick(m,"sleeve",85,-19.,.084,1.79,.169,.221,.83,.28,106,2228)
    p.cloth(m,86.4,.259,-20.,.073,"hemp",fold=.215,send=.29)
    p.pick(m,"buckles",91,-16.,.062,.61,.107,.193,1.001,.28)
    p.hit(m,91.14,"click",-17.,.063,1.271,damp=.849,sharp=.47,send=.231)
    p.cloth(m,96,.268,-23.,.14,"hemp",fold=.376,send=.261)
    p.hit(m,106,"hide",-18.,.31,.823,damp=.733,sharp=.39,send=.31)
    p.spill(m,106.16,.183,19,-23.,.31,194,1377,width=.133,material="grit")
    for f,az,mark,k,db in [(98,-.14,8.915,.906,-20.),(103,.48,10.525,.81,-19.),
                            (109,-.34,11.505,1.041,-17.),(119,.18,7.625,.76,-16.),
                            (131,-.56,12.275,1.12,-16.),(138,.07,13.215,.961,-15.)]:
        p.pick(m,"passingsteps",f,db,az,mark,.113,.31,k,.39,107,2845)
        p.hit(m,f+.25,"heel",db-3.,az,k*.86,sharp=.36)
    p.pick(m,"twill",105,-19.,-.17,.76,.16,.281,.978,.249,176,2848)
    p.pick(m,"writing",116,-16.,-.14,.855,.169,.243,.896,.14,330,3640)
    p.paper(m,125,-16.,-.19,1.072,fold=3,send=.182)
    p.pick(m,"china",132,-19.,.38,.37,.129,.19,.932,.48,217,2741)
    p.cloth(m,141,.41,-20.,.09,"wool")
    m.space(.663,.038,.42,2957)


SCENES={f.__name__:f for f in (ev_discovered,ev_research,ev_hospitals,ev_anarchy,ev_cure_half,ev_cure)}
