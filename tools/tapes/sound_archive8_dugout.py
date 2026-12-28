"""After lights out. A thin strip of canvas separates the dugout from the line."""
import numpy as np
from field8 import SR, TAU, secs, edge
import sound_archive8_practical as p


def wick(m,db,pan,level,sparks):
    # Air moving through the collar of a lamp. Tiny impurities spit.
    t=m.clock
    gas=m.noise(m.duration,228,624)*.82+m.noise(m.duration,681,2678)
    gas*=p.level(t,level)*p.grain(m,t,.06,.54)*p.grain(m,t,.013,.31)
    m.add(1,edge(gas,.039,.053),db,pan,.11)
    for f,depth in sparks:
        u=secs(.067)
        crack=m.noise(.067,460,5451)*np.exp(-m.rng.uniform(152.,362.)*u)
        crack+=.094*m.noise(.067,186,1561)*np.exp(-72*u)
        m.add(f,edge(crack,.00074,.016),db+depth,pan,.23)


def sy_insomnia(m):
    # First light from outside. Long enough before the pressure reaches
    # the chain for him to realize that he has been counting the seconds.
    p.booth(m,-26.,.811,-.44,width=1853,focus=[(1,0),(39,-1),(63,-5),(101,-2),(143,-6),(164,-2)])
    wick(m,-25.,.41,[(1,-4),(42,-1),(53,0),(79,-5),(118,-2),(137,0),(151,-4)],[(9,-2),(53,2),(56,0),(116,1),(141,-4)])
    p.hall(m,1,6.,-26.,-.31,1.89,pickup="booth",tone=.713,bounds=(68,143),send=.41,
           focus=[(1,-3),(36,0),(49,-8),(72,-6),(111,-2),(133,0),(143,-7),(172,-2)],rise=.09)
    p.pick(m,"sleeping",11,-16.,-.38,1.214,.553,.88,.929,.35,138,2340)
    p.pick(m,"gown",17,-24.,.45,.675,.203,.293,.797,.49,141,1520)
    p.pick(m,"chain",25,-18.,.13,1.03,.083,.233,.842,.31,348,4346)
    p.hit(m,25.6,"frame",-19.,.13,1.15,damp=.41,sharp=.25)
    p.pick(m,"expire",33,-20.,-.01,.975,.489,.297,.924,.21,108,3170)
    p.knockdown(m,51,-15.,-.47,1.28,send=.33)
    p.hit(m,52,"panel",-15.5,-.29,.819,sharp=.2,damp=1.13,send=.43)
    p.pick(m,"chain",53,-15.,.14,.46,.107,.333,1.197,.3,362,5270)
    p.pick(m,"twill",56,-17.,-.18,.185,.169,.37,.89,.24)
    p.spill(m,57,.58,22,-19.,-.12,487,1832,width=.44,material="chips")
    p.pick(m,"keychain",69,-21.,.15,2.59,.117,.118,.77,.28,167,3912)
    p.hit(m,69.8,"frame",-18.,.14,1.114,damp=.38,sharp=.21)
    p.pick(m,"breathing",76,-14.,.06,.175,.158,.931,.938,.1,122,3760)
    p.pick(m,"chair",98,-17.,-.56,1.24,.341,.322,.677,.43,60,1943)
    p.pick(m,"sleeve",105,-16.,-.52,1.79,.213,.336,.719,.39,146,1987)
    p.pick(m,"sleeping",117,-17.,-.57,6.34,.253,.431,.88,.46,113,1618)
    p.knockdown(m,136,-17.,.35,1.56,send=.38)
    p.pick(m,"chain",137,-17.,.09,3.155,.178,.177,.94,.29,296,3918)
    p.hit(m,137.2,"frame",-19.,.11,1.131,damp=.31,sharp=.32)
    p.pick(m,"croak",151,-18.,.49,.49,.163,.421,.818,.51,154,1859)
    p.pick(m,"quiet",161,-16.5,-.03,.24,.18,.664,1.066,.17,159,3543)
    p.hit(m,173.1,"frame",-20.,.1,1.12,damp=.28,sharp=.28)
    m.space(.497,.014,.32,2318)


