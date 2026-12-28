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


def overhead(m,frame,db,pan,hz,span):
    """Muffled air rush across the timbers. Hear wind on the roof first,
    an unsteady high partial and then the low thud through the wall.
    """
    t=secs(span)
    u=t/span
    bend=np.arctan(6.4*(u-.692))
    rate=hz*(1.-.097*bend)*p.grain(m,t,.009,.087)
    phase=TAU*np.cumsum(rate)/SR
    distance=np.interp(u,[.0,.29,.51,.72,.83,1.],[.0,.22,.47,1.,.54,0.])
    rush=m.noise(span,133,574)+.27*m.noise(span,754,1677)
    rush*=distance*p.grain(m,t,.093,.47)
    fleeting=m.noise(span,321,736)*.43+m.noise(span,1298,1747)*.21
    fleeting+=.28*np.sin(phase)+.101*np.sin(phase*1.72)
    fleeting*=p.grain(m,t,.036,.65)*distance**1.47
    height=np.clip(bend*.51+.5,.0,1.)
    first=((1.-height)*(.743*rush+fleeting))
    second=(height*(.736*rush+fleeting))
    at=frame-span*30.*.694
    m.add(at,edge(first,.1,.07),db,pan,.36)
    m.add(at,edge(second,.1,.07),db-.91,-pan*.71,.47)


