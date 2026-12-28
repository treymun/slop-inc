"""Emergency billets at the rear. Different cots, witnesses and quiet spaces."""
import numpy as np
from field8 import SR, TAU, secs, edge
import sound_archive8_practical as p


def oilskin(m,f,span,db,pan,turns,*,send=.23):
    """Rubberised curtain. At each fold, stiff little sections release."""
    t=secs(span)
    strength=np.zeros_like(t)
    for phase in turns:
        strength+=np.exp(-((t/span-phase)/m.rng.uniform(.084,.174))**2)
        p.arc(m,f+phase*span*30.,m.rng.uniform(.042,.139),db-5.,pan,283,3163,
              m.rng.uniform(145.,585.),send=send)
    shell=m.noise(span,91,716)+.76*m.noise(span,227,3341)
    shell*=p.grain(m,t,.031,.55)*p.grain(m,t,.004,.39)*strength
    m.add(f,edge(shell,.012,.049),db,pan,send)


def sy_immune_supp(m):
    # Outside the bay for the opening of the shot, almost at the man's
    # sleeve once the blanket parts. The webbing on the satchel slips.
    p.booth(m,-26.,.924,-.42,width=1960,focus=[(1,0),(36,-2),(87,-5),(134,-4),(176,-1)])
    p.hall(m,1,5.97,-22.,.46,.78,tone=.931,send=.63,bounds=(160,1446),
           focus=[(1,0),(41,-1),(67,-5),(103,-11),(141,-5),(179,-2)],rise=.031)
    p.air(m,-24.,-.36,[(1,-2),(37,0),(53,-3),(119,-6),(171,-4)],top=272,wash=914)
    p.pick(m,"sleeping",13,-18.,.08,14.7,.46,.56,.897,.44,155,2123)
    p.cloth(m,21,.978,-15.,-.26,"wool",fold=.61,send=.12)
    p.pick(m,"membrane",30,-17.,.12,15.475,.269,.281,.736,.26,83,2161)
    p.hit(m,36,"frame",-17.,-.21,.677,sharp=.21,damp=.76)
    for f,db in ((38,-19.),(39.82,-18.),(42.8,-21.)):
        p.hit(m,f,"rail",db,-.36,.877,damp=.13,sharp=.47,send=.23)
    p.pick(m,"sleeve",62,-17.,-.08,2.115,.227,.163,.876,.11)
    p.pick(m,"leather",72,-16.,.12,.545,.146,.223,.751,.15,137,2176)
    p.hit(m,77,"hide",-15.,.08,1.16,sharp=.22,damp=.93)
    p.pick(m,"buckles",80,-17.,.11,.61,.142,.269,1.196,.26,154,3604)
    p.pick(m,"strap",87,-17.,.13,1.185,.17,.246,.986,.21)
    p.pick(m,"wearyworker",100,-15.,.03,4.52,.416,.369,.914,.17,176,2474)
    p.cloth(m,104,.29,-19.,.11,"twill",fold=.53)
    p.pick(m,"twill",121,-17.,-.16,.76,.28,.218,1.164,.23,163,2139)
    p.pick(m,"satchel",132,-16.,.11,.255,.169,.244,.864,.23,103,2295)
    p.hit(m,133,"panel",-17.,.09,.763,damp=.64,sharp=.19)
    p.pick(m,"wardbreaths",148,-21.,.54,4.775,.263,.49,.914,.63,202,1661)
    p.pick(m,"quiet",156,-18.,.02,1.28,.227,.514,.844,.2,148,2743)
    p.cloth(m,163,.594,-16.,-.17,"wool",fold=.17,send=.16)
    p.pick(m,"twill",172,-19.,-.04,.185,.119,.261,.736,.26)
    m.space(.717,.024,.49,2284)


