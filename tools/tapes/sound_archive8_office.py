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
    cuts=m.sl.get("scan8",{}).get("cuts",[54,109,137,166])
    p.booth(m,-26.,.912,.53,[(f,-27.) for f in cuts],width=2136,
            focus=[(1,-3),(56,-6),(98,-1),(132,0),(166,-7),(204,-5)])
    p.air(m,-22.,-.46,[(1,-2),(21,0),(48,-5),(70,-9),(89,-4),(116,-2),
            (141,-6),(158,-3),(169,-11),(190,-8),(199,-2),(205,-3)],top=257)
    downpour(m,-24.)
    wick(m,-24.,.43,[(1,-4),(55,-4),(72,0),(94,-1),(128,-6),(149,-5),
         (167,-9),(190,-6)],[(32,-2),(78,4),(87,1),(98,-2),(153,-1)])
    p.cloth(m,17,.42,-21.,-.53,"canvas",send=.51)
    p.pick(m,"croak",30,-14.,-.39,.85,.166,.247,.976,.6,181,2277)
    p.pick(m,"leather",44,-20.,.1,.345,.248,.31,.767,.24,133,2208)
    p.pick(m,"sleeve",56,-18.,-.23,1.79,.183,.29,.913,.17)
    p.hit(m,62,"frame",-16.,.26,1.119,damp=.56,sharp=.63,send=.19)
    p.pick(m,"china",62.19,-20.,.26,3.06,.089,.19,.719,.28,331,3811)
    m.modal(62.3,1456,.157,-22.,.26,.34,(1.,1.053,1.419,2.557),.28)
    p.pick(m,"writing",68,-20.,.17,2.775,.107,.125,.764,.17,493,3191)
    p.creak(m,73,.393,-20.,-.03,186,231,grain_rate=.018,colour=1626)
    p.pick(m,"twill",83,-22.,-.13,.76,.133,.15,.78,.2,104,1344)
    p.pick(m,"signalman",93,-22.,.08,13.075,.169,.281,1.074,.23,175,1816)
    p.pick(m,"croak",110,-17.,-.43,1.195,.137,.39,.829,.75,168,1575)
    p.cloth(m,121,.356,-21.,.04,"linen",fold=.41)
    p.hit(m,128,"frame",-16.,.19,.779,damp=.72,sharp=.33,send=.19)
    m.modal(128.31,1458,.126,-21.,.19,.29,(1.,1.053,1.419,2.557),.21)
    for f,k in [(129.,0),(130.95,-2),(132.18,-5),(132.94,-7)]:
        x=.22+.024*(f-129.)
        p.hit(m,f,"click",-17.+k,x,1.127,damp=.66,sharp=.62,send=.19)
        p.hit(m,f+.111,"rail",-19.+k,x,.963,damp=.224,sharp=.47,send=.14)
    p.pick(m,"pen",138,-19.,-.17,3.98,.085,.092,.837,.23,364,3264)
    nib(m,142,148,-14.,-.13,.071,lead=.051,leadweight=.97)
    p.pick(m,"shudder",156,-17.,.08,1.975,.115,.167,.927,.18,136,1987)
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
    p.hit(m,81,"frame",-18.,-.296,1.12,damp=.416,sharp=.32,send=.23)
    p.pick(m,"writing",82,-20.,-.24,7.605,.128,.206,.862,.24,327,3226)
    p.pick(m,"sleeve",88,-19.,-.17,1.035,.11,.23,.904,.26)
    p.pick(m,"envelope",94,-17.,-.085,3.325,.069,.123,1.128,.27,198,4541)
    p.hit(m,95.41,"rail",-20.,-.088,.967,damp=.37,sharp=.43,send=.24)
    p.pick(m,"coat",104,-21.,.1,.34,.12,.186,.879,.27)
    numberer(m,111,117,-11.,.04)
    p.pick(m,"pen",119,-21.,.32,.995,.078,.156,.949,.39,266,3257)
    p.pick(m,"writing",128,-19.,.12,2.775,.147,.11,.931,.22)
    p.pick(m,"oldporter",129,-19.,.15,7.901,.116,.263,1.032,.44,166,978)
    p.hit(m,139,"frame",-15.,-.31,.912,damp=.748,sharp=.45,send=.37)
    for f,k in [(139.31,0),(140.21,-2),(141.49,-4),(143.59,-7)]:
        p.hit(m,f,"click",-16.+k,-.32,1.171,damp=.671,sharp=.58,send=.32)
        p.hit(m,f+.23,"rail",-21.+k,-.321,1.248,damp=.313,sharp=.52,send=.36)
    m.space(.801,.019,.473,3154)


