"""Public records before electrical location sound.

The six historical scenes use different listening positions. Leave the palace
pilot to its approved field8 track. Keep music out of every optical stem.
"""
from field8 import TAU, SR, edge, secs, speed, take, band, mono, scale
import sound_archive8_practical as p
import numpy as np


def _detector(m):
    """Valve hum and interfering stations appear only as the dial moves past."""
    t=m.clock
    hum=.74*np.sin(TAU*100*t)+.46*np.sin(TAU*50*t)+.11*np.sin(TAU*200*t)
    hum*=p.level(t,[(1,-42),(26,-31),(35,-2),(49,-1),(61,0),(72,-6),(117,-4),(127,-1),(154,-14),(168,-10)])
    m.add(1,hum,-32.,-.29,.11)
    noise=m.noise(m.duration,280,2871)
    noise*=p.level(t,[(1,-35),(24,-18),(38,-3),(49,-9),(57,0),(63,-4),
                     (72,-12),(88,-8),(97,-16),(114,-6),(131,-4),(144,-18),(160,-30)])
    m.add(1,noise*p.grain(m,t,.033,.64),-17.,-.184,.07)
    p.arc(m,25,.409,-19.,-.22,191,3418,137,send=.05)
    p.arc(m,49,.221,-16.,-.22,232,3760,291,send=.06)
    p.arc(m,115,.668,-19.,-.18,372,2562,123,send=.06)
    # A brief no-man's-land between two stations. Never a pitched ostinato.
    u=secs(.31)
    pitch=344.+552.*u+855.*u**2+27.*np.sin(42*u)
    w=np.sin(TAU*np.cumsum(pitch)/SR)*p.grain(m,u,.012)
    m.add(54,edge(w,.052,.12),-30.,-.14,.031)
    # Receiver leakage. Repeat only the pinched edges of an indistinct
    # vocalization inside a narrow bakelite earpiece, without a spoken line.
    for f,cut,k,db in [(66,.283,.932,-15.),(80,.201,.916,-19.),(90,.113,.946,-22.)]:
        clip=mono(take("wearyworker")[round(3.12*SR):round((3.12+cut)*SR)])
        voice=speed(clip,k)
        voice=band(voice,372,2034,4.)
        d=len(voice)/SR
        grit=m.noise(d,340,1741)
        env=p.grain(m,secs(d),.016)
        sound=np.tanh(scale(voice)*1.24+grit*.22)*env
        m.add(f,edge(sound,.011,.043),db,.178,.085)


def hi_wireless(m):
    p.booth(m,-27.,.844,-.67,[(66,-24.),(128,-28.)],lamp=-29.,width=1630,
            focus=[(1,-1),(34,-4),(71,-9),(102,-2),(152,0)])
    p.arc(m,1,1.78,-22.,-.75,162,2210,49,send=.25)
    p.arc(m,104,1.37,-25.,-.61,231,2370,19,send=.38)
    for j,at in enumerate((5,34.93,64.89,94.86,124.83,154.8)):
        p.hit(m,at,"click",-24.-(4. if j in [1,2] else 0.),.59,.75,damp=.94,sharp=.51,send=.38)
        p.hit(m,at+1.16,"click",-28.,.62,.678,damp=.74,send=.32)
    p.pick(m,"leather",10,-15.,-.21,.345,.224,.442,.96,.21,397,3980)
    p.creak(m,11,.292,-19.,-.15,528,266,grain_rate=.0074,colour=3180)
    p.pick(m,"dial",24,-12.,-.153,.205,.132,.294,1.18,.24,174,4600)
    _detector(m)
    p.hit(m,48,"click",-16.,-.07,.72,damp=.77)
    p.pick(m,"pen",49,-19.,-.11,.995,.08,.167,.81,.11,336,3981)
    p.pick(m,"recover",77,-17.,.28,.76,.28,.21,.827,.084,246,2860)
    p.pick(m,"passingsteps",97,-16.,.46,3.35,.19,.28,.727,.32,119,1809)
    p.creak(m,96,.397,-21.,.42,165,219,grain_rate=.023)
    p.pick(m,"dial",113,-15.,-.29,.565,.186,.224,.847,.22)
    p.pick(m,"twill",125,-21.,.22,.76,.37,.23,1.212,.27)
    p.pick(m,"hmm",140,-20.,.23,.2,.17,.45,.867,.249,137,2420)
    p.pick(m,"coat",149,-14.,.05,1.26,.31,.37,1.044,.21)
    p.pick(m,"chair",163,-12.,.47,1.07,.397,.456,.893,.4)
    p.pick(m,"breathing",168,-18.,.34,.17,.156,.236,1.136,.16,191,3204)
    m.space(.591,.014,.43,3190)