def sy_necrosis(m):
    """The Waiting Boots. The lamp goes down, and back up again,
    travelling close by the two drops left hanging on the loose laces.
    """
    from sound_archive8_dugout import wick
    cuts=m.sl.get("scan8",{}).get("cuts",[28,81,111])
    p.booth(m,-27.,.789,.45,[(f,-27.) for f in cuts],width=1978,
            focus=[(1,-1),(48,-3),(76,-1),(117,-3),(153,-4),(167,-1)])
    wick(m,-24.,.26,[(1,-11),(57,-13),(93,-9),(121,-1),(145,0),(167,-5)],
         [(68,-11),(106,-3),(122,0),(143,-1),(165,-1)])
    p.air(m,-23.,-.39,[(1,-1),(17,0),(46,-6),(85,-3),(113,-5),(136,-7),(167,-4)],
          top=247,wash=1173)
    p.draught(m,1,.936,-23.,-.34,387,631,drag=.72,send=.36)
    p.draught(m,76,1.35,-26.,-.39,618,392,drag=.59,send=.46)
    for f,db,x,k in [(13,-16.,-.13,.959),(24,-18.,.09,1.141)]:
        p.droplet(m,f,db,x,k,deep=.11,send=.21)
        p.hit(m,f+.14,"plank",db-5.,x,1.23*k,damp=.22,sharp=.14,send=.18)
        p.spill(m,f+.24,.095,15,db-7.,x,932,1890,material="water",width=.07,send=.19)
    p.pick(m,"membrane",33,-17.,.12,8.125,.183,.348,.878,.23,173,3468)
    p.cloth(m,34,.427,-19.,.116,"linen",fold=.19,send=.21)
    p.pick(m,"breathing",46,-15.,-.34,.175,.169,.373,.687,.21,138,3369)
    p.pick(m,"sleeve",68,-16.,.286,.095,.07,.316,.87,.22,185,2963)
    p.cloth(m,75,.381,-17.,.244,"wool",fold=.34,send=.19)
    p.hit(m,86,"hide",-15.,.121,.846,damp=.86,sharp=.29)
    p.hit(m,86.29,"frame",-16.,.123,.784,damp=.79,sharp=.32)
    p.hit(m,87.12,"rail",-22.,.118,.698,damp=.28,sharp=.25)
    p.pick(m,"chair",94,-18.,.16,1.24,.229,.196,.69,.29,172,1841)
    p.pick(m,"passingsteps",101,-17.,.31,2.27,.202,.333,.868,.37,107,1772)
    p.pick(m,"hinge",113,-19.,.28,.705,.168,.331,1.228,.26,281,3297)
    p.creak(m,111,.34,-22.,.285,295,241,grain_rate=.013,send=.23)
    p.pick(m,"keychain",124,-17.,.308,3.025,.134,.16,.952,.29,251,3916)
    for f,db in [(124.14,-19.),(125.26,-17.),(127.48,-20.)]:
        p.hit(m,f,"tin",db,.317,.81,damp=.27,sharp=.54)
    p.pick(m,"wearyworker",143,-16.,.09,7.996,.291,.337,.854,.27,221,2713)
    p.pick(m,"twill",157,-18.,.14,.76,.15,.282,.782,.21,211,2767)
    p.hit(m,159.12,"tin",-21.,.18,.816,damp=.18,sharp=.51)
    p.creak(m,158,.317,-22.,.19,252,359,grain_rate=.009,send=.31)
    m.space(.724,.026,.39,2476)


