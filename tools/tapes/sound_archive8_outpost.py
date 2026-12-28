"""The outside positions. Rations, weather and the operator at the gate."""
from field8 import TAU, SR, edge, secs, speed, take, band, mono, scale
import sound_archive8_practical as p
import numpy as np


def sy_haemophilia(m):
    # The image moves closer twice. The rain stays mainly overhead up left.
    p.booth(m,-22.5,.832,-.41,[(81,-21.5),(123,-29.)],width=2360,
            focus=[(1,-1),(66,0),(81,-3),(114,-2),(125,-1),(149,0)])
    p.spray(m,-23.,-.24,[(1,-1),(37,0),(72,-2),(82,-7),(117,-6),(125,-2),(149,-1)],233,.87)
    p.air(m,-25.,.32,[(1,0),(66,-1),(84,-6),(121,-5),(149,-.6)],top=276)
    p.droplet(m,12,-18.,-.27,.92,deep=.38,send=.44)
    p.spill(m,12,.142,16,-21.,-.23,554,2028,material="water")
    p.pick(m,"buckles",17,-19.,-.12,.38,.159,.44,.97,.19,293,5480)
    # Fold the square, press, turn the free sleeve and reluctantly let go.
    p.pick(m,"twill",28,-16.,-.18,.185,.18,.65,1.06,.13)
    p.cloth(m,31,.374,-18.,-.17,"linen",send=.14,fold=.61)
    p.hit(m,31,"hide",-19.,-.08,.94,damp=.46,sharp=.25,send=.11)
    p.draught(m,33,.58,-23.,-.13,1051,438,drag=.31)
    p.pick(m,"sleeve",48,-15.,.18,1.035,.36,.48,.91,.18,126,6980)
    p.cloth(m,64,.512,-20.,-.12,"wool",send=.13)
    p.pick(m,"coat",73,-14.,.11,2.54,.23,.33,1.21,.22)
    p.cloth(m,75,.293,-16.,-.07,"linen",fold=.49)
    # A small wet release, then the sound of a single cold button in the insert.
    p.pick(m,"tea",76.5,-21.,-.08,.63,.07,.09,1.39,.095,275,3730)
    p.cloth(m,86,.39,-20.,.03,"twill",fold=.57)
    p.hit(m,98,"click",-14.,.07,.85,damp=.68,send=.146)
    p.cloth(m,99,.28,-18.,.11,"linen",send=.08)
    p.droplet(m,116,-18.,.22,1.2,deep=.47,send=.35)
    p.pick(m,"recover",128,-13.,-.08,.76,.34,.34,.79,.19,139,2600)
    p.pick(m,"soles",136,-20.,-.54,1.845,.17,.29,.89,.54,83,1210)
    p.cloth(m,136,.343,-22.,-.59,"sand",send=.67,fold=.62)
    p.cloth(m,143,.362,-19.,.16,"linen",fold=.33)
    m.space(.48,.022,.35,2430)


def sy_sneezing(m):
    # A catch in the throat, coat sleeve, then he follows a much larger
    # disturbance to the left. The dirt arrives later than the thump.
    p.booth(m,-22.,1.081,.39,[(89,-22.)],width=2370,focus=[(1,-2),(30,0),(78,-1),(85,-10),(92,-1),(129,-2)])
    p.spray(m,-24.,-.33,[(1,0),(17,-2),(55,-1),(80,-5),(91,-16),(125,-6)],108,1.46)
    p.air(m,-24.,.47,[(1,0),(59,-2),(79,0),(90,-13),(126,-6)],top=421)
    p.droplet(m,8,-23.,.54,1.56,send=.54)
    p.pick(m,"intake",13,-16.,-.07,.345,.241,.152,1.21,.29,102,3575)
    p.pick(m,"dry",17,-10.5,.06,.275,.075,.21,.97,.31,170,3260)
    p.draught(m,18.2,.29,-9.,.01,2813,1834,drag=.53,send=.31)
    p.draught(m,19,.47,-13.,.09,1413,658,drag=.46)
    p.pick(m,"catch",21,-10.,-.08,2.145,.12,.43,.83,.3,124,2600)
    p.cloth(m,30,.53,-15.,.12,"twill",fold=.62)
    p.pick(m,"coat",32,-17.,.13,.34,.25,.51,.92,.22)
    p.hit(m,32,"hide",-19.,.1,.97,damp=.52,sharp=.38)
    p.pick(m,"wearyworker",66,-12.,.01,9.225,.239,.36,1.03,.15,214,4870)
    p.cloth(m,68,.44,-18.,-.13,"wool",fold=.21)
    p.knockdown(m,83,-9.,-.64,1.65,send=.64)
    p.pick(m,"roof",85,-15.,-.52,.49,.084,1.31,.72,.69,46,820)
    p.hit(m,89,"frame",-16.,.18,.83,damp=.69,send=.24)
    p.spill(m,90,.81,44,-15.,-.45,273,1600,width=.53,peak=.15,material="chips")
    p.grit(m,100,.68,-14.,-.23,.86)
    p.hit(m,104,"hide",-16.,.18,.93,sharp=.75)
    p.cloth(m,114,.37,-16.,.03,"wool")
    m.add(119,edge(m.noise(.87,42,126),.18,.45),-19.,.38,.29)
    m.space(.77,.032,.38,2505)


