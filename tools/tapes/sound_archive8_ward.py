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
    # Property. The passing figure has somewhere to get to. The man
    # holding his satchel hears the whirr of wool against wool.
    cuts=m.sl.get("scan8",{}).get("cuts",[46,74,127,158])
    p.booth(m,-27.,.924,-.42,[(f,-27.) for f in cuts],width=1960,
            focus=[(1,-2),(36,-4),(87,-5),(134,-4),(176,-1)])
    p.hall(m,1,5.97,-23.,.46,.78,tone=.931,send=.63,bounds=(160,1446),
           focus=[(1,0),(41,-1),(67,-5),(103,-11),(141,-5),(179,-2)],rise=.031)
    p.air(m,-25.,-.36,[(1,-2),(37,0),(53,-3),(119,-6),(171,-4)],top=272,wash=914)
    curtain(m,9,-17.,.18,-.42)
    p.pick(m,"winded",29,-16.,-.11,.6,.171,.208,.961,.22,169,2341)
    p.hit(m,38,"hide",-20.,-.33,1.11,damp=.62,sharp=.26)
    p.pick(m,"sleeve",40,-18.,-.27,2.115,.156,.239,.813,.19)
    p.pick(m,"leather",52,-16.,.07,.345,.116,.327,.791,.13,136,3117)
    p.creak(m,51,.291,-22.,.06,283,213,grain_rate=.019,send=.11,colour=1596)
    p.hit(m,58,"hide",-16.,.08,1.026,sharp=.22,damp=.79)
    p.pick(m,"satchel",59,-16.,.07,.255,.142,.317,.786,.19,119,2347)
    p.hit(m,61,"click",-19.,.07,.886,damp=.61,sharp=.36)
    p.hit(m,61.33,"brass",-22.,.07,.714,damp=.26,sharp=.24)
    p.pick(m,"writing",67,-21.,-.13,2.775,.188,.163,.869,.13,271,3692)
    for f,loc,mark,db,k in [(78,-.71,15.25,-19.,.851),(85,-.47,15.585,-17.,.937),
            (91,-.19,15.88,-15.,.888),(102,.14,16.165,-17.,.983),
            (114,.39,16.565,-17.,.817),(129,.69,16.94,-20.,.787)]:
        p.pick(m,"passingsteps",f,db,loc,mark,.107,.199,k,.38+abs(loc)*.34,87,2378)
        p.hit(m,f+.32,"plank",db-2.,loc,k,damp=.76,sharp=.35,send=.43)
    p.cloth(m,88,.323,-16.,-.19,"wool",fold=.16,send=.18)
    p.pick(m,"coat",93,-17.,.08,2.54,.167,.236,.876,.22)
    p.pick(m,"twill",97,-19.,.28,.185,.147,.175,.942,.23)
    p.hit(m,103,"hide",-21.,-.37,.996,damp=.54,sharp=.29)
    p.pick(m,"inhale",101,-16.,.04,.471,.19,.217,.913,.16,177,2944)
    p.pick(m,"envelope",134,-19.,.14,.762,.147,.179,.827,.23,266,3563)
    p.paper(m,138,-19.,.17,1.083,fold=0,send=.28)
    p.arc(m,140,.176,-19.,.24,327,3117,147,shade=.63,send=.31)
    p.pick(m,"passingsteps",147,-22.,-.15,6.61,.156,.355,.756,.43,106,2427)
    p.hit(m,147.37,"heel",-23.,-.14,.861,damp=1.06,sharp=.37,send=.41)
    p.pick(m,"writing",149,-15.,.094,3.065,.057,.173,1.047,.16,661,4263)
    p.hit(m,149.35,"hide",-18.,.083,1.341,damp=.21,sharp=.37)
    curtain(m,161,-20.,.41,-.11)
    p.pick(m,"buckles",171,-16.,-.21,.61,.108,.196,.934,.23,215,3710)
    m.space(.717,.024,.46,2284)