def sy_abscesses(m):
    # Returned mail. Heavy packet tied with string, one thin loose
    # envelope. The first drops of summer rain are quite separate.
    cuts=m.sl.get("scan8",{}).get("cuts",[33,47,62,121])
    p.booth(m,-26.,.848,-.37,[(f,-26.) for f in cuts],
            width=2361,focus=[(1,-1),(18,-3),(41,-5),(72,-2),(99,-4),(130,-7)])
    p.air(m,-26.,.42,[(1,-3),(27,-2),(64,-6),(82,-2),(127,0),(143,-2)],top=261,wash=1284)
    p.hall(m,1,4.63,-29.,-.42,12.16,tone=.863,send=.57,bounds=(143,1637),
           focus=[(1,0),(28,-1),(39,-6),(52,-5),(90,-4),(114,-12)],rise=.064)
    p.pick(m,"drawer",9,-15.,-.26,4.065,.214,.39,.961,.38,123,2811)
    p.creak(m,10,.194,-21.,-.26,276,337,grain_rate=.019,send=.31)
    p.pick(m,"sleeve",18,-18.,-.04,1.79,.132,.237,.901,.19)
    p.pick(m,"strap",18,-20.,-.07,.63,.079,.192,.916,.26,134,2942)
    p.hit(m,22,"frame",-15.,-.18,1.07,damp=.64,sharp=.37)
    p.hit(m,22.58,"click",-19.,-.16,.818,damp=.45,sharp=.47)
    p.cloth(m,25,.421,-18.,.18,"wool",fold=.51)
    p.pick(m,"strap",34,-16.,.21,1.185,.199,.237,1.041,.2)
    p.hit(m,36,"hide",-17.,.19,.936,damp=.81,sharp=.29)
    p.pick(m,"signalman",38,-14.,.04,.375,.214,.354,.883,.21,161,3084)
    p.pick(m,"buckles",39,-19.,.21,.61,.137,.223,.843,.28)
    p.pick(m,"envelope",47,-17.,.31,1.455,.141,.183,.776,.24,191,4110)
    p.hit(m,52,"plank",-14.,.27,.866,damp=.931,sharp=.43,send=.34)
    p.pick(m,"satchel",52,-14.,.27,.255,.09,.268,1.217,.3)
    p.pick(m,"writing",54,-17.,.36,2.775,.174,.132,.913,.17,177,3761)
    p.paper(m,59,-17.,.34,1.117,fold=1,send=.26)
    p.cloth(m,61,.297,-21.,.35,"linen",fold=.17)
    p.pick(m,"twill",68,-16.,-.12,.76,.231,.272,1.014,.21)
    p.hit(m,69,"hide",-15.,-.14,.914,damp=.58,sharp=.18)
    p.pick(m,"wearyworker",80,-14.,-.05,6.045,.156,.316,.974,.19,155,2489)
    p.cloth(m,85,.362,-18.,-.12,"leather",fold=.16)
    p.pick(m,"passingsteps",94,-17.,-.11,3.35,.131,.246,.77,.39,91,2364)
    p.pick(m,"chair",100,-21.,-.24,.83,.178,.243,.816,.39,96,1728)
    p.pick(m,"breathing",105,-21.,-.08,.175,.152,.303,.891,.24,169,2134)
    p.spray(m,-21.,.26,[(1,-71),(111,-71),(115,-21),(122,-6),(135,-2),(146,0)],
            287,.833,send=.29)
    for f,x,k in [(115,-.34,.863),(119.4,.47,1.248),(121.28,.13,.714),(125.91,.26,1.064)]:
        p.hit(m,f,"stone",-21.,x,k,damp=.369,sharp=.49,send=.41)
        p.spill(m,f+.34,.083,14,-23.,x,781,2151,material="water",width=.11,send=.39)
    p.pick(m,"writing",134,-17.,.19,3.065,.186,.341,.79,.29,238,3564)
    p.arc(m,130,.44,-17.,.12,522,2793,181,send=.18,shade=.58)
    p.pick(m,"envelope",141,-16.,.041,.762,.167,.173,1.013,.18,251,3337)
    p.hit(m,142,"hide",-20.,.04,1.182,damp=.44,sharp=.18)
    m.space(.587,.021,.39,2549)


def vessel(m,frame,db,pan,cavity,fill,damp,*,send=.29):
    """The rim of a thin bottle or basin. Liquid shortens the decay
    and a finger on the glass muffles both the rim and the air inside.
    """
    duration=.76*damp*(1.-.429*fill)
    t=secs(duration)
    air=cavity/(1.-.523*fill)**.5
    ring=cavity*(1.-.166*fill**1.3)
    y=np.zeros_like(t)
    for hz,q,k in [(air,.417,.338),(ring*1.673,.91,.72),(ring*1.707,.317,1.),
                   (ring*2.852,.46,.644),(ring*4.779,.29,.433),(ring*5.917,.176,.172)]:
        n=m.rng.uniform(.994,1.008)
        y+=k*np.sin(t*TAU*hz*n)*np.exp(-5.72*t/(duration*q))
    y+=m.noise(duration,131,6711)*3.4*np.exp(-117*t)
    m.add(frame,edge(y,.00091,.042),db,pan,send)