def scrape(m,frame,db,pan,span,passes,rate=1.,send=.13):
    """Rubbing at a seam. Each pass picks up a few individual threads."""
    for i,pos in enumerate(passes):
        at=frame+pos
        tip=m.rng.uniform(.94,1.07)*rate
        hold=span*m.rng.uniform(.87,1.06)
        t=secs(hold)
        u=t/hold
        force=np.interp(u,[0.,.137,.374,.606,.81,1.],[0.,.42,.84,1.,.57,0.])
        thread=TAU*np.cumsum((68.+113.*np.sin(np.pi*u))*tip*p.grain(m,t,.009,.65))/SR
        drag=m.noise(hold,441,4325)+.48*m.noise(hold,129,693)
        drag*=.19+.81*np.abs(np.sin(thread))**4
        drag*=force*p.grain(m,t,.013,.47)
        m.add(at,edge(drag,.004,.021),db+(.9 if i==0 else -.63*i),pan,send,hold*.47)
        p.hit(m,at+.2,"click",db-8.,pan,.713*tip,damp=.33,sharp=.21,send=send)


def sy_rash(m):
    p.booth(m,-23.,.878,.49,width=2260,focus=[(1,-2),(28,-4),(68,-1),(89,-5),(112,-4),(148,0)])
    p.air(m,-23.,-.46,[(1,0),(25,-3),(45,-7),(66,-1),(98,-6),(131,-1),(150,-2)],top=272)
    p.cloth(m,5,.447,-17.,-.54,"canvas",fold=.28,send=.38)
    p.pick(m,"membrane",9,-18.,-.56,15.175,.318,.277,.741,.37,82,3411)
    p.pick(m,"sleeve",17,-14.,.09,.095,.074,.211,1.157,.19)
    scrape(m,24,-14.,.16,.168,[0,5.1,9.18],.934)
    p.pick(m,"writing",38,-18.,.26,2.775,.181,.153,1.123,.22,323,3830)
    p.hit(m,41,"hide",-18.,.17,1.08,damp=.53,sharp=.47)
    p.pick(m,"twill",51,-18.,.19,.76,.163,.319,.935,.18)
    p.pick(m,"winded",60,-14.,.01,.6,.176,.23,1.01,.14,124,3180)
    p.paper(m,74,-18.,-.28,.96,fold=0,send=.21)
    p.hit(m,79,"frame",-18.,-.24,.71,damp=.47,sharp=.29)
    p.pick(m,"membrane",83,-20.,-.46,8.125,.112,.136,1.173,.32,316,2826)
    p.pick(m,"leather",88,-17.,.02,.545,.128,.141,1.081,.23)
    scrape(m,95,-14.,-.03,.139,[0.,4.14,8.28,12.73],1.182)
    p.pick(m,"sleeve",107,-17.,.02,1.035,.134,.231,1.116,.18)
    p.hit(m,115,"hide",-15.,.04,.871,sharp=.31,damp=.74)
    p.pick(m,"wearyworker",124,-17.,-.07,5.18,.138,.28,1.077,.2,133,2733)
    p.pick(m,"passingsteps",130,-18.,-.44,6.61,.282,.277,.71,.62,172,1433)
    p.cloth(m,142,.552,-17.,-.48,"canvas",fold=.61,send=.31)
    m.space(.397,.014,.31,2426)