def curtain(m,f,db,start,stop):
    p.cloth(m,f-3.68,.558,db,start,"wool",fold=.524,send=.17)
    p.pick(m,"membrane",f+2.,db+1.,stop,15.475,.209,.274,.811,.29,139,2410)
    for delay,level in [(0,-5.),(2.08,-4.),(5.07,-2.),(6.19,-5.),(7.13,-6.)]:
        x=start+(stop-start)*(delay/7.13)
        p.hit(m,f+delay,"rail",db+level,x,.971,damp=.196,sharp=.32,send=.26)
        p.hit(m,f+delay+.24,"brass",db-3.+level,x,1.091,damp=.275,sharp=.27,send=.31)
    p.hit(m,f+8.19,"frame",db-1.,stop,.843,damp=.41,sharp=.31,send=.34)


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
    p.pick(m,"drawer",9,-15.,.243,4.065,.214,.39,.961,.38,123,2811)
    p.creak(m,10,.194,-21.,.246,276,337,grain_rate=.019,send=.31)
    p.pick(m,"sleeve",18,-18.,.126,1.79,.132,.237,.901,.19)
    p.pick(m,"strap",18,-20.,.178,.63,.079,.192,.916,.26,134,2942)
    p.hit(m,22,"frame",-15.,.117,1.07,damp=.64,sharp=.37)
    p.hit(m,22.58,"click",-19.,.127,.818,damp=.45,sharp=.47)
    p.cloth(m,25,.421,-18.,.18,"wool",fold=.51)
    p.pick(m,"strap",34,-16.,.21,1.185,.199,.237,1.041,.2)
    p.hit(m,36,"hide",-17.,.19,.936,damp=.81,sharp=.29)
    p.pick(m,"signalman",38,-14.,.04,.375,.214,.354,.883,.21,161,3084)
    p.pick(m,"buckles",39,-19.,.21,.61,.137,.223,.843,.28)
    p.pick(m,"envelope",47,-17.,.31,1.455,.141,.183,.776,.24,191,4110)
    p.hit(m,52,"plank",-14.,.08,.866,damp=.931,sharp=.43,send=.34)
    p.pick(m,"satchel",52,-14.,.091,.255,.09,.268,1.217,.3)
    p.pick(m,"writing",54,-18.,.104,2.775,.174,.132,.913,.17,177,3761)
    p.hit(m,56.21,"hide",-17.,-.13,1.147,damp=.76,sharp=.31)
    p.hit(m,56.42,"plank",-18.,-.13,.817,damp=.37,sharp=.34)
    p.paper(m,59,-17.,.34,1.117,fold=1,send=.26)
    p.cloth(m,61,.297,-21.,.35,"linen",fold=.17)
    p.hit(m,62.16,"hide",-22.,.21,1.216,damp=.24,sharp=.26)
    p.arc(m,64,.287,-22.,.16,591,2618,127,send=.26,shade=.63)
    p.pick(m,"twill",68,-18.,.08,.76,.231,.272,1.014,.21)
    p.hit(m,69,"hide",-20.,.013,.914,damp=.58,sharp=.18)
    p.pick(m,"wearyworker",80,-14.,-.05,6.045,.156,.316,.974,.19,155,2489)
    p.cloth(m,85,.362,-18.,-.12,"leather",fold=.16)
    p.pick(m,"passingsteps",94,-17.,-.11,3.35,.131,.246,.77,.39,91,2364)
    p.pick(m,"chair",100,-21.,-.24,.83,.178,.243,.816,.39,96,1728)
    p.pick(m,"breathing",105,-21.,-.08,.175,.152,.303,.891,.24,169,2134)
    p.spray(m,-23.,.26,[(1,-71),(111,-71),(115,-21),(122,-6),(135,-2),(146,0)],
            287,.833,send=.29)
    for f,x,k in [(115,-.34,.863),(119.4,.47,1.248),(121.28,.13,.714),(125.91,.26,1.064)]:
        p.hit(m,f,"stone",-21.,x,k,damp=.369,sharp=.49,send=.41)
        p.spill(m,f+.34,.083,14,-23.,x,781,2151,material="water",width=.11,send=.39)
    p.draught(m,117,.788,-22.,.39,417,739,drag=.83,send=.27)
    p.cloth(m,119,.431,-22.,.36,"linen",fold=.64,send=.17)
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
    # Days without Word. A tally on slate. The telephone never rings.
    # The blow to the desk makes its loose clapper touch one gong.
    from sound_archive8_dugout import wick
    cuts=m.sl.get("scan8",{}).get("cuts",[54,99,116,144])
    p.booth(m,-26.,.974,.46,[(f,-26.) for f in cuts],width=2113,
            focus=[(1,-1),(43,-3),(59,-11),(102,-8),(127,-5),(169,0)])
    p.air(m,-25.,-.49,[(1,-3),(52,-7),(73,-11),(93,-11),(105,-13),(131,-3),(168,-1)],
          top=224,wash=871)
    wick(m,-25.,-.36,[(1,0),(61,-9),(83,-12),(106,-4),(113,-1),(142,-4),(183,-4)],
         [(12,-1),(32,-2),(77,-3),(112,3),(162,-1)])
    p.draught(m,1,1.24,-26.,-.58,629,781,drag=.861,send=.47)
    p.draught(m,29,1.029,-29.,-.51,753,447,drag=.724,send=.39)
    p.pick(m,"sleeve",9,-21.,-.26,1.79,.121,.192,.888,.19,176,2315)
    chalk(m,16,35,-17.,-.052,.009)
    p.pick(m,"twill",44,-17.,-.03,.185,.159,.206,.879,.22)
    for f,depth,x in [(48,-15.,-.013),(49.65,-18.,-.049),(50.75,-21.,-.084),(53.41,-23.,-.135)]:
        p.hit(m,f,"frame",depth,x,1.551,damp=.36,sharp=.61,send=.29)
        p.hit(m,f+.19,"stone",depth-2.,x,.739,damp=.47,sharp=.71,send=.26)
    p.arc(m,49,.181,-23.,-.077,281,3146,153,send=.23)
    # The escapement is increasingly distinct as he watches the phone.
    for f,db,x,k in [(23,-27.,.57,1.07),(53,-20.,.39,.912),(83,-20.,.24,1.07)]:
        p.hit(m,f,"click",db,x,k,damp=1.24,sharp=.56,send=.58)
        p.hit(m,f+.43,"frame",db-2.,x,1.482,damp=.312,sharp=.43,send=.49)
        p.hit(m,f+.87,"rail",db-6.,x,1.144,damp=.137,sharp=.34,send=.58)
    p.pick(m,"quiet",10,-18.,.13,.24,.141,.296,.923,.26,173,2414)
    p.pick(m,"twill",83,-21.,-.08,.76,.181,.223,.891,.16,203,3208)
    p.pick(m,"chair",94,-21.,.24,.83,.176,.163,.714,.39,173,1874)
    p.cloth(m,100,.211,-17.,-.07,"twill",fold=.47,send=.23)
    p.hit(m,106,"hide",-13.,-.22,1.16,sharp=.51,damp=.78)
    p.hit(m,106.17,"panel",-14.,-.23,.843,sharp=.31,damp=1.09)
    p.pick(m,"knock",106.4,-14.5,-.24,.305,.09,.216,.743,.41,89,2460)
    p.hit(m,107.38,"click",-19.,.28,1.117,damp=.51,sharp=.57)
    m.modal(108,1116.,.382,-18.,.418,.59,(1.,1.006,1.707,2.944),.43)
    p.pick(m,"sugarcube",112,-20.,-.26,2.455,.108,.165,.748,.33,176,3237)
    p.hit(m,112.41,"rail",-17.,-.27,.773,damp=.81,sharp=.29)
    p.paper(m,118,-16.,-.21,1.081,fold=1,send=.16)
    p.hit(m,119.46,"frame",-19.,-.24,1.224,damp=.27,sharp=.51)
    p.pick(m,"writing",125,-19.,-.11,3.065,.16,.239,1.143,.19,173,3287)
    p.pick(m,"envelope",133,-16.,.14,1.455,.134,.274,.917,.34)
    p.hit(m,133.27,"plank",-19.,.17,1.071,sharp=.36,damp=.43)
    p.pick(m,"wearyworker",140,-17.,.03,3.265,.16,.452,.936,.22,149,2571)
    p.cloth(m,154,.429,-18.,-.08,"wool",fold=.51)
    p.pick(m,"chair",166,-16.,-.14,1.24,.264,.297,.637,.29,102,1932)
    p.hit(m,166.51,"plank",-16.,-.08,.941,damp=.841,sharp=.28)
    p.pick(m,"exhale",176,-18.,.14,7.725,.217,.428,1.011,.16,153,2582)
    m.space(.638,.018,.44,3271)