def prayerbook(m,first,last,db,pan):
    """Thumb along a sheaf of thin pages. The old cover yields once."""
    span=(last-first)/30.
    t=secs(span)
    time=.026
    pressure=np.zeros_like(t)
    while time<span:
        w=m.rng.uniform(.0015,.0047)*(1.+.39*time/span)
        strength=m.rng.uniform(.37,1.)*(.67+.33*np.sin(np.pi*time/span))
        pressure+=strength*np.exp(-((t-time)/w)**2)
        time+=m.rng.uniform(.006,.023)*(.64+time/span)**1.26
    leaves=m.noise(span,711,4190)*.71+m.noise(span,206,1463)
    m.add(first,edge(leaves*pressure,.03,.074),db,pan,.29)
    p.pick(m,"envelope",first,db-2.,pan,1.9,.086,.292,1.137,.41,276,4190)
    p.pick(m,"leather",last,db,pan,.345,.135,.194,.796,.48,154,2613)
    p.hit(m,last+.41,"hide",db-2.,pan-.03,1.141,damp=.61,sharp=.21,send=.44)
    p.hit(m,last+.71,"frame",db-3.,pan-.02,1.164,damp=.74,sharp=.25,send=.52)


def ev_hospitals(m):
    # Behind the limestone pier the direct sounds are occluded. The last
    # object in the aisle is a small prayer book on the cot rail.
    p.hall(m,1,m.duration,-24.,.25,10.56,tone=.916,bounds=(141,1075),send=.82,
           focus=[(1,-2),(51,0),(80,-4),(119,-2),(138,-7),(149,-5)])
    p.pick(m,"croak",17,-14.,-.42,1.195,.192,.387,.897,.84,175,1416)
    p.pick(m,"wearyworker",38,-17.,.43,5.18,.185,.263,.824,.73,118,1971)
    p.pick(m,"throat",62,-16.,.61,.47,.261,.292,.813,.83,157,1964)
    p.pick(m,"hack",90,-14.,-.36,1.895,.158,.239,1.043,.81,175,2470)
    p.pick(m,"chair",96,-15.,-.53,1.245,.31,.25,.69,.73,73,1857)
    p.capsule(m,"catch",124,-22.,.54,.265,.142,.223,.953,.78,119,1917,channel=1)
    # Long reflection from high empty space, then the listener's own steps.
    m.space(2.74,.087,.78,2050)
    m.send.fill(0.)
    for f,pan,hit,k,db in [(15,-.03,1.15,.69,-15.),(40,.13,1.63,.793,-14.),
            (57,-.11,2.27,.861,-13.),(82,.07,3.35,.873,-13.),
            (99,-.04,4.515,.901,-15.),(123,.15,5.555,.795,-17.),(141,-.03,6.61,.763,-18.)]:
        p.pick(m,"passingsteps",f,db-2.,pan,hit,.189,.394,k,.54,89,3098)
        p.hit(m,f+.23,"stone",db-6.,pan,.654,damp=.83,sharp=.47,send=.67)
    p.cloth(m,29,.447,-18.,-.23,"wool",send=.38)
    p.cloth(m,70,.47,-16.,-.27,"linen",send=.21)
    p.creak(m,94,.521,-18.,-.48,241,329,grain_rate=.014,send=.67)
    p.pick(m,"twill",105,-18.,-.28,.185,.135,.366,.927,.33)
    prayerbook(m,108,122,-13.,-.26)
    p.hit(m,123.42,"rail",-20.,-.34,.837,damp=.54,sharp=.32,send=.51)
    m.space(2.048,.052,.679,3141)
    opening=p.level(m.clock,[(1,-10),(27,-8),(39,-2),(52,0),(117,-1),(145,0)])[:,None]
    m.track=m.track*opening+.48*band(m.track,101,751)*(1.-opening)
    p.booth(m,-24.,.776,.33,width=1627)