def sy_insomnia(m):
    # There should be time to hear the watch again after each report.
    # The fingertip stills the case but the watch keeps counting.
    p.booth(m,-27.,.811,-.44,[(36,-29.),(73,-27.),(115,-28.)],width=1629,focus=[(1,-3),(31,-1),(46,-6),(78,-2),(109,-3),(129,-7),(162,-4),(180,-6)])
    p.air(m,-26.,.29,[(1,-1),(36,0),(49,-8),(72,-6),(111,-2),(133,0),(143,-7),(172,-2)],bass=61,top=194,wash=1253)
    def swing_at(frame):
        # Copied as elementary motion from period8_night.arc. Positive
        # displacement moves the escapement to the right of the hand.
        def impulse(at,decay):
            delta=max(0.,frame-at)
            return np.sin(delta*TAU/39.)*np.exp(-delta/decay)
        damp=np.interp(frame,[1,78,84,87,88],[1.,1.,.717,.08,0.])
        return ((.029*impulse(0,51)+.183*impulse(40,36))*damp+
                .116*impulse(128,54)+.033*impulse(111,19))

    for n in range(30):
        frame=1.82+6.*n
        held=88.<=frame<=111.
        swing=swing_at(frame)
        db=-21.+1.31*np.cos(n*.39)-(1.15 if held else 0.)+(3.61 if n==29 else 0.)
        key=.065+.44*swing
        p.hit(m,frame,"click",db,key,1.06 if n%2 else 1.21,damp=.36 if held else .46,sharp=.47,send=.068)
        p.hit(m,frame+.09,"hide",db-4.,key,.836,damp=.23,sharp=.29,send=.07)
    p.pick(m,"sleeping",9,-17.,-.39,1.214,.571,.686,.934,.32,124,1834)
    p.pick(m,"coat",23,-20.,.19,1.26,.147,.241,.837,.27,111,1790)
    overhead(m,32,-18.,.47,791.,.937)
    p.knockdown(m,40,-17.,-.41,1.308,send=.47)
    p.hit(m,41,"panel",-18.,-.26,.673,damp=.91,sharp=.19,send=.43)
    p.pick(m,"chain",46,-19.,.17,1.03,.153,.165,.773,.38,219,3042)
    p.cloth(m,46,.351,-18.,.04,"wool",send=.17)
    p.pick(m,"wearyworker",54,-19.,.09,.52,.069,.149,.941,.21,136,2252)
    p.pick(m,"sleeping",63,-18.,.46,4.736,.173,.406,.817,.41,128,1946)
    p.pick(m,"chair",64,-20.,.43,1.24,.341,.322,.713,.38,97,1567)
    p.pick(m,"sleeve",76,-17.,.22,.095,.085,.219,.906,.16,126,2960)
    p.hit(m,88,"hide",-16.,.09,1.165,damp=.53,sharp=.34,send=.13)
    p.hit(m,88.15,"brass",-21.,.09,.94,damp=.21,sharp=.36,send=.14)
    p.pick(m,"sleeping",102,-20.,-.43,6.34,.241,.414,.86,.43,113,1621)
    p.pick(m,"keychain",111,-20.,.09,2.59,.083,.112,.86,.17,218,3071)
    overhead(m,119,-17.,.61,936.,1.171)
    p.knockdown(m,128,-14.,-.24,1.56,send=.42)
    p.hit(m,128.13,"panel",-15.5,-.29,.819,sharp=.2,damp=1.13,send=.31)
    p.pick(m,"chain",142,-17.,.19,3.155,.123,.246,.743,.33,169,2035)
    p.hit(m,142.74,"frame",-17.,.17,1.131,damp=.31,sharp=.32)
    p.spill(m,134,.567,21,-20.,-.12,243,884,width=.29,material="chips")
    p.pick(m,"wetclay",136,-20.,.03,14.505,.197,.283,.708,.33,154,2346)
    p.spill(m,138,.487,89,-23.,.07,561,2601,width=.31,material="grit")
    p.pick(m,"twill",146,-17.,-.14,.185,.097,.263,.88,.23,182,2211)
    p.pick(m,"sleeping",161,-16.,-.42,7.885,.311,.501,.921,.29,113,1881)
    p.pick(m,"sleeping",164,-21.,.46,3.531,.458,.529,.863,.41,128,1846)
    m.space(.536,.017,.36,2177)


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
    # The Roster. The first scratch is cut short when he notices
    # the shadow. Dry hair, then a very different rasp on the cuff.
    p.booth(m,-24.,.878,.49,[(104,-27.)],width=2260,focus=[(1,-2),(25,-5),(66,-1),(89,-5),(112,-4),(148,-2)])
    p.air(m,-23.,-.46,[(1,0),(25,-6),(45,-7),(64,-3),(98,-6),(131,-1),(150,-4)],top=272,wash=1392)
    p.draught(m,1,1.47,-24.,-.34,356,252,drag=.831,send=.29)
    p.pick(m,"membrane",9,-21.,-.51,15.175,.318,.277,.741,.37,82,2610)
    p.pick(m,"sleeve",17,-16.,-.18,.095,.074,.211,1.013,.19)
    for f,span,db in [(21.41,.076,-20.),(24.27,.102,-16.),(30.34,.127,-17.)]:
        t=secs(span)
        pressure=np.sin(np.pi*t/span)**.74
        brush=p.grain(m,t,.0018,.97)*m.noise(span,971,6570)
        root=m.noise(span,226,871)*p.grain(m,t,.008,.72)
        m.add(f,edge((.51*brush+.82*root)*pressure,.015,.014),db,-.21,.147)
        p.spill(m,f+.4,span,33,db-4.,-.18,1187,3572,width=.08,peak=.24,send=.11)
    p.pick(m,"twill",37,-17.,-.14,.76,.15,.219,1.084,.17,247,3227)
    p.hit(m,46,"rail",-21.,-.41,.58,damp=.47,sharp=.47,send=.43)
    p.hit(m,47.35,"rail",-23.,-.43,.51,damp=.38,sharp=.37,send=.41)
    p.pick(m,"chain",46.62,-20.,-.39,1.03,.087,.17,.674,.39,118,1896)
    p.pick(m,"pant",60,-16.,.01,.755,.172,.159,.897,.17,132,2521)
    p.cloth(m,71,.34,-18.,-.14,"linen",fold=.34,send=.21)
    p.pick(m,"sleeve",75,-16.,-.09,1.79,.134,.257,.841,.28,166,3471)
    p.pick(m,"membrane",83,-21.,-.24,8.125,.112,.136,1.173,.32,316,2826)
    p.hit(m,88,"hide",-18.,-.06,.879,damp=.73,sharp=.27)
    scrape(m,94.71,-14.,-.03,.127,[0.,6.74],1.09)
    scrape(m,97.66,-19.,-.03,.073,[0.],1.29)
    p.pick(m,"sleeve",107,-17.,.02,1.035,.134,.231,1.116,.18)
    p.pick(m,"shudder",116,-16.,-.21,.325,.159,.234,.858,.16,154,2511)
    p.pick(m,"pant",119,-20.,-.23,2.275,.094,.101,.962,.19,143,2913)
    p.pick(m,"strap",132,-17.,-.29,1.185,.184,.121,.881,.29,121,2972)
    p.hit(m,135,"frame",-16.,-.32,.714,damp=.67,sharp=.34)
    p.pick(m,"buckles",135.39,-17.,-.31,.61,.09,.125,.707,.29,291,3750)
    p.pick(m,"chain",142,-16.,.32,.46,.071,.289,.971,.27,132,4456)
    p.hit(m,146.26,"brass",-21.,.35,.773,damp=.51,sharp=.33)
    m.space(.474,.017,.33,2410)