def chalk(m,first,last,db,pan,finish):
    """Drag a worn edge across the grain of a slate. A short catch
    near the end of the stroke throws a few crumbs onto the lip.
    """
    d=(last-first)/30.
    t=secs(d)
    q=t/d
    pressure=np.interp(q,[0.,.06,.31,.56,.637,.693,.74,.95,1.],
                       [.18,.74,.87,.73,.89,.21,1.,.63,0.])
    steering=pan+(finish-pan)*(.5-.5*np.cos(np.pi*q))
    flex=p.grain(m,t,.036,.38)*p.grain(m,t,.005,.43)*pressure
    noise=.64*m.noise(d,977,3617)+.45*m.noise(d,239,963)
    chatter=np.sin(TAU*np.cumsum((1484.-pressure*306.)*p.grain(m,t,.003,.321))/SR)
    edge_tone=chatter*(np.exp(-((q-.688)/.061)**2)+.47*np.exp(-((q-.29)/.093)**2))
    stroke=flex*(noise+.391*edge_tone)
    image=stroke[:,None]*np.sqrt(np.array([1.-steering,1.+steering]).T)
    m.add(first,edge(image,.011,.029),db,0.,.29)
    p.hit(m,first,"stone",db-2.,pan,.826,damp=.62,sharp=.36,send=.39)
    p.pick(m,"writing",first+2.,db-.5,pan,2.775,.122,.267,.934,.21,411,4117)
    p.spill(m,last-.83,.219,19,db-7.,finish,371,2216,material="grit",send=.14)


