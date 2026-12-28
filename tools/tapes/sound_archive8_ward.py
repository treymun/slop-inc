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
    from sound_archive8_dugout import wick
    p.booth(m,-27.,.789,.45,width=1978,focus=[(1,0),(48,-2),(76,-3),(117,-2),(153,-4),(167,-1)])
    wick(m,-22.,-.22,[(1,-7),(42,-4),(72,-1),(121,-2),(145,0),(167,-4)],
         [(11,-2),(39,-3),(55,0),(86,2),(126,-1),(161,1)])
    p.air(m,-24.,-.39,[(1,-1),(37,0),(66,-4),(107,-6),(138,-5),(165,-3)],top=221,wash=1154)
    oilskin(m,2,.978,-14.,-.18,[.144,.39,.58,.81])
    p.pick(m,"membrane",22,-17.,-.33,15.175,.261,.276,.936,.21)
    p.pick(m,"passingsteps",35,-16.,.35,1.63,.186,.296,.946,.37,113,1929)
    p.cloth(m,38,.365,-17.,.36,"twill",fold=.34,send=.28)
    p.pick(m,"sleeve",49,-17.,.04,.095,.07,.316,.98,.22,185,2963)
    p.pick(m,"passingsteps",56,-18.,.47,2.27,.192,.256,.968,.47,119,1384)
    p.pick(m,"hinge",61,-19.,.23,.705,.163,.353,.654,.47,221,1713)
    p.pick(m,"quiet",78,-16.,.11,.24,.191,.53,.859,.21,123,2347)
    p.hit(m,91,"plank",-16.,.18,.742,damp=.86,sharp=.24)
    p.cloth(m,96,.671,-15.,.08,"linen",fold=.189,send=.23)
    p.pick(m,"membrane",104,-16.,.13,8.125,.183,.348,.718,.19,274,3962)
    p.pick(m,"keychain",114,-21.,.46,4.45,.103,.146,.763,.52)
    p.hall(m,117,1.37,-23.,.46,7.13,tone=.911,send=.63,bounds=(216,1339))
    p.pick(m,"sleeping",138,-16.,.16,11.24,.326,.459,.799,.23,119,2358)
    oilskin(m,153,.62,-16.,-.31,[.33,.66],send=.29)
    m.space(.768,.028,.38,2616)


def sy_abscesses(m):
    p.booth(m,-25.,.848,-.37,width=2483,focus=[(1,-1),(18,-3),(41,-5),(72,-2),(99,-3),(130,0)])
    p.air(m,-24.,.42,[(1,-4),(27,-2),(64,-5),(82,-2),(127,0),(143,-2)],top=289,wash=1324)
    p.hall(m,1,4.94,-25.,-.42,12.16,tone=.863,send=.57,bounds=(143,1923),
           focus=[(1,0),(28,-1),(39,-4),(52,-6),(90,-4),(146,-2)],rise=.06)
    p.pick(m,"chair",6,-17.,-.26,1.24,.237,.293,.819,.41,117,2151)
    p.pick(m,"sleeve",16,-17.,.09,1.79,.132,.25,.909,.19)
    p.cloth(m,25,.456,-16.,.18,"wool",fold=.51)
    p.pick(m,"strap",32,-15.,.21,1.185,.19,.263,1.041,.2)
    p.hit(m,36,"hide",-16.,.19,.936,damp=.81,sharp=.29)
    p.pick(m,"signalman",38,-14.,.04,.375,.224,.403,.883,.21,161,3084)
    p.pick(m,"buckles",39,-17.,.21,.61,.147,.247,.843,.28)
    p.hit(m,40,"frame",-15.,.23,.838,damp=.58,sharp=.28)
    p.paper(m,48,-16.,.32,.839,fold=0,send=.24)
    p.pick(m,"writing",54,-17.,.36,2.775,.21,.148,.913,.17,177,3761)
    p.pick(m,"envelope",66,-14.,.42,1.9,.189,.394,1.221,.25,132,3901)
    p.pick(m,"soles",69,-16.,-.14,1.845,.137,.283,.744,.32)
    p.pick(m,"wearyworker",80,-16.,-.05,6.045,.143,.261,.952,.19,155,2177)
    p.cloth(m,85,.435,-16.,-.12,"leather",fold=.16)
    p.pick(m,"twill",104,-17.,.07,.76,.231,.386,1.054,.26)
    p.pick(m,"chair",112,-17.,-.24,.83,.178,.243,.816,.38)
    p.hit(m,118,"panel",-16.,-.12,.891,damp=.67,sharp=.28)
    p.pick(m,"writing",125,-16.,.39,3.065,.195,.268,1.13,.29)
    p.pick(m,"breathing",136,-17.,-.08,.175,.157,.35,.831,.22,115,2371)
    m.space(.592,.024,.37,2572)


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
    p.pick(m,"catch",112,-15.,.29,2.145,.137,.34,.731,.44,136,2170)
    p.pick(m,"chair",122,-17.,.32,1.24,.173,.192,.627,.44,137,1994)
    p.cloth(m,134,.39,-18.,.28,"linen",send=.47,fold=.27)
    p.pick(m,"hack",146,-15.,.31,1.505,.16,.204,.738,.43,131,1859)
    p.pick(m,"twill",151,-17.,-.11,.185,.143,.278,.923,.19)
    vessel(m,159,-19.,-.07,826.,.78,.38)
    m.space(.76,.026,.38,2764)