def sy_sweating(m):
    # The cup hangs empty. No continuous water even when he reaches for it.
    p.booth(m,-26.,.906,.53,focus=[(1,0),(29,-4),(45,-7),(60,0),(123,-2),(150,-2)])
    p.air(m,-20.,-.28,[(1,-1),(28,-2),(44,-6),(57,-2),(72,-3),(99,0),(117,-2),(150,-1)],top=293,wash=1390)
    p.pick(m,"wheel",8,-20.,-.54,.27,.14,.32,.706,.36,470,3047)
    p.hit(m,18,"brass",-15.,-.26,.81,damp=.69)
    p.pick(m,"leather",18,-17.,-.09,.345,.18,.34,1.23,.12)
    p.hit(m,26,"frame",-13.,-.31,.96,damp=.83,sharp=.64)
    p.hit(m,26.43,"tin",-23.,-.29,1.12,damp=.67,sharp=.44)
    p.pick(m,"enamel",26.45,-11.,-.24,.09,.082,.34,1.12,.38,217,5160)
    p.pick(m,"chain",35,-17.,-.32,1.03,.123,.18,1.39,.19,142,4571)
    p.droplet(m,45,-16.,-.56,1.16,deep=.49,send=.38)
    p.spill(m,45,.123,9,-22.,-.49,174,1471,peak=.23,send=.31,material="water")
    p.pick(m,"twill",62,-13.,.19,.76,.47,.26,.91,.17)
    p.cloth(m,70,.68,-20.,.28,"linen",fold=.32)
    # A cluster under the stretched awning, unlike the single crossing fly.
    for f,base,pan in [(77,332.,.42),(80,343.,.04),(83,357.,-.3)]:
        t=secs(.94)
        pulse=.31+.55*np.sin(t*26.4+pan*5.7)**2
        v=base*(1.+.031*np.sin(t*32.+pan*4.)+.013*np.cos(t*83.))
        phase=TAU*np.cumsum(v)/SR
        y=(.34*np.sin(phase*2.)+.82*np.sin(phase*4.)+.47*np.sin(phase*5.))*pulse*p.grain(m,t,.043)
        m.add(f,edge(y,.21,.37),-36.,pan,.034)
    p.cloth(m,99,.51,-17.,.24,"twill",fold=.38)
    p.pick(m,"pant",117,-15.,.16,2.71,.22,.211,.863,.16,129,2746)
    p.pick(m,"wearyworker",126,-15.,.11,.52,.21,.22,.91,.17)
    p.pick(m,"passingsteps",142,-13.,.14,7.625,.224,.38,.88,.17,118,4220)
    m.space(.35,.012,.34,2770)