def ab_drug(m):
    """September. An amber bottle over the tray. The cork stays in.
    It sounds different in the hand than when standing beside another.
    """
    cuts=m.sl.get("scan8",{}).get("cuts",[31,78,115,144])
    p.booth(m,-26.,.782,-.49,[(f,-26.) for f in cuts],width=2148,
            focus=[(1,-3),(47,-4),(68,-2),(99,0),(126,-2),(166,-1)])
    p.air(m,-26.,.47,[(1,-3),(37,-5),(76,-2),(115,-3),(146,0),(167,-1)],top=223,wash=1013)
    p.pick(m,"shiver",6,-18.,.08,.86,.12,.233,.912,.23,135,2513)
    p.hit(m,6.15,"frame",-17.,.14,.937,damp=.46,sharp=.34)
    vessel(m,6.37,-19.,.17,826.,.78,.49)
    p.pick(m,"enamel",6.28,-21.,.19,.09,.058,.185,.813,.23,220,2749)
    vessel(m,11.3,-21.,.147,826.,.78,.36)
    p.pick(m,"twill",19,-18.,.14,.76,.193,.316,.842,.13,170,2513)
    # One man in the same far cot. Let the last sound carry us
    # through the cut with the shutter closed.
    p.pick(m,"hinge",23,-18.,.32,.705,.132,.282,1.176,.27,381,2876)
    p.arc(m,23,.322,-22.,.31,551,2194,163,send=.18,shade=.64)
    p.hit(m,34.26,"rail",-21.,.31,1.074,damp=.221,sharp=.44)
    p.pick(m,"hack",36,-18.5,-.46,1.895,.119,.223,.899,.68,151,1589)
    p.pick(m,"sleeve",45,-17.,-.248,2.115,.208,.193,.83,.18)
    p.hit(m,47,"frame",-18.,-.222,.836,damp=.46,sharp=.28)
    vessel(m,48,-19.,-.207,826.,.78,.25)
    p.pick(m,"stopper",51,-20.,-.214,.225,.118,.135,.786,.16,126,1941)
    p.cloth(m,54,.311,-21.,-.241,"twill",fold=.43,send=.16)
    p.pick(m,"writing",61,-19.,.07,3.065,.165,.136,.741,.23,176,2296)
    p.pick(m,"quiet",65,-21.,.146,.24,.209,.391,.893,.14,137,2287)
    p.pick(m,"leather",77,-16.,.14,.545,.137,.266,.744,.17,233,2276)
    p.cloth(m,79,.366,-20.,.09,"leather",fold=.41,send=.13)
    p.pick(m,"hollow",92,-20.,-.144,.475,.139,.17,.931,.18,194,2341)
    p.hit(m,92.31,"hide",-20.,-.114,1.311,damp=.33,sharp=.48)
    vessel(m,94,-21.,-.121,826.,.78,.141)
    p.pick(m,"hack",112,-17.,-.17,1.505,.116,.192,.888,.47,149,2216)
    p.pick(m,"chair",122,-20.,.32,1.24,.173,.192,.627,.44,137,1994)
    p.pick(m,"membrane",126,-17.,-.14,15.175,.137,.183,.926,.19,128,2789)
    p.cloth(m,124,.23,-22.,-.18,"leather",fold=.33,send=.16)
    p.hit(m,133,"frame",-15.,-.176,.936,damp=.57,sharp=.39)
    vessel(m,133.17,-16.,-.178,826.,.78,.43)
    p.pick(m,"dial",139,-16.,.266,.565,.086,.179,.741,.23,147,2934)
    p.hit(m,139.32,"click",-18.,.19,.806,damp=.71,sharp=.41)
    p.arc(m,132,.224,-21.,.16,781,2761,129,send=.19)
    p.hit(m,139.49,"brass",-17.,.17,.951,damp=.46,sharp=.39)
    p.hit(m,142.81,"rail",-22.,.16,1.071,damp=.23,sharp=.31)
    p.pick(m,"hack",146,-14.,.101,1.03,.157,.303,.916,.31,117,2681)
    p.cloth(m,151,.387,-19.,.12,"linen",send=.24,fold=.27)
    p.pick(m,"keychain",157,-17.,-.13,2.59,.117,.184,.717,.26,339,3679)
    p.hit(m,157.61,"rail",-18.,-.131,.678,damp=.46,sharp=.41)
    p.hit(m,159.34,"frame",-19.,-.17,.913,damp=.47,sharp=.37)
    p.hit(m,165.28,"rail",-23.,-.084,.678,damp=.261,sharp=.34)
    m.space(.76,.026,.38,2764)


