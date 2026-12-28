"""Domestic, street and broadcast recordings. Cue positions are one-based."""
from field8 import secs, edge, band, take, SR, TAU
import numpy as np


def bath(m,air,pipe,fan=-25.,pitch=.88):
    t=m.clock
    # The blade is missing a tooth. A second shadow pulley turns at 50 Hz.
    rot=49.63*t+np.sin(t*1.16)*.157
    motor=.66*np.sin(TAU*rot)+.28*np.sin(TAU*rot*4.)+.16*np.sin(TAU*rot*7.04)
    hiss=m.noise(m.duration,100,321)*(.61+.35*np.sin(t*3.75))
    m.add(1,motor+.23*hiss,-33.,.51,.166)
    m.add(1,(.8*m.noise(m.duration,65,490)+.26*m.noise(m.duration,509,1160))*air,-21.+18.*np.log10(np.max(air)), -.16,.26)
    m.add(1,m.noise(m.duration,260,2820)*pipe,-23.+20.*np.log10(max(.01,np.max(pipe))),-.56,.49)
    m.fx("extractor",1,fan,.68,.74,7.26,pitch,.01,.34,49,3369)


def bowl(m,f,pan,k=1.,level=-14.):
    # Short pulse with a descending ceramic ring. Avoid turning a real
    # droplet into the rhythmic plink of a UI notification.
    m.fx("splash",f,level,pan,6.91,7.8,k,.394,.47,140,9231)
    m.modal(f,1227.*k,.105,level-8.,pan,.31,(1.,1.51,2.45,3.113))
    m.modal(f,514.*k,.38,level-12.,pan,.52,(1.,1.37,3.573),.68)


def sy_rash(m):
    t=m.clock
    pulse=np.interp(t,[0,1.65,1.73,1.94,2.38,4.99],[1.,.91,.18,.51,.11,.035])
    bath(m,.86-.39*pulse,pulse,-23.,1.1)
    m.fx("splash",1,-21.,-.59,1.49,3.17,.87,0.,.43,314,4700)
    m.fx("gown",16,-16.,.14,.67,1.67,1.04,.27,.42)
    for f,k,pan in [(24,1.,-.17),(28,.78,-.14),(37,.86,-.15),(99,.79,.28),(113,1.12,.31)]:
        m.scuff(f,.151*k,-18.5 if f<70 else -24.,pan,251,4570,.041,.24)
    m.fx("spigot",52,-12.,-.45,.45,1.47,.82,.47,.53)
    m.modal(55,211.,.46,-15.,-.51,.72,(1.,1.76,4.34,5.74))
    m.fx("strap",82,-20.,.13,.22,1.23,1.27,.38,.28,210,4100)
    m.fx("inhale",105,-10.5,.06,.03,.947,1.08,.27,.49,119,6700)
    m.fx("gown",112,-16.,.02,1.75,3.51,1.16,.37,.26)
    bowl(m,131,-.32,.83,-12.)
    m.space(.67,.009,.68,4930)


def sy_haemophilia(m):
    t=m.clock
    bath(m,.57+.37*np.cos(t*1.23),.22,-23.,.78)
    m.fx("street",1,-29.,-.64,.02,1.61,.62,.32,.17,70,569)
    m.fx("envelope",10,-16.,-.22,.53,1.63,1.18,.25,.33,330,6430)
    bowl(m,17,.08,1.31,-17.)
    m.fx("intake",27,-17.,-.02,.024,.759,.89,.31,.29,141,3391)
    m.fx("writing",37,-21.,-.15,.14,.87,.68,.19,.24,499,3800)
    m.scuff(49,.49,-18.,.29,414,3400,.041,.39)
    m.fx("gown",56,-14.,-.17,.58,2.35,.92,.19,.23,81,5345)
    m.fx("spigot",92,-18.,.48,3.05,3.74,.861,.299,.32,123,4370)
    m.modal(94,466.,.42,-21.,.5,.74)
    m.fx("catch",104,-12.,.07,.03,1.34,.982,.24,.39,116,4631,channel=1)
    m.fx("envelope",117,-19.,-.24,2.13,2.925,1.22,.11,.16,260,3600)
    m.fx("inhale",134,-15.,-.13,.98,2.19,1.16,.26,.5)
    bowl(m,134,-.16,1.03,-18.)
    m.space(.72,.011,.59,4645)