def tx_blood(m):
    # Glass at eye level. The first drop has a tiny brass aftersound.
    # When the second one falls the listener is already beside the cot.
    p.booth(m,-26.,.832,-.38,width=2134,focus=[(1,-2),(48,-3),(76,-6),(97,-5),(151,0)])
    p.air(m,-25.,-.36,[(1,-2),(34,-1),(71,-4),(122,-6),(157,0)],top=176,wash=1326)
    p.pick(m,"sleeping",8,-19.,-.18,14.7,.349,.447,.837,.59,144,1693)
    p.hit(m,12,"rail",-18.,.07,1.098,damp=.41,sharp=.23,send=.31)
    vessel(m,14,-19.,.11,479.,.51,.87)
    p.droplet(m,16,-15.,.12,.817,deep=.57)
    p.hit(m,17.36,"brass",-20.,.07,.611,damp=.41,sharp=.27)
    p.pick(m,"sleeve",35,-17.,.16,1.035,.214,.336,.97,.16)
    p.pick(m,"hinge",44,-18.,.19,.705,.146,.177,1.143,.29,321,3694)
    p.hit(m,47,"rail",-18.,.17,1.098,damp=.29,sharp=.39)
    p.cloth(m,52,.621,-18.,.12,"linen",send=.19,fold=.54)
    p.pick(m,"passingsteps",58,-18.,-.53,5.555,.212,.28,.89,.57,104,1652)
    p.pick(m,"sleeping",70,-15.,.04,1.214,.345,.638,.858,.19,118,2772)
    p.pick(m,"membrane",80,-18.,.11,15.175,.223,.261,1.076,.18)
    p.droplet(m,90,-18.,.27,.813,deep=.47,send=.45)
    vessel(m,90.6,-22.,.26,479.,.51,.53,send=.46)
    p.creak(m,99,.27,-19.,-.17,143,117,grain_rate=.014,send=.31)
    p.hit(m,102.5,"plank",-17.,-.09,1.061,damp=.32,sharp=.17)
    p.pick(m,"signalman",120,-15.,-.07,4.175,.289,.534,.857,.26,119,2190)
    p.cloth(m,124,.367,-17.,.08,"linen",fold=.38,send=.12)
    p.hit(m,136,"hide",-16.,.08,.869,damp=.41,sharp=.32)
    p.pick(m,"sleeve",140,-18.,.09,.095,.077,.264,.836,.18)
    p.pick(m,"wardbreaths",152,-21.,.47,8.375,.233,.314,.946,.59,172,1510)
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
    p.pick(m,"sugarcube",19,-17.,-.21,1.74,.109,.314,.873,.31,177,4617)
    vessel(m,19.35,-20.,-.18,512.,.36,.64)
    p.hit(m,23.7,"frame",-20.,-.17,.784,damp=.42,sharp=.23)
    p.pick(m,"passingsteps",37,-20.,-.33,1.63,.161,.314,1.03,.52,118,2118)
    p.cloth(m,40,.392,-22.,-.32,"twill",fold=.24,send=.41)
    p.pick(m,"sleeve",51,-17.,-.21,.095,.078,.294,.751,.23,174,2384)
    p.pick(m,"membrane",58,-16.,-.13,8.125,.146,.226,.71,.14,135,2549)
    p.cloth(m,64,.437,-17.,-.01,"wool",fold=.51,send=.17)
    p.pick(m,"sleeping",73,-16.,.14,4.736,.217,.334,.784,.26,122,2114)
    p.hit(m,73.14,"hide",-17.,.04,.827,damp=.41,sharp=.13)
    p.pick(m,"chair",78,-22.,-.06,.83,.119,.284,.871,.37,131,1813)
    p.pick(m,"recover",88,-21.,.13,.76,.253,.29,.879,.24,186,2434)
    p.pick(m,"twill",98,-18.,.043,.76,.141,.278,1.093,.21,211,2872)
    p.hit(m,109,"frame",-17.,.46,.791,damp=.69,sharp=.27,send=.55)
    p.pick(m,"hinge",110,-19.,.47,.705,.254,.443,.63,.69,87,1796)
    p.hit(m,116.27,"frame",-21.,.46,.791,damp=.58,sharp=.21,send=.61)
    p.draught(m,113,.776,-23.,.36,591,273,send=.39)
    p.pick(m,"coat",144,-17.,-.15,2.54,.153,.286,.771,.24,167,2691)
    p.pick(m,"quiet",158,-18.,.11,1.28,.515,.676,.817,.21,146,2463)
    p.pick(m,"sugarcube",171,-16.,-.17,1.925,.081,.17,.87,.35,175,4550)
    vessel(m,171.1,-19.,-.18,512.,.36,.66,send=.33)
    m.space(.791,.023,.43,2190)