def tx_blood(m):
    # An indicator on a spring. The nurse presses the brass tab once.
    # No bell or patient intervention. The plate must stop hard at HOLD.
    cuts=m.sl.get("scan8",{}).get("cuts",[38,69,114])
    p.booth(m,-27.,.832,-.38,[(f,-25.) for f in cuts],
            width=2134,focus=[(1,-2),(48,-3),(76,-6),(97,-5),(119,-1),(151,-4)])
    p.air(m,-25.,-.36,[(1,-2),(34,-1),(71,-4),(96,-8),(122,-6),(157,-2)],
          top=176,wash=1193)
    p.hit(m,4,"rail",-25.,.07,1.098,damp=.41,sharp=.23,send=.31)
    vessel(m,4.36,-24.,.11,479.,.51,.58)
    p.hit(m,11,"rail",-25.,.09,1.097,damp=.29,sharp=.25)
    vessel(m,11.87,-25.,.11,479.,.51,.43)
    p.droplet(m,16,-19.,.12,.844,deep=.18)
    p.hit(m,16.16,"plank",-20.,.12,1.261,damp=.28,sharp=.32)
    p.hit(m,17.36,"brass",-23.,.07,.611,damp=.37,sharp=.21)
    p.pick(m,"sleeve",35,-19.,.16,1.035,.214,.336,.97,.16)
    p.creak(m,37,.281,-22.,.05,227,153,grain_rate=.018,send=.29)
    p.cloth(m,38,.444,-20.,.08,"linen",send=.19,fold=.54)
    p.pick(m,"expire",47,-20.,.04,.975,.15,.14,.884,.21,123,2214)
    p.pick(m,"membrane",51,-17.,-.14,15.175,.15,.213,.976,.14,172,3758)
    p.pick(m,"wardbreaths",51,-21.,-.11,8.397,.094,.161,.978,.17,181,2571)
    p.pick(m,"twill",66,-17.,-.26,.76,.171,.191,.951,.19)
    p.hit(m,69,"hide",-18.,-.13,1.014,damp=.51,sharp=.17)
    p.pick(m,"dial",69.5,-19.,-.14,.205,.073,.135,.861,.24,177,3384)
    p.hit(m,70.41,"brass",-21.,-.12,.827,damp=.44,sharp=.42)
    p.pick(m,"spring",79,-16.,-.11,.225,.136,.187,.807,.19,178,3203)
    p.creak(m,80,.243,-19.,-.12,229,378,grain_rate=.009,send=.23)
    p.arc(m,83,.21,-22.,.041,267,3174,92,send=.19,shade=.67)
    p.pick(m,"lock",90,-14.,-.06,.275,.058,.123,1.08,.31,148,3621)
    p.hit(m,90.17,"rail",-20.,.069,.886,damp=.481,sharp=.43,send=.32)
    p.hit(m,90.54,"panel",-20.,.018,.981,damp=.38,sharp=.56)
    for f,db,mark in [(94,-18.,.205),(101,-21.,.565)]:
        p.pick(m,"dial",f,db,.126,mark,.037,.071,.943,.23,277,3241)
        p.hit(m,f+.31,"rail",db-4.,.114,.883,damp=.179,sharp=.34)
        p.hit(m,f+.57,"click",db-7.,.124,.918,damp=.337,sharp=.48)
    p.pick(m,"signalman",120,-18.,-.284,4.175,.231,.42,.878,.31,186,2188)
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
    for f,db,x,k in [(144,-21.,.172,.894),(158,-23.,.214,1.062)]:
        p.droplet(m,f,db,x,k,deep=.284,send=.21)
        p.spill(m,f+.21,.14,7,db-6.,x,682,1416,material="water",width=.09,send=.19)
    p.pick(m,"winded",162,-21.,.19,.6,.179,.221,.794,.42,177,2118)
    m.space(.618,.019,.39,2413)