def ab_drug(m):
    t=m.clock
    bath(m,.756+.134*np.sin(t*.86),.164,-24.,.92)
    m.fx("envelope",13,-13.,-.45,.73,1.98,1.4,.31,.16,420,7600)
    m.fx("writing",21,-22.,-.27,6.07,6.75,1.14,.21,.18,410,5201)
    for at,db,pan in [(36,-20.,-.32),(39,-17.,-.19),(41,-23.,-.17),(63,-24.,-.11),(67,-19.,.09),(71,-17.,.11)]:
        for i in range(3):
            m.modal(at+i*.38,865.*m.rng.uniform(.88,1.17),.076,db-i*2.,pan,.88,(1.,1.67,3.348),.33)
    m.fx("winded",48,-18.,-.237,1.45,2.349,.919,.349,.312,142,2073)
    m.fx("tumbler",52,-17.,-.21,2.597,3.514,.914,.356,.319,141,2136)
    m.fx("stopper",76,-9.,.07,.04,.89,1.19,.195,.55)
    m.modal(76,313,.19,-11.,.12,.9)
    m.fx("spigot",80,-13.,.38,2.99,4.12,1.11,.354,.56)
    for i in range(17):
        m.modal(80+1.79*i-.045*i*i,340+2.5*i,.055,-20.-.74*i,.3+.024*i,.62,(1.,1.9,4.62))
    m.fx("gown",95,-16.,-.18,.06,.94,1.04,.09,.3)
    m.fx("hack",102,-9.,-.2,.79,1.524,.78,.235,.48,69,3990)
    m.fx("pant",118,-14.,-.09,.21,1.47,1.07,.17,.57)
    m.fx("croak",136,-9.5,-.29,.287,1.708,.943,.302,.472,89,3773)
    m.fx("hack",177,-12.,-.226,.894,1.512,.893,.144,.362,126,2389)
    m.fx("splash",175,-16.,.39,6.044,7.942,.783,1.256,.647,128,2250)
    m.fx("sleeping",184,-16.,-.163,5.948,7.084,1.065,.392,.373,173,2213)
    m.space(.55,.012,.58,3620)


def perform(m):
    scenes={"sy_rash":sy_rash,"sy_haemophilia":sy_haemophilia,"ab_drug":ab_drug,
            "ns_prague":ns_prague,"ns_ward":ns_ward,"ab_hive":ab_hive,"ev_cure":ev_cure}
    scenes.update({"ns_kitchen":ns_kitchen})
    scenes.update({"sy_paranoia":sy_paranoia,"sy_seizures":sy_seizures,"sy_pulm_fibrosis":sy_pulm_fibrosis})
    scenes.update({"sy_tumours":sy_tumours,"sy_diarrhoea":sy_diarrhoea,"ab_horde":ab_horde,"ab_bite":ab_bite})
    from sound_modern8_window import ab_risen
    scenes["ab_risen"]=ab_risen
    import sound_modern8_ward as visits
    if m.tid in visits.cues:
        return visits.cues[m.tid](m)
    import sound_modern8_home as flats
    if m.tid in flats.cues:
        return flats.cues[m.tid](m)
    import sound_modern8_public as public
    if m.tid in public.cues:
        return public.cues[m.tid](m)
    import sound_modern8_night as night
    if m.tid in night.cues:
        return night.cues[m.tid](m)
    import sound_modern8_store as stores
    if m.tid in stores.cues:
        return stores.cues[m.tid](m)
    import sound_modern8_service as dispatch
    if m.tid in dispatch.cues:
        return dispatch.cues[m.tid](m)
    import sound_modern8_outage as outages
    if m.tid in outages.cues:
        return outages.cues[m.tid](m)
    import sound_modern8_history as events
    if m.tid in events.cues:
        return events.cues[m.tid](m)
    scenes[m.tid](m)


def pulse(m,at,d,hz,level,pan,attack=.003,release=.03,send=.24):
    x=secs(d)
    y=np.sin(TAU*hz*x)+.14*np.sin(TAU*hz*2.*x)+.18*np.sin(TAU*hz*3.01*x)
    m.add(at,edge(y,attack,release),level,pan,send)