def sy_pulm_fibrosis(m):
    # From behind the rail the runner is a soft shape until the last stride.
    p.booth(m,-25.,.81,-.21,width=2269)
    p.air(m,-22.,-.18,[(1,-1),(24,0),(51,-2),(93,-3),(124,-6),(159,-5)],top=246)
    for f,drip,k in [(2,-16.,1.08),(8,-21.,.94),(34,-20.,1.03),(49,-23.,1.18),(88,-20.,1.01)]:
        p.droplet(m,f,drip,.55,k,send=.46)
    p.pick(m,"pant",21,-21.,-.18,.35,.21,.56,.817,.72,133,1519)
    p.string(m,22,1.3,-28.,-.67,168,17,send=.69)
    for j,(f,db,x,k) in enumerate([(25,-25.,.04,.88),(39,-19.,-.14,.77),(54,-15.,.17,1.06),
                                     (68,-14.,-.1,.98),(80,-14.,.03,.84),(90,-11.,-.07,1.11)]):
        p.pick(m,"passingsteps",f,db,x,(1.15,2.27,3.35,4.515,5.555,6.61)[j],
               .126,.258,k,.71-j*.096,52,1170+j*655)
        if j in (1,3,5):
            p.spill(m,f,.192,13,db-7.,x,287,2293,material="water")
    p.creak(m,54,.24,-18.,.13,146,312)
    p.string(m,78,.73,-22.,.57,249,-28,send=.42)
    p.cloth(m,94,.29,-17.,.29,"twill",fold=.52)
    p.pick(m,"stumble",109,-13.,-.013,.91,.35,.34,.79,.25,68,2077)
    p.cloth(m,109,.34,-17.,-.18,"sand",fold=.41)
    p.pick(m,"strap",117,-17.,.1,.63,.23,.31,.86,.32,152,3086)
    p.pick(m,"satchel",123,-11.,.58,.255,.09,.29,1.09,.21,83,2630)
    p.hit(m,123,"rail",-21.,.54,.84,damp=.39,sharp=.51,send=.49)
    p.pick(m,"leather",124,-15.,.44,1.785,.128,.27,.849,.21)
    p.cloth(m,143,.815,-16.,.47,"wool",fold=.36)
    p.pick(m,"shiver",143,-12.,.05,1.55,.419,.339,.923,.13,115,3100)
    p.creak(m,151,.524,-21.,.53,180,141,send=.35)
    p.pick(m,"pant",164,-11.,-.14,1.06,.17,.31,.93,.21,106,3166)
    m.space(.64,.018,.45,2390)


def sy_systemic_inf(m):
    # A loose flag in the top right corner. The loop and the operator's
    # winding hand go in opposite directions as the box loses purchase.
    p.booth(m,-25.,.947,-.55,[(124,-17.)],width=2181,
            focus=[(1,0),(94,-2),(111,-5),(126,0),(139,-10)])
    p.air(m,-23.,.56,[(1,-1),(36,-6),(66,-2),(89,0),(118,-4),(131,-10)],top=391)
    p.creak(m,1,.45,-18.,-.57,389,517,grain_rate=.011)
    p.string(m,7,.382,-24.,-.49,340,18)
    p.cloth(m,12,.528,-16.,.19,"wool",fold=.38)
    p.pick(m,"strap",30,-17.,.12,1.185,.25,.26,.93,.34,286,3102)
    p.pick(m,"passingsteps",31,-15.,-.075,16.165,.117,.22,.71,.45,70,1900)
    p.step(m,44,-14.,.04,.77,"wet",sole=2,depth=.45)
    p.pick(m,"stumble",64,-14.,-.16,.335,.14,.46,1.086,.45,62,2941)
    p.pick(m,"wearyworker",70,-17.,-.04,5.18,.216,.234,1.13,.33)
    p.hit(m,86,"brass",-15.,.56,.74,damp=.59,send=.26)
    p.hit(m,87.36,"click",-16.,.51,.81)
    p.pick(m,"keychain",86,-19.,.45,4.45,.169,.46,.92,.3,281,5226)
    p.cloth(m,98,.404,-16.,.02,"canvas")
    p.pick(m,"leather",104,-14.,-.28,1.785,.242,.36,.77,.19)
    p.creak(m,103,.34,-17.,-.29,225,316,grain_rate=.016)
    p.hit(m,112,"rail",-11.,.52,.695,damp=.61,sharp=.44)
    p.hit(m,112.63,"hide",-14.,.31,1.05)
    p.cloth(m,116,.216,-11.,.22,"canvas",fold=.46)
    p.pick(m,"coat",116,-13.,.18,2.365,.11,.12,.817,.087)
    p.pick(m,"crank",124,-12.,-.36,3.025,.213,.33,1.33,.211)
    p.hit(m,125,"frame",-13.,-.18,1.31,damp=.69,send=.152)
    p.hit(m,134,"panel",-10.,-.28,.822,damp=.61,sharp=.73,send=.1)
    p.grit(m,134,.32,-13.,-.19,1.132,send=.14)
    m.space(.537,.023,.38,3130)


