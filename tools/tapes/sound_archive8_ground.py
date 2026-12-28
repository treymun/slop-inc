"""Waterlogged ground and the movement of a person or an object over it."""
import sound_archive8_practical as p


def clay(m, f, db, pan, height, *, send=.26, scatter=.402, pitch=1.,damp=1.):
    """The first clod seals against the ground, the pieces break and run."""
    mark=(9.68,10.21,11.61,12.21)[height%4]
    p.pick(m,"wetclay",f,db,pan,mark,.129,.287,pitch,send,72,2564)
    p.spill(m,f+.25,scatter,round(114*scatter),db-6.,pan,221*pitch,1420,
            material="grit",send=send,width=.26,peak=.28)
    p.spill(m,f-.24,scatter*.36,round(71*scatter),db-8.,pan,259*pitch,837,
            material="water",send=send,width=.096)
    tick=f
    for i in range(4):
        tick+=m.rng.uniform(.32,1.11)
        k=m.rng.uniform(.77,1.38)*pitch
        p.hit(m,tick,"hide",db-6.-1.6*i,pan-i*.033,k,damp=.54*damp,sharp=.19,send=send)


def blade(m, f, lift, db, pan, cut, pull, pitch, *, send=.33):
    """Spade bites, then the edge parts company with the mud."""
    p.pick(m,"wetclay",f,db,pan,cut,.16,.34,pitch,send,81,4710)
    p.hit(m,f-.21,"sole",db-2.,pan,.771,damp=.63,sharp=.48,send=send)
    p.hit(m,f+.41,"rail",db-8.,pan,.534,damp=.44,sharp=.35,send=send)
    p.pick(m,"wetclay",lift,db-1.,pan,pull,.224,.358,pitch*.97,send,161,4663)
    p.cloth(m,lift+1.,.42,db-4.,pan,"wool",send=send)
    p.spill(m,lift+2.4,.29,23,db-7.,pan,172,1471,material="grit",send=send)


def ev_graves(m):
    # Wind over open ground. First the digging of the nearer man, then we
    # begin hearing the other spade, at a very different stage of the lift.
    p.booth(m,-29.,.849,.47,width=2480)
    p.air(m,-24.,-.38,[(1,-4),(18,-2),(31,-4),(55,-8),(79,-6),(101,0),(126,-2),(150,-6)],
          bass=44,top=313,wash=1000)
    p.spray(m,-25.,.53,[(1,-2),(21,0),(53,-3),(95,-1),(131,-3),(149,-2)],336,.89,send=.14)
    p.pick(m,"soles",6,-20.,.12,1.845,.115,.257,.701,.22,74,1261)
    p.pick(m,"wetclay",9,-18.,.13,2.1,.172,.307,.641,.26)
    blade(m,14,23,-13.,.07,4.51,1.16,.87)
    p.pick(m,"wearyworker",27,-17.,.06,5.18,.192,.245,.961,.32,98,2329)
    p.cloth(m,37,.475,-16.,.14,"twill",send=.12)
    blade(m,38,48,-19.,-.48,6.32,.21,1.081,send=.64)
    p.pick(m,"twill",39,-18.,.18,.185,.157,.326,.87,.37)
    clay(m,48,-13.,.3,0,pitch=.87,scatter=.54)
    p.pick(m,"wetclay",51,-17.,.39,14.71,.407,.521,.73,.25,270,3608)
    p.droplet(m,55,-16.,-.31,1.04,deep=.19,send=.08)
    # The second spade catches a stone. Earth hits the end of the plank.
    blade(m,62,69,-14.,.09,6.32,3.4,.79)
    p.hit(m,62.7,"stone",-14.,.04,.652,send=.41)
    p.hit(m,63,"rail",-19.,.07,.44,damp=.29,send=.46)
    p.spill(m,71,.44,38,-21.,-.41,137,1194,material="chips",send=.57)
    p.pick(m,"oldporter",80,-16.,.17,7.901,.159,.244,1.071,.34,118,2328)
    p.pick(m,"sleeve",85,-17.,.23,1.035,.35,.22,1.13,.27)
    p.pick(m,"wetclay",89,-18.,-.41,5.31,.221,.31,1.098,.57,101,1876)
    clay(m,95,-13.,.31,1,pitch=1.194,scatter=.39)
    p.hit(m,95,"plank",-13.5,.35,.896,sharp=.36,send=.24)
    p.spill(m,95.76,.537,103,-15.,.33,242,2204,material="chips")
    p.pick(m,"wetclay",98,-17.,-.49,.21,.119,.439,1.03,.58,89,2289)
    # A rain streak near the camera, a smaller, laboured last throw.
    p.spill(m,104,.31,35,-18.,-.21,461,2112,material="water",send=.06)
    blade(m,110,121,-14.,.14,4.51,2.1,1.17)
    p.pick(m,"wearyworker",127,-14.,.18,.205,.165,.37,.947,.24,108,1790)
    p.pick(m,"satchel",132,-19.,.13,.255,.153,.341,.841,.25,117,1776)
    clay(m,143,-12.,.31,3,pitch=1.04,scatter=.31)
    p.pick(m,"wetclay",145,-14.,.37,14.505,.181,.36,1.27,.19)
    m.space(.64,.037,.37,2167)