def ev_anarchy(m):
    # Film a crush from inside the crowd. A sign breaks and the camera
    # ducks. Distant voices carry on even after the bearer catches himself.
    p.booth(m,-26.,1.014,-.34,[(46,-15.),(91,-24.)],width=2770)
    p.hall(m,1,m.duration,-15.,-.31,2.61,tone=.904,bounds=(99,2254),send=.81,
           focus=[(1,-4),(19,0),(43,-3),(48,-9),(71,-1),(100,-3),(124,0),(149,-5)],rise=.047)
    p.hall(m,1,2.29,-17.,.43,.44,pickup="crowd",tone=.93,bounds=(159,2321),send=.62,rise=.087)
    p.pick(m,"crowd",18,-15.,.29,3.37,.144,.258,.827,.67,270,2516)
    p.pick(m,"passingsteps",25,-14.,-.21,15.25,.216,.269,.89,.36,86,2409)
    p.cloth(m,32,.47,-14.,.21,"canvas",fold=.541,send=.33)
    p.pick(m,"satchel",36,-14.,.23,.255,.127,.19,1.13,.38,110,3117)
    p.pick(m,"wearyworker",42,-15.,-.17,7.05,.178,.284,.89,.37,173,1943)
    p.hit(m,46,"frame",-10.,.07,.913,sharp=.92)
    p.arc(m,46.14,.182,-9.5,.11,253,4786,204,send=.31,shade=.84)
    p.spill(m,47,.51,67,-15.,.14,383,2479,material="chips",width=.38)
    p.pick(m,"passingsteps",50,-12.,-.14,16.165,.165,.56,1.121,.28)
    p.hit(m,56,"panel",-13.,-.26,1.163,sharp=.64,send=.62)
    p.paper(m,57,-16.,-.16,1.16,fold=1)
    p.pick(m,"strap",65,-16.,.11,.63,.116,.43,.861,.45)
    p.pick(m,"crowd",73,-16.,-.54,4.181,.238,.319,1.004,.74,216,2147)
    p.pick(m,"passingsteps",79,-17.,.09,12.275,.189,.92,.687,.34)
    p.hall(m,81,2.21,-16.,.47,5.07,pickup="crowd",tone=1.087,bounds=(180,2783),send=.73)
    p.pick(m,"keychain",94,-18.,-.34,3.025,.17,.22,.734,.53)
    p.pick(m,"coat",101,-13.,-.24,2.54,.32,.227,1.147,.23)
    p.pick(m,"slam",110,-13.,.43,.375,.263,.438,.821,.57,55,2291)
    p.hit(m,110.34,"frame",-14.,.41,.744,sharp=.37,send=.62)
    p.pick(m,"yardcalls",117,-16.,.08,1.13,.17,.497,.838,.59,153,2338)
    p.hit(m,124,"plank",-13.,-.17,.713,sharp=.48)
    p.cloth(m,126,.28,-15.,-.19,"sand",send=.24)
    p.pick(m,"passingsteps",132,-15.,-.21,17.345,.19,.49,1.031,.29)
    p.cloth(m,145,.342,-15.,.28,"twill")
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
    cuts=m.sl.get("scan8",{}).get("cuts",[43,91,132])
    p.booth(m,-26.,.897,-.41,[(f,-29.) for f in cuts],width=1962,
            focus=[(1,-1),(49,0),(87,-4),(129,-7),(164,-3)])
    p.hall(m,1,m.duration,-21.,.31,.273,tone=.946,send=.57,bounds=(156,1931),
           focus=[(1,-1),(20,-1),(54,0),(79,-4),(94,-8),(120,-11),(136,-8),(155,-1)])
    p.street(m,1,1.89,-27.,-.55,.833,send=.62)
    for i,(frame,level) in enumerate([(9,-20.),(39,-20.),(69,-21.),(99,-23.),(129,-25.),(159,-20.)]):
        ratio=(.848,1.102)[i%2]
        p.hit(m,frame,"click",level,.41,ratio,damp=.88,sharp=.59,send=.63)
        p.hit(m,frame+.216,"frame",level-1.,.424,ratio*1.184,damp=.43,sharp=.53,send=.58)
        p.hit(m,frame+.49,"rail",level-6.,.418,1.057,damp=.22,sharp=.41,send=.64)
    p.pick(m,"envelope",18,-17.,-.13,.762,.212,.31,1.072,.29)
    p.pick(m,"passingsteps",27,-21.,.37,3.35,.217,.373,.862,.57)
    p.pick(m,"sleeve",36,-19.,.21,2.115,.137,.198,.844,.33)
    p.pick(m,"pen",42,-17.,-.2,.48,.103,.161,.942,.44)
    p.pick(m,"chair",49,-16.,.06,1.245,.271,.413,.899,.53)
    p.pick(m,"sleeve",63,-17.,.13,1.035,.237,.381,.911,.24)
    p.pick(m,"pen",69,-17.,-.163,.73,.128,.179,.843,.37)
    p.hit(m,72,"frame",-18.,-.152,1.244,damp=.42,sharp=.38)
    p.cloth(m,75,.297,-21.,-.34,"hemp",fold=.43,send=.189)
    p.creak(m,77,.193,-23.,-.362,542,678,grain_rate=.007,send=.211,colour=1446)
    p.pick(m,"twill",84,-18.,-.11,.185,.169,.192,.791,.16)
    p.pick(m,"writing",89,-19.,-.213,.855,.207,.158,.907,.22)
    p.hit(m,94,"frame",-19.,-.11,1.071,damp=.52,sharp=.43,send=.26)
    p.hit(m,94.18,"click",-21.,-.124,.917,damp=.382,sharp=.57)
    p.pick(m,"wearyworker",99,-18.,.11,5.535,.087,.121,.873,.19,184,2331)
    graphite(m,104,113,-14.,-.088,.168,5.441,.876)
    graphite(m,118,129,-14.,.136,-.113,.217,1.087)
    p.cloth(m,131,.268,-20.,-.33,"hemp",fold=.39,send=.23)
    p.pick(m,"pen",136,-18.,-.28,.995,.123,.213,.973,.32,216,3068)
    p.pick(m,"passingsteps",139,-20.,.173,2.27,.159,.296,.911,.46,109,2219)
    p.pick(m,"coat",143,-19.,.061,1.26,.243,.294,.819,.38,114,1875)
    p.creak(m,148,.47,-16.,-.42,236,117,grain_rate=.018,colour=1646,send=.59)
    p.pick(m,"chair",151,-18.,-.41,1.071,.209,.25,.799,.61,141,2048)
    p.pick(m,"passingsteps",158,-21.,.114,4.515,.132,.328,.911,.53,133,2045)
    m.space(.863,.021,.47,3226)