def ab_risen(m):
    # No running from the opening. From the low lip all we hear is the dark
    # underneath it and a few loose grains crossing the bags. At the end
    # the operator takes the weight of the camera against his own ribs.
    p.booth(m,-26.,.754,.16,[(123,-23.5),(181,-18.)],lamp=-30.,width=1804,
            focus=[(1,0),(60,-3),(102,-2),(129,-10),(168,-4),(179,0),(192,-9)])
    p.air(m,-25.,.24,[(1,-2),(34,-8),(52,-5),(77,-1),(136,-5),(177,-4),(192,0)],bass=47,top=176,wash=670)
    for f,k,db,x in [(3,.79,-17.,-.48),(19,.852,-21.,-.42),(28,.911,-24.,-.46),(72,.825,-24.,-.46)]:
        p.droplet(m,f,db,x,k,deep=.62,send=.72)
    p.pick(m,"chair",14,-20.,-.53,.83,.24,.49,.68,.81,64,1630)
    p.pick(m,"leather",32,-16.,-.19,.545,.32,.48,.892,.32,131,3260)
    p.grit(m,32,.33,-21.,-.23,1.014)
    p.hit(m,40,"hide",-21.,-.13,.921,damp=.43,sharp=.35)
    p.hit(m,43,"hide",-15.,-.14,.86,damp=.79,sharp=.52)
    p.cloth(m,46,.51,-18.,-.24,"hemp",fold=.26)
    p.spill(m,54,.395,36,-19.,-.12,136,2840,peak=.29,material="chips")
    p.pick(m,"sleeve",66,-15.,.41,1.035,.19,.47,.843,.24)
    p.hit(m,66,"hide",-17.,.39,.831,damp=.76)
    p.pick(m,"strap",77,-21.,.29,1.185,.6,.38,.923,.16,177,1900)
    p.pick(m,"passingsteps",88,-14.,-.01,4.515,.29,.32,.61,.55,72,1746)
    p.creak(m,88,.51,-19.,-.28,136,153,grain_rate=.013)
    p.pick(m,"wearyworker",97,-19.,-.16,3.265,.22,.3,.77,.54,91,1780)
    p.cloth(m,103,.391,-19.,-.28,"leather",fold=.34)
    p.pick(m,"leather",109,-18.,.36,1.785,.249,.38,.88)
    p.hit(m,123,"frame",-20.,-.27,.873,damp=.66,sharp=.43,send=.24)
    p.pick(m,"intake",120,-18.,-.06,.515,.317,.187,.648,.43,177,2381)
    p.pick(m,"wearyworker",131,-8.,.03,7.05,.18,.55,.795,.35,72,3780)
    p.cloth(m,148,.52,-18.,-.43,"wool",fold=.46)
    p.pick(m,"strapfall",154,-13.,-.26,1.845,.21,.302,.84,.23)
    p.hit(m,161,"hide",-15.,.38,.892,damp=.68,sharp=.47,send=.26)
    p.spill(m,161,.273,27,-18.,.39,294,1768,width=.067,send=.24)
    p.pick(m,"winded",164,-16.,.01,1.965,.233,.365,.862,.19,126,3200)
    p.cloth(m,171,.35,-17.,.21,"leather",fold=.77)
    p.hit(m,176,"hide",-11.,.02,.69,damp=1.28,sharp=.54,send=.071)
    p.pick(m,"land",176,-10.,-.05,1.30,.12,.27,.864,.24,38,1908)
    p.pick(m,"crank",181,-15.,-.37,1.325,.073,.21,.937,.224)
    p.hit(m,183,"frame",-14.,-.12,.78,damp=.82,sharp=.53)
    p.hit(m,192,"brass",-23.,.43,.718,damp=.77)
    p.pick(m,"keychain",192,-14.,.42,2.59,.131,.37,1.16,.268,275,5897)
    p.hit(m,193.2,"frame",-16.,.41,1.03,sharp=.74,send=.53)
    m.space(.762,.019,.46,2780)