def sy_cysts(m):
    # The bench, writing and a candle. Do not let a full street crowd
    # through the canvas when the only movement is the flame.
    p.booth(m,-24.,.768,-.39,width=1822,focus=[(1,0),(38,-3),(67,-6),(108,-4),(136,-1),(150,-1)])
    wick(m,-19.,.23,[(1,-4),(43,-3),(57,0),(66,-8),(78,-6),(104,-7),(128,-4),(143,-2)],[(8,-3),(38,-4),(46,-1),(53,1),(56,4),(81,-4),(123,-2),(142,-1)])
    p.air(m,-24.,-.53,[(1,-3),(17,-4),(44,-6),(62,-3),(96,-6),(121,-8),(150,-1)],top=221,wash=936)
    p.pick(m,"writing",5,-17.,-.12,3.065,.241,.416,.903,.19,191,5018)
    p.hit(m,14,"click",-16.,-.21,.78,damp=.53,sharp=.18,send=.28)
    p.pick(m,"envelope",24,-14.,-.08,1.455,.273,.612,.829,.22,154,4620)
    p.pick(m,"sleeve",39,-17.,.09,2.115,.241,.173,.956,.17)
    p.hit(m,42,"frame",-16.5,.23,.936,damp=.66,sharp=.41)
    p.pick(m,"wearyworker",55,-15.,.03,.205,.161,.295,.937,.21,137,3245)
    p.draught(m,55,.334,-19.,.14,2740,825,send=.08)
    p.pick(m,"twill",58,-14.,.12,.185,.16,.392,1.132,.14)
    p.hit(m,60.5,"hide",-18.,.06,.866,damp=.52,sharp=.46)
    p.pick(m,"chair",65,-17.,-.31,.92,.123,.191,.947,.47,78,2070)
    p.cloth(m,91,.39,-21.,-.24,"linen",send=.17,fold=.47)
    p.pick(m,"expire",100,-15.,-.04,.975,.536,.557,.774,.15,135,2951)
    p.pick(m,"membrane",118,-18.,-.12,8.125,.319,.275,.766,.17,352,3018)
    p.paper(m,130,-16.,-.07,1.087,fold=1,send=.24)
    p.hit(m,135,"hide",-17.,-.08,1.16,damp=.43,sharp=.28)
    m.space(.42,.016,.36,2980)


def shiver(m,frame,stop,plate,db,pan,body,weight):
    """A small spoon trembles intermittently against the lip of a cup.
    As the cup grows less steady, it touches the saucer more often.
    """
    when=frame
    cycle=0
    while when<stop:
        cycle+=1
        tilt=m.rng.uniform(.42,1.18)
        phase=(when-frame)/(stop-frame)
        if m.rng.random()>.23:
            k=body*m.rng.uniform(.994,1.006)
            loud=db-8.3*(1.-tilt)
            if cycle%2:
                p.hit(m,when,"click",loud,pan,1.51*k,damp=.81,sharp=.19,send=.17)
                p.hit(m,when+.067,plate,loud-5.5,pan,k,damp=.17,sharp=.16,send=.19)
            elif tilt>.66:
                p.hit(m,when,plate,loud,pan,k,damp=.33,sharp=.22,send=.17)
                p.hit(m,when-.02,"frame",loud-4.,pan,.823,damp=.23,sharp=.27,send=.17)
            if m.rng.random()<.38:
                p.hit(m,when+.41*tilt,"click",loud-7.,pan,k*1.17,damp=.51,sharp=.42,send=.19)
        when+=m.rng.uniform(1.49,3.81)*(1.211-.37*phase)/weight