def sy_internal_haem(m):
    # The six sheets have very different edges. The first two are backed
    # by card. Number six comes almost to the cameraman's feet.
    p.booth(m,-23.,.834,-.27,[(99,-17.),(105,-24.)],width=2410)
    p.spray(m,-21.,.36,[(1,-2),(25,-1),(51,-4),(87,-3),(99,0),(110,-9),(133,-11),(170,-13)],
            rate=191,pitch=.734,send=.26)
    p.air(m,-23.,-.43,[(1,0),(16,-3),(57,-6),(93,-7),(114,-5),(159,-2)],top=303,wash=1038)
    p.cloth(m,11,.372,-17.,.14,"canvas",send=.18)
    p.paper(m,11.7,-19.,.19,.76,fold=1)
    p.pick(m,"winded",22,-14.,.01,3.27,.22,.209,.863,.21,123,2266)
    p.pick(m,"coat",28,-17.,-.13,.34,.181,.301,.921,.31)
    p.pick(m,"hack",30,-12.,.04,1.03,.221,.233,1.04,.32,149,2854)
    p.pick(m,"strap",34,-13.,.26,.63,.127,.212,.849,.27,171,3369)
    p.cloth(m,37,.27,-18.,.22,"linen",fold=.51)
    p.paper(m,41,-15.,.25,1.229,fold=3)
    p.pick(m,"hack",44,-13.,-.03,1.505,.158,.164,.993,.24,173,2105)
    p.pick(m,"twill",47,-18.,.29,.185,.17,.343,.91,.14)
    p.hit(m,49,"frame",-15.,.31,.936,damp=.83,sharp=.54)
    p.pick(m,"satchel",51,-13.,.29,.255,.123,.214,1.148,.22,130,3914)
    p.hit(m,51,"plank",-14.,.27,.857,damp=.61,sharp=.49)
    for frame,db,pan,key in [(55,-19.,.33,1.13),(57,-16.,.36,1.33),(60,-19.,.19,1.),(64,-15.,.1,.94)]:
        p.cloth(m,frame,.17,db,pan,"linen",fold=.46,send=.19)
        p.hit(m,frame+.21,"hide",db-4.,pan,key,damp=.33,sharp=.52,send=.22)
    p.pick(m,"tea",64.5,-18.,.1,.425,.113,.123,1.113,.17,260,3281)
    p.hit(m,67,"plank",-13.,-.06,.942,sharp=.36,send=.33)
    p.pick(m,"passingsteps",67.3,-16.,-.18,15.88,.142,.14,.701,.26,66,1949)
    p.pick(m,"chain",68,-15.,.17,3.155,.103,.377,.824,.39,118,4107)
    p.pick(m,"recover",88,-14.,-.21,.76,.216,.227,.741,.24,146,2109)
    p.pick(m,"passingsteps",98,-15.,-.58,14.71,.11,.144,.847,.25,106,2628)
    p.cloth(m,101,.334,-17.,-.4,"wool",send=.18)
    clay(m,104,-11.,-.09,2,pitch=.863,scatter=.321)
    p.pick(m,"coat",104.3,-13.,-.06,2.54,.127,.219,.873,.19,129,2558)
    p.pick(m,"wetclay",113,-15.,-.24,4.51,.127,.24,.758,.17,126,3240)
    p.spill(m,113,.36,58,-17.,-.11,218,1448,material="water",send=.18,width=.32)
    p.pick(m,"wearyworker",125,-16.,-.16,4.52,.182,.221,.891,.26,134,1654)
    p.hit(m,141,"hide",-16.,.48,.813,damp=.66,sharp=.37,send=.17)
    p.pick(m,"wetclay",141.4,-18.,.47,6.32,.074,.213,.773,.19,157,2010)
    p.spill(m,141.4,.14,22,-21.,.46,329,1253,material="water",send=.12)
    p.droplet(m,148,-16.,.21,1.23,deep=.21,send=.17)
    p.hit(m,148.32,"hide",-19.,.22,1.483,damp=.37,sharp=.29,send=.14)
    p.spill(m,148.42,.117,18,-20.,.22,702,2117,material="water",width=.09)
    m.space(.649,.019,.43,2738)