def graphite(m,f,db,pan):
    """A graphite point moves without lifting for the whole word 'well'."""
    # Distance in mm travelled by the tip on each frame of the card,
    # measured from STROKE in period8_postcard. The two l loops are
    # distinct long movements with a quick turn at the top.
    mm=np.array([3.59,5.78,2.84,5.18,2.75,3.68,2.76,7.91,1.89,2.67,
       3.13,3.74,4.38,1.84,4.47,3.18,3.19,6.23,10.58,2.75,2.64,7.7,
       5.77,2.74,10.62,6.97,2.05,5.36,9.71,3.19,6.96])
    d=len(mm)/30.
    t=secs(d)
    speed=np.interp(t*30.,np.arange(len(mm))+.5,mm)/10.62
    corners=np.arange(1.,32.)
    pressure=np.ones(31)
    pressure[[3,6,8,13,19,23,26,30]]=[.22,.51,.36,.24,.52,.62,.45,.09]
    force=np.interp(t*30.,corners,pressure)*p.grain(m,t,.009,.42)
    # Soft wood resonating under the graphite, paper tooth and dust.
    grain=p.grain(m,t,.0018,.853)
    angle=TAU*np.cumsum((98.+speed*453.)*p.grain(m,t,.004,.59))/SR
    leaf=m.noise(d,771,4468)*(.29+.71*np.cos(angle)**6)
    wood=m.noise(d,238,1097)
    line=force*grain*(speed*leaf+.37*speed**.58*wood)
    m.add(f,edge(line,.018,.027),db,pan,.16)
    p.hit(m,f+.12,"click",db-6.,pan,.783,damp=.27,sharp=.29,send=.13)
    p.hit(m,f+20.9,"click",db-6.,pan+.07,.741,damp=.21,sharp=.31,send=.12)


def sy_cysts(m):
    # The Postcard. Start close enough to hear the graphite on the
    # grain, then let the pencil finish travelling while the hand recoils.
    p.booth(m,-26.,.768,-.39,[(43,-26.),(98,-28.)],width=1822,focus=[(1,-7),(27,-6),(38,-3),(67,-6),(108,-4),(136,-1),(150,-1)])
    wick(m,-20.,.23,[(1,-6),(42,-5),(57,-2),(66,-7),(78,-4),(104,-6),(121,-4),(129,0),(138,-2),(150,-6)],
         [(8,-3),(38,-4),(55,-1),(71,2),(79,-2),(124,3),(129,2),(130,1),(139,-3)])
    p.air(m,-25.,-.53,[(1,-4),(17,-4),(44,-6),(62,-3),(96,-6),(118,-7),(131,0),(150,-3)],top=221,wash=1037)
    graphite(m,1,-12.5,-.11)
    p.pick(m,"writing",26,-21.,-.12,3.065,.221,.31,.914,.21,329,4108)
    p.pick(m,"twill",33,-16.,.09,.185,.113,.261,.825,.13,247,2760)
    p.hit(m,33.15,"hide",-17.,.04,.914,damp=.47,sharp=.32)
    p.pick(m,"keychain",33,-20.,.07,3.025,.074,.11,.76,.19,215,3016)
    p.hit(m,39,"click",-19.,.04,1.07,damp=.36,sharp=.24)
    p.hit(m,41,"frame",-14.,-.03,1.282,damp=.49,sharp=.53)
    p.hit(m,41.34,"click",-15.,.04,.87,damp=.76,sharp=.51)
    # The brass ferrule bounces clear from 42 to 45. The shaft then
    # turns through just over one full revolution on the boards.
    for i,at in enumerate([45.,46.11,47.37,48.56,49.71,50.86,52.09,54.06]):
        loc=.03+i*.027
        p.hit(m,at,"frame",-16.-.91*i,loc,1.274,damp=.39,sharp=.3,send=.17)
        p.hit(m,at+.13,"click",-19.-.81*i,loc,.711,damp=.71,sharp=.51,send=.21)
    p.pick(m,"pen",48,-18.,.17,1.37,.181,.227,.693,.18,333,2844)
    p.hit(m,57,"click",-13.5,.26,.834,damp=.73,sharp=.43,send=.14)
    p.pick(m,"wearyworker",55,-15.,.03,.205,.161,.295,.937,.21,137,3245)
    p.pick(m,"sleeve",64,-17.,-.11,2.115,.241,.173,.956,.17)
    p.hit(m,66,"click",-15.,-.14,.729,damp=.81,sharp=.74)
    p.hit(m,66.23,"frame",-17.,-.14,1.081,damp=.41,sharp=.29)
    p.draught(m,76,.32,-19.,-.16,2071,871,send=.08)
    p.pick(m,"coat",79,-15.,-.07,1.26,.264,.266,1.13,.2,253,2832)
    p.pick(m,"chair",84,-18.,-.31,.92,.123,.191,.947,.47,78,2070)
    p.pick(m,"expire",95,-15.,-.04,.975,.356,.336,.814,.15,135,2951)
    p.pick(m,"envelope",100,-15.,-.12,1.455,.126,.362,.849,.23,174,4379)
    p.cloth(m,107,.462,-17.,-.14,"linen",send=.17,fold=.53)
    p.paper(m,115,-15.,-.23,1.017,fold=1,send=.2)
    p.hit(m,118,"hide",-17.,-.21,1.16,damp=.43,sharp=.28)
    p.draught(m,125,.611,-22.,-.14,651,313,send=.28)
    m.space(.42,.016,.36,2980)