def sy_pneumonia(m):
    from sound_archive8_dugout import wick
    p.booth(m,-25.,.766,-.41,width=2367,focus=[(1,0),(24,-3),(57,-5),(126,-4),(161,-2)])
    wick(m,-25.,.38,[(1,-5),(38,-3),(73,0),(123,-2),(169,-1)],[(39,1),(63,3),(118,-1)])
    p.air(m,-24.,.48,[(1,-4),(38,-3),(57,0),(108,-6),(126,-7),(166,-4)],top=227,wash=934)
    p.pick(m,"membrane",9,-18.,.14,15.825,.298,.34,.868,.21)
    p.draught(m,15,.58,-18.,.05,1427,795,drag=.846,send=.27)
    p.pick(m,"shudder",21,-15.,.08,1.75,.266,.312,.767,.31,137,2726)
    p.pick(m,"hack",34,-13.,.06,1.895,.137,.327,.883,.38,138,2724)
    p.hit(m,36,"frame",-16.,-.11,.691,damp=.64,sharp=.41)
    p.pick(m,"sleeping",42,-18.,.12,4.736,.201,.406,.792,.26,167,2319)
    p.pick(m,"sleeve",48,-18.,-.14,2.115,.274,.191,.861,.24)
    p.hit(m,51,"plank",-15.,-.22,1.144,damp=.91,sharp=.33)
    p.hit(m,52,"tin",-18.,-.29,.674,damp=.73,sharp=.31)
    p.pick(m,"splash",55,-16.,-.3,.495,.167,.391,.726,.22,261,2289)
    p.droplet(m,62,-21.,-.33,1.06,send=.32)
    p.spill(m,65,.49,27,-20.,-.29,351,1018,material="water")
    p.pick(m,"winded",75,-16.,.11,.6,.194,.207,.887,.29,172,2317)
    p.pick(m,"catch",88,-14.,.09,.265,.171,.29,.765,.31,145,1986)
    p.cloth(m,93,.482,-17.,.04,"linen",fold=.53,send=.27)
    p.hit(m,95,"frame",-16.,-.22,.719,damp=.63,sharp=.33)
    p.hit(m,96,"tin",-19.,-.31,.677,damp=.47,sharp=.23)
    p.pick(m,"splash",99,-16.,-.33,7.76,.197,.319,1.186,.26,165,3016)
    p.pick(m,"membrane",110,-17.,.12,8.125,.116,.193,.777,.17,212,3125)
    p.pick(m,"breathing",126,-15.,.07,.175,.159,.694,.833,.22,156,2820)
    p.pick(m,"dry",149,-17.,.11,.275,.196,.394,.846,.36,118,1832)
    p.hit(m,155,"frame",-18.,-.21,.675,damp=.56,sharp=.29)
    p.droplet(m,162,-19.,-.3,.984,deep=.37)
    m.space(.689,.022,.38,2437)