def hi_tutankhamun(m):
    # Up to 91 the camera is in the narrow passage. The slight draft carries
    # plaster away from the light. The room on the far side has a second,
    # much longer reflection. Keep its release audible through the return.
    p.booth(m,-27.,.762,.43,[(45,-24.),(91,-22.),(157,-25.)],lamp=-28.,width=1570,
            focus=[(1,-2),(24,0),(60,-5),(85,-4),(93,-11),(134,-8),(157,-2),(170,-5)])
    p.air(m,-23.,-.15,[(1,-1),(24,0),(40,-7),(86,-12),(101,-9),(131,-4),(148,-7),(173,-15)],
          bass=51,top=212,wash=783)
    p.pick(m,"passingsteps",5,-17.,-.41,7.625,.211,.497,.81,.32,219,2867)
    p.hit(m,11,"stone",-18.,.24,.764,damp=.52,sharp=.72,send=.51)
    p.pick(m,"leather",11,-15.,.163,.345,.113,.277,1.071,.34)
    p.cloth(m,17,.421,-17.,.02,"twill",send=.32)
    p.arc(m,23,.467,-22.,-.07,741,3806,172)
    p.draught(m,24,.791,-22.,-.092,1768,1216,drag=.73,send=.49)
    p.grit(m,33,.829,-16.,.37,.879,send=.47)
    p.hit(m,39,"stone",-19.,.32,.79,damp=.75,send=.46)
    p.pick(m,"leather",45,-14.,.17,1.785,.34,.438,.971,.29)
    p.pick(m,"breathing",59,-16.,-.23,.209,.204,.17,.793,.18,206,3511)
    p.spill(m,68,.64,31,-18.,-.42,313,2432,material="chips",peak=.19,send=.52)
    p.hit(m,70,"stone",-16.,-.36,.615,damp=1.14,send=.47)
    p.hit(m,71.8,"stone",-21.,-.31,.758,damp=.83,send=.52)
    p.pick(m,"twill",81,-19.,.05,.185,.173,.318,1.17,.12)
    p.pick(m,"shiver",84,-16.,-.38,.86,.276,.36,1.145,.57,239,2144)
    p.draught(m,82,.286,-18.,-.35,1187,2274,drag=.45,send=.44)
    p.cloth(m,157,.285,-21.,.24,"canvas",send=.19)
    p.pick(m,"wearyworker",170,-19.,.41,3.265,.19,.34,1.09,.41,106,1324)
    p.draught(m,171,.453,-19.,.39,670,1437,drag=.27,send=.28)
    m.space(.398,.011,.56,2810)
    m.send.fill(0.)
    p.arc(m,91,.583,-23.,-.08,703,3780,193,send=.25)
    p.air(m,-21.,.248,[(1,-62),(90,-42),(96,-15),(119,0),(144,-5),(161,-40)],top=115,wash=618,send=.69)
    # Neutral cavity noise and a small cascade make the depth legible.
    p.spill(m,112,1.21,19,-21.,.42,304,1481,peak=.36,material="chips",send=.72)
    p.hit(m,117,"stone",-21.,.34,.681,damp=.78,sharp=.78,send=.76)
    p.pick(m,"earthenware",136,-16.,-.31,.875,.167,.41,.831,.78,226,4406)
    p.spill(m,134,.623,31,-19.,-.31,238,2446,material="grit",peak=.23,send=.67)
    m.space(1.633,.056,.818,2020)