def ab_lab(m):
    from sound_archive8_dugout import wick
    p.booth(m,-26.,.974,.46,width=2113,focus=[(1,-1),(65,-2),(106,-6),(127,-3),(169,0)])
    p.air(m,-26.,-.49,[(1,0),(52,-2),(77,-5),(109,-7),(145,-4),(168,-1)],top=224,wash=871)
    wick(m,-24.,-.36,[(1,0),(64,-4),(83,-5),(106,-4),(113,-1),(142,-4),(183,-4)],[(24,-1),(36,-3),(82,1),(112,3),(162,-1)])
    p.pick(m,"breathing",8,-17.,.08,.175,.161,.341,.937,.23,138,2537)
    p.pick(m,"writing",15,-17.,-.24,7.605,.142,.183,.88,.28,212,3641)
    p.pick(m,"drawer",26,-16.,-.37,1.6,.322,.69,.911,.34,281,3871)
    p.hit(m,34,"click",-18.,-.31,1.036,damp=.91,sharp=.32)
    p.pick(m,"membrane",43,-17.,-.21,8.125,.139,.299,1.19,.21)
    vessel(m,51,-16.,-.18,617.,.61,.41)
    p.pick(m,"sugarcube",54,-19.,-.13,1.925,.137,.184,.78,.28,283,4148)
    p.pick(m,"twill",62,-18.,.19,.185,.159,.284,.742,.3)
    p.pick(m,"chair",79,-18.,.26,1.24,.364,.237,.773,.38,173,1743)
    p.pick(m,"wearyworker",91,-17.,.03,6.73,.217,.188,1.118,.22)
    p.cloth(m,99,.244,-17.,.12,"canvas",fold=.67,send=.19)
    p.hit(m,106,"hide",-12.,-.08,1.16,sharp=.51,damp=.78)
    p.hit(m,106.17,"panel",-13.,-.1,.843,sharp=.31,damp=1.09)
    p.pick(m,"lock",106.7,-15.,-.22,.275,.057,.176,.71,.31,176,2670)
    vessel(m,107.2,-16.,-.17,617.,.61,.93)
    p.hit(m,108.42,"rail",-18.,-.26,.743,damp=.82,sharp=.18)
    p.pick(m,"spring",111,-16.,-.16,.225,.218,.249,.871,.21,174,3373)
    p.pick(m,"drawer",116,-17.,-.35,4.065,.127,.726,.901,.37)
    p.paper(m,125,-16.,-.24,1.16,fold=0,send=.21)
    p.hit(m,129,"frame",-18.,-.3,.884,damp=.71,sharp=.32)
    p.pick(m,"wearyworker",140,-16.,.03,.205,.154,.361,1.09,.23,133,2472)
    p.pick(m,"sleeve",144,-17.,.07,1.79,.154,.277,.761,.21)
    p.pick(m,"envelope",157,-15.,-.26,1.9,.179,.261,.794,.19)
    p.hit(m,161,"click",-19.,-.32,1.052,damp=.74,sharp=.41)
    p.pick(m,"exhale",176,-17.,.14,7.725,.295,.489,1.011,.13,153,2582)
    m.space(.638,.018,.44,3391)


def ab_drug(m):
    # A small amber bottle in the foreground. The bearer presses
    # the stopper into the neck before it can rattle against a second one.
    p.booth(m,-24.,.782,-.49,width=2148,focus=[(1,-3),(47,-4),(68,-2),(99,0),(126,-2),(166,-1)])
    p.air(m,-23.,.47,[(1,-4),(37,-5),(76,0),(115,-2),(146,-3),(167,-1)],top=239,wash=1073)
    p.pick(m,"shiver",6,-18.,-.24,.86,.13,.213,.912,.38,135,2413)
    vessel(m,9,-15.,.17,826.,.78,.61)
    p.pick(m,"sugarcube",10,-18.,.22,2.455,.115,.145,.931,.22)
    p.pick(m,"twill",19,-16.,.14,.76,.193,.356,.774,.11,170,2513)
    p.pick(m,"stopper",26,-14.,.11,.225,.171,.269,1.164,.17)
    vessel(m,26.28,-19.,.11,826.,.78,.27)
    p.pick(m,"croak",36,-17.,-.35,1.195,.124,.303,.728,.57,162,1941)
    p.hit(m,39,"frame",-15.,.11,.861,damp=.5,sharp=.37)
    p.pick(m,"hollow",40,-20.,.16,.475,.178,.154,.818,.25,151,2738)
    p.draught(m,44,.451,-21.,.14,427,291,drag=.67,send=.14)
    p.pick(m,"sleeve",51,-18.,-.03,2.115,.24,.193,.83,.18)
    p.pick(m,"quiet",63,-17.,-.06,.24,.209,.391,.893,.14,137,2287)
    p.pick(m,"passingsteps",79,-18.,.36,3.35,.177,.243,.812,.48,216,1578)
    p.pick(m,"coat",91,-18.,-.14,1.26,.144,.384,.861,.29,123,2468)
    p.pick(m,"shudder",95,-15.,-.07,.29,.197,.34,1.119,.21,166,2722)
    p.hit(m,102,"hide",-18.,-.03,1.131,damp=.42,sharp=.38)
    p.capsule(m,"catch",112,-18.,.29,2.145,.137,.34,.731,.44,136,2170,channel=0)
    p.pick(m,"chair",122,-17.,.32,1.24,.173,.192,.627,.44,137,1994)
    p.cloth(m,134,.39,-18.,.28,"linen",send=.47,fold=.27)
    p.pick(m,"hack",146,-15.,.31,1.505,.16,.204,.738,.43,131,1859)
    p.pick(m,"twill",151,-17.,-.11,.185,.143,.278,.923,.19)
    vessel(m,159,-19.,-.07,826.,.78,.38)
    m.space(.76,.026,.38,2764)