def ns_prague(m):
    t=m.clock
    vent=(.22*np.sin(TAU*97.47*t)+.82*m.noise(m.duration,68,393)+.19*m.noise(m.duration,701,1880))
    m.add(1,vent*np.interp(t,[0.,2.6,3.1,3.6,4.8,5.6,6.4,7.2],[.63,.69,.41,.59,.38,.45,.94,1.]),-20.,.12,.41)
    m.fx("extractor",1,-24.,.27,.166,6.99,.833,.131,.34,99,1790)
    m.fx("writing",12,-19.,-.37,.029,.891,.64,.17,.32,371,5310)
    m.fx("twill",21,-23.,-.37,.05,.85,.82,.36,.41,191,4700)
    def receiver(start,length,rate):
        # A coin-sized motor on a resilient foot. The case briefly
        # lifts off the desk and its different resonances beat together.
        x=secs(length)
        curve=np.clip(np.minimum(x/.051,(length-x)/.069),0.,1.)
        turns=np.cumsum((73+rate*curve+1.71*np.sin(63*x)))/SR
        a=TAU*turns
        jitter=m.noise(length,384,2900)
        edge_burst=(np.cos(a)**23)*jitter
        buzz=.37*np.sin(a)+.45*np.sin(2*a)+.11*np.sin(3*a)+.045*np.sin(7*a)+.54*edge_burst
        m.add(start,edge(buzz*curve,.022,.037),-14.,-.36,.57)
        m.modal(start+.37,178.,.16,-21.,-.31,.68,(1.,1.39,3.53,5.17))
        m.modal(start+length*30-.38,146.,.149,-21.,-.36,.61)
    receiver(26,.418,51.)
    receiver(48,.946,46.)
    m.fx("gown",45,-26.,-.18,1.49,2.66,.92,.41,.37,129,4210)
    m.fx("dial",68,-12.,-.36,.036,.493,1.19,.17,.38,131,5220)
    pulse(m,78,.075,1662.,-22.,-.34)
    m.fx("leather",82,-22.,-.35,.22,1.27,.836,.29,.26,230,3770)
    # Behind a locked door and again in the monitor speaker, too soon.
    for f,db,pan,speed_ in ((91,-13.,.66,.66),(100,-19.,.21,1.16)):
        m.fx("knock",f,db,pan,.0,1.31,speed_,.306,.89,76,1540)
        m.modal(f,107.*speed_,.61,db-3.,pan,.69,(1.,1.82,3.2),.84)
    m.fx("hinge",117,-14.,.68,.0,1.51,.76,.71,.69,100,3650)
    m.fx("soles",116,-19.,-.13,2.45,3.35,.79,.31,.63)
    m.fx("spring",126,-17.,.55,.027,1.,.92,.231,.31)
    m.fx("sleeve",133,-19.,-.14,1.43,2.51,.88,.19,.27)
    m.fx("lock",139,-17.,.46,.015,.747,.83,.261,.39)
    m.fx("envelope",150,-16.,.47,2.78,3.689,.87,.34,.36)
    m.fx("stamp",161,-8.,.51,4.27,5.1,.86,.12,.52,81,4910)
    m.modal(161,146.,.13,-16.,.43,.83,(1.,1.93,3.71))
    m.fx("writing",166,-18.,.41,.32,1.07,.72,.29,.58,379,6800)
    m.fx("envelope",168,-18.,.44,.45,1.56,1.24,.32,.46,128,6800)
    m.fx("china",178,-14.,.48,.04,.94,.53,.325,.46,42,7100)
    m.modal(178,263.,.17,-16.,.39,.63)
    m.fx("strap",194,-21.,.11,.41,1.17,1.19,.32,.32)
    m.fx("intake",195,-16.,-.04,.03,.88,1.15,.34,.59,187,3291)
    m.fx("dial",202,-18.,.26,.02,.61,.82,.18,.41)
    pulse(m,205,.44,439.,-24.,.21)
    m.modal(214,577.,.079,-15.,.32,.73)
    m.space(.66,.009,.61,3080)


def backwards(m,name,at,db,pan,begin,end,k,contact,send=.43,lo=61,hi=5300):
    from field8 import speed
    buf=take(name)[round(begin*SR):round(end*SR)]
    rev=edge(speed(band(buf,lo,hi)[::-1],k),.043,.004)
    m.add(at,rev,db,pan,send,(end-contact)/k)


