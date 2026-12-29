"""Handlines and movement through the front positions.
All cue numbers here are 30 Hz acting frames, before the projector gate.
"""
import numpy as np
from field8 import TAU, SR, secs, edge, band, scale
import sound_archive8_practical as p


def cord(m, f, db, pan, length, tension, pressure=1., send=.31):
    """Hemp moving through an eye. Distinct strands fretting as the line stops."""
    t=secs(length)
    phase=t/length
    rate=73.*(1.-.843*phase**1.47)*p.grain(m,t,.038,.45)
    slubs=np.cumsum(rate)/SR
    knocks=np.diff(slubs.astype(int),prepend=0)
    knock=knocks*m.rng.lognormal(0.,.43,len(t))
    h=secs(.042)
    # Lacings damp the wood far more than the high rub of the metal eye.
    bump=(np.sin(h*TAU*163*tension)+.71*np.sin(h*TAU*195*tension)
          +.31*np.sin(h*TAU*496*tension)+.18*np.sin(h*TAU*1211))*np.exp(-129*h)
    n=1<<(len(t)+len(h)-1).bit_length()
    body=np.fft.irfft(np.fft.rfft(knock,n)*np.fft.rfft(bump,n),n)[:len(t)]
    body+=m.noise(length,149,3098)*np.maximum(.14,np.cos(TAU*slubs))*.97
    body=band(body,80,2170)*p.grain(m,t,.046,.68)
    m.add(f,edge(body,length*.19,length*.29),db,pan,send)
    p.cloth(m,f+length*10.,length*1.32,db-6,pan,"hemp",send=send,fold=.34)
    if pressure>.6:
        p.creak(m,f+length*6.,length*.82,db-6.,pan,432.*pressure,706.*pressure,grain_rate=.01,send=send)


def sy_nausea(m):
    # Close to the eyelet on his left. The grunt starts behind the fingers
    # and reaches us without the muffling of the glove on the second heave.
    p.booth(m,-23.,.889,.35,[(92,-26.)],width=2186,
            focus=[(1,0),(48,-2),(67,-3),(92,-2),(103,0),(149,-1)])
    p.air(m,-21.,-.31,[(1,-4),(37,-8),(58,-3),(81,-6),(106,0),(123,-2),(150,-1)],top=275,wash=1346)
    p.spray(m,-23.,.31,[(1,-2),(32,0),(48,-1),(83,-6),(99,-3),(132,-5),(150,-3)],161,.82)
    for f in [3.,7.8,14.5,23.9,28.3,47.4,76.,115.8,117.4,130.]:
        p.hit(m,f,"tin",m.rng.uniform(-31.,-23.),-.57,.69,damp=.72,sharp=.26,send=.48)
    cord(m,1,-24.,.59,.34,.72,.56)
    p.pick(m,"oldporter",16,-16.5,-.08,14.175,.188,.147,.853,.17,92,1510)
    p.spill(m,15,.166,19,-26.,-.06,89,639,material="water",width=.02,send=.11)
    p.pick(m,"sleeve",31,-14.,-.31,1.035,.31,.319,1.03,.16)
    p.pick(m,"wearyworker",39,-15.5,-.21,5.556,.129,.142,1.061,.16,173,2191)
    p.pick(m,"leather",44,-14.,.36,.345,.136,.28,1.21,.18)
    p.hit(m,44,"hide",-12.,.31,.753,sharp=.21,damp=.65)
    p.spill(m,44,.152,23,-21.,.29,443,2889,material="water",width=.07)
    cord(m,49,-13.,.44,.412,.99,.912)
    p.pick(m,"wearyworker",66,-10.5,-.11,6.045,.24,.26,1.094,.29,138,2410)
    p.draught(m,64.,.43,-16.,-.08,572,1192,drag=.82)
    p.cloth(m,73,.45,-18.,-.13,"wool")
    p.pick(m,"wearyworker",81,-10.,.07,.205,.165,.324,.932,.332,93,2970)
    cord(m,79,-18.,.49,.41,1.13,1.13)
    p.hit(m,90,"plank",-11.,.51,1.094,damp=1.33,sharp=.68,send=.52)
    p.pick(m,"buckles",90.46,-13.,.57,.38,.132,.211,.78,.36,212,2961)
    p.hit(m,91.61,"rail",-16.5,.53,1.087,damp=.76,sharp=.47)
    p.string(m,91.7,.52,-18.,.33,119.,-16.,send=.26)
    p.pick(m,"passingsteps",96,-12.,-.34,1.63,.18,.37,.89,.32,79,2503)
    p.pick(m,"splash",96.4,-16.,-.32,.56,.17,.25,1.12,.22,204,4220)
    p.step(m,102,-18.,.17,.81,"wet",toe=.112)
    p.pick(m,"yardcalls",111,-19.,-.56,9.265,.264,.67,.939,.85,222,1368)
    p.pick(m,"twill",127,-15.,-.02,.185,.144,.38,.751,.17)
    cord(m,127,-19.,.46,.321,1.114,.54)
    p.droplet(m,142,-18.,.39,1.04,deep=.23)
    p.spill(m,142,.074,17,-20.,.39,132,2063,material="water")
    m.space(.46,.017,.41,2774)