def tx_blood(m):
    # An indicator on a spring. The nurse presses the brass tab once.
    # No bell or patient intervention. The plate must stop hard at HOLD.
    cuts=m.sl.get("scan8",{}).get("cuts",[38,69,114])
    p.booth(m,-27.,.832,-.38,[(f,-25.) for f in cuts],
            width=2134,focus=[(1,-2),(48,-3),(76,-6),(97,-5),(119,-1),(151,-4)])
    p.air(m,-25.,-.36,[(1,-2),(34,-1),(71,-4),(96,-8),(122,-6),(157,-2)],
          top=176,wash=1193)
    p.hit(m,4,"rail",-21.,.07,1.098,damp=.41,sharp=.23,send=.31)
    vessel(m,4.36,-21.,.11,479.,.51,.58)
    p.hit(m,11,"rail",-22.,.09,1.097,damp=.29,sharp=.25)
    vessel(m,11.87,-23.,.11,479.,.51,.43)
    p.droplet(m,16,-19.,.12,.844,deep=.18)
    p.hit(m,16.16,"plank",-20.,.12,1.261,damp=.28,sharp=.32)
    p.hit(m,17.36,"brass",-23.,.07,.611,damp=.37,sharp=.21)
    p.pick(m,"sleeve",35,-17.,.16,1.035,.214,.336,.97,.16)
    p.creak(m,37,.281,-22.,.05,227,153,grain_rate=.018,send=.29)
    p.cloth(m,38,.444,-20.,.08,"linen",send=.19,fold=.54)
    p.pick(m,"expire",47,-20.,.04,.975,.15,.14,.884,.21,123,2214)
    p.pick(m,"membrane",51,-17.,-.14,15.175,.15,.213,.976,.14,172,3758)
    p.pick(m,"wardbreaths",51,-21.,-.11,8.397,.094,.161,.978,.17,181,2571)
    p.pick(m,"twill",66,-17.,-.26,.76,.171,.191,.951,.19)
    p.hit(m,69,"hide",-18.,-.13,1.014,damp=.51,sharp=.17)
    p.pick(m,"dial",69.5,-15.,-.14,.205,.073,.135,.861,.24,177,3384)
    p.hit(m,70.41,"brass",-19.,-.12,.827,damp=.44,sharp=.42)
    p.pick(m,"spring",79,-16.,-.11,.225,.136,.187,.807,.19,178,3203)
    p.creak(m,80,.243,-19.,-.12,229,378,grain_rate=.009,send=.23)
    p.cloth(m,84,.163,-21.,-.09,"linen",fold=.18,send=.18)
    p.pick(m,"lock",90,-14.,-.06,.275,.058,.123,1.08,.31,148,3621)
    p.hit(m,90.17,"rail",-16.,-.08,.886,damp=.677,sharp=.47,send=.32)
    p.hit(m,90.54,"panel",-18.,-.05,.981,damp=.38,sharp=.56)
    for f,db in [(94,-17.),(101,-20.)]:
        p.hit(m,f,"rail",db,-.08,.883,damp=.35,sharp=.47)
        p.hit(m,f+.61,"tin",db-3.,-.07,.817,damp=.41,sharp=.29)
    p.pick(m,"signalman",120,-18.,-.07,4.175,.231,.42,.878,.31,186,2188)
    p.pick(m,"sleeve",132,-18.,.09,.095,.077,.264,.836,.18)
    p.cloth(m,135,.45,-17.,.08,"linen",fold=.41,send=.12)
    p.pick(m,"membrane",141,-16.,.12,10.175,.148,.216,.811,.22,138,3267)
    p.droplet(m,151,-19.,.27,.813,deep=.19,send=.39)
    p.hit(m,151.16,"plank",-22.,.27,1.231,damp=.32,sharp=.29)
    vessel(m,151.6,-24.,.27,479.,.51,.37,send=.46)
    m.space(.589,.022,.37,2678)