def freewheel(m):
    """Trace the turning angles in period8_courier.

    Rear freewheel first. The bent stay only touches the thirty-six
    front spokes as the whole frame rolls over on its side. Align a
    pawl at frame 11 and the last grazing spoke at 157.
    """
    import numpy as np
    from field8 import edge
    f=1.+m.clock*30.
    y=np.interp(f,[1,26,45,61,68,75,83,94],[-.219,-.254,-.352,-.419,-.457,-.604,-.796,-.809])
    travel=-(y+.219)*181./np.pi/.337
    coast=69.*(1.-np.exp(-np.maximum(0.,f-82.)/23.1))
    rear=travel+.357*coast
    front=travel+coast
    for angle,step,offset,back in [(rear,20.,11,True),(front,10.,157,False)]:
        clicks=np.diff(np.floor((angle-np.interp(offset,f,angle))/step))
        for sample in np.flatnonzero(clicks):
            at=f[sample]
            if not back and at<80.:
                continue
            db=m.rng.uniform(-17.,-14.5)
            loc=np.interp(at,[1,62,83,116,119,157],[-.41,-.29,-.38,-.41,-.51,-.42])
            if at>=117.:
                db-=1.71
            if back:
                p.hit(m,at-.149,"click",db-8.,loc,.877,damp=.41,sharp=.71,send=.17)
                p.hit(m,at,"click",db,loc,1.313,damp=.59,sharp=.93,send=.24)
            else:
                p.hit(m,at,"rail",db-1.,loc,1.763,damp=.19,sharp=.52,send=.22)
                p.hit(m,at+.086,"click",db-4.,loc,1.31,damp=.63,sharp=.49,send=.19)
    rubbing=m.noise(m.duration,142,1929)*p.grain(m,m.clock,.021,.64)
    rubbing*=np.gradient(front)*(.63+.37*np.cos(front*np.pi/5.))
    m.add(1,edge(rubbing,.031,.184),-19.,-.36,.23)