def tea_mug(m,pan,across):
    # The tin cup resonates above the irregularities in the floor.
    # The final meeting is with the wood of the crate.
    p.hit(m,26,"heel",-16.,pan,.783,damp=.51,sharp=.33,send=.28)
    p.hit(m,26.18,"tin",-21.,pan,.731,damp=.43,sharp=.58,send=.31)
    p.pick(m,"tins",26.2,-14.,pan,1.455,.089,.137,.874,.36,179,4230)
    p.pick(m,"hollow",38.3,-17.,pan+.57*across,1.975,.212,.41,.664,.27,216,3842)
    for f,position,duration in [(27.,0.,.28),(33.,.34,.33),(41.,.71,.29)]:
        phase=secs(duration)/duration
        roll=m.noise(duration,117,413)+.39*m.noise(duration,631,1118)
        roll*=p.grain(m,phase,.035,.71)*np.sin(phase*np.pi)**.56
        m.add(f,edge(roll,.032,.043),-19.-position*2.,pan+across*position,.31)
    for f,rot,db in [(29.2,.17,-16.),(32.61,.34,-13.5),(35.8,.51,-22.),
                      (38.58,.63,-12.),(44.6,.79,-18.),(48.3,.94,-21.)]:
        az=pan+rot*across
        p.hit(m,f,"frame",db-4.,az,1.13,damp=.29,sharp=.41,send=.27)
        p.hit(m,f+.19,"tin",db-6.,az,.738,damp=.27,sharp=.41,send=.28)
    az=pan+across
    p.hit(m,51,"panel",-14.,az,1.213,damp=.62,sharp=.59)
    p.hit(m,51.13,"tin",-22.,az,.732,damp=.61,sharp=.57,send=.28)
    p.pick(m,"tins",51.14,-17.,az,1.08,.116,.192,.742,.31,137,4062)
    p.hit(m,55.62,"click",-18.,az-.025,.878,damp=.34,sharp=.37)
    p.hit(m,61,"tin",-19.,az-.05,.742,damp=.224,sharp=.71,send=.21)


def sy_fever(m):
    # Cold Stove. The tiny sound from the far end of the room
    # hangs in the air before the second shudder travels down the cot.
    p.booth(m,-26.,.907,.47,[(55,-27.),(104,-29.)],width=2330,focus=[(1,-2),(41,-2),(61,-5),(75,-2),(89,-4),(127,-1),(148,-5)])
    p.air(m,-23.,.53,[(1,-5),(14,-1),(38,-6),(77,-2),(114,-6),(143,-2)],top=217,wash=815)
    p.pick(m,"shiver",3,-15.,.11,.86,.13,.32,1.067,.16,145,2741)
    p.cloth(m,4,.38,-17.,.19,"wool",fold=.32)
    p.draught(m,8,.651,-19.,-.36,218,466,drag=.73,send=.39)
    p.pick(m,"coat",18,-18.,.11,1.26,.112,.277,.984,.21,145,2460)
    tea_mug(m,-.145,-.16)
    p.pick(m,"shudder",74,-16.,.04,.69,.176,.291,1.071,.19,134,2973)
    p.hit(m,80,"sole",-14.,.2,.781,damp=1.22,sharp=.29)
    p.hit(m,80.48,"plank",-15.,.21,.937,damp=.68,sharp=.31)
    p.pick(m,"shiver",82,-16.,.05,1.55,.217,.253,1.134,.22,146,2831)
    p.hit(m,92,"panel",-17.,-.33,.634,damp=.49,sharp=.42)
    p.pick(m,"spigot",92.33,-17.,-.37,.915,.124,.209,.621,.38,171,2771)
    for f in [92.15,94.27,95.83,98.2]:
        p.hit(m,f,"rail",-21.-(f-92)*.56,-.36,.672,damp=.59,sharp=.37,send=.39)
    p.pick(m,"coat",114,-15.,-.09,2.54,.196,.297,.913,.13,131,2917)
    p.hit(m,117.7,"hide",-19.,-.09,.91,damp=.41,sharp=.24,send=.19)
    p.cloth(m,112,.64,-17.,-.11,"wool",fold=.48)
    p.pick(m,"shudder",133,-16.,.02,.325,.213,.38,1.092,.21,178,2816)
    p.pick(m,"twill",135,-18.,.06,.185,.114,.193,.817,.17)
    p.pick(m,"intake",147,-15.,.07,.321,.271,.135,1.021,.17,172,3042)
    m.space(.43,.012,.29,2714)