def sy_fever(m):
    p.booth(m,-25.,.907,.47,width=2330,focus=[(1,-2),(41,-2),(74,-5),(89,-4),(103,-1),(121,-2),(148,0)])
    wick(m,-23.,-.48,[(1,-3),(34,-1),(78,-5),(112,-1),(129,0),(148,-2)],[(31,0),(56,-1),(81,2),(86,1),(139,-3)])
    p.air(m,-25.,.53,[(1,-2),(42,-3),(79,0),(82,-4),(115,-6),(143,-2)],top=174,wash=830)
    p.pick(m,"shiver",3,-16.,.11,.86,.18,.31,1.09,.19,152,2731)
    p.pick(m,"tumble",11,-17.,.23,.275,.193,.376,.939,.21,276,3551)
    shiver(m,8,27,"glaze",-19.,.18,.932,.91)
    p.pick(m,"twill",25,-17.5,.14,.76,.139,.201,.932,.19)
    p.hit(m,37,"frame",-16.,.18,.693,damp=.7,sharp=.23)
    p.pick(m,"sugarcube",37.5,-18.,.21,.305,.133,.153,.743,.21,175,4188)
    p.pick(m,"shudder",44,-14.,.07,.69,.128,.279,1.138,.12,125,2572)
    p.pick(m,"membrane",53,-19.,-.31,15.475,.231,.34,.624,.23,103,2216)
    p.spill(m,61,.62,64,-17.,-.21,269,1719,width=.21,send=.22)
    p.pick(m,"wetclay",66,-19.,-.39,14.505,.219,.277,1.148,.26)
    p.pick(m,"twill",76,-18.,.03,.185,.132,.174,.66,.15,146,2194)
    shiver(m,82,111,"glaze",-17.,.14,.932,1.14)
    p.pick(m,"shiver",86,-15.,.02,1.55,.211,.24,1.034,.14,143,3113)
    p.pick(m,"china",93,-19.,.17,3.06,.162,.294,1.049,.31)
    p.hit(m,115,"hide",-14.,.09,.92,damp=.75,sharp=.36,send=.16)
    p.pick(m,"sugarcube",115.3,-16.,.1,.52,.106,.131,.737,.15,146,3281)
    p.cloth(m,121,.61,-18.,.01,"wool",fold=.53)
    p.pick(m,"expire",138,-17.,.03,.975,.367,.357,.853,.16,116,2834)
    m.space(.43,.012,.29,2714)


def tx_insect(m):
    # The operator leans very close. Nails on a button, a folded ridge
    # pulled tight, the two hands coming together out of sight of the room.
    p.booth(m,-26.,.783,.24,width=1576,focus=[(1,0),(28,-5),(89,-7),(129,-4),(150,-1),(165,0)])
    p.air(m,-25.,-.48,[(1,0),(32,-5),(51,-9),(84,-10),(131,-3),(154,-2)],top=254,wash=1641)
    wick(m,-24.,.39,[(1,-2),(56,-6),(89,-2),(128,-6),(146,-4),(161,0)],[(5,-2),(61,2),(79,-4),(112,1),(155,1)])
    p.pick(m,"quiet",11,-15.,-.09,.24,.17,.62,1.127,.16,173,2803)
    p.pick(m,"sleeve",21,-16.,.17,1.79,.234,.197,1.13,.11)
    p.cloth(m,30,.31,-18.,.04,"hemp",fold=.44,send=.08)
    p.pick(m,"membrane",34,-15.,.01,8.125,.144,.136,.976,.14,431,5720)
    p.hit(m,40,"click",-13.,.04,.922,damp=.79,sharp=.89,send=.113)
    p.hit(m,40.15,"hide",-16.,.05,1.09,sharp=.26,damp=.64,send=.104)
    p.pick(m,"twill",45,-15.,-.09,.185,.145,.233,.811,.075,361,4947)
    p.pick(m,"sleeve",59,-17.,-.08,1.035,.197,.264,.71,.08,376,4620)
    p.hit(m,72,"click",-14.,-.03,.947,damp=.58,sharp=.68,send=.112)
    p.hit(m,72.04,"hide",-15.,.01,1.124,sharp=.37,damp=.51,send=.084)
    p.cloth(m,75,.308,-19.,.06,"leather",fold=.33,send=.09)
    scrape(m,81,-18.,.06,.071,[0,2.71],1.23,.08)
    p.pick(m,"membrane",95,-18.,.04,15.475,.135,.337,.93,.11,176,4387)
    p.pick(m,"wearyworker",112,-17.,.09,3.94,.183,.31,.923,.17,152,2814)
    p.hit(m,122,"hide",-16.,.06,.953,sharp=.42,damp=.93)
    p.pick(m,"coat",127,-16.,.12,1.26,.213,.246,1.093,.18,121,3681)
    p.pick(m,"chair",140,-16.,-.18,1.16,.271,.386,.827,.43,71,2175)
    p.pick(m,"strap",153,-18.,.16,1.185,.24,.261,1.042,.21,245,3193)
    p.cloth(m,159,.28,-17.,.23,"wool",fold=.66)
    m.space(.384,.013,.27,2371)