def ceiling(m,dB=-21.,note=51.,pan=.3):
    t=m.clock
    a=TAU*note*t+.39*np.sin(14.*t)
    tone=.5*np.sin(a)+np.sin(a*2.)+.28*np.sin(a*2.998)+.11*np.sin(a*12.)
    m.add(1,(.48+.27*np.cos(7.*t)+.08*np.sin(42.*t))*tone,dB-10.,pan,.21)
    m.add(1,m.noise(m.duration,44,650)+.343*m.noise(m.duration,432,1976),dB,-pan,.28)


def shoes(m,f,level,pan,kind=0,rate=1.,reverse=False):
    b,e,peak=[(.017,.524,.20),(.697,1.31,1.011),(1.481,2.121,1.806),(2.241,2.844,2.596),(2.967,3.62,3.318)][kind%5]
    if reverse:
        backwards(m,"soles",f,level,pan,b,e,rate,peak,.71,88,1760)
    else:
        m.fx("soles",f,level,pan,b,e,rate,peak-b,.57,71,2720)
        m.scuff(f+.34,.118,level-7.,pan,171,3740,.021,.39)


def switch(m,f,level,pan,k=1.,wet=.41):
    m.fx("lock",f,level,pan,.017,.577,1.24*k,.218,wet,226,5310)
    m.modal(f+.63,316.*k,.165,level-4.,pan,.41,(1.,1.91,3.1),wet)


def phone(m,f,level,pan,back=False):
    # A striker between two metal gongs a little over a tone apart.
    d=.464
    t=secs(d)
    y=np.zeros_like(t)
    for i in range(9):
        p=t-i*.0425
        amp=np.maximum(0.,np.exp(-np.maximum(p,0.)*(14.+i%2))*(p>0))
        a=TAU*(1168.+(i%2)*191.)*p
        y+=amp*(np.sin(a)+.49*np.sin(a*1.37)+.31*np.sin(a*2.13))
    if back:y=y[::-1]
    m.add(f,edge(y,.002,.006),level,pan,.67,.312 if back else .024)


def ns_ward(m):
    ceiling(m,-22.,49.4,.51)
    backwards(m,"rollers",8,-17.,-.59,.08,3.213,.718,.379,.67,47,1945)
    backwards(m,"chain",26,-22.,.13,.11,.969,1.14,.294,.36,249,4984)
    for i,f in enumerate([12,28,44,61,76,95,118,154,179,194,209,226,239]):
        shoes(m,f,-19.-.038*f,-.52,i+2,.818+(i%3)*.141,True)
    for i,f in enumerate([9,23,36,49,61,73,85,97,110,122,133,145,157,171,184,198]):
        shoes(m,f,-34.+.087*f,.21-.092*(i%2),i,.91+.045*(i%4))
    m.fx("keychain",27,-22.,.06,.19,.633,.94,.21,.54,492,7510)
    phone(m,58,-16.,.69,True)
    backwards(m,"tumble",88,-18.,-.44,.113,1.414,1.09,.323,.63,93,3740)
    m.fx("gown",93,-20.,.54,.7,2.1,1.14,.43,.37)
    backwards(m,"plastic",115,-17.,.55,.08,.86,.77,.43,.51)
    backwards(m,"clunk",130,-13.,.63,.096,1.346,1.16,.733,.69)
    backwards(m,"rollers",153,-19.,-.45,2.814,5.533,.809,3.33,.69,106,2014)
    m.fx("case",169,-13.,.136,.248,.799,1.29,.118,.34)
    m.fx("keychain",175,-19.,.152,.25,1.129,.95,.317,.4)
    backwards(m,"chain",182,-19.,-.24,.0,1.46,.854,.436,.84,84,3250)
    m.fx("twill",201,-16.,.019,.378,1.059,.831,.312,.39)
    m.fx("quiet",211,-13.,-.11,.174,2.497,1.02,.639,.35,149,4757)
    switch(m,233,-12.,.58,.95)
    m.space(.97,.018,.72,2810)