def _propeller(m):
    # One last uneven half-revolution. Two small clacks still make it out of
    # the wet air after it stops. Never imply a running engine in the insert.
    t=secs(.886)
    a=np.zeros_like(t)
    for j,d in enumerate((.011,.094,.191,.32,.49,.765)):
        x=t-d
        speed=1.04-.087*j
        env=np.where(x<0,0.,np.exp(-np.maximum(0.,x)*(22.-j*.69)))
        rotor=np.sin(TAU*x*84.*speed)+.48*np.sin(TAU*x*129.*speed)
        rotor+=m.noise(.886,94,941)*2.53
        a+=rotor*env*(1.-.089*j)
    m.add(1,edge(a,.03,.19),-12.,-.43,.21)
    p.hit(m,10,"panel",-16.,-.29,.917,damp=.48,sharp=.39)
    p.pick(m,"keychain",25,-17.,-.36,3.025,.123,.309,.58,.43,312,5140)


def hi_transatlantic(m):
    p.booth(m,-27.,.937,.68,[(50,-26.),(101,-21.)],width=2550)
    p.air(m,-18.,-.39,[(1,-2),(10,-1),(21,-3),(41,-1),(58,-6),(79,-3),(99,-2),(123,0),(139,-4),(157,-.5),(180,-1)],
          bass=41,top=278,wash=1580,send=.09)
    p.cloth(m,21,1.19,-19.,.61,"hemp",send=.12,fold=.49)
    _propeller(m)
    p.string(m,27,.482,-22.,-.28,212,-34,send=.31)
    p.pick(m,"yardcalls",39,-16.,.552,5.59,.349,.351,.907,.66,188,1672)
    p.hall(m,51,1.4,-20.,-.24,2.981,pickup="splash",tone=.729,bounds=(162,1747),send=.26)
    p.pick(m,"leather",58,-14.,-.06,.545,.241,.428,.84,.18)
    p.pick(m,"passingsteps",66,-13.,.07,9.715,.144,.263,.78,.29,71,2511)
    p.spill(m,66,.39,56,-19.,.03,176,2110,material="water")
    p.pick(m,"knock",73,-14.,.32,.305,.19,.381,.82,.26,96,2604)
    p.creak(m,71,.47,-16.,.31,171,210,send=.26)
    for frame,k in [(81,1.08),(90,.836),(101,.951),(126,1.219)]:
        p.hit(m,frame,"click",-22. if frame>91 else -18.,-.44,.704*k,damp=1.03,send=.31)
    p.cloth(m,109,.519,-17.,-.329,"leather",fold=.62)
    p.pick(m,"sleeve",111,-16.,-.291,1.79,.17,.481,.816,.18)
    p.pick(m,"shudder",115,-14.,-.02,1.75,.139,.25,.936,.31,118,3120)
    p.pick(m,"yardcalls",139,-18.,.53,9.265,.25,.351,1.12,.54,221,1744)
    p.pick(m,"twill",160,-17.,-.3,.76,.29,.216,.888,.16)
    p.pick(m,"coat",174,-14.,-.31,.34,.316,.287,1.168,.14)
    p.hit(m,174,"hide",-16.,-.24,.777,damp=.61,send=.14)
    m.space(.421,.041,.28,2210)


def _barrel(m, f, db, pan, height, ring):
    # The head flexes against the hoop. The first two impacts bounce clear.
    p.cloth(m,f-2.8,.157,db-9.,pan+.06,"canvas",send=.14,fold=.44)
    p.hit(m,f,"panel",db,pan,height,damp=.894,sharp=.429,send=.44)
    p.pick(m,"knock",f,db-2.,pan,.305,.028,.301,height,.53,78,3516)
    p.hit(m,f+.54,"frame",db-5.,pan,.97*height,damp=.521,send=.37)
    if ring:
        p.pick(m,"chain",f+3.9,db-5.,pan+.113,.46,.116,.341,.792/height,.59,157,4823)
        p.hit(m,f+4.6,"tin",db-12.,pan+.09,.722,damp=.59,sharp=.62,send=.33)