def ab_horde(m):
    # Three pursuers resolve at three distances. Unlike Hive, no coordinated
    # drill. His heavy, irregular left foot keeps falling between theirs.
    p.booth(m,-23.,.976,.59,[(84,-23.),(112,-26.)],width=2700)
    p.air(m,-20.,-.31,[(1,-2),(22,-4),(60,0),(81,-3),(91,-11),(113,-3),(136,0),(183,-5)],top=553,wash=2760)
    p.pick(m,"passingsteps",14,-14.,-.23,6.61,.22,.41,.691,.39,76,2390)
    p.hit(m,14,"plank",-17.,-.21,.817,send=.491)
    for f,x,mark,k in [(31,.03,14.71,.97),(34,.45,15.25,.834),(39,-.42,16.94,.746)]:
        p.pick(m,"passingsteps",f,-17.,x,mark,.083,.207,k,.54,113,2060)
    p.pick(m,"passingsteps",45,-13.,-.26,3.35,.19,.29,.781,.32)
    p.pick(m,"twill",52,-18.,-.23,.76,.41,.28,.95,.31,184,2861)
    p.pick(m,"wearyworker",57,-12.,-.09,4.52,.31,.35,1.157,.623,159,3002)
    p.pick(m,"passingsteps",61,-19.,.31,15.25,.67,1.48,.859,.58,108,2398)
    p.pick(m,"chain",73,-21.,.42,3.155,.19,.69,.91,.32,402,3218)
    # Through the low camera. The toe glances off a hollow canister
    # before a board splits under the heel. The metal lands twice.
    p.step(m,88,-15.,.29,.97,"plank",depth=.34,sole=4)
    p.pick(m,"case",94,-14.,-.38,.16,.086,.254,1.031,.21,147,3726)
    p.hit(m,94.21,"tin",-19.,-.41,.728,damp=.59,sharp=.51,send=.31)
    p.spill(m,95,.31,48,-19.,-.24,281,2096,width=.21)
    p.hit(m,96,"panel",-13.,-.18,1.12,damp=.71,sharp=.8)
    p.pick(m,"check",96,-14.,-.12,.97,.061,.39,.796,.34)
    p.pick(m,"buckles",97,-17.,-.39,.38,.203,.397,1.04,.23)
    p.pick(m,"passingsteps",101,-14.,.29,1.15,.15,.74,1.39,.28)
    p.pick(m,"earthenware",105,-15.,-.51,.875,.078,.129,.873,.26,83,3254)
    p.hit(m,105.13,"tin",-18.,-.51,.736,damp=.44,sharp=.71)
    p.hit(m,105.06,"stone",-17.,-.51,.792,damp=.51,sharp=.31)
    p.spill(m,105.71,.173,35,-21.,-.53,281,2167,width=.15)
    p.hit(m,110.11,"tin",-20.,-.55,.742,damp=.29,sharp=.56)
    p.hit(m,110.27,"stone",-20.,-.54,.932,damp=.61,sharp=.31)
    p.cloth(m,116,.387,-16.,.13,"wool")
    p.pick(m,"chair",129,-15.,-.44,1.07,.54,.494,.64,.21,90,2958)
    p.creak(m,125,.51,-18.,-.28,96,169,grain_rate=.025)
    p.pick(m,"pant",138,-16.,.17,2.71,.258,.479,.92,.3)
    p.pick(m,"passingsteps",144,-20.,.38,15.005,.31,2.03,1.025,.64,155,2160)
    p.pick(m,"lock",151,-15.,.09,.285,.22,.49,.72,.46)
    p.creak(m,152,.87,-20.,.27,371,274,grain_rate=.014)
    p.cloth(m,173,.49,-16.,.35,"twill")
    p.pick(m,"knock",181,-12.,-.19,.305,.16,.27,1.185,.36)
    p.hit(m,181,"frame",-14.,-.23,.97,damp=.83,send=.53)
    p.pick(m,"spring",186,-11.,-.11,.245,.11,.21,.84,.43)
    p.hit(m,186.43,"rail",-16.,-.09,.71,damp=.56,sharp=.72,send=.51)
    p.pick(m,"slam",193,-9.,.21,.375,.091,.28,.91,.68,57,3424)
    p.hit(m,193,"panel",-13.,.19,.943,damp=.75,sharp=.82)
    p.hit(m,195.1,"plank",-16.,-.13,1.164,damp=.61)
    p.spill(m,193,.38,36,-17.,-.04,518,2353,material="chips",send=.52)
    p.pick(m,"pant",198,-13.,-.15,.35,.18,.235,1.053,.23)
    m.space(.515,.021,.43,3420)


SCENES={f.__name__:f for f in (sy_haemophilia,sy_sneezing,sy_sweating,sy_pulm_fibrosis,sy_systemic_inf,ab_risen,ab_horde)}