def ab_hive(m):
    ceiling(m,-19.,47.4,.36)
    for j in range(6):
        m.modal(4+j*30.,294.+43.*(j%2),.102,-22.,.12,.57,(1.,1.377,1.67))
    for j,pan in [(31,.435),(109,-.46)]:
        switch(m,j,-13.,pan,.92,.71)
        switch(m,j+2.45,-19.,pan*.626,1.23,.62)
    phone(m,43,-15.,.62)
    for f in (57,119):
        k=1. if f==57 else .84
        m.fx("intake",f,-14.,.02,.0,.872,.981*k,.325,.389)
        m.fx("expire",f,-15.,-.47,.201,1.203,1.114*k,.307,.409,120,4760)
        m.fx("inhale",f+.47,-15.,.38,.0,.821,.886*k,.331,.386)
    for f in (71,137):
        for i in range(3):
            shoes(m,f+.49*i,-18.,-.45+i*.42,12+i,.94+i*.123)
        m.scuff(f-1,.266,-15.,-.067,272,3710,.06,.46)
    t=secs(1.25)
    m.add(159,edge((np.sin(TAU*(96.*t-11*t*t))+.75*m.noise(1.25,90,1274))*np.exp(-t*4.),.037,.16),-17.,-.56)
    m.fx("plastic",185,-12.,.52,.04,.819,.796,.38,.68)
    m.space(.73,.014,.61,3154)


def ev_cure(m):
    ceiling(m,-26.,50.,-.581)
    m.fx("crowd",1,-22.,.439,.046,2.76,.901,.71,.61,145,1530)
    m.fx("crowd",110,-23.,.227,.463,2.237,.72,.32,.71,135,1420)
    m.fx("leather",3,-16.,-.41,.209,1.393,.71,.243,.31)
    switch(m,20,-16.,.492,1.21)
    pulse(m,22,.21,709.,-17.,.37)
    pulse(m,28,.283,943.,-18.,.37,.006,.201,.62)
    m.fx("envelope",42,-17.,.047,1.45,2.989,.834,.53,.347)
    m.fx("sleeve",72,-15.,-.28,.22,1.43,.804,.36,.29)
    m.fx("writing",82,-18.,-.36,.36,1.191,1.21,.307,.53)
    m.fx("shiver",89,-14.,-.183,.21,1.516,1.23,.268,.391,156,4641)
    m.fx("hinge",124,-14.,.19,.0,1.038,.82,.394,.61,103,3260)
    m.fx("tea",128,-20.,.44,.37,1.85,.903,.363,.52)
    m.fx("recover",139,-13.,.113,.071,2.047,.96,.584,.31)
    m.fx("case",154,-15.,-.253,.07,.712,.87,.29,.53)
    m.space(.65,.013,.52,3467)


def ns_kitchen(m):
    t=m.clock
    # A closed window facing out onto the repair yard. The muffled blows
    # come through the wall, the foreground tick is almost dry.
    m.add(1,(m.noise(m.duration,68,354)+.27*m.noise(m.duration,375,1200))*(1.+.29*np.sin(t*.997)),-27.,-.41,.239)
    m.add(1,m.noise(m.duration,183,3120)*(.13+.447*np.sin(t*.642)**2),-30.,-.69,.51)
    for i in range(13):
        m.modal(i*30.+1.3,537.+(i%2)*64.,.046,-31.2,-.295,.79,(1.,1.08,1.64),.19)
    m.fx("case",3,-18.,-.11,.0,.819,.843,.35,.31)
    m.modal(9.,286.,2.19,-27.,-.39,.49,(1.,1.44,2.276),.91)
    shoes(m,15,-24.,.18,3,.79)
    shoes(m,29,-19.,.57,1,.81)
    shoes(m,42,-24.,.67,4,.66)
    m.fx("second_side",49,-7.,.145,0.,0.,1.,.62,.27,81,8190)
    m.fx("whistle",201,-26.,-.53,.7,7.307,.846,4.06,.45,169,6899)
    m.fx("tins",152,-25.,-.41,.24,.961,1.4,.302,.46,302,6400)
    shoes(m,195,-25.,.67,1,.71)
    shoes(m,213,-22.,.53,0,.804)
    m.fx("chair",235,-16.,.39,.166,1.819,.75,.9,.37,53,3056)
    m.fx("sugarcube",254,-22.,.13,.1,.937,.76,.214,.27,142,5701)
    m.fx("earthenware",259,-19.,.103,.319,1.081,1.236,.212,.21)
    m.fx("earthenware",283,-17.,.126,1.21,2.756,1.184,1.033,.23)
    m.fx("hinge",308,-21.,.621,.023,1.1,.7,.44,.32,81,1815)
    m.modal(308.,151.,.137,-17.,.196,.54)
    m.fx("sleeve",322,-17.,.49,.38,1.33,.72,.42,.29)
    m.fx("shiver",340,-16.,.03,.032,1.81,1.061,.43,.247,164,5401)
    m.fx("sugarcube",349,-17.,-.286,1.72,2.958,1.22,.205,.243)
    m.space(.42,.013,.54,3390)


