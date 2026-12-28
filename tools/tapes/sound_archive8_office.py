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


def ev_discovered(m):
    # A record line by lamplight. The bed remains at the other end of the
    # tent. A breath falls away without resolving before the underline.
    p.booth(m,-23.,.912,.53,[(166,-19.)],width=2136,
            focus=[(1,-3),(56,-6),(98,-1),(132,0),(166,-7),(204,-5)])
    p.air(m,-23.,-.46,[(1,-2),(21,0),(48,-5),(70,-9),(89,-4),(116,-2),(141,-6),(158,-3),(169,-11),(205,-9)],top=257)
    p.arc(m,1,5.31,-27.,.43,347,2912,23,send=.24)
    p.pick(m,"chain",9,-21.,.46,3.155,.23,.182,.613,.39,210,2450)
    p.cloth(m,19,.59,-18.,-.53,"canvas",send=.51)
    p.pick(m,"croak",29,-19.,-.39,.85,.17,.52,.877,.67,213,1613)
    p.pick(m,"leather",44,-16.,.1,.345,.248,.318,.767,.24)
    p.pick(m,"sleeve",56,-15.,-.23,1.79,.183,.29,.913,.17)
    p.pick(m,"china",62,-14.,.31,3.06,.243,.19,.794,.36,216,5588)
    p.hit(m,63,"glaze",-20.,.34,.852,damp=.63,send=.48)
    p.pick(m,"envelope",68,-15.,-.19,1.455,.219,.531,.843,.2)
    p.creak(m,73,.393,-19.,-.03,186,231,grain_rate=.018,colour=1826)
    p.pick(m,"strap",82,-18.,-.12,.63,.256,.21,.67,.28,77,1631)
    p.pick(m,"signalman",93,-17.,.08,13.075,.169,.281,1.074,.25,175,1937)
    p.pick(m,"dry",110,-22.,-.43,.275,.137,.24,.829,.82,134,1263)
    p.cloth(m,124,.446,-19.,.04,"linen",fold=.41)
    p.hit(m,133,"frame",-16.,-.06,.67,damp=.72,sharp=.19,send=.19)
    p.pick(m,"writing",142,-14.,-.12,2.775,.213,.297,.81,.19)
    p.pick(m,"shudder",156,-17.,.08,1.975,.115,.167,.927,.18,136,1987)
    p.pick(m,"twill",168,-19.,.34,.76,.241,.182,1.17,.16)
    nib(m,172,186,-10.,-.27,.62,lead=.123)
    p.pick(m,"pen",188,-14.,.34,.73,.053,.156,.91,.21,370,4932)
    p.cloth(m,199,.31,-21.,.19,"linen",fold=.54,send=.11)
    m.space(.48,.013,.35,2665)


def ev_research(m):
    # A view through aprons on a hook into a much brighter working room.
    # A ledger goes down and the foot of the china taps twice on the wood.
    p.booth(m,-24.,1.028,-.31,width=2790)
    p.street(m,1,2.94,-23.,.51,.846,send=.69)
    p.air(m,-23.,.43,[(1,-5),(21,-2),(55,-1),(83,-5),(114,-2),(145,0)],top=211,wash=1184)
    p.pick(m,"buckles",6,-16.,-.44,.38,.136,.391,1.137,.26)
    p.hit(m,8,"rail",-20.,-.39,1.037,damp=.72,sharp=.33,send=.36)
    p.cloth(m,18,.732,-15.,-.37,"linen",fold=.473)
    p.pick(m,"sleeve",23,-18.,-.13,.095,.091,.252,.89,.21)
    p.pick(m,"writing",42,-18.,.13,7.605,.41,.33,1.14,.48,352,3187)
    p.pick(m,"passingsteps",51,-15.,-.37,1.63,.176,.28,.92,.46)
    p.pick(m,"china",64,-14.,.43,.37,.23,.291,.94,.37)
    p.pick(m,"passingsteps",77,-14.,-.15,2.27,.127,.28,.991,.38)
    p.creak(m,79,.248,-19.,-.16,277,188,grain_rate=.016)
    p.pick(m,"twill",88,-17.,-.13,.185,.162,.525,.884,.24)
    p.pick(m,"envelope",97,-15.,-.08,1.455,.231,.368,.831,.23)
    p.pick(m,"satchel",111,-11.,-.06,.255,.127,.422,.714,.36)
    p.hit(m,111,"plank",-13.,-.11,.817,damp=1.19,sharp=.48,send=.44)
    p.pick(m,"sugarcube",112,-15.,.27,.305,.078,.293,.962,.37,288,5680)
    p.paper(m,116,-16.,-.14,.946,fold=1)
    p.pick(m,"chair",126,-21.,-.09,.83,.182,.242,.918,.46,147,1870)
    p.pick(m,"sleeve",135,-18.,.34,2.115,.176,.25,1.071,.26)
    p.hit(m,142,"click",-20.,.24,.729,damp=.63,sharp=.41)
    m.space(.795,.016,.51,3598)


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


def ev_cure_half(m):
    # A volunteer in front of a schoolroom desk. The whole room can be
    # heard behind the pause in the middle of a pencilled word.
    p.booth(m,-24.,.897,-.41,width=2035)
    p.hall(m,1,m.duration,-19.,.31,.273,tone=.946,send=.57,bounds=(156,1931),
           focus=[(1,-4),(20,-1),(74,0),(89,-3),(120,-8),(142,-12),(155,-7)])
    p.street(m,1,2.37,-23.,-.55,.833,send=.45)
    p.pick(m,"writing",12,-17.,-.17,2.775,.246,.411,1.047,.24)
    p.pick(m,"passingsteps",27,-18.,.37,3.35,.217,.373,.862,.57)
    p.pick(m,"pen",35,-16.,-.19,.73,.128,.179,.843,.37)
    p.pick(m,"pen",42,-18.,-.2,.48,.103,.161,.942,.44)
    p.pick(m,"chair",49,-16.,.36,1.245,.271,.413,.899,.53)
    p.pick(m,"sleeve",63,-14.,.13,1.035,.263,.388,.911,.24)
    p.pick(m,"passingsteps",74,-16.,.04,1.15,.189,.38,.984,.34,92,1985)
    p.cloth(m,82,.41,-17.,-.16,"wool",fold=.51)
    p.hit(m,91,"frame",-15.,-.17,1.33,damp=.57,sharp=.14)
    p.hit(m,91.264,"click",-17.,-.21,.915,sharp=.52)
    p.pick(m,"envelope",94,-16.,-.24,1.9,.21,.38,.9,.16)
    p.pick(m,"writing",104,-13.,-.29,3.065,.32,.271,.916,.16,233,4372)
    nib(m,115,120,-16.,-.21,.12,lead=.049,leadweight=.91)
    p.pick(m,"quiet",128,-19.5,.11,.24,.206,.271,1.162,.23,191,1866)
    p.creak(m,139,.47,-21.,.16,244,148,grain_rate=.025,colour=1394)
    p.pick(m,"pen",155,-17.,-.18,.995,.09,.151,.793,.32,174,3046)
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