def sy_pulm_oedema(m):
    """The Bell Pull. A carriage goes past far below the veranda.
    The old spring bell is sounded once, and catches on the way back.
    """
    from sound_archive8_front import cord
    cuts=m.sl.get("scan8",{}).get("cuts",[39,63,114])
    p.booth(m,-26.,.932,.45,[(f,-27.) for f in cuts],
            width=2238,focus=[(1,-3),(43,0),(58,-4),(75,-3),(134,-3),(148,-1)])
    p.air(m,-21.,-.37,[(1,-3),(13,0),(42,-4),(76,-5),(103,-6),(129,-1),(148,-3)],
          top=237,wash=1346)
    steam_cutting(m)
    cord(m,2,-23.,-.341,.339,.813,.41,.28)
    p.pick(m,"membrane",13,-16.,-.23,10.175,.158,.277,.911,.19,182,3714)
    p.pick(m,"pant",14,-15.5,-.04,1.06,.197,.288,.861,.31,126,2871)
    p.cloth(m,16,.527,-19.,-.18,"linen",fold=.38,send=.14)
    p.pick(m,"sleeve",28,-17.,.12,1.79,.231,.199,.889,.13,146,2597)
    p.hit(m,35,"hide",-14.,.22,.936,damp=.719,sharp=.43)
    p.hit(m,35.31,"rail",-18.,.196,.694,damp=.49,sharp=.27)
    p.pick(m,"chair",43,-17.,.04,.83,.116,.229,.674,.27,74,1924)
    p.pick(m,"twill",54,-18.,.13,.76,.142,.214,1.113,.18)
    p.pick(m,"leather",61,-16.,.088,.545,.147,.204,.871,.19,166,2563)
    p.hit(m,61.25,"frame",-17.,.08,1.326,damp=.41,sharp=.28)
    p.pick(m,"oldporter",70,-16.,.172,.618,.253,.293,1.031,.16,131,3011)
    p.draught(m,68,.236,-24.,.06,691,946,drag=.66,send=.18)
    cord(m,77,-15.,-.069,.349,1.084,1.,.24)
    p.string(m,84,.316,-21.,-.071,129,31,send=.29)
    p.creak(m,81,.244,-18.,-.083,339,547,grain_rate=.012,send=.38)
    p.hit(m,86.73,"frame",-17.,-.091,.806,damp=.47,sharp=.36)
    spring_bell(m,89,99,-18.,-.102)
    p.pick(m,"twill",107,-17.,-.09,.185,.117,.233,1.073,.14)
    p.hit(m,108.31,"frame",-19.,-.083,1.346,damp=.289,sharp=.24)
    p.pick(m,"spring",109,-21.,-.092,.225,.076,.133,.798,.27,178,2260)
    p.pick(m,"sleeve",132,-19.,-.17,2.115,.224,.304,.849,.31,261,2917)
    p.cloth(m,129,.479,-18.,-.28,"linen",fold=.49,send=.24)
    p.pick(m,"shudder",124,-18.,-.24,4.225,.236,.256,.971,.27,167,2416)
    m.space(.789,.035,.33,2781)


def steam_cutting(m):
    """Steam exhaust heard over the crossing by the cutting, no whistle."""
    t=m.clock
    barrel=(1.807*t+.175*t*t)
    pressure=barrel%1.
    pump=np.minimum(1.,pressure*17.)*np.exp(-5.9*pressure)
    shade=p.level(t,[(1,-3),(34,-7),(73,-8),(106,-6),(115,-2),(124,0),(139,-3),(149,-8)])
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