def sy_vomiting(m):
    # A porch keeps the wind out of the cook's hair. We still hear rain
    # landing in the folds of the fly, and the pot on the stove behind him.
    p.booth(m,-22.5,.966,-.43,[(50,-21.)],width=2348)
    p.spray(m,-24.,.47,[(1,-2),(20,0),(42,-8),(78,-4),(101,0),(118,0),(150,-2)],283,.69)
    p.air(m,-25.,.57,[(1,-2),(21,-3),(36,-7),(95,-5),(116,-1),(150,0)],top=333)
    p.draught(m,1,.87,-25.,-.35,1765,2175,drag=.79)
    p.draught(m,69,1.44,-24.,-.46,2640,1042,drag=.61)
    p.arc(m,2,3.94,-26.,-.42,260,2854,24,shade=.28)
    p.pick(m,"wearyworker",7,-17.,.04,4.52,.156,.302,.89,.19,97,1714)
    p.pick(m,"sugarcube",18,-18.,-.34,.305,.132,.39,.939,.33)
    p.pick(m,"winded",29,-14.,.09,.23,.17,.17,1.082,.17)
    p.pick(m,"throat",34,-12.,.03,.265,.123,.145,.81,.29,129,2993)
    p.pick(m,"coat",34,-15.,-.15,.34,.23,.29,1.06,.22)
    p.hit(m,34.65,"tin",-18.,.31,.832,damp=.75)
    p.pick(m,"winded",44,-14.5,.04,.60,.16,.128,.931,.19,121,3033)
    p.hit(m,48,"plank",-12.,-.52,1.121,damp=.91,sharp=.69)
    p.pick(m,"leather",48,-14.,-.49,.345,.119,.233,1.06,.18)
    # His breath hits a second time off the inside of the enamel bowl.
    p.pick(m,"wearyworker",51,-10.,.04,7.05,.156,.467,.881,.24,120,3615)
    p.pick(m,"wearyworker",51.16,-17.,-.1,7.05,.156,.467,.886,.22,322,1051)
    p.pick(m,"tea",62,-13.,.01,.425,.251,.293,1.19,.29,173,4344)
    p.spill(m,60.4,.35,37,-16.,-.02,497,1686,material="water",peak=.13)
    p.hit(m,62.3,"tin",-22.,.07,.674,damp=.53,sharp=.23)
    p.pick(m,"winded",75,-13.5,.06,1.965,.285,.367,.92,.43,221,2750)
    p.cloth(m,86,.49,-19.,.22,"twill")
    p.pick(m,"enamel",92,-11.,-.08,.09,.087,.32,.83,.38)
    p.hit(m,92,"plank",-15.,.01,.923,sharp=.44)
    p.hit(m,92.3,"tin",-17.,-.03,.811,damp=.82,sharp=.67)
    p.pick(m,"earthenware",93,-17.5,-.04,2.305,.192,.355,.872,.19,91,1750)
    p.pick(m,"earthenware",96,-15.,.54,.875,.178,.462,1.057,.41)
    p.pick(m,"winded",107,-14.,.09,3.27,.34,1.08,.891,.37,176,3209)
    p.pick(m,"yardcalls",130,-22.,-.64,1.13,.295,.72,1.086,.87,251,1172)
    p.pick(m,"catchdry",142,-20.,.03,.475,.091,.099,.87,.21,112,871)
    p.spill(m,140.8,.109,13,-24.,.02,168,653,material="water",width=.04)
    p.droplet(m,144,-22.,-.22,.89,deep=.37)
    m.space(.524,.014,.46,2818)