def tx_insect(m):
    # Seam. Keep the booth beyond the partition. On the two insert
    # cuts, individual threads rasp against one another at the lens.
    p.booth(m,-27.,.783,.24,[(60,-28.),(75,-32.),(135,-32.)],width=1576,
            focus=[(1,-1),(28,-4),(57,-1),(61,-9),(90,-3),(131,-3),(135,-19),(165,-21)])
    p.air(m,-22.,-.41,[(1,-4),(32,-6),(51,-2),(63,-9),(81,-10),
          (114,-3),(131,-5),(136,-17),(154,-14),(165,-19)],top=204,wash=971)
    p.draught(m,5,1.87,-24.,-.38,312,224,drag=.65,send=.35)
    p.draught(m,129,1.33,-35.,-.41,221,397,drag=.83,send=.41)
    p.pick(m,"coat",9,-17.,.08,.34,.19,.39,.771,.14,145,2548)
    p.creak(m,9.6,.248,-23.,.06,137,164,grain_rate=.016,send=.19)
    p.pick(m,"sleeve",21,-18.,.17,1.79,.234,.197,1.13,.11)
    p.cloth(m,28,.264,-20.,.04,"hemp",fold=.44,send=.08)
    for i,f in enumerate((37.,44.)):
        p.pick(m,"membrane",f-.8,-17.,.04,8.125,.137,.123,.947+.15*i,.11,431,4857)
        p.hit(m,f,"click",-15.-i,.04,.913,damp=.62,sharp=.67,send=.11)
        p.hit(m,f+.19,"hide",-17.,.05,1.11,sharp=.29,damp=.44,send=.08)
    p.pick(m,"sleeve",49,-18.,-.08,1.035,.154,.186,.789,.12,316,3713)
    p.pick(m,"shudder",55,-16.,.01,1.05,.157,.213,.921,.21,156,2973)
    scrape(m,60,-21.,.06,.167,[0],.791,.09)
    for i,f in enumerate((66.87,68.29,69.08)):
        p.hit(m,f,"click",-20.-i,.06,1.37-.084*i,damp=.21,sharp=.39,send=.07)
    p.pick(m,"exhale",72,-14.5,.01,.575,.093,.163,1.049,.16,211,3173)
    p.hit(m,72.19,"hide",-18.,.03,1.218,damp=.49,sharp=.19,send=.09)
    p.pick(m,"twill",86,-15.,.04,.185,.136,.171,1.071,.09,173,4727)
    p.cloth(m,88,.374,-17.,-.09,"wool",fold=.49)
    p.pick(m,"sleeve",95,-18.,-.16,2.115,.157,.211,.894,.17,141,2543)
    for i,f in enumerate((101.,108.)):
        pan=-.06-.08*i
        p.pick(m,"stopper",f,-15.-1.5*i,pan,.225,.076,.111,1.24-.27*i,.18,126,3491)
        p.hit(m,f+.1,"frame",-16.-i,pan,.91,damp=.41,sharp=.38,send=.21)
        p.hit(m,f+.23,"click",-17.-i,pan,.837,damp=.67,sharp=.38,send=.13)
    p.pick(m,"strap",119,-17.,-.16,1.185,.162,.229,.931,.16,137,2711)
    scrape(m,120,-17.,-.19,.224,[0],.84,.14)
    p.pick(m,"membrane",130,-21.,-.16,15.175,.087,.233,.812,.21,74,2047)
    p.hit(m,137,"click",-30.,-.07,1.47,damp=.23,sharp=.34,send=.08)
    p.spill(m,142,.226,16,-31.,.03,676,2672,width=.14,peak=.18,send=.14)
    m.space(.412,.014,.26,2470)