def sy_coma(m):
    # The visitor is heard from the passage, then vanishes into the
    # regular movement of the blankets. Leave air for three near breaths.
    cuts=m.sl.get("scan8",{}).get("cuts",[32,101,146])
    p.booth(m,-27.,.751,-.47,[(f,-27.) for f in cuts],width=1728,
            focus=[(1,-3),(21,-1),(56,-2),(72,-5),(96,-7),(116,-3),(157,-9),(180,-7)])
    p.air(m,-25.,.51,[(1,-3),(34,0),(71,-4),(94,-7),(109,-3),(121,-1),
          (147,-7),(173,-11)],top=167,wash=897)
    p.spray(m,-26.,.21,[(1,0),(42,-3),(82,-9),(101,-4),(109,-1),(129,-4),(148,-9),(176,-12)],
            185,.83,send=.26)
    p.hall(m,1,1.73,-28.,-.36,6.66,tone=.873,send=.61,bounds=(161,1324),
           focus=[(1,-2),(15,0),(37,-5),(51,-18)],rise=.068,fall=.41)
    p.pick(m,"sleeping",4,-19.,.19,11.24,.297,.594,1.074,.21,128,2086)
    p.pick(m,"sugarcube",19,-17.,-.034,1.74,.109,.314,.873,.31,177,4617)
    vessel(m,19.35,-20.,-.023,512.,.36,.64)
    p.hit(m,23.7,"frame",-20.,-.17,.784,damp=.42,sharp=.23)
    p.pick(m,"passingsteps",37,-20.,.19,1.63,.161,.314,1.03,.52,118,2118)
    p.cloth(m,40,.392,-22.,.29,"twill",fold=.24,send=.41)
    p.pick(m,"sleeve",51,-17.,.31,.095,.078,.294,.751,.23,174,2384)
    p.pick(m,"membrane",58,-17.,.26,8.125,.146,.226,.71,.14,135,2549)
    p.cloth(m,64,.437,-18.,.206,"wool",fold=.51,send=.17)
    p.pick(m,"sleeping",73,-17.,.163,4.736,.217,.334,.784,.26,122,2114)
    p.hit(m,73.14,"hide",-17.,.04,.827,damp=.41,sharp=.13)
    p.pick(m,"chair",78,-22.,-.06,.83,.119,.284,.871,.37,131,1813)
    p.pick(m,"shiver",88,-20.,-.38,1.55,.284,.299,1.036,.24,165,2612)
    p.pick(m,"twill",98,-18.,.249,.76,.141,.278,1.093,.21,211,2872)
    p.hit(m,109,"frame",-17.,.46,.791,damp=.69,sharp=.27,send=.55)
    p.pick(m,"hinge",110,-19.,.47,.705,.254,.443,.63,.69,87,1796)
    p.hit(m,116.27,"frame",-21.,.46,.791,damp=.58,sharp=.21,send=.61)
    p.draught(m,113,.776,-23.,.36,591,273,send=.39)
    p.pick(m,"coat",144,-17.,-.15,2.54,.153,.286,.771,.24,167,2691)
    p.pick(m,"quiet",158,-18.,.026,1.28,.411,.565,.887,.21,146,2363)
    p.pick(m,"sugarcube",171,-17.,-.316,1.925,.081,.17,.87,.35,175,4550)
    vessel(m,171.1,-20.,-.294,512.,.36,.66,send=.33)
    m.space(.791,.023,.43,2190)


def washstand(m,f,db,pan,force=1.,spill=False):
    # A thin enamel basin resting on two bent brackets. The uneven
    # lip chatters against the iron as the water rocks in the bowl.
    t=secs(.618)
    fill=.811 if not spill else .811-.049*np.clip((t-.12)/.187,0.,1.)
    y=np.zeros_like(t)
    depth=.047*force*np.cos(TAU*1.81*t)*np.exp(-3.72*t)
    for hz,drain,q,k in ((246,.346,.191,.61),(511,.202,.449,.85),(519,.207,.337,.41),
                         (924,.152,.326,.288),(1409,.134,.411,.61),
                         (2061,.061,.262,.338),(3144,.011,.122,.179)):
        phase=TAU*hz/SR*np.cumsum(1.-drain*(fill+depth))
        y+=np.sin(phase)*k*np.exp(-8.61*t/q)*m.rng.uniform(.84,1.08)
    y+=1.94*m.noise(.618,421,5368)*np.exp(-139*t)
    m.add(f,edge(y,.001,.027),db-8.,pan,.27)
    p.pick(m,"enamel",f,db,pan,.09,.058,.198,.833+.279*force,.24,127,4122)
    p.hit(m,f-.18,"rail",db-2.,pan,.721,damp=.33,sharp=.28,send=.26)
    for i in range(2 if force<.72 else 4):
        at=f+.51+i**1.16*(.38+.41*force)
        p.hit(m,at,"click",db-4.-2.37*i,pan,.77,damp=.84,sharp=.48,send=.19)
        p.hit(m,at+.11,"tin",db-5.-2.69*i,pan,.86,damp=.41,sharp=.72,send=.23)
    p.arc(m,f+2.71,.259,db-16.,pan-.04,339,1654,81,send=.16)
    if spill:
        p.pick(m,"splash",f+4,db-8.,pan,.836,.173,.39,1.167,.27,381,3751)
        p.spill(m,f+6.67,.396,29,db-10.,pan,413,1339,material="water",width=.13)