def sy_haem_shock(m):
    from sound_archive8_harbour import handbell
    from sound_archive8_last import toll
    # January. A courier loses his grip, the back wheel outlasts him.
    p.booth(m,-25.,.825,.39,[(35,-26.),(82,-22.),(117,-25.)],width=1928,focus=[(1,-1),(60,-3),(84,-5),(106,-3),(134,0),(166,-1)])
    p.air(m,-22.,.46,[(1,0),(35,-4),(66,-2),(89,-6),(101,-7),(143,-3),(166,0)],top=258,wash=1179)
    freewheel(m)
    p.pick(m,"wetclay",11,-20.,.17,7.765,.217,.153,.839,.23,108,1647)
    p.pick(m,"strap",16,-19.,-.19,1.185,.173,.285,.843,.19,145,2610)
    p.pick(m,"wearyworker",25,-15.,.27,6.045,.159,.315,1.077,.16,172,2395)
    p.cloth(m,28,.338,-17.,.09,"wool",fold=.34,send=.12)
    p.pick(m,"chain",33,-18.,-.33,3.155,.213,.197,.95,.23,233,3830)
    p.pick(m,"wetclay",39,-16.,.09,1.16,.196,.313,.783,.26,106,2273)
    p.pick(m,"winded",47,-16.,.18,1.03,.177,.24,.823,.24,141,2477)
    p.pick(m,"leather",46,-18.,-.07,.545,.189,.132,1.131,.24)
    p.pick(m,"wetclay",53,-18.,.22,2.1,.18,.261,.91,.19)
    p.creak(m,52,.336,-19.,-.31,1326,1171,grain_rate=.004,send=.26,colour=3914)
    p.pick(m,"strap",55,-17.,-.31,.63,.207,.17,1.289,.25,681,4932)
    p.pick(m,"sleeve",62,-16.,-.11,.095,.091,.396,.844,.23,163,3158)
    p.pick(m,"dial",63,-18.,-.24,.205,.082,.154,1.23,.31,358,4766)
    p.pick(m,"stumble",68,-15.,.06,.91,.239,.316,.731,.27,87,2392)
    p.hit(m,73,"frame",-15.,-.32,1.083,damp=.72,sharp=.54)
    p.pick(m,"crank",74,-17.,-.34,1.325,.102,.219,.739,.27,144,3130)
    p.pick(m,"wetclay",81,-16.,.21,5.31,.224,.286,1.13,.13,142,3615)
    p.hit(m,83,"rail",-13.,-.44,.713,damp=.53,sharp=.42)
    p.pick(m,"wetclay",83.21,-14.,-.49,12.21,.138,.246,1.109,.24,92,1961)
    p.pick(m,"tins",83.56,-15.,-.41,1.455,.167,.275,.747,.29,148,3181)
    p.pick(m,"chain",85,-16.,-.53,.46,.134,.227,1.166,.32,261,3942)
    handbell(m,89,-16.,-.39,1772.,.744,.21)
    p.cloth(m,92,.264,-16.,.24,"canvas",fold=.59)
    p.hit(m,94,"sole",-11.,.27,.882,damp=1.28,sharp=.17,send=.21)
    clay(m,94.12,-12.,.22,3,pitch=.867,scatter=.63)
    p.pick(m,"coat",96,-14.5,-.03,.34,.108,.329,.861,.19,121,2491)
    p.hit(m,97,"hide",-13.5,-.12,1.07,damp=.89,sharp=.51,send=.14)
    p.spill(m,98,.414,67,-17.,.17,263,1391,width=.47,material="water")
    # Peak of the cloth cap catches the puddle, tips back once.
    p.hit(m,100,"hide",-17.,.04,1.127,damp=.56,sharp=.34)
    p.pick(m,"splash",101,-19.,.05,7.76,.142,.154,1.057,.21,222,2431)
    p.hit(m,104.1,"hide",-20.,.02,1.078,damp=.47,sharp=.21)
    p.pick(m,"wetclay",109,-18.,-.09,3.4,.26,.292,.837,.13,122,1846)
    p.pick(m,"expire",119,-18.,-.12,.975,.261,.37,.748,.17,163,1644)
    p.pick(m,"tumble",109,-17.,-.42,.275,.138,.461,.624,.29,89,1710)
    p.spill(m,129,.531,39,-20.,.16,247,970,width=.21,send=.24)
    toll(m,147,-23.,.46,284.,2.11,.43)
    p.cloth(m,154,.713,-23.,.46,"sand",fold=.51,send=.27)
    m.space(.67,.036,.29,1956)