def silver(m,f,db,pan):
    """Damp fingers stick, release and rasp over the cold mirror."""
    p.hit(m,f,"click",db-2,pan,.793,damp=.31,sharp=.47,send=.148)
    for n,(start,length,pitch,level) in enumerate([
            (.65,.086,831.,-2.),(3.3,.177,527.,.5),(6.65,.13,684.,-4.),
            (9.21,.124,683.,-3.),(12.79,.071,1069.,-4.)]):
        t=secs(length)
        press=np.sin(np.pi*t/length)**.62
        force=p.grain(m,t,.009,.73)*p.grain(m,t,.002,.41)
        clock=TAU*np.cumsum(pitch*(.73+.27*press)*p.grain(m,t,.007,.19))/SR
        grain=m.noise(length,324,1874)+.51*m.noise(length,973,3346)
        rub=(.23*np.sin(clock)+.11*np.sin(clock*1.96))*press
        y=(grain+rub)*force*press
        m.add(f+start,edge(y,.003,.004),db+level,pan+start*.008,.22)


def sy_skin_lesions(m):
    # The Shaving Glass. A little air behind a canvas curtain. The
    # broken ring on the rod is the last thing we hear before it closes.
    from sound_archive8_ward import vessel
    p.booth(m,-25.,.872,.28,[(49,-28.),(91,-26.)],width=2270,focus=[(1,-1),(19,-2),(35,-7),(51,-4),(79,-7),
           (96,-4),(115,-9),(143,-5),(165,-1)])
    p.air(m,-20.,.33,[(1,-10),(21,-14),(44,-9),(73,-8),(89,-12),(108,-10),
          (121,0),(133,-3),(147,-5),(156,-7),(163,-15)],top=283,wash=1468)
    p.droplet(m,1.79,-14.,.19,.79,deep=.14)
    vessel(m,1.90,-18.,.21,342.,.61,.62)
    p.pick(m,"oldporter",8,-17.,-.09,4.057,.286,.397,1.19,.25,168,2730)
    p.cloth(m,15,.391,-18.,.12,"linen",fold=.35)
    silver(m,22,-17.,.16)
    p.pick(m,"membrane",37,-18.,.25,8.125,.134,.087,.742,.18,225,2588)
    p.pick(m,"sleeve",47,-15.,.21,2.115,.144,.275,.751,.16,198,3215)
    p.pick(m,"tea",57,-18.,-.09,.63,.132,.166,.887,.14,127,2670)
    p.hit(m,60,"hide",-18.,-.04,.877,damp=.73,sharp=.31,send=.21)
    p.hit(m,60.23,"frame",-22.,-.09,.776,damp=.58,sharp=.26)
    p.pick(m,"enamel",59.79,-17.,-.14,.09,.067,.259,.668,.21,155,2914)
    vessel(m,60.15,-18.,-.14,342.,.61,.39)
    p.spill(m,59.8,.261,38,-16.,-.11,421,1972,material="water",width=.15)
    p.pick(m,"splash",66,-15.,-.08,2.36,.138,.41,1.09,.41,134,3657)
    p.spill(m,66,.348,61,-17.,-.07,354,1931,material="water",send=.24,width=.17)
    p.droplet(m,73,-17.,-.19,.88,deep=.37)
    p.droplet(m,80,-14.,-.15,.95,deep=.18)
    vessel(m,80.13,-18.,-.16,342.,.45,.59)
    p.pick(m,"shudder",94,-15.,-.08,1.775,.141,.171,1.05,.19,143,3084)
    p.pick(m,"lock",108,-15.,.26,.275,.114,.216,.847,.46,134,2739)
    p.hit(m,109.91,"panel",-16.,.29,.709,damp=.63,sharp=.31,send=.47)
    p.draught(m,111,.708,-21.,.25,913,216,drag=.41,send=.49)
    p.pick(m,"membrane",118,-17.,.19,15.475,.273,.38,.798,.33,121,3117)
    p.cloth(m,111,.431,-18.,.32,"linen",send=.42,fold=.29)
    p.cloth(m,125,.521,-18.,.17,"canvas",send=.29)
    p.pick(m,"signalman",139,-19.,.09,4.175,.174,.235,.823,.27,143,1483)
    p.pick(m,"sleeve",147,-16.,.12,1.79,.183,.154,.784,.18,173,3921)
    # Rings tracking up a rod. Metal gathers at the left jamb.
    p.hit(m,151,"brass",-20.,.36,.881,damp=.51,sharp=.34)
    for i,at in enumerate([151,153.13,156.17,157.72,159.07,160.33,162.09]):
        pan=.36-.079*i
        p.hit(m,at,"rail",-18.-(i%4),pan,1.128+.017*i,damp=.29,sharp=.71)
        p.hit(m,at+.27,"click",-19.-(i%3),pan,.827-.021*i,damp=.77,sharp=.35)
    p.pick(m,"chain",157,-17.,.04,1.03,.187,.209,1.113,.34,371,4230)
    p.cloth(m,151,.378,-15.,.03,"linen",fold=.67)
    p.hit(m,164.15,"frame",-17.,-.28,.96,damp=.63,sharp=.21)
    m.space(.493,.014,.34,2648)