def sy_skin_lesions(m):
    # The wind catches a corner of a letter. When the helmet comes
    # down against the edge of the table it deadens the next impact.
    p.booth(m,-24.,.872,.28,width=2270,focus=[(1,-1),(44,-2),(87,-5),(119,-4),(153,-1),(169,0)])
    p.air(m,-23.,.42,[(1,-2),(21,-5),(44,-4),(72,-2),(89,0),(106,-2),(139,-7),(168,-2)],top=321)
    p.pick(m,"sleeping",9,-16.,-.13,11.24,.314,.51,1.17,.14,131,3214)
    p.pick(m,"twill",16,-17.,-.37,.76,.224,.186,.897,.39,179,2429)
    p.hit(m,27,"frame",-14.,-.17,.722,damp=.68,sharp=.41)
    p.pick(m,"tins",27.3,-17.,-.16,1.455,.106,.229,.624,.39,165,3497)
    p.hit(m,28.7,"tin",-19.,-.19,.641,damp=.31,sharp=.51)
    p.pick(m,"strap",36,-17.,-.23,.63,.219,.317,.944,.19,131,2392)
    p.pick(m,"envelope",49,-14.,.03,1.455,.324,.293,1.17,.21,245,5241)
    p.cloth(m,57,.329,-16.,.17,"linen",fold=.31,send=.19)
    p.pick(m,"membrane",61,-17.,.12,8.125,.192,.133,1.142,.17,387,5319)
    p.hit(m,70,"frame",-15.,-.19,.722,damp=.49,sharp=.13)
    p.hit(m,70.4,"tin",-20.,-.17,.636,damp=.19,sharp=.39)
    p.paper(m,85,-15.,.18,.971,fold=1,send=.23)
    p.pick(m,"quiet",96,-16.,-.02,1.28,.25,.298,1.076,.12,146,2791)
    p.cloth(m,107,.486,-17.,-.03,"leather",send=.14,fold=.37)
    p.pick(m,"writing",114,-17.,.16,2.775,.114,.196,.746,.22,328,4871)
    p.pick(m,"coat",121,-18.,-.05,2.54,.214,.427,.701,.32)
    p.hit(m,128,"hide",-17.,.09,1.13,damp=.76,sharp=.34)
    p.pick(m,"wearyworker",140,-15.,.11,4.52,.257,.427,1.028,.26,122,2536)
    p.pick(m,"membrane",153,-16.,-.16,15.175,.268,.36,.784,.26,196,3294)
    p.hit(m,164,"click",-19.,-.16,.793,damp=.66,sharp=.46)
    m.space(.571,.017,.33,2440)


def tx_air(m):
    # The shutter swings out. Three uneven responses travel around
    # the room. The last is heard from inside the hanging blanket.
    p.booth(m,-24.,.951,-.26,focus=[(1,-2),(20,-5),(36,-3),(70,0),(114,-2),(142,-1)])
    p.air(m,-22.,.62,[(1,-6),(16,-3),(28,0),(61,-1),(77,-6),(110,-4),(150,-3)],top=319,wash=2431)
    p.pick(m,"hinge",5,-17.,.47,.705,.213,.316,.824,.46,77,2531)
    p.draught(m,4,1.4,-20.,.53,260,475,drag=.86,send=.46)
    p.pick(m,"gate",16,-14.,.51,.825,.135,.26,.818,.43,171,2673)
    p.cloth(m,22,.594,-17.,.33,"canvas",fold=.28,send=.34)
    p.pick(m,"catch",28,-13.,-.42,.265,.15,.583,1.119,.47,163,3024)
    p.pick(m,"sleeve",39,-18.,-.43,.095,.087,.286,1.026,.42,258,3194)
    p.pick(m,"keychain",45,-17.,.06,4.45,.137,.192,.865,.28,294,4982)
    p.hit(m,46,"glaze",-23.,.1,.751,damp=.32,sharp=.21)
    p.pick(m,"wearyworker",51,-17.,.08,6.73,.179,.202,.853,.19,151,3544)
    p.pick(m,"hack",62,-13.,.08,1.505,.225,.193,.944,.22,125,3741)
    p.pick(m,"hack",71,-15.,.07,1.895,.149,.307,.966,.26,146,3094)
    p.hit(m,72,"plank",-15.,.12,.693,damp=.66,sharp=.32)
    p.pick(m,"twill",76,-18.,.02,.76,.242,.416,.873,.19)
    p.pick(m,"chain",88,-19.,-.05,3.155,.193,.191,.82,.26)
    p.pick(m,"dry",96,-15.,.51,.275,.165,.49,.776,.59,143,2171)
    p.pick(m,"quiet",108,-19.,.04,.24,.21,.298,.89,.19,152,3352)
    p.cloth(m,119,.478,-15.,.26,"wool",fold=.51)
    p.pick(m,"catch",128,-16.,-.36,2.145,.194,.465,1.143,.53,157,1641)
    p.hit(m,134,"frame",-17.,-.31,.667,damp=.43,sharp=.32)
    m.space(.83,.019,.42,2516)