def sy_paralysis(m):
    # Through November grass. Weight and breathing are muffled
    # against the ground. Only the wrist clears it. A short passage
    # of ticking returns as focus falls on the stranded watch.
    p.booth(m,-25.,.934,-.44,width=2198,
            focus=[(1,-1),(38,-3),(72,-1),(102,-4),(123,-6),(143,-4),(167,-8),(178,-13)])
    p.air(m,-22.,-.49,[(1,-3),(21,-3),(54,-1),(87,0),(132,-5),(144,-6),(165,-6),(178,-9)],top=314,wash=2630)
    for f,db,k in [(1.6,-18.,1.19),(7.54,-19.,1.27),(13.53,-21.,1.19),
                   (112.7,-14.,1.27),(118.73,-15.,1.19),(124.84,-15.5,1.27)]:
        p.hit(m,f,"click",db,.05,k,damp=.65,sharp=.78,send=.09)
        p.hit(m,f+.131,"frame",db-3.,.04,1.162,damp=.23,sharp=.33,send=.09)
    p.pick(m,"wetclay",5,-18.,-.37,.21,.149,.354,.961,.34,163,2672)
    p.cloth(m,16,.42,-18.,.19,"hemp",send=.19,fold=.53)
    p.pick(m,"membrane",17,-17.,.14,8.125,.128,.271,.883,.16,447,4260)
    p.droplet(m,21,-22.,.19,1.327,deep=.13,send=.17)
    p.pick(m,"buckles",27,-19.,-.33,.61,.137,.194,.868,.39,114,2780)
    p.pick(m,"coat",32,-16.,-.19,1.26,.124,.317,.739,.33,131,2236)
    p.cloth(m,41,.675,-16.,-.09,"wool",fold=.39,send=.24)
    p.pick(m,"wetclay",44,-15.,-.26,1.16,.29,.41,.836,.32,147,2389)
    p.hit(m,52,"hide",-16.,.17,.796,damp=.93,sharp=.32,send=.33)
    p.pick(m,"shudder",49,-15.,.01,1.75,.216,.39,1.077,.2,134,2472)
    p.pick(m,"sleeve",53,-17.,.21,2.115,.164,.274,.984,.39,154,2647)
    p.hit(m,73,"stone",-22.,-.23,.936,damp=.81,sharp=.23,send=.29)
    p.pick(m,"wetclay",77,-14.,.12,3.4,.157,.321,1.261,.24,162,3109)
    p.spill(m,80,.481,28,-17.,.09,461,1547,width=.16)
    p.cloth(m,93,.341,-18.,.17,"leather",fold=.27,send=.29)
    p.pick(m,"wearyworker",91,-15.,-.17,5.18,.203,.344,.929,.22,151,2316)
    p.pick(m,"twill",127,-19.,.12,.76,.163,.264,.819,.21)
    p.pick(m,"leather",132,-18.,.04,.545,.107,.176,.967,.15)
    p.spill(m,132.13,.217,38,-16.,.04,369,2182,width=.13,peak=.24,send=.11)
    p.hit(m,135,"hide",-16.,.03,.926,damp=.87,sharp=.27,send=.16)
    p.pick(m,"keychain",136,-16.,.03,2.59,.123,.094,1.08,.19,398,4896)
    p.hit(m,137,"brass",-19.,.03,1.161,damp=.29,sharp=.28,send=.17)
    p.pick(m,"winded",148,-16.,-.34,3.27,.272,.289,.797,.32,183,2331)
    p.pick(m,"shudder",152,-18.,-.29,1.075,.11,.132,.947,.23,212,2167)
    p.cloth(m,158,.246,-17.,.03,"leather",fold=.61,send=.14)
    p.hit(m,162,"brass",-17.,.02,1.163,damp=.26,sharp=.37,send=.16)
    p.hit(m,163.5,"click",-19.,.03,1.239,damp=.63,sharp=.47,send=.14)
    p.hit(m,177,"click",-14.,.01,1.34,damp=.72,sharp=.86,send=.09)
    p.hit(m,177.13,"frame",-17.,.01,1.16,damp=.24,sharp=.37,send=.09)
    m.space(.79,.052,.28,1758)