def tx_air(m):
    # The order of the four responses follows the turn of the lamp.
    # Keep it audible through each new angle, then take it away.
    p.booth(m,-26.,.951,-.26,[(39,-26.),(73,-25.),(106,-26.),(137,-25.)],
            focus=[(1,-2),(20,-6),(36,-3),(70,0),(114,-2),(142,-5),(150,-7)])
    p.air(m,-20.,.41,[(1,-10),(16,-10),(29,-2),(50,-6),(64,-3),(77,-8),
           (90,-9),(112,-3),(128,-6),(140,0),(146,-5),(150,-9)],top=281,wash=1964)
    p.draught(m,1,1.55,-22.,.39,315,587,drag=.861,send=.41)
    p.draught(m,100,1.31,-24.,-.47,496,219,drag=.714,send=.31)
    wick(m,-22.,-.11,[(1,-3),(21,0),(38,-4),(55,-12),(74,-8),(96,-4),(106,-12),
          (129,-16),(138,0),(142,-2),(144,-54),(150,-68)],[(11,1),(27,-3),(94,0),(142,3)])
    p.pick(m,"keychain",9,-16.,-.12,4.45,.13,.179,.829,.41,241,3864)
    p.hit(m,9.27,"rail",-22.,-.13,.874,damp=.38,sharp=.23,send=.37)
    # A man beside the lamp. His second effort now comes from the far wall.
    p.capsule(m,"catch",16,-14.,.34,.265,.11,.34,.909,.27,157,3421,channel=1)
    p.pick(m,"sleeve",21,-20.,.41,.095,.087,.241,1.018,.42,251,2876)
    p.creak(m,31,.257,-18.,.01,242,169,grain_rate=.021,send=.34)
    p.capsule(m,"catch",41,-22.,.55,2.145,.144,.366,.877,.69,163,1662,channel=1)
    # Cloth right against the mouth for the second one.
    p.pick(m,"sleeve",46,-15.,-.07,1.035,.158,.259,.946,.13,216,3617)
    p.pick(m,"hack",49,-13.,-.06,1.03,.209,.256,1.096,.21,174,2814)
    p.pick(m,"hack",62,-16.,-.08,1.895,.143,.312,1.116,.23,147,1817)
    p.cloth(m,65,.318,-17.,-.11,"wool",fold=.26,send=.23)
    # Higher up by the stair, with wood reflecting the reply.
    p.pick(m,"passingsteps",76,-18.,-.19,2.27,.138,.217,.693,.43,112,2613)
    p.hit(m,76.67,"plank",-18.,-.17,.762,sharp=.29,damp=.61)
    p.pick(m,"dry",82,-14.,-.06,.275,.179,.377,.863,.41,128,2473)
    p.pick(m,"twill",86,-18.,-.17,.76,.142,.264,.971,.21)
    p.pick(m,"chain",96,-16.,.16,3.155,.146,.211,.779,.32,147,3118)
    p.hit(m,96.13,"glaze",-21.,.18,.77,damp=.41,sharp=.35)
    p.pick(m,"catchdry",106,-21.,-.44,.475,.251,.327,.934,.64,207,1977)
    # Weak waking movement, away from the light.
    p.pick(m,"chair",112,-16.,.16,1.24,.261,.246,.713,.34,93,1938)
    p.pick(m,"croak",116,-14.,-.09,.495,.177,.234,.944,.29,148,2733)
    p.pick(m,"sleeping",120,-19.,.14,4.736,.136,.274,1.04,.26,148,2648)
    p.pick(m,"shudder",133,-14.,.03,.289,.143,.172,1.074,.23,172,2841)
    p.draught(m,137,.381,-17.,.03,441,1513,drag=.611,send=.17)
    p.hit(m,143,"click",-13.,.02,1.063,damp=.54,sharp=.38,send=.21)
    p.cloth(m,142,.14,-17.,.01,"linen",fold=.44,send=.14)
    m.space(.79,.021,.39,2516)