def sy_pulm_oedema(m):
    from sound_archive8_front import cord
    p.booth(m,-24.,.932,.45,width=2238,focus=[(1,-3),(43,0),(58,-4),(75,-3),(134,-2),(148,0)])
    p.air(m,-25.,-.37,[(1,-3),(19,-1),(42,-4),(76,-5),(121,-6),(148,-3)],top=201,wash=1092)
    p.pick(m,"pant",7,-16.,.24,1.06,.26,.432,.854,.41,126,2871)
    p.pick(m,"sleeve",11,-16.,-.23,1.79,.261,.207,.917,.1,146,3670)
    p.cloth(m,16,.579,-14.,-.09,"linen",fold=.39,send=.12)
    p.pick(m,"spring",24,-19.,-.27,.225,.176,.174,.875,.26,198,3073)
    p.hit(m,27,"rail",-19.,-.24,.743,damp=.39,sharp=.32)
    p.pick(m,"sleeping",35,-16.,.18,4.736,.223,.36,.762,.26,133,2145)
    p.pick(m,"chair",43,-16.,.04,.83,.109,.291,.781,.28,74,1924)
    cord(m,48,-16.,.12,.361,.843,.54,.28)
    p.string(m,52,.326,-21.,.09,146,44,send=.31)
    p.hit(m,54,"frame",-16.,.18,.712,damp=.71,sharp=.26)
    p.pick(m,"membrane",60,-17.,.16,15.175,.187,.295,1.087,.24)
    p.pick(m,"oldporter",70,-17.,.03,.618,.277,.522,1.042,.16,131,3011)
    p.draught(m,73,.431,-22.5,.06,491,961,drag=.66,send=.18)
    p.pick(m,"twill",84,-16.,-.04,.76,.157,.326,1.148,.18)
    cord(m,91,-15.,-.13,.29,1.04,.97,.25)
    p.string(m,98,.367,-21.,-.14,124,26,send=.36)
    p.hit(m,98.62,"frame",-17.,-.11,.791,damp=.64,sharp=.21)
    p.pick(m,"shudder",106,-18.,.04,1.05,.256,.37,1.067,.2,124,2188)
    p.cloth(m,118,.637,-17.,-.05,"linen",fold=.49,send=.24)
    p.pick(m,"chair",123,-18.,-.09,1.24,.104,.203,.733,.31,78,1734)
    p.pick(m,"quiet",136,-16.,.02,1.28,.368,.431,.937,.26,147,2635)
    m.space(.514,.017,.41,2781)


SCENES={f.__name__:f for f in (sy_immune_supp,sy_necrosis,sy_abscesses,ab_lab,ab_drug,tx_blood,sy_coma,sy_pneumonia,sy_pulm_oedema)}