def sy_seizures(m):
    # Hard weather, broken boards. Keep the operator's own boots out
    # of time with the soldier. Both hands land before the grit settles.
    p.booth(m,-25.,1.109,.41,[(21,-23.),(35,-27.),(110,-24.)],width=2641,focus=[(1,-2),(63,-2),(84,0),(126,-3),(145,-8),(166,-4)])
    p.spray(m,-19.,-.36,[(1,0),(29,-1),(42,-2),(73,-5),(104,-1),(144,-5),(163,-1),(170,0)],132,1.063)
    p.air(m,-22.,.42,[(1,-1),(27,-4),(56,0),(109,-4),(166,-9)],top=381,wash=2164)
    p.pick(m,"passingsteps",5,-19.,.42,8.915,.169,.226,.813,.27,128,2274)
    p.pick(m,"recover",9,-16.,.02,1.61,.38,.324,.844,.26,138,2814)
    p.pick(m,"sleeve",12,-15.,-.14,2.115,.242,.208,1.104,.24)
    p.hit(m,16,"hide",-15.,-.12,1.09,damp=.68,sharp=.46)
    p.pick(m,"strap",23,-17.,-.11,.63,.171,.216,.893,.22)
    p.pick(m,"wetclay",24,-16.,-.21,7.765,.121,.18,.819,.27,108,2314)
    p.hit(m,27,"plank",-14.,-.19,.896,damp=.82,sharp=.41)
    p.creak(m,26.5,.217,-17.,-.16,162,386,grain_rate=.011)
    p.pick(m,"winded",29,-16.,.04,.23,.175,.139,1.104,.29,146,2768)
    p.spill(m,27,.401,49,-18.,-.18,337,1683,width=.33,material="water")
    p.hit(m,39,"frame",-13.,.27,.673,damp=.77,sharp=.28)
    p.hit(m,39.13,"hide",-16.,.23,.911,damp=.76,sharp=.29)
    p.pick(m,"twill",46,-17.,-.19,.76,.219,.18,.816,.27)
    p.pick(m,"quiet",50,-16.,.04,.24,.174,.318,1.07,.21,156,3146)
    p.hit(m,55,"hide",-16.,.06,1.044,damp=.78,sharp=.27)
    p.pick(m,"tins",56,-20.,.27,1.08,.153,.181,.586,.42,164,1937)
    p.pick(m,"coat",63,-16.,-.13,.34,.214,.337,1.13,.29)
    p.pick(m,"leather",69,-16.,.09,.545,.123,.192,1.07,.21,103,2863)
    p.pick(m,"keychain",80,-15.,.12,4.45,.144,.244,.773,.38,248,3714)
    p.pick(m,"shudder",78,-16.,-.07,1.05,.257,.26,.848,.27,142,2970)
    p.pick(m,"passingsteps",90,-17.,.29,7.625,.141,.32,.912,.31,127,2253)
    p.hit(m,91.7,"plank",-15.,-.1,.849,damp=.69,sharp=.24)
    p.cloth(m,107,.637,-17.,-.16,"hemp",send=.36,fold=.35)
    p.pick(m,"wearyworker",108,-16.,.01,6.73,.291,.194,.937,.27,137,2833)
    p.hit(m,116,"plank",-13.,.19,.927,damp=.87,sharp=.29)
    p.hit(m,120,"plank",-14.,-.11,.861,damp=.73,sharp=.46)
    p.pick(m,"wetclay",116,-16.,.25,4.51,.141,.267,.83,.29,141,2368)
    p.creak(m,118,.327,-20.,.09,179,82,grain_rate=.014)
    p.pick(m,"wearyworker",143,-14.,.06,.205,.132,.242,1.056,.26,174,2334)
    clay(m,136,-15.,-.23,0,scatter=.285,pitch=1.06)
    p.hit(m,136.12,"hide",-15.,-.24,.897,damp=.71,sharp=.42)
    p.pick(m,"gate",141,-15.,.095,.825,.117,.163,.734,.29,156,2280)
    p.hit(m,141.3,"panel",-14.,.12,.816,damp=.96,sharp=.33)
    p.pick(m,"sleeve",143,-17.,.08,1.035,.213,.217,.789,.36)
    p.pick(m,"splash",145,-14.,.025,.495,.132,.247,1.044,.29,168,2583)
    p.spill(m,145,.371,61,-17.,.14,279,1618,width=.27,material="water")
    p.hit(m,151,"plank",-15.,-.07,.763,damp=.76,sharp=.32)
    p.cloth(m,142,.274,-16.,-.09,"wool",fold=.19,send=.32)
    p.spill(m,153,.488,44,-18.,.02,239,1261,material="grit",width=.38)
    p.pick(m,"wetclay",153.75,-15.,-.07,14.87,.175,.264,.977,.28,246,3060)
    p.pick(m,"splash",163,-18.,.41,7.76,.239,.266,.741,.26,483,3314)
    p.spill(m,157,.391,22,-21.,.18,277,1024,width=.14,material="grit")
    m.space(.568,.021,.32,2689)