def ab_spore(m):
    from sound_archive8_front import cord
    from sound_archive8_ward import vessel
    # No. 6. Rain beats on boards and some of it gets through. The
    # heaviest isolated drop has to compete with nothing at the end.
    p.booth(m,-25.,.721,-.31,[(48,-28.),(91,-26.),(153,-31.)],width=2094,focus=[(1,-2),(48,-6),(86,-4),(147,-3),(165,-7),(190,-1)])
    p.air(m,-23.,-.48,[(1,0),(21,-3),(47,-5),(61,-8),(94,-3),(111,-6),(163,-8),(190,-3)],top=314,wash=970)
    p.spray(m,-23.,.34,[(1,-1),(20,-3),(30,-7),(52,-3),(88,-1),(123,-6),(159,-7),(177,-2),(190,-2)],86,.819)
    for at,x,k in [(3,.42,.71),(11,.13,1.16),(29,.42,.76),(57,-.1,.84),
                   (63,.41,.725),(89,-.27,.94),(133,.41,.73),(173,-.23,1.22)]:
        p.droplet(m,at,-20.,x,k,deep=.47,send=.43)
    p.pick(m,"coat",12,-16.,.08,1.26,.191,.273,.802,.21,143,2710)
    p.grit(m,21,.274,-16.,.09,1.13,send=.23)
    p.creak(m,27,.143,-17.,.33,149,383,grain_rate=.017,send=.37)
    p.pick(m,"membrane",30,-14.,.27,10.175,.093,.237,.773,.34,181,3917)
    p.hit(m,30.34,"panel",-16.,.32,.931,sharp=.39,damp=.78)
    # A handful of chips and then a dusty fall on the canvas.
    p.spill(m,38,.447,58,-16.,.16,459,1916,material="chips",width=.14,send=.27)
    p.pick(m,"wetclay",44,-17.,.19,14.505,.111,.314,.944,.18,315,3390)
    p.spill(m,42,.73,155,-18.,.08,1113,3578,width=.24,send=.14)
    p.hit(m,49,"hide",-19.,.14,.931,damp=.61,sharp=.27)
    p.pick(m,"oldporter",56,-17.,.01,5.787,.151,.201,1.041,.19,156,3012)
    p.hit(m,62,"hide",-15.,.06,.737,damp=.81,sharp=.32)
    cord(m,62,-16.,.12,.342,.811,.81,.24)
    p.string(m,63,.466,-22.,.19,107,36,send=.31)
    p.pick(m,"oldporter",70,-13.,-.13,11.01,.164,.313,1.073,.26,129,3281)
    p.pick(m,"sleeve",76,-16.,-.07,1.035,.187,.227,.769,.21)
    p.pick(m,"wetclay",84,-15.,-.05,7.765,.142,.237,1.164,.29,84,2533)
    p.cloth(m,84,.316,-16.,-.04,"sand",fold=.46)
    p.hit(m,98,"frame",-14.,-.36,.746,damp=.51,sharp=.29)
    p.hit(m,98.14,"hide",-14.,-.36,.885,damp=.74,sharp=.17)
    p.pick(m,"chair",101,-18.,-.39,1.16,.212,.297,.741,.47,114,2184)
    p.pick(m,"oldporter",112,-16.,.24,14.98,.249,.347,1.141,.26,158,2417)
    p.pick(m,"twill",125,-18.,.15,.185,.171,.201,.8,.23)
    p.pick(m,"pant",128,-17.,.23,2.275,.163,.217,.947,.26,148,2870)
    p.pick(m,"croak",154,-16.,-.27,1.195,.148,.162,.957,.28,167,2663)
    p.pick(m,"oldporter",156,-21.,-.27,11.54,.137,.146,.926,.25,149,2271)
    p.droplet(m,165,-14.,-.04,.814,deep=.59,send=.36)
    vessel(m,165.21,-18.,-.02,392.,.52,.62,send=.29)
    p.hit(m,185,"frame",-17.,.22,.883,damp=.47,sharp=.21)
    p.cloth(m,182,.216,-19.,.21,"hemp",fold=.34)
    m.space(.66,.017,.41,2576)


SCENES={f.__name__:f for f in (sy_insomnia,sy_rash,sy_cysts,sy_fever,tx_insect,sy_skin_lesions,tx_air,ab_spore)}