def rubber(m,f,k,db,pan,length=.125):
    # Scuff on waxed linoleum. Stick, chirp, slide, rather than a footstep.
    u=secs(length)/length
    freq=1096.+430*np.sin(3.76*u)+161.*np.cos(5.48*u)+107*np.sin(u*29.5)
    wave=TAU*np.cumsum(freq*k)/SR
    tone=.57*np.sin(wave)+.33*np.sin(wave*2.034)+.88*m.noise(length,624,2790)
    m.add(f,edge(tone*np.sin(np.pi*u)**.58,.009,.045),db,pan,.56,.032)
    m.scuff(f-.57,length*2.,db-2.,pan,60,2400,.028,.53)


def sy_paranoia(m):
    ceiling(m,-27.,49.,.59)
    m.fx("extractor",1,-22.,-.42,.691,7.521,.717,.071,.58,51,1503)
    for f in (3,33,63,93,123,153):
        m.modal(f,103.,.14,-22.,.54,1.23,(1.,1.82,4.61))
    rubber(m,32,.728,-21.,.38,.086)
    m.fx("hinge",59,-13.,-.65,.0,1.42,.67,.44,.538,132,3920)
    m.fx("spring",71,-17.,-.51,.23,.86,.823,.284,.659,171,3343)
    shoes(m,97,-19.,-.178,3,.786)
    m.fx("coat",102,-21.,-.129,.18,.899,1.27,.23,.469)
    m.fx("quiet",113,-20.,-.176,.092,1.0,.819,.28,.41,135,4410)
    m.fx("pant",127,-12.,-.126,.17,.717,.952,.212,.19,142,5012)
    m.fx("shiver",148,-16.,.073,.012,1.348,1.037,.61,.183,176,2910)
    m.fx("gown",156,-19.,-.03,.239,.722,1.139,.175,.25,320,5431)
    shoes(m,148,-17.,.12,2,.764)
    shoes(m,157,-14.,-.26,1,.694)
    switch(m,166,-8.,-.53,.771,.629)
    m.fx("strap",169,-13.,-.17,.38,.991,.75,.296,.34)
    m.space(.82,.017,.68,3062)


def sy_seizures(m):
    ceiling(m,-25.,47.17,-.48)
    for j,f in enumerate([1,20,39,58,77,96,112,117]):
        m.fx("wheel",f,-24.+(f*.044),.53,.44,.873,.716+.127*(j%2),.177,.57,554,2534)
    m.fx("recover",31,-15.,-.079,.08,2.106,.984,.48,.52,183,3410)
    m.fx("inhale",60,-16.,.157,.0,.879,.811,.179,.28,322,4305)
    shoes(m,70,-18.,-.208,1,.66)
    m.scuff(74,.576,-16.,-.237,131,1947,.047,.56)
    rubber(m,82,.973,-24.,-.342,.19)
    m.fx("coat",101,-16.,.07,.2,1.334,.92,.375,.577)
    m.modal(104.,178.,.928,-11.,.219,.761,(1.,1.734,2.921,4.34))
    m.fx("rollers",109,-17.,.41,1.84,2.72,.86,.261,.68)
    m.fx("tins",113,-16.,.44,.0,1.19,.87,.26,.54)
    for j in range(2):
        f=120+j*1.77
        m.fx("land",f,-9.-j*4,-.07+.24*j,.023,.653,.89+j*.3,.26,.53,36,1690)
        m.modal(f,93.+11.*j,.142,-13.,.096,.83)
    m.fx("envelope",132,-15.,.43,1.04,2.057,1.28,.369,.37)
    m.fx("gown",144,-14.,-.166,.122,1.289,.913,.332,.38)
    m.fx("wetclay",144,-9.,-.14,9.977,10.757,.915,.234,.61,39,583)
    m.modal(144.68,126.,.128,-15.,-.26,.57,(1.,2.16,3.411),.459)
    shoes(m,151,-18.,.131,2,.871)
    shoes(m,161,-16.,.458,1,.674)
    m.fx("lid",156,-11.,.56,.0,.898,1.094,.34,.68)
    m.modal(157.,671.,.74,-21.,.41,.42)
    m.space(.88,.017,.611,3410)