def hi_prohibition(m):
    p.booth(m,-26.,.938,.516,[(44,-22.),(89,-24.)],width=2410)
    p.air(m,-26.,.177,[(1,0),(26,-3),(42,-5),(76,-1),(103,-8),(171,-7)],top=306)
    p.hall(m,1,m.duration,-22.,-.39,5.442,tone=1.04,send=.56,bounds=(154,2016),
           focus=[(1,0),(38,-3),(65,-7),(91,-11),(109,-8),(121,-6),(149,-1),(158,-5),(168,-9)])
    p.hall(m,1,1.718,-24.,.21,1.844,pickup="splash",tone=.832,bounds=(192,2553),send=.14)
    p.pick(m,"leather",12,-17.,-.134,.345,.193,.39,1.066,.28)
    p.creak(m,12,.232,-21.,-.23,278,206,send=.29)
    _barrel(m,32,-12.,-.032,.963,True)
    p.pick(m,"sleeve",49,-16.,-.274,2.115,.264,.39,.782,.24)
    p.pick(m,"pant",61,-14.,-.18,2.71,.31,.167,.87,.21)
    _barrel(m,70,-10.,.21,.882,True)
    p.hit(m,72.3,"plank",-17.,.21,1.29,damp=.78)
    p.creak(m,81,.39,-16.,.17,153,282,grain_rate=.018)
    p.pick(m,"strap",94,-19.,-.29,1.185,.332,.23,.892,.29,119,2438)
    _barrel(m,108,-9.,-.04,.769,False)
    p.pick(m,"check",108,-11.,-.08,.97,.027,.327,1.318,.47)
    p.hit(m,110,"brass",-17.,.076,.726,damp=.91)
    p.spill(m,109,.56,69,-17.,.18,459,2830,material="chips",send=.44)
    p.hall(m,110,2.57,-14.,.063,.09,pickup="splash",tone=1.175,send=.28,bounds=(113,5648),rise=.056,fall=.098)
    p.spray(m,-18.,-.18,[(1,-83),(110,-63),(119,-6),(123,-3),(141,0),(174,-1)],569,1.06,send=.33)
    p.spill(m,119,.527,156,-13.,-.26,556,2600,material="water",peak=.54,send=.38)
    p.spill(m,123,.391,72,-14.,.043,318,1760,material="water",peak=.123,send=.56)
    p.pick(m,"spigot",138,-16.,-.231,3.29,.197,.629,.771,.41)
    p.hit(m,139,"rail",-21.,-.143,.518,damp=.491,send=.41)
    # Short, distant reed horn heard from the street over the grating.
    t=secs(.452)
    hz=216+27*np.minimum(t*17.,1.)-33*np.clip((t-.312)*8.,0.,1.)
    phase=np.cumsum(hz)*TAU/SR
    klaxon=np.tanh(2.7*np.sin(phase)+.55*np.sin(phase*2.))
    klaxon*=.91+.09*np.sin(59*t)
    m.add(148,edge(band(klaxon,190,1406),.072,.149),-27.,-.634,.68)
    p.hall(m,146,.891,-20.,.41,3.63,pickup="crowd",tone=1.058,bounds=(212,1710),send=.681,rise=.198)
    p.street(m,154,.966,-22.,.44,.768)
    p.hall(m,162,.86,-17.,.14,6.96,pickup="splash",tone=.537,send=.58,bounds=(95,847),rise=.137)
    m.space(.818,.041,.44,2575)