def sy_pneumonia(m):
    # The Unsteady Lamp. At first the listener is practically in the
    # water, and a cough is heard through the curved steel of the basin.
    from sound_archive8_dugout import wick
    cuts=m.sl.get("scan8",{}).get("cuts",[33,81,108,137])
    p.booth(m,-29.,.766,-.41,[(f,-29.) for f in cuts],width=1671,
            focus=[(1,-13),(24,-11),(38,-3),(68,0),(92,-3),(127,-2),(142,-7),(168,-11)])
    wick(m,-30.,.38,[(1,-9),(29,-7),(53,-1),(97,-3),(132,0),(168,-7)],[(59,-3),(118,-1)])
    p.air(m,-26.,.48,[(1,-16),(24,-11),(41,-1),(68,0),(108,-4),(127,-5),(147,-10),(166,-13)],
          top=198,wash=719)
    p.hall(m,1,1.033,-35.,-.18,.73,pickup="splash",tone=.677,send=.13,
           bounds=(131,904),focus=[(1,-5),(11,-2),(24,-3),(29,0)],rise=.071,fall=.23)
    p.creak(m,1,.624,-32.,-.23,221,176,grain_rate=.022,send=.63,colour=1173)
    p.creak(m,22,.333,-26.,-.29,183,122,grain_rate=.017,send=.61,colour=961)
    p.pick(m,"croak",26,-22.,-.16,.493,.127,.251,.914,.47,169,1534)
    p.hit(m,26.35,"tin",-27.,-.07,.71,damp=.46,sharp=.19,send=.23)
    p.pick(m,"membrane",36,-19.,.11,15.825,.228,.34,.817,.19)
    p.draught(m,42,.441,-25.,-.24,1651,729,drag=.663,send=.24)
    p.pick(m,"recover",48,-17.,-.226,.76,.169,.277,.763,.26,189,2713)
    p.pick(m,"sleeve",61,-17.,-.13,2.115,.262,.251,.891,.16)
    p.pick(m,"dry",69,-12.,-.17,.275,.169,.334,.903,.32,138,2864)
    p.cloth(m,72,.33,-19.,-.12,"linen",fold=.43,send=.28)
    p.pick(m,"twill",81,-19.,.066,.76,.123,.241,.783,.26,148,2235)
    p.creak(m,83,.239,-21.,-.09,327,241,grain_rate=.009,send=.35,colour=1781)
    p.hit(m,92,"hide",-15.,-.035,1.094,damp=.79,sharp=.46)
    washstand(m,92,-14.,-.047,1.,True)
    p.pick(m,"keychain",104,-17.,.015,3.025,.109,.173,1.107,.21,431,4392)
    p.hit(m,104.16,"brass",-19.,.018,1.023,damp=.59,sharp=.49)
    p.pick(m,"membrane",110,-18.,.08,8.125,.117,.193,.826,.16,192,3144)
    p.pick(m,"winded",122,-15.,.089,1.965,.208,.316,.977,.31,161,2537)
    p.hit(m,124.29,"frame",-19.,-.08,.671,damp=.39,sharp=.21)
    p.pick(m,"twill",135,-21.,.12,.185,.161,.287,.747,.26,135,2571)
    for f,db,x,k in [(144,-21.,-.147,.894),(158,-23.,-.126,1.062)]:
        p.droplet(m,f,db,x,k,deep=.284,send=.21)
        p.spill(m,f+.21,.14,7,db-6.,x,682,1416,material="water",width=.09,send=.19)
    p.pick(m,"winded",162,-21.,.19,.6,.179,.221,.794,.42,177,2118)
    m.space(.618,.019,.39,2413)