def alarm(m,at,db,pan,soft=False):
    """A hammered disc suspended on wire. Two broad resonances
    beat against each other as the disc swings on its mounting.
    """
    import numpy as np
    from field8 import TAU, SR, secs, edge
    length=.357 if soft else 2.11
    t=secs(length)
    flat=1.-.016*np.exp(-3.13*t)
    axis=TAU*np.cumsum(flat)/SR
    w=np.zeros_like(t)
    for hz,a,tail in [(193,.64,.964),(342,.8,1.),(348,.46,.846),(553,.34,.647),
                      (697,.41,.771),(1041,.33,.59),(1610,.27,.38),(2123,.14,.29)]:
        s=.65 if soft and hz>500 else 1.
        w+=np.sin(axis*hz)*a*np.exp(-4.8*t/(length*tail))*s
    w*=.62+.38*np.cos(5.85*t+.37)**2
    w+=m.noise(length,136,2268 if soft else 4290)*2.84*np.exp(-214*t)
    m.add(at,edge(w,.00071,.043),db,pan,.61 if not soft else .26)
    p.hit(m,at+.08,"brass",db-5.,pan,.783,damp=.54,sharp=.46,send=.41)


def sy_organ_failure(m):
    from sound_archive8_front import cord
    # The pull fails to send the warning a second time.
    p.booth(m,-24.,.794,.52,[(84,-24.),(118,-23.)],width=1912,focus=[(1,-1),(26,-2),(99,-4),(146,-2),(162,-7),(174,0),(181,1)])
    p.air(m,-21.,-.47,[(1,-2),(28,-4),(64,0),(78,-3),(105,-6),(145,-4),(181,-7)],top=271)
    alarm(m,2,-13.,.09)
    p.pick(m,"scoop",2.56,-15.,.09,.475,.155,.77,.681,.43,148,2743)
    p.pick(m,"chain",9,-19.,.19,3.155,.214,.206,.737,.36)
    p.pick(m,"hack",16,-19.,.12,.531,.273,.156,.927,.25,192,2718)
    p.pick(m,"hack",21,-14.,.09,1.03,.164,.287,.914,.24,114,3025)
    p.cloth(m,30,.437,-15.,.09,"leather",fold=.387)
    p.pick(m,"buckles",32,-15.,.16,.61,.316,.237,.731,.19,116,3017)
    p.hit(m,33,"hide",-15.,.04,.873,damp=.78,sharp=.31)
    p.pick(m,"wearyworker",42,-15.,-.04,3.94,.163,.317,.931,.18,119,3138)
    p.pick(m,"sleeve",53,-17.,.07,1.79,.182,.301,.847,.17)
    p.hit(m,59,"hide",-15.,.26,1.071,damp=.91,sharp=.41)
    p.cloth(m,60,.291,-16.,.26,"hemp",fold=.37,send=.17)
    cord(m,66,-17.,.26,.266,.837,.56,.31)
    alarm(m,71.62,-22.,.39,True)
    p.pick(m,"keychain",74,-20.,.37,3.025,.129,.157,.638,.36,347,3109)
    p.pick(m,"twill",83,-14.,.23,.76,.158,.197,1.094,.19)
    p.pick(m,"passingsteps",86,-16.,.12,7.625,.147,.27,.911,.27,174,2213)
    p.spill(m,87,.329,31,-18.,.18,222,1828,width=.27)
    p.hit(m,96.8,"plank",-14.,.16,.949,damp=.69,sharp=.36)
    clay(m,97.4,-15.,.11,2,pitch=.947)
    p.hit(m,101,"plank",-14.,-.11,1.138,damp=.66,sharp=.29)
    p.hit(m,102,"rail",-21.,-.28,.893,damp=.63,sharp=.31)
    p.spill(m,104,.53,49,-18.,-.17,299,1532,material="grit")
    p.pick(m,"shudder",114,-16.,.07,.69,.236,.34,.895,.19,135,2664)
    p.pick(m,"throat",125,-14.,.02,.47,.137,.287,.817,.19,132,2033)
    p.draught(m,127,.412,-17.,.04,486,243,drag=.779,send=.17)
    p.pick(m,"expire",134,-17.,.02,.975,.143,.234,.844,.13,151,1937)
    p.pick(m,"coat",144,-16.,.18,.34,.173,.242,.883,.16,81,2395)
    p.hit(m,146,"rail",-21.,.27,.939,damp=.37,sharp=.31)
    p.cloth(m,153,.59,-17.,.12,"wool",send=.17,fold=.45)
    p.grit(m,157,.239,-18.,.13,.913,send=.23)
    p.hit(m,165.18,"hide",-15.,.29,.916,damp=.67,sharp=.37,send=.19)
    p.pick(m,"satchel",165,-17.,.16,.255,.14,.27,.764,.26,106,2586)
    p.cloth(m,167,.233,-16.,-.05,"wool",fold=.26,send=.18)
    p.hit(m,169.86,"plank",-15.,-.09,.707,damp=1.13,sharp=.19,send=.26)
    p.spill(m,170,.302,43,-19.,-.17,209,1332,material="water",width=.25)
    p.hit(m,171,"sole",-15.,-.11,.739,damp=1.38,sharp=.26,send=.21)
    p.hit(m,177,"hide",-15.,-.13,.773,damp=1.1,sharp=.19,send=.17)
    p.hit(m,177.1,"frame",-17.,-.13,.632,damp=.83,sharp=.16,send=.21)
    p.hit(m,172.3,"click",-16.,.38,.721,damp=.81,sharp=.49,send=.07)
    p.hit(m,173.15,"frame",-14.,.37,.842,damp=.57,sharp=.91,send=.11)
    p.draught(m,174,.388,-19.,.36,181,333,drag=.67,send=.24)
    m.space(.54,.021,.34,2210)


SCENES={f.__name__:f for f in (ev_graves,sy_internal_haem,sy_haem_shock,sy_paralysis,sy_seizures,sy_organ_failure)}