def _column(m,f,db,pan,texture=1.,depth=.54):
    # A deep rank, as heard between buildings. Initial heels nearly coincide,
    # then separate as each person transfers their weight onto uneven paving.
    if texture>1.:
        # Walking shoes spread along the edge of the kerb. Keep the cadence
        # in pairs without giving the front row the weight of army boots.
        mark=m.rng.choice([8.915,9.715,10.525,11.505,12.275])
        p.pick(m,"passingsteps",f,db-3.,pan,mark,.102,.238,texture,depth,144,3067)
        p.pick(m,"passingsteps",f+1.4,db-6.,pan-.17,15.25,.11,.144,.79*texture,depth,142,3016)
        p.hit(m,f+2.27,"heel",db-11.,pan+.1,texture,damp=.56,send=depth)
        return
    for i in range(5):
        shift=m.rng.uniform(-1.05,.56)+i*.27
        x=max(-.88,min(.88,pan+m.rng.uniform(-.41,.41)))
        k=m.rng.uniform(.731,1.18)*texture
        p.hit(m,f+shift,"heel" if i%2 else "sole",db-8.-i*.837,x,k,
              damp=m.rng.uniform(.54,1.14),sharp=.53,send=depth)
    p.pick(m,"passingsteps",f,db-3.,pan,m.rng.choice([1.15,2.27,3.35,5.555]),.097,.288,texture,depth,112,2812)
    ext=.242
    t=secs(ext)
    pressure=m.noise(ext,115,312)*p.grain(m,t,.015)
    m.add(f-.25,edge(pressure,.017,.17),db-9.,pan*.65,depth)


def hi_suffrage(m):
    p.booth(m,-27.,1.006,.61,[(64,-26.),(119,-24.)],width=1842)
    p.hall(m,1,m.duration,-17.,-.193,6.3,tone=1.126,bounds=(154,2920),send=.56,
           focus=[(1,-6),(17,-3),(46,0),(65,-4),(78,-7),(110,-6),(121,-10),(142,-12),(158,-19)])
    p.hall(m,1,2.621,-21.,.52,.186,pickup="crowd",tone=1.058,bounds=(318,2372),send=.58)
    p.hall(m,77,2.57,-23.,-.378,1.104,send=.67,bounds=(166,1880),rise=.28,fall=.516)
    for f,x,k,db in [(4,-.11,1.13,-14.),(19,.063,1.264,-14.),(34,-.14,1.141,-16.),
                      (49,.054,1.093,-16.),(64,-.119,1.154,-16.),(79,.13,1.24,-21.),
                      (94,.269,1.16,-23.),(109,.32,1.125,-22.),(125,.41,1.09,-21.),(141,.44,1.11,-25.)]:
        _column(m,f,db,x,k,.57)
    p.pick(m,"scoop",18,-15.,-.43,.205,.123,.226,.86,.68,106,2119)
    p.hit(m,19.1,"heel",-18.,.391,1.27,sharp=.627,send=.73)
    p.cloth(m,24,.823,-16.,-.251,"linen",send=.51,fold=.35)
    p.paper(m,31,-23.,-.28,1.19,fold=2)
    # A call up the column, then a single higher voice clear of the group.
    for t,a,k,x in [(38,3.18,1.118,.351),(38.32,3.33,.94,-.225),(40,3.128,1.23,.075)]:
        p.hall(m,t,.482,-21.,x,a,pickup="crowd",tone=k,bounds=(247,2818),send=.54,rise=.074,fall=.188)
    p.pick(m,"yardcalls",61,-18.,.394,1.13,.161,.429,1.16,.392,268,3187)
    # As the lens finds the handbill the crowd is left on the far wall.
    p.cloth(m,72,.425,-19.,.324,"twill")
    p.paper(m,77,-14.,.23,.945,fold=1,send=.18)
    p.arc(m,80,.192,-25.,.16,1440,4165,98,send=.08)
    p.pick(m,"writing",92,-13.,-.036,3.065,.191,.21,.981,.125,388,4846)
    p.paper(m,94,-17.,-.076,1.173,fold=0,send=.155)
    p.pick(m,"sleeve",100,-15.,.39,1.035,.179,.317,1.217,.181)
    p.pick(m,"twill",118,-15.,.46,.76,.328,.295,.846,.182)
    p.cloth(m,120,.429,-17.,-.32,"linen",send=.13,fold=.427)
    p.pick(m,"passingsteps",123,-16.,-.36,7.625,.152,.292,1.106,.26,176,3810)
    p.pick(m,"breathing",142,-15.,-.18,.216,.186,.279,1.022,.144)
    p.paper(m,154,-17.,-.32,.927,fold=1,send=.21)
    p.pick(m,"writing",160,-16.,-.22,4.815,.16,.216,1.21,.213,339,3840)
    m.space(.904,.042,.49,2617)