def sy_pulm_oedema(m):
    """The Bell Pull. A carriage goes past far below the veranda.
    The old spring bell is sounded once, and catches on the way back.
    """
    from sound_archive8_front import cord
    cuts=m.sl.get("scan8",{}).get("cuts",[])
    p.booth(m,-26.,.932,.45,[(f,-27.) for f in cuts],
            width=2238,focus=[(1,-3),(43,0),(58,-4),(75,-3),(134,-3),(148,-1)])
    p.air(m,-21.,-.37,[(1,-3),(13,0),(42,-4),(76,-5),(103,-6),(129,-1),(148,-3)],
          top=237,wash=1346)
    steam_cutting(m)
    cord(m,2,-23.,.23,.339,.813,.41,.28)
    p.pick(m,"membrane",13,-16.,-.23,10.175,.158,.277,.911,.19,182,3714)
    p.pick(m,"pant",14,-15.5,-.04,1.06,.197,.288,.861,.31,126,2871)
    p.cloth(m,16,.527,-19.,-.18,"linen",fold=.38,send=.14)
    p.pick(m,"sleeve",28,-17.,.12,1.79,.231,.199,.889,.13,146,2597)
    p.hit(m,35,"hide",-14.,-.15,.936,damp=.719,sharp=.43)
    p.hit(m,35.31,"rail",-18.,-.14,.694,damp=.49,sharp=.27)
    p.pick(m,"chair",43,-17.,.04,.83,.116,.229,.674,.27,74,1924)
    p.pick(m,"twill",54,-18.,.13,.76,.142,.214,1.113,.18)
    p.pick(m,"leather",61,-16.,.22,.545,.147,.204,.871,.19,166,2563)
    p.hit(m,61.25,"frame",-17.,.219,1.326,damp=.41,sharp=.28)
    p.pick(m,"oldporter",70,-16.,.03,.618,.253,.293,1.031,.16,131,3011)
    p.draught(m,68,.236,-24.,.06,691,946,drag=.66,send=.18)
    cord(m,77,-15.,.17,.349,1.084,1.,.24)
    p.string(m,84,.316,-21.,.16,129,31,send=.29)
    p.creak(m,81,.244,-18.,.24,339,547,grain_rate=.012,send=.38)
    p.hit(m,86.73,"frame",-17.,.24,.806,damp=.47,sharp=.36)
    spring_bell(m,89,99,-18.,.31)
    p.pick(m,"twill",107,-17.,.18,.185,.117,.233,1.073,.14)
    p.hit(m,108.31,"frame",-19.,.21,1.346,damp=.289,sharp=.24)
    p.pick(m,"spring",109,-21.,.29,.225,.076,.133,.798,.27,178,2260)
    p.pick(m,"sleeve",123,-20.,-.17,2.115,.224,.304,.849,.31,261,2917)
    p.cloth(m,126,.581,-18.,-.28,"linen",fold=.49,send=.24)
    p.pick(m,"shudder",133,-17.,-.091,4.225,.236,.256,.971,.27,167,2416)
    m.space(.789,.035,.33,2781)


def steam_cutting(m):
    """Steam exhaust heard over the crossing by the cutting, no whistle."""
    t=m.clock
    barrel=(1.807*t+.175*t*t)
    pressure=barrel%1.
    pump=np.minimum(1.,pressure*17.)*np.exp(-5.9*pressure)
    shade=p.level(t,[(1,-11),(73,-8),(106,-6),(115,-2),(124,0),(139,-3),(149,-8)])
    mist=m.noise(m.duration,74,466)+.38*m.noise(m.duration,337,1361)
    plume=mist*(.186+pump*p.grain(m,t,.074,.28))*shade
    x=np.interp(t,[0.,3.27,4.13,5.],[.19,.16,-.31,-.56])
    m.add(1,edge(plume[:,None]*np.sqrt(np.array([1.-x,1.+x]).T),.08,.139),-20.,0.,.57)
    for f in [104,109,125,129.6,143.2,147.3]:
        p.hit(m,f,"panel",-29.-(f-104)*.084,-.42,.767,damp=1.521,sharp=.07,send=.69)


def spring_bell(m,first,last,db,pan):
    # Thin spun bell. The tongue is trapped briefly on the second strike.
    t=secs(.987)
    for f,damp,level in [(first,1.,db),(last,.68,db-6.)]:
        y=np.zeros_like(t)
        for hz,w,life in [(423,.239,.119),(814,.436,.183),(1285,.61,.771),(1291,.477,.546),
                          (2273,.68,.193),(3639,.416,.231),(4663,.23,.152)]:
            y+=w*np.cos(TAU*hz*t+m.rng.uniform(-.68,.72))*np.exp(-3.27*t/(life*damp))
        y+=m.noise(t.size/SR,411,5037)*np.exp(-193*t)*2.1
        m.add(f,edge(y,.00048,.062),level,pan,.51)
        p.hit(m,f+.28,"click",level-2.,pan,.986,damp=.617,sharp=.51,send=.29)
        p.pick(m,"sugarcube",f,level-.5,pan,2.455,.063,.118,.843,.22,217,5101)
        p.hit(m,f+.44,"frame",level-3.,pan,1.236,damp=.521,sharp=.34,send=.31)
    p.pick(m,"hinge",first+5.,db-6.,pan,.705,.093,.169,1.486,.33,259,3901)


SCENES={f.__name__:f for f in (sy_immune_supp,sy_necrosis,sy_abscesses,ab_lab,ab_drug,tx_blood,sy_coma,sy_pneumonia,sy_pulm_oedema)}