def sy_pulm_fibrosis(m):
    ceiling(m,-27.,50.1,-.77)
    m.fx("rollers",1,-17.,.38,.23,5.77,1.377,.183,.65,51,2874)
    for j,f in enumerate([6,34,59,80,95,103,110]):
        m.modal(f,174.+23*(j%3),.103,-18.,.48,.58)
        m.fx("tumble",f,-22.,.119,.08,.613,1.23-.18*(j%2),.174,.55,71,940)
    m.fx("wheel",18,-20.,.423,.068,1.276,.809,.318,.42,357,4152)
    m.fx("croak",32,-12.,-.314,.083,1.184,1.164,.279,.47,178,3482)
    for i,f in enumerate([46,56,65,73,82,92]):
        shoes(m,f,-21.+i*1.2,-.48+i*.074,i,.812+.122*(i%3))
    m.fx("clunk",92,-10.,.86,.101,1.24,.76,.63,.56,55,3543)
    rubber(m,97,.604,-20.,.59,.214)
    m.fx("sleeve",97,-14.,-.137,.37,1.113,1.234,.316,.24,341,4940)
    m.scuff(98.1,.161,-18.,-.128,145,1050,.023,.328)
    m.fx("twill",131,-13.,-.16,.021,1.02,.881,.41,.289)
    m.fx("wardbreaths",146,-10.,-.143,8.,8.882,.877,.366,.344,131,3899)
    m.fx("winded",160,-14.,-.23,1.165,2.188,.804,.312,.286,189,2682)
    m.fx("check",167,-12.,.64,.069,.709,1.12,.231,.68)
    m.space(.73,.013,.629,2847)


def sy_tumours(m):
    ceiling(m,-28.,49.73,-.648)
    m.fx("extractor",1,-22.,-.53,.214,6.55,.984,.126,.441,78,1643)
    m.fx("plastic",15,-10.,.52,.136,.721,.72,.203,.44,85,4254)
    m.modal(15.6,419.,.154,-20.,.467,.45)
    m.fx("rollers",39,-20.,-.63,.671,4.175,1.09,.72,.631,41,907)
    m.fx("slam",59,-23.,-.66,.07,1.312,1.123,.379,.53,89,1825)
    m.fx("shudder",74,-14.,-.037,2.092,3.51,1.061,.393,.382,163,3782)
    m.fx("recover",59,-19.,.069,.165,.967,1.216,.218,.433,169,3049)
    m.fx("sleeve",104,-13.,-.155,.16,.916,.973,.391,.263,109,5675)
    m.fx("wardbreaths",137,-12.,.112,13.493,15.407,.896,.691,.252,181,3973)
    m.fx("chair",171,-12.,-.221,.22,1.752,.859,.842,.52)
    m.space(.564,.009,.57,3017)


def sy_diarrhoea(m):
    ceiling(m,-25.,51.3,.53)
    m.fx("crowd",1,-26.,-.576,.19,2.811,.584,.17,.86,131,1462)
    shoes(m,2,-14.,-.487,2,1.03)
    for j,f in enumerate([23,34,44,53,60,68,75,83,91,98,107,116,124,135,145,156,167]):
        x=-.486+j*.051+.132*(j%2)
        shoes(m,f,-21.+2.64*(j%3),x,j,.957+.175*(j%3))
    m.fx("tins",67,-14.,-.611,.033,.506,.71,.211,.547,124,4541)
    m.modal(68,393.,.597,-19.,-.547,.73)
    for j,at in enumerate((78,88,97)):
        pan=(-.24,-.49,-.394)[j]
        m.fx("wetclay",at,-15.+j,pan,4.375,4.804,1.34-.17*j,.135,.41,211,4119)
        m.scuff(at+.27,.164,-19.+j,pan,321,2783,.017,.465)
    m.fx("splash",88,-16.,-.412,.14,.427,1.46,.143,.427)
    m.fx("splash",97,-20.,-.382,6.371,6.743,1.561,.185,.311)
    m.fx("winded",121,-13.,-.081,.036,1.136,1.084,.374,.221,143,5170)
    m.fx("recover",144,-16.,.136,.121,.884,.774,.24,.281,124,2770)
    rubber(m,158,.877,-12.,.313,.159)
    m.fx("stamp",171.75,-8.,.411,1.022,1.705,.715,.206,.463,71,3468)
    m.modal(172.44,96.,.208,-10.,.432,.644,(1.,1.47,3.471),.478)
    m.fx("buckles",176,-10.,.626,.183,.883,1.067,.278,.57)
    m.modal(177.2,487.,.177,-14.,.519,.764,(1.,1.094,1.81,4.126),.536)
    m.space(.746,.012,.592,2976)