def sy_diarrhoea(m):
    # A man leaves the ration line. Stay behind him on the boards. The
    # further he gets from us, the less of the landing toe we can hear.
    p.booth(m,-23.,1.022,.38,[(43,-17.),(94,-22.)],width=2421,focus=[(1,-2),(43,-6),(113,-3),(145,-1),(180,0)])
    p.spray(m,-23.,-.32,[(1,-2),(26,0),(54,-4),(82,-6),(125,-3),(147,-2),(179,-3)],90,1.214)
    p.air(m,-24.,.47,[(1,-3),(31,-2),(96,-6),(127,-3),(169,0)],top=274,wash=1350)
    p.hall(m,1,3.4,-20.,-.46,9.17,tone=.931,send=.54,bounds=(173,1987),
           focus=[(1,-4),(22,0),(39,-1),(64,-6),(95,-14)],rise=.053)
    p.hit(m,1.32,"tin",-16.,-.52,.922,damp=.53,sharp=.34,send=.48)
    p.pick(m,"tins",4.5,-18.,-.56,1.08,.166,.141,.889,.58,218,2475)
    p.pick(m,"recover",12,-14.,.15,.76,.197,.239,1.143,.16,159,3747)
    p.draught(m,15,.45,-15.,.03,219,79,drag=.8,send=.04)
    p.pick(m,"sleeve",14,-14.,.26,2.115,.318,.294,.948,.18)
    p.pick(m,"wearyworker",20.5,-13.,.16,6.045,.149,.227,.907,.31,136,2278)
    p.pick(m,"leather",28,-13.,.05,.345,.166,.361,1.129,.24)
    p.pick(m,"keychain",30,-16.,.04,3.025,.174,.193,.817,.28,210,4170)
    p.cloth(m,38,.52,-14.,-.21,"wool",fold=.43)
    p.hit(m,28,"frame",-15.,-.31,.939,damp=.71,sharp=.36)
    p.pick(m,"twill",31,-17.,-.24,.185,.131,.29,.883,.21)
    p.pick(m,"winded",44,-16.,-.12,1.03,.234,.298,.981,.34,107,3422)
    # Off his left foot and over the loose board.
    for f,mark,az,db,k,sole,level in [
            (54,14.71,.13,-13.,.953,3,.33),(75,15.25,-.06,-12.,.829,0,.32),
            (96,16.165,-.11,-14.,.877,5,.35),(116,17.345,-.1,-13.,.921,1,.47),
            (135,15.005,.08,-15.,.866,4,.51),(153,15.88,-.08,-16.,.942,2,.56),
            (171,16.94,.09,-18.,.823,3,.64)]:
        p.pick(m,"passingsteps",f-.42,db,az,mark,.127,.136,k,level,72,3430-11*f)
        p.step(m,f,db-1.,az,k,"wet",sole=sole,toe=.071,depth=level)
    p.pick(m,"coat",62,-16.,.08,2.54,.193,.331,.921,.37)
    p.pick(m,"strap",79,-17.,.02,.63,.276,.29,1.129,.38,129,2630)
    p.creak(m,52,.25,-16.,.13,371,143,grain_rate=.009)
    p.hit(m,55,"panel",-12.,.19,.91,damp=1.17,sharp=.36,send=.39)
    p.pick(m,"splash",56,-20.,.12,.495,.075,.245,.916,.25)
    p.pick(m,"wetclay",58,-17.,.16,14.71,.172,.278,1.113,.28)
    p.spill(m,55,.439,71,-14.,-.11,414,2281,width=.47,material="water")
    p.hit(m,75.42,"panel",-13.,-.12,1.08,damp=.85,sharp=.41)
    p.spill(m,75,.354,53,-17.,-.16,530,2784,width=.32,material="water")
    p.cloth(m,95,.56,-15.,-.25,"canvas",send=.16,fold=.28)
    p.pick(m,"passingsteps",110,-18.,-.48,2.27,.17,.31,.791,.38,72,1739)
    p.pick(m,"winded",127,-18.,.05,3.27,.274,.51,.912,.53,136,1732)
    p.pick(m,"buckles",141,-20.,-.09,.38,.116,.41,.94,.59,98,1960)
    p.hit(m,160,"hide",-13.,-.07,.965,sharp=.58,damp=.57,send=.42)
    p.hit(m,160.1,"panel",-13.,-.11,.851,damp=.77,sharp=.36,send=.46)
    p.pick(m,"hinge",164,-15.,-.25,.705,.128,.411,1.23,.52,218,2760)
    p.creak(m,162.5,.372,-18.,-.17,483,829,grain_rate=.011,send=.48)
    p.pick(m,"clunk",177.82,-14.,-.16,.72,.14,.22,.763,.53,108,2151)
    p.hit(m,178,"plank",-12.,-.23,.854,sharp=.49,damp=.67,send=.44)
    m.space(.51,.019,.49,2553)