def ev_cure(m):
    # Hear the queue turn into a procession after the sign is righted.
    # Steps resolve from heel, to sole, to the little bell on a buckle.
    p.booth(m,-22.,.814,-.51,width=2216)
    p.air(m,-22.,.43,[(1,-2),(28,-5),(44,-6),(80,-3),(96,-1),(135,-4),(149,-2)],top=263)
    p.hall(m,1,m.duration,-16.,.04,5.182,tone=1.093,send=.52,bounds=(121,2643),
           focus=[(1,-3),(22,0),(40,-4),(71,-9),(93,-4),(112,-2),(134,.5),(148,2)],rise=.047)
    p.pick(m,"tins",5,-16.,.49,1.08,.139,.319,.747,.63,137,2165)
    p.pick(m,"coat",18,-17.,.23,.34,.23,.199,1.039,.25)
    p.pick(m,"passingsteps",32,-14.,-.13,10.525,.19,.36,.827,.38)
    p.pick(m,"shudder",37,-17.,-.08,1.75,.182,.254,.931,.21,156,1872)
    p.hit(m,42,"frame",-14.,.11,1.24,damp=.73,sharp=.49)
    p.pick(m,"twill",44,-15.,.13,.185,.181,.279,.94,.22)
    p.creak(m,56,.723,-17.,.14,229,406,grain_rate=.018,colour=1829)
    p.pick(m,"chain",65,-17.,.21,3.155,.167,.286,.934,.47)
    p.pick(m,"wetclay",74,-17.,.18,14.505,.19,.289,.951,.27)
    p.hit(m,84,"plank",-11.,.27,.784,damp=.86,sharp=.63,send=.49)
    p.pick(m,"knock",84,-17.,.23,.305,.111,.287,1.081,.37)
    p.spill(m,84.41,.25,35,-17.,.21,308,1727,width=.23)
    for f,az,mark,k,db in [(98,-.14,8.915,.906,-14.),(103,.48,10.525,.81,-16.),
                            (109,-.34,11.505,1.041,-14.),(119,.18,7.625,.76,-13.),
                            (131,-.56,12.275,1.12,-17.),(138,.07,13.215,.961,-15.)]:
        p.pick(m,"passingsteps",f,db,az,mark,.113,.31,k,.39,107,2845)
        p.hit(m,f+.25,"heel",db-2.,az,k*.86,sharp=.37)
    p.pick(m,"buckles",112,-16.,-.24,.61,.113,.184,1.038,.28)
    p.pick(m,"china",132,-19.,.38,.37,.129,.19,.932,.48,217,2741)
    p.cloth(m,141,.41,-18.,.09,"wool")
    m.space(.663,.038,.42,2957)


SCENES={f.__name__:f for f in (ev_discovered,ev_research,ev_hospitals,ev_anarchy,ev_cure_half,ev_cure)}