def ab_horde(m):
    ceiling(m,-25.,51.8,.535)
    m.fx("rollers",2,-21.,.596,.81,5.71,.717,.017,.719,47,1926)
    m.fx("crowd",6,-19.,-.45,.03,2.756,.83,.217,.74,246,2167)
    m.fx("chain",37,-16.,.554,.011,1.14,1.048,.379,.67)
    m.fx("case",58,-15.,-.56,.211,.72,1.186,.104,.56)
    m.modal(58.1,173.,.38,-14.,-.521,.68,(1.,2.24,3.87))
    for i,f in enumerate([46,62,74,81,99,114,122,131,143,153,164,171]):
        shoes(m,f,-27.+.063*f,.61-.543*(i%3),i,.72+.256*(i%3))
    m.fx("shudder",17,-17.,-.351,.038,1.213,.843,.28,.481,178,1642)
    m.fx("wearyworker",34,-16.,.417,2.889,3.961,.876,.417,.718,152,1434)
    m.fx("sleeve",48,-19.,-.312,.323,1.057,.773,.321,.311)
    m.fx("hmm",71,-17.,-.245,.029,.735,.787,.18,.624,178,2575)
    m.fx("signalman",89,-16.,.438,3.667,5.287,.876,.543,.756,182,2005)
    m.fx("shudder",123,-12.,-.097,1.424,3.676,.754,1.058,.592,156,3333)
    m.fx("wearyworker",137,-18.,.478,5.641,6.64,.916,.374,.658,138,1594)
    m.fx("bulb",108,-9.,-.58,.04,.99,1.343,.264,.53)
    m.fx("stumble",142,-11.,-.067,.01,1.393,.898,.316,.412)
    m.fx("sleeve",164,-16.,-.312,.111,.767,.827,.23,.271)
    m.fx("wince",172,-12.,-.179,.064,.994,.739,.30,.327)
    m.fx("recover",176,-16.,.387,.041,1.416,1.177,.705,.462)
    m.fx("plastic",189,-8.,-.411,.211,.751,.936,.183,.349)
    m.fx("strapfall",195,-6.,.07,.033,1.147,.864,.373,.39)
    m.space(.82,.017,.64,3062)


def ab_bite(m):
    ceiling(m,-24.,47.3,.59)
    for f,k in [(3,.954),(14,1.21),(31,1.07),(47,1.27)]:
        m.modal(f,447.*k,.221,-21.-f*.132,-.56,.98)
        m.fx("dial",f,-18.-f*.113,-.527,.15,.49,1.4*k,.087,.32)
    m.fx("gown",19,-13.,.121,.042,.954,1.038,.36,.46)
    m.fx("shudder",31,-13.,.127,.149,1.081,.862,.169,.451,178,2834)
    m.fx("wearyworker",38,-15.,-.14,5.648,6.318,1.143,.37,.417,154,2289)
    shoes(m,49,-11.,-.318,2,.78)
    m.fx("leather",56,-17.,.06,.197,1.423,1.088,.316,.341)
    m.fx("case",65,-15.,.12,.074,.694,.771,.239,.37,62,1956)
    m.fx("coat",66,-13.,.017,.196,1.014,.801,.21,.467)
    for i,f in enumerate([86,98,112,126,139]):
        shoes(m,f,-19.,-.58+.097*i,i,.78+.068*(i%3))
    m.modal(125,213.,.779,-13.,.61,1.31,(1.,2.04,3.771))
    m.fx("crank",126,-14.,.53,.219,.933,1.49,.319,.47,181,4172)
    m.fx("sleeve",150,-16.,.277,1.324,2.847,.962,.791,.372)
    m.fx("wearyworker",158,-11.,.24,6.637,7.991,.981,.415,.486,146,2374)
    m.fx("signalman",179,-18.,-.376,12.44,13.994,.893,.572,.616,174,1736)
    m.fx("bulb",187,-11.,-.533,.013,.959,.863,.34,.446,125,6729)
    m.fx("quiet",204,-13.,-.134,.562,1.973,1.071,.797,.31)
    m.space(.632,.011,.619,3119)