def passing(m, f, db, length, side, high, low):
    """Rush of air overhead, heard as an intermittent, moving whine."""
    t=secs(length)
    x=t/length
    air=m.noise(length,210,2780)
    drift=p.grain(m,t,.029,.07)
    y=np.zeros_like(t)
    freq=high+(low-high)*np.power(x,.723)
    for hz in np.geomspace(low*.82,high*1.09,17):
        banded=band(air,hz*.904,hz*1.078,n=14)
        y+=banded*np.exp(-((freq*drift-hz)/276.)**2)
    y=scale(y)*p.grain(m,t,.036,.61)+.421*air
    sweep=side*(-.66+1.24*x)
    z=y[:,None]*np.sqrt(np.stack((1.-sweep,1.+sweep),axis=1))
    m.add(f,edge(z,.36*length,.54*length),db,0.,.38,length*.40)


def sy_hypersens(m):
    # Darkness, a glass lantern on a lash and the high wind across a cable.
    # The arc lamp's generator is out of shot. There is no sound of light.
    p.air(m,-20.,.27,[(1,-1),(26,-5),(41,-3),(59,0),(80,-7),(107,-5),(117,-2),(147,-1),(168,-5)],
          bass=55,top=247,wash=1143)
    p.hall(m,1,m.duration,-25.,.59,1.219,pickup="booth",tone=.596,send=.76,
           bounds=(71,591),focus=[(1,-5),(33,0),(79,-2),(112,-6),(141,-2),(167,-4)],rise=.085,fall=.145)
    # Short runs of unstable friction, well above the wind but very faint.
    t=m.clock
    gust=.28+.72*p.grain(m,t,.083,.68)
    wind=m.noise(m.duration,190,1131)
    tones=band(wind,371,435,n=22)+.71*band(wind,592,673,n=22)
    strength=p.level(t,[(1,-6),(17,-10),(46,-3),(61,0),(67,-6),(91,-16),(118,-9),(138,-3),(155,-1),(176,-11)])
    m.add(1,edge(tones*gust*strength,.254,.435),-24.,-.52,.52)
    cord(m,4,-18.,-.45,.57,.938,.71)
    p.pick(m,"sleeve",16,-15.,.18,.86,.397,.52,1.04,.31)
    p.pick(m,"wearyworker",15,-14.,.02,4.52,.153,.217,1.04,.34,131,2360)
    p.pick(m,"chain",33,-23.,-.37,3.155,.153,.16,1.08,.25)
    passing(m,40,-21.,.819,-1,1916,1357)
    p.pick(m,"winded",46,-17.,.11,.6,.173,.092,.83,.17,146,2636)
    p.hit(m,49,"hide",-15.,.12,.762,damp=.51,sharp=.16,send=.13)
    p.knockdown(m,57,-12.,.59,1.36,send=.39)
    p.pick(m,"buckles",58.1,-13.,-.38,.38,.096,.321,1.074,.31)
    p.hit(m,59.1,"glaze",-18.,-.37,.71,damp=.75,send=.32)
    p.spill(m,61,.747,136,-16.,-.32,294,2123,width=.39)
    p.cloth(m,64,.48,-16.,.03,"wool",fold=.41)
    p.pick(m,"coat",70,-16.,.03,1.26,.241,.34,1.161,.14)
    p.pick(m,"shudder",79,-15.,.07,1.75,.282,.226,.873,.31,133,1956)
    p.pick(m,"wince",99,-16.,.09,.685,.16,.191,.747,.24,129,1884)
    p.draught(m,98,.373,-19.,.17,713,413,send=.21)
    p.pick(m,"coat",107,-16.,-.08,2.54,.212,.33,.939,.29)
    p.cloth(m,114,.22,-16.,.11,"wool",fold=.52,send=.15)
    p.hit(m,116,"hide",-18.,.04,.883,damp=.37,sharp=.15,send=.13)
    passing(m,119,-17.,.592,1,1127,582)
    p.pick(m,"sleeve",135,-17.,-.11,1.79,.228,.387,1.181,.37)
    p.knockdown(m,125,-10.,-.49,1.49,send=.48)
    p.pick(m,"passingsteps",127,-13.,-.28,3.35,.113,.284,.814,.25,141,2615)
    p.hit(m,129,"panel",-11.,.34,.823,damp=1.037,sharp=.46)
    p.pick(m,"chain",137,-13.,-.34,1.03,.083,.263,1.031,.29)
    p.hit(m,137.4,"glaze",-16.,-.33,.71,damp=.84)
    p.spill(m,129,.638,32,-17.,-.42,207,1564,material="chips",width=.32)
    p.pick(m,"shudder",159,-13.,.02,2.475,.251,.553,.931,.29,138,2215)
    p.cloth(m,163,.314,-19.,.04,"wool",fold=.52)
    m.space(.69,.019,.38,2414)
    # Ear pressure blunts both the high end and the reflected sound.
    # The little machine is in another place entirely.
    clear=p.level(t,[(1,0),(61,0),(74,-21),(90,-20),(110,0),(130,0),(146,-8),(164,-6),(176,-4)])[:,None]
    m.track=m.track*clear+band(m.track,67,769,n=3)*.706*(1.-clear)
    left=band(wind,659,706,n=21)
    fade=p.level(t,[(1,-60),(135,-60),(147,-8),(159,0),(179,-8)])
    m.add(1,edge(left*fade,.34,.18),-25.,.13,.0)
    p.booth(m,-23.,.768,-.31,width=2140,focus=[(1,-3),(46,-1),(80,0),(111,-5),(152,-1),(180,-3)])