def ab_spore(m):
    from sound_archive8_front import cord
    p.booth(m,-23.,.721,-.31,width=2094,focus=[(1,-2),(48,-6),(86,-4),(147,-3),(188,0)])
    p.air(m,-23.,-.48,[(1,0),(21,-3),(47,-5),(61,-8),(94,-3),(111,-6),(163,-7),(187,-1)],top=314,wash=970)
    p.pick(m,"pant",5,-17.,-.04,2.71,.216,.366,.867,.31,122,2716)
    p.pick(m,"passingsteps",14,-16.,-.27,1.15,.164,.269,.861,.46,71,1951)
    p.pick(m,"coat",22,-16.,.12,1.26,.296,.314,.834,.21,143,2710)
    cord(m,26,-16.,.26,.341,.974,.48,.24)
    p.hit(m,34,"frame",-17.,.36,.781,damp=.51,sharp=.37)
    p.pick(m,"membrane",38,-14.,.27,10.175,.093,.237,.773,.34,181,3917)
    p.hit(m,38.3,"panel",-16.,.32,.931,sharp=.39,damp=.78)
    # Chips land on the running board first, then the fines on canvas.
    p.spill(m,42,.447,57,-16.,.28,499,1961,material="chips",width=.16,send=.31)
    p.pick(m,"wetclay",47,-17.,.19,14.505,.114,.343,.873,.23,315,3390)
    p.spill(m,52,1.93,238,-18.,-.03,1113,3578,width=.48,send=.14)
    p.hit(m,54,"hide",-19.,.14,.931,damp=.61,sharp=.27)
    p.pick(m,"intake",68,-15.,.01,.345,.168,.221,.911,.18,211,3903)
    p.pick(m,"throat",83,-13.,.04,.265,.191,.417,.917,.31,151,3855)
    p.pick(m,"sleeve",91,-14.,-.07,1.035,.237,.213,.861,.21)
    p.pick(m,"chair",94,-18.,.36,1.16,.23,.32,.723,.47,114,2184)
    p.spill(m,99,.46,25,-20.,.16,1573,2932,width=.17,send=.12)
    p.pick(m,"catchdry",111,-14.,.05,.475,.208,.29,.884,.31,136,3121)
    p.hit(m,116,"frame",-15.,.13,.954,damp=.41,sharp=.38)
    p.pick(m,"twill",125,-18.,.15,.185,.171,.201,.8,.23)
    p.pick(m,"hack",132,-15.,.04,1.03,.238,.19,.976,.28,167,2984)
    p.pick(m,"shudder",155,-16.,.03,1.75,.183,.397,.912,.26,135,2237)
    p.creak(m,171,.31,-20.,.41,167,246,grain_rate=.033,send=.36)
    p.spill(m,176,.383,19,-16.,.03,831,2725,width=.14,send=.22)
    m.space(.66,.017,.41,2576)


SCENES={f.__name__:f for f in (sy_insomnia,sy_rash,sy_cysts,sy_fever,tx_insect,sy_skin_lesions,tx_air,ab_spore)}