def _side_drum(m,f,db,pan,length):
    # One loose buzz from a wire snare passing the microphone. The sound
    # dissociates from the footsteps. No tune or sequence of drum strokes.
    t=secs(length)
    buzz=np.zeros_like(t)
    pos=0
    while pos<len(buzz):
        n=min(len(buzz)-pos,int(SR*.086))
        u=t[:n]
        event=m.rng.standard_normal(n)*np.exp(-u*94)
        event+=.39*np.sin(TAU*252.*u)*np.exp(-u*61)
        buzz[pos:pos+n]+=event*m.rng.uniform(.493,1.)
        pos+=round(SR*m.rng.uniform(.012,.036))
    y=band(buzz,151,2676,3.)
    m.add(f,edge(y,.082,length*.674),db,pan,.52)


def hi_peace_day(m):
    p.booth(m,-29.,.873,-.58,[(53,-19.),(115,-25.)],width=2220)
    p.hall(m,1,m.duration,-20.,.173,5.714,tone=.88,bounds=(101,1801),send=.682,
           focus=[(1,-2),(39,0),(56,-3),(84,-7),(97,-9),(112,-5),(126,-6),(151,-13),(165,-14)])
    p.air(m,-22.,-.37,[(1,0),(34,-2),(52,-3),(71,-9),(100,-12),(115,-8),(127,-4),(146,-8),(165,-11)],
          top=295,wash=866)
    # Catches moving on distant straps, no music in the covering track.
    p.pick(m,"chain",8,-20.,.44,3.155,.37,.612,1.04,.77,227,2318)
    p.pick(m,"scoop",19,-23.,.38,.45,.126,.24,1.243,.71,192,2113)
    _column(m,5,-20.,.14,.84,.79)
    _column(m,21,-14.,.02,.929,.69)
    p.paper(m,34,-16.,-.56,1.147,fold=0,send=.592)
    p.cloth(m,38,.582,-19.,-.4,"linen",send=.483)
    _column(m,38,-17.,.16,.891,.64)
    _side_drum(m,52,-19.,-.52,.678)
    _column(m,54,-15.,-.12,.741,.59)
    p.pick(m,"leather",68,-16.,-.29,.545,.371,.373,.937,.319)
    p.hit(m,68.3,"frame",-15.,-.35,1.28,damp=.713,send=.28)
    p.pick(m,"twill",80,-14.,.239,.185,.164,.475,.913,.246)
    # As the soldier cups the medals the weight of the metal dies out.
    p.pick(m,"chain",83,-16.,.22,.46,.146,.279,.73,.36,226,5126)
    p.pick(m,"china",88,-18.,.222,.37,.107,.13,1.114,.25,308,5696)
    p.pick(m,"buckles",90,-16.,.193,.38,.108,.081,.934,.217,107,2306)
    p.hit(m,91,"hide",-13.,.15,.694,damp=.45,sharp=.214,send=.146)
    p.pick(m,"passingsteps",105,-12.,-.1,5.555,.17,.36,.818,.44,50,2416)
    p.pick(m,"passingsteps",114,-14.,.281,2.27,.167,.29,.729,.375,94,2118)
    _column(m,121,-21.,-.438,.713,.74)
    p.cloth(m,128,.317,-15.,.31,"linen",send=.16,fold=.62)
    p.paper(m,132,-18.,.367,1.066,fold=1,send=.21)
    _side_drum(m,135,-25.,-.631,.67)
    p.pick(m,"recover",143,-13.,-.11,.76,.332,.246,1.147,.152,159,3891)
    p.pick(m,"coat",145,-15.,.06,1.26,.284,.407,1.326,.18)
    p.creak(m,158,.186,-18.,.123,437,338,grain_rate=.011,send=.183,colour=2250)
    p.pick(m,"sleeve",161,-17.,-.08,1.79,.153,.218,1.142,.114)
    m.space(1.14,.034,.523,2361)


SCENES={f.__name__:f for f in (
    hi_wireless,hi_tutankhamun,hi_transatlantic,hi_prohibition,hi_suffrage,hi_peace_day)}