def seam(m, engage, release, db, pan):
    """Twisted thread at a nail. Tightening increases pitch and attack rate."""
    t=secs((release-engage)/30.)
    q=(t/t[-1])
    pull=q**.81*p.grain(m,t,.066,.52)
    phase=np.cumsum(19.+77*pull**1.7)/SR
    y=m.noise(t.size/SR,472,3537)
    click=.16+np.maximum(0.,np.cos(TAU*phase))**7
    y=y*click*pull+p.grain(m,t,.014,.81)*.29*band(y,263,1257)*pull
    m.add(engage,edge(y,.12,.037),db,pan,.17)
    p.hit(m,release,"hide",db+1.,pan,1.37,damp=.58,sharp=.79,send=.16)
    p.arc(m,release-.95,.073,db-3.,pan,825,5724,746,send=.18,shade=.39)
    p.string(m,release+.18,.094,db-10.,pan,363.,29.,send=.08)
    p.pick(m,"leather",release+2.,db-1.,pan,.345,.107,.266,1.27,.29)


def sy_tumours(m):
    # His left step doesn't have the weight of the other. Only on the
    # reverse can the camera hear the two loose ends flapping on his coat.
    p.booth(m,-22.,.926,.31,[(88,-18.)],width=2540,
            focus=[(1,-1),(67,0),(87,-1),(91,-5),(139,-4),(179,-1)])
    p.air(m,-21.,-.34,[(1,-3),(23,-1),(43,-4),(69,0),(84,-4),(121,-7),(143,-3),(177,-1)],
          top=372,wash=1579)
    t=secs(1.84)
    buzz=TAU*np.cumsum(245.+13.*np.sin(13.73*t)+8.*np.cos(32.7*t))/SR
    wing=np.sin(3*buzz)+.53*np.sin(5.01*buzz)+.64*np.sin(6*buzz)
    m.add(1,edge(wing*p.grain(m,t,.058),.42,.97),-34.,-.51,.11)
    p.pick(m,"passingsteps",3,-15.,.18,4.515,.145,.344,.873,.36,76,1637)
    p.hit(m,3.2,"plank",-13.,.22,.764,sharp=.32)
    p.pick(m,"sleeve",23,-15.,-.04,1.035,.277,.34,.916,.24)
    p.pick(m,"soles",31,-14.,-.06,.17,.16,.365,.857,.39,49,2091)
    p.pick(m,"wearyworker",32,-15.,.08,3.94,.181,.164,.954,.21,121,2060)
    p.pick(m,"leather",38,-14.,.31,.345,.099,.262,1.171,.21)
    p.hit(m,38.47,"rail",-17.5,.27,.78,damp=.58,sharp=.35)
    p.hit(m,52,"panel",-14.,.37,.963,sharp=.21)
    p.creak(m,53,.315,-16.,.34,285,179,grain_rate=.024,colour=1475)
    seam(m,55,68,-17.,-.08)
    p.pick(m,"twill",70,-14.,.13,.185,.139,.326,.91,.25)
    p.pick(m,"soles",81,-12.,.09,2.73,.15,.33,.914,.32)
    p.hit(m,81,"plank",-14.,.14,.917,damp=.67,sharp=.32)
    p.pick(m,"winded",91,-14.,.06,1.965,.212,.379,.884,.21,151,2482)
    # The tails are bound at one end, with different lengths of free linen.
    for frame,db,span,loc in [(94,-16.,.132,-.17),(98.6,-17.5,.149,-.14),(106,-16.,.116,-.15),
                              (113.5,-19.,.127,-.16),(120,-17.,.174,-.16),(128,-19.,.153,-.12)]:
        p.cloth(m,frame,span,db,loc,"linen",fold=.51,send=.13)
        p.hit(m,frame+.58,"hide",db-4.,loc,.864,damp=.39,sharp=.11,send=.09)
    p.pick(m,"passingsteps",110,-13.,.18,5.555,.175,.26,.811,.31,79,2400)
    p.pick(m,"hinge",111,-15.,.41,.705,.251,.19,.924,.39,254,2831)
    p.cloth(m,114,.312,-17.,.18,"sand",send=.21)
    p.pick(m,"leather",135,-13.,.36,.345,.212,.285,.871,.17)
    p.hit(m,136,"rail",-18.,.36,.78,damp=.73,sharp=.32)
    p.pick(m,"wearyworker",148,-14.,.09,6.73,.171,.238,1.041,.21)
    p.pick(m,"soles",161,-13.,-.1,3.655,.14,.36,.824,.43)
    p.hit(m,161,"plank",-13.,-.12,.957,damp=.89,sharp=.4)
    p.pick(m,"winded",171,-15.,.04,3.27,.216,.41,1.029,.24,154,3331)
    m.space(.57,.018,.32,2620)


def sy_insanity(m):
    # The dead switch. Only a few bursts make it past the carbon
    # contacts before the receiver leaves his hand. No spoken lines.
    p.booth(m,-26.,.781,.46,width=1817,
            focus=[(1,-3),(19,-6),(33,-8),(78,-3),(111,-5),(126,-15),(141,-14),(143,-3),(166,-8),(174,0)])
    p.air(m,-23.,-.51,[(1,-2),(17,0),(39,-7),(58,-4),(93,-5),(117,-4),(128,-14),(141,-12),(143,-7),(167,-2)],
          top=257,wash=1670)
    p.pick(m,"crank",4,-17.,-.41,.865,.191,.211,.726,.37,121,3391)
    p.pick(m,"dial",13,-14.,-.42,.205,.161,.251,1.107,.26,197,4351)
    p.hit(m,18,"click",-16.,-.41,.762,damp=.71,sharp=.42)
    p.pick(m,"keychain",23,-20.,.15,3.025,.086,.112,1.134,.22)
    p.arc(m,28,.25,-16.,.07,519,3220,390,send=.11)
    p.arc(m,32,.16,-14.,.06,273,2780,570,send=.09)
    p.arc(m,38,.125,-17.,-.08,513,3160,126,send=.08)
    p.hit(m,43,"rail",-21.,-.13,1.32,damp=.42,sharp=.31,send=.14)
    p.hit(m,43.41,"brass",-23.,-.13,1.19,damp=.66,sharp=.14,send=.11)
    p.draught(m,49,.54,-17.,-.12,2020,1481,drag=.89,send=.08)
    p.pick(m,"intake",57,-16.,-.04,.345,.162,.213,.812,.16,194,2713)
    p.pick(m,"leather",64,-16.,.07,.545,.147,.187,1.13,.19)
    p.hit(m,64,"click",-15.,.09,.758,damp=.41,sharp=.43)
    cord(m,67,-16.,.14,.24,.78,.46,.19)
    p.hit(m,76.6,"rail",-19.,.17,.921,damp=.38,sharp=.44)
    p.pick(m,"clunk",77.35,-12.,-.02,.365,.165,.213,.867,.34,73,3413)
    p.hit(m,77.49,"plank",-14.,.06,.916,damp=.77,sharp=.42)
    p.pick(m,"signalman",83,-12.,.19,8.031,.257,1.27,.964,.34,127,3541)
    p.hit(m,96,"frame",-19.,.17,.82,damp=.44,sharp=.31)
    p.pick(m,"signalman",106,-20.,.07,5.525,.211,.293,1.118,.15,218,3161)
    p.pick(m,"strap",115,-22.,.19,1.185,.125,.17,.921,.21)
    p.pick(m,"signalman",118,-16.,.09,13.025,.128,.235,.954,.18,142,2834)
    p.hit(m,129,"frame",-27.,.19,.814,damp=.43,sharp=.23)
    p.pick(m,"passingsteps",144,-14.,-.07,17.345,.125,.134,.789,.37)
    p.hit(m,144.12,"panel",-14.,-.05,.753,damp=.71,sharp=.48)
    p.pick(m,"stumble",153,-14.,.11,.335,.186,.233,1.131,.26)
    p.cloth(m,156,.347,-14.,.08,"canvas",fold=.65)
    p.pick(m,"signalman",156.5,-14.,.08,.375,.159,.187,.924,.18,141,2925)
    p.pick(m,"sleeve",161,-14.,-.08,1.035,.158,.17,.893,.11)
    p.hit(m,162,"hide",-11.,-.13,.911,damp=.74,sharp=.51,send=.14)
    p.hit(m,162.1,"frame",-14.,-.12,.781,damp=.79,sharp=.49,send=.17)
    p.draught(m,163,.27,-16.,.07,354,147,send=.19)
    p.pick(m,"land",171.9,-12.,.23,.625,.18,.277,1.04,.34,119,3316)
    p.hit(m,172.17,"plank",-13.,.17,.913,sharp=.63,damp=1.16,send=.46)
    p.pick(m,"spring",174,-15.,.26,.225,.118,.223,1.114,.26)
    p.hit(m,178.65,"frame",-12.,-.18,.889,damp=.69,sharp=.44)
    m.space(.67,.026,.37,2728)


SCENES={f.__name__:f for f in (sy_nausea,sy_vomiting,sy_diarrhoea,sy_hypersens,sy_tumours,sy_insanity)}
