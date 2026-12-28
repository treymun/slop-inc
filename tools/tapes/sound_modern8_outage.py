"""Emptying and abandoned places. These signals stop when someone lets go."""
import numpy as np
from field8 import SR,TAU,edge,secs,band
from sound_modern8 import shoes,switch,rubber,ceiling
from sound_modern8_ward import circulation
from sound_modern8_home import crt


def ev_hospitals(m):
    ceiling(m,-25.,59.76,.492)
    m.fx("coatqueue",1,-17.,.581,11.864,17.876,1.021,.017,.681,186,2401)
    m.fx("rollers",1,-21.,-.437,.04,1.57,.892,.053,.611,97,1838)
    # The fire door announcement is a recording. Its weak delayed
    # repetition is the station over the next bay of cots.
    m.fx("firedoors",1,-8.,-.379,.028,2.41,1.,.014,.561,241,3883)
    m.fx("firedoors",3.47,-24.,.682,.068,2.41,1.,.041,.729,451,1736)
    m.fx("gown",17,-24.,-.411,.126,1.16,1.046,.408,.357,151,3486)
    m.fx("pant",25,-23.,.627,.687,1.532,.841,.374,.437)
    rubber(m,36,.62,-19.,.62,.119)
    m.fx("dry",48,-18.,.591,.041,.678,.81,.234,.426,140,2976)
    m.fx("lock",54,-16.,-.641,.07,.496,.63,.137,.624)
    m.modal(54.23,118.,.243,-17.,-.551,.37,(1.,1.28,2.71),.631)
    m.fx("wardbreaths",61,-13.,-.249,4.291,5.613,.934,.49,.431)
    for j,f in enumerate((65,77,89,104,113,127)):
        shoes(m,f,-21.+1.39*j,.172-.077*j,2+j,.983+.182*np.sin(j*2.32))
    m.fx("queuevisitor",85,-12.,-.457,.61,1.86,.972,.561,.548,132,3119)
    m.fx("satchel",102,-15.,.109,.094,.618,.69,.162,.417)
    m.modal(102,192.,.132,-17.,.11,.429,(1.,1.217,2.731),.479)
    m.fx("sleeve",113,-16.,.336,.151,.911,.823,.411,.317)
    m.fx("hmm",113,-18.,.426,.014,.699,1.203,.191,.538,183,1801)
    m.fx("breathing",127,-14.,-.139,.491,1.413,.914,.274,.328)
    m.fx("wardbreaths",135,-12.,-.427,.018,1.154,1.097,.274,.378)
    m.fx("hack",136,-13.,.349,.85,1.893,1.15,.188,.553)
    rubber(m,142,.846,-19.,-.156,.104)
    m.fx("twill",148,-14.,-.106,.016,.847,.791,.173,.234)
    m.fx("plastic",160,-15.,.271,.196,.827,.862,.248,.281)
    m.modal(161,98.,.263,-12.,.627,.397,(1.,1.344,2.99,3.127),.54)
    m.space(.684,.022,.599,3471)


def carrier(m,at,end,points,db,pan):
    duration=(end-at)/30
    u=secs(duration)
    f=u*30+at
    level=np.interp(f,*zip(*points))
    # A leaky tuning condenser. A lower carrier is always audible in
    # the receiver, but a station several hundred Hz off never locks.
    phase=TAU*np.cumsum(1316.+162.*np.cos(3.7*u)+211.*np.sin(2.211*u))/SR
    hiss=.78*m.noise(duration,394,3304)+.37*m.noise(duration,119,756)
    whine=.056*np.sin(u*TAU*438.)+.081*np.sin(phase)
    warble=.921+.153*np.cos(u*58.33)+.28*np.sin(u*211.)
    z=(hiss+whine)*warble*level
    m.add(at,edge(z,.012,.018),db,pan,.372)


def ev_all_infected(m):
    t=m.clock
    wind=m.noise(m.duration,53,268)+.182*m.noise(m.duration,342,1651)
    m.add(1,wind*(.7+.3*np.cos(t*1.19)),-21.,-.541,.43)
    m.fx("hinge",4,-20.,-.47,.187,1.21,.493,.238,.437,96,2861)
    carrier(m,1,169,[(1,.44),(10,.73),(19,1.),(22,.352),(32,.07),(63,.132),
                    (66,.694),(72,.924),(83,.436),(89,.128),(98,.79),(107,.349),
                    (117,.254),(143,.391),(149,.77),(156,.54),(168,.721)],-16.,.561)
    for j,f in enumerate((5,34,65,97,126,155)):
        m.modal(f,387.+127.*(j%2),.093,-22.,-.576,.391,(1.,1.19,3.142),.372)
    m.scuff(11,.184,-16.,.533,512,1405,.064,.31)
    m.scuff(15.7,.101,-14.,.553,835,2371,.021,.393)
    for f,k in ((22,1.292),(64,.812),(88,1.107),(142,1.199)):
        switch(m,f,-15.,.253,k,.334)
    m.fx("shudder",34,-15.,-.27,.056,.762,.948,.262,.23)
    m.fx("throat",52,-10.,.046,.136,.935,.886,.337,.329,109,3628)
    m.fx("dry",59,-13.,-.043,.07,.604,.849,.205,.271)
    m.fx("coat",76,-17.,-.26,.104,1.483,.786,.357,.377)
    m.fx("tractor",94,-22.,.426,5.583,6.358,.756,.326,.393,71,945)
    m.fx("exhale",113,-14.,-.083,.147,1.171,.856,.464,.384,113,3072)
    m.fx("hack",128,-11.,-.294,.851,1.654,.838,.187,.44,142,2762)
    m.fx("shiver",135,-14.,-.148,.107,1.176,.793,.329,.391)
    m.fx("strapfall",150,-10.,.314,.016,.733,.786,.285,.41,122,4619)
    m.modal(150.13,166.,.211,-12.,.249,.384,(1.,1.174,1.96),.472)
    m.fx("plastic",154,-14.,.313,.078,.647,1.179,.246,.348)
    m.modal(161,911.,.201,-19.,.577,.213,(1.,1.03,1.79),.331)
    m.modal(161.41,294.,.181,-21.,.529,.683,(1.,2.796),.274)
    m.fx("motor",172,-23.,.539,.622,1.49,.87,.318,.47,154,1566)
    m.space(.36,.011,.416,2749)





def dial_chime(m,f,pan,db):
    u=secs(.174)
    motor=np.sin(u*TAU*23.13)
    hz=1443.+326.*np.tanh(7.*motor)
    r=np.sin(TAU*np.cumsum(hz)/SR)
    y=band(np.tanh(r*2.31),912.,3207.)
    m.add(f,edge(y*(.674+.27*motor),.008,.014),db,pan,.656)


def ev_collapse(m):
    t=m.clock
    room=m.noise(m.duration,39,319)+.214*m.noise(m.duration,342,1247)
    env=np.interp(t*30.+1.,[1,46,87,113,142,179],[.431,.463,.773,.917,.648,.417])
    m.add(1,env*(room+.219*np.cos(TAU*t*119.8)),-21.,.534,.371)
    m.fx("envelope",7,-17.,-.592,.891,1.914,.743,.551,.41)
    shoes(m,14,-17.,-.097,4,.823)
    for j,f in enumerate((8.,18.,44.,55.,84.,94.)):
        dial_chime(m,f,.493-.166*(j//2),-22.+1.033*j)
    m.fx("tumble",32,-16.,.347,.396,1.713,.717,.241,.427)
    m.fx("envelope",39,-18.,-.433,.291,1.036,.781,.315,.349)
    m.fx("keychain",67,-14.,-.372,.323,1.348,.997,.293,.453)
    m.fx("leather",69,-17.,-.261,.176,.917,.861,.306,.359)
    u=secs(2.41)
    buzz=.57*np.cos(TAU*u*542.73)+.31*np.cos(TAU*u*554.)
    a=np.interp(u*30+73,[73,79,91,113,119,121,138,143],[0.,.193,.317,.173,.129,1.,.827,0.])
    m.add(73,edge(a*(buzz+.211*m.noise(2.41,471,3327)),.064,.109),-23.,-.539,.612)
    # Low pressure over a loose window, then the louvres and
    # finally the receiver against the wooden edge.
    m.modal(91,74.,.638,-10.,-.391,.187,(1.,1.059,2.062),.611)
    m.scuff(91,.576,-14.,-.401,42,246,.017,.676)
    m.fx("railpane",93,-13.,-.431,.999,2.421,1.143,.846,.613,389,4595)
    m.fx("chair",94,-19.,-.169,.196,.784,.81,.251,.488)
    m.fx("rattle",95,-16.,-.599,1.079,2.543,1.321,.223,.531)
    m.fx("check",97,-10.,.249,.792,1.592,.93,.182,.417)
    m.fx("envelope",105,-14.,-.153,2.56,4.366,1.126,.414,.374)
    m.fx("plastic",109,-12.,.234,.055,.812,.712,.228,.352)
    m.modal(109.089,169.,.132,-11.,.244,.391,(1.,1.726,2.08),.441)
    m.fx("spring",117,-17.,.243,.154,1.167,.939,.315,.453,191,2163)
    switch(m,120,-17.,-.59,.918)
    m.modal(127,193.,.122,-14.,.222,.429,(1.,1.41,2.73),.419)
    m.fx("dial",127.4,-13.,.185,.093,.53,.87,.144,.397)
    crt(m,[(1,0.),(119,0.),(129,.228),(140,.971),(167,.817)],-19.,-.437,60.12)
    m.fx("sirens",160,-18.,-.591,1.997,5.193,.769,.753,.687,112,1823)
    m.modal(160,471.,.311,-19.,-.327,.21,(1.,1.024,2.471),.313)
    m.fx("bulb",174,-17.,.537,.031,.735,1.18,.197,.491)
    m.space(.578,.019,.574,3395)


def wagon(m):
    # A real pass keeps changing pitch through closest approach.
    # Use distance at emission time for both the tyres and the motor.
    t=m.clock
    speed=26.9
    x=(t-74./30.)*speed
    dist=np.sqrt(x*x+8.7**2)
    tau=t-(dist-dist.min())/343.
    f=t*30.+1.
    engine=.62*np.sin(TAU*78.27*tau)+.39*np.cos(TAU*156.54*tau)+.177*np.sin(TAU*234.81*tau)
    rub=m.noise(m.duration,42,363)+.28*m.noise(m.duration,546,1809)
    under=np.interp(f,[1,45,66,73,76,79,87,106,180],[.39,.679,.92,.55,.436,.76,1.,.711,.348])
    amount=(dist.min()/dist)**.967
    amp=amount*under
    side=np.interp(f,[1,59,82,126,180],[-.757,-.604,.31,.53,.62])
    pan=np.sqrt(np.stack((1.-side,1.+side),axis=-1))
    m.add(1,((engine+.733*rub)*amp)[:,None]*pan,-12.,0.,.421)
    low=524.
    high=959.
    ph=TAU*(low*tau+(high-low)*(.5*tau+.19*np.sin(2.607*tau+1.52)))
    cry=.708*np.sin(ph)+.14*np.cos(2.*ph)+.043*np.sin(3.*ph)
    level=np.interp(f,[1,26,50,71,75,80,91,137,166,180],[0.,.082,.783,1.,.354,.913,.78,.36,.072,0.])
    m.add(1,(cry*amount**.463*level)[:,None]*pan,-17.,0.,.612)


def ev_half_dead(m):
    t=m.clock
    hiss=m.noise(m.duration,48,261)+.147*m.noise(m.duration,319,1936)
    m.add(1,hiss*(.78+.18*np.cos(t*1.371)+.137*np.sin(t*3.126)),-21.,-.071,.276)
    m.fx("twill",6,-16.,-.349,.13,1.024,.636,.214,.296)
    m.modal(13,276.,.526,-15.,.459,.462,(1.,1.091,2.29),.421)
    m.fx("chain",14,-17.,.327,.014,.931,.912,.451,.421,161,2697)
    m.add(1,np.cos(TAU*t*121.)*(.53+.347*np.cos(t*3.342)),-32.,-.597,.386)
    m.modal(39,80.,.794,-15.,.687,.141,(1.,1.77,2.146),.764)
    m.scuff(39,.731,-19.,.481,51,194,.124,.617)
    wagon(m)
    m.scuff(82,.416,-13.,.061,53,1089,.107,.271)
    m.fx("sleeve",87,-16.,-.217,.92,1.571,1.24,.313,.341)
    m.fx("motor",99,-17.,-.246,.664,1.198,1.694,.153,.173,282,2261)
    m.fx("hatchrain",112,-17.,.487,1.123,2.434,1.048,.531,.463,71,1738)
    m.fx("railpane",127,-16.,.614,6.433,7.313,.827,.381,.674,92,3618)
    m.fx("yardcalls",141,-19.,-.337,5.163,6.071,.932,.432,.741,147,1932)
    shoes(m,156,-18.,.219,3,1.091)
    u=secs(.164)
    m.add(162,edge(np.tanh(np.sin(u*TAU*371.)+np.sin(u*TAU*432.)),.018,.068),-21.,.63,.641)
    m.fx("motor",176,-22.,.17,.154,.791,1.337,.234,.147,91,1604)
    m.space(.761,.039,.436,3264)


def ev_graves(m):
    t=m.clock
    # Offstage compressors at opposite ends of the rink. The slap
    # off the far seating bank reaches us about a fifth of a second late.
    for j,(phase,pan) in enumerate(((60.01,.631),(59.74,-.513))):
        theta=TAU*t*phase+.31*np.sin(2.76*t)
        machinery=np.cos(theta)+.37*np.sin(theta*2.)+.241*np.cos(theta*4.029)
        air=m.noise(m.duration,63,248)+.14*m.noise(m.duration,427,1132)
        m.add(1,air+machinery*.46,-25.+j,pan,.719)
    m.fx("envelope",16,-20.,-.39,.729,1.892,.713,.728,.369,137,2684)
    m.fx("rollers",27,-19.,.526,.663,2.843,.859,1.059,.927,136,1032)
    m.fx("wheel",29,-24.,.568,.023,.794,.723,.241,.974,185,1712)
    m.fx("curtainzip",39,-15.,.131,8.139,9.532,.872,.25,.517,133,3864)
    m.fx("curtainzip",47,-17.,.219,9.739,10.783,1.194,.203,.616,181,3737)
    m.modal(47.381,217.,.518,-19.,.263,.664,(1.,1.093,2.68),.896)
    m.fx("envelope",66,-16.,-.361,1.891,3.284,1.029,.731,.351)
    shoes(m,73,-14.,.272,3,.884)
    m.scuff(81,.297,-18.,.211,168,2528,.027,.416)
    rubber(m,83,.731,-19.,.387,.104)
    m.fx("curtainzip",92,-19.,-.634,.129,2.511,1.177,.401,.799,318,3046)
    m.fx("keychain",104,-19.,.27,.197,1.379,.831,.419,.641,228,4012)
    for j,f in enumerate((118.,129.,135.)):
        m.modal(f,159.+j*21,.126,-19.,.192,.381,(1.,1.097,2.362),.722)
        m.scuff(f+.37,.171,-21.,.174,179,2197,.008,.54)
    switch(m,129,-17.,.096,.84,.476)
    m.fx("throat",140,-13.,.116,.127,.939,.868,.346,.723,139,1759)
    m.fx("bulb",149,-22.,.21,.158,.714,1.127,.187,.491,196,1762)
    rubber(m,155,.542,-18.,.249,.197)
    # The second arrival is nearly lost in the refrigeration.
    m.fx("throat",146.52,-22.,-.492,.127,.939,.868,.346,.694,196,1121)
    m.fx("throat",173,-24.,-.293,.127,.931,.853,.346,.915,137,905)
    m.space(1.644,.054,.781,2266)





def ev_anarchy(m):
    t=m.clock
    f=t*30.+1
    # Lit car below and left. A distant fire reflected off the closed
    # shop next door. The window frame occludes both when we duck.
    left=np.interp(f,[1,12,36,67,100,129,138,152,159,166,180],
                     [.21,.79,.96,.72,.51,.53,.99,.91,.72,.19,.13])
    roar=m.noise(m.duration,42,204)
    m.add(1,roar*left,-19.,-.416,.421)
    m.fx("courtyard",1,-14.,-.47,.53,7.326,1.071,0.,.396,76,3401)
    m.fx("crowd",1,-18.,.213,.02,6.921,.957,.081,.693,159,1542)
    m.fx("passingsteps",6,-18.,.536,14.682,18.051,.917,.38,.621,121,1678)
    m.fx("gate",9,-14.,-.326,.29,1.442,.653,.548,.271,101,3401)
    # Hinged steel curtain. The individual slats accelerate as they
    # feed out of the casing, and two shorter runs jump back up the guide.
    for i in range(15):
        at=19.78+i*1.48-.0231*i*i
        m.modal(at,143.-2.32*i,.244,-19.7+i*.28,.452,.67,(1.,1.082,2.621,4.271),.646)
        m.scuff(at,.069,-25.+i*.169,.317,279,2145,.003,.473)
    m.fx("rattle",32,-17.,.419,.034,1.133,.81,.236,.693,118,2620)
    m.fx("slam",37,-12.,.463,.014,1.113,.781,.319,.741,107,2081)
    m.modal(37.42,87.,.926,-15.,.437,.228,(1.,1.181,2.69),.673)
    m.fx("envelope",48,-17.,-.243,.472,1.638,1.142,.34,.46)
    m.fx("courtyard",48,-20.,-.349,7.395,7.923,.669,.282,.823,181,1682)
    m.fx("crowd",51,-19.,-.26,.48,1.393,1.133,.43,.643,111,2921)
    m.fx("sirens",65,-16.,-.129,1.173,5.227,.891,2.053,.683,177,2231)
    m.fx("yardcalls",78,-15.,.543,.868,2.216,.916,.487,.744,142,2241)
    m.fx("sugarcube",94,-19.,.346,.283,.821,1.179,.199,.49,617,3361)
    rubber(m,105,.682,-20.,.413,.136)
    m.fx("wearyworker",114,-13.,.367,6.786,7.756,1.067,.266,.613,118,2919)
    m.fx("glassdrop",131,-9.,-.16,4.655,6.081,.947,.268,.568,143,4948)
    m.scuff(132.27,.719,-12.,-.136,41,416,.092,.697)
    m.fx("intake",134,-13.,.181,.133,.881,1.086,.223,.146)
    u=secs(.739)
    s=TAU*(738.*u+4.14*np.sin(35.921*u))
    m.add(142,edge(np.sin(s)+.278*np.sin(3.*s),.048,.253),-23.,-.45,.606)
    m.fx("courtyard",154,-13.,-.211,15.381,16.869,1.061,.707,.413,197,4913)
    m.fx("railpane",155,-14.,.316,6.653,7.162,1.087,.161,.436)
    m.fx("strap",160,-14.,-.407,.137,1.051,1.263,.377,.138)
    m.fx("earthenware",166,-12.,-.664,.098,1.098,.897,.317,.397)
    m.modal(166.07,86.,.18,-11.,-.317,.591,(1.,1.792,3.24),.347)
    m.fx("twill",172,-12.,.251,.281,1.268,1.041,.518,.18)
    m.space(.713,.032,.523,3125)


def sparrow(m,at,seconds,freq,gain,pan,scale=1.,drag=False):
    t=secs(seconds)
    u=t/seconds
    # Two acoustic chambers close in pitch. The tail of the final
    # trill slows as the recorder eats the tape.
    hz=scale*np.interp(u,[0.,.19,.34,.53,.86,1.],freq)
    hz=hz+53.*np.sin(219.*t)+11.*np.sin(331.*t)
    if drag:
        hz*=np.interp(u,[0.,.21,.49,.94,1.],[1.,.97,.731,.381,.204])
    q=TAU*np.cumsum(hz)/SR
    trill=np.sin(q)+.11*np.sin(1.989*q+.27*np.cos(361.*t))+.036*np.sin(3.08*q)
    trill+=m.noise(seconds,2401,6637)*.14
    env=np.interp(u,[0.,.062,.36,.512,.71,.91,1.],[0.,.316,.928,.788,.91,.117,0.])
    m.add(at,trill*env,gain,pan,.518)


def ev_extinction(m):
    from sound_modern8 import pulse
    t=m.clock
    frame=t*30.+1.
    crt(m,[(1,.769),(46,.534),(136,.62),(169,.59),(178,.0)],-25.,.633,59.78)
    air=m.noise(m.duration,64,483)+.193*m.noise(m.duration,682,5982)
    m.add(1,air*(.62+.241*np.sin(t*2.616)),-24.,-.327,.576)
    for i in range(6):
        m.modal(4.97+i*30.,584.-96.*(i%2),.094,-21.,-.577,.78,(1.,1.697,2.117),.53)
    hz=(62.-13.*np.clip((frame-32.)/4.,0.,1.))
    p=TAU*np.cumsum(hz)/SR
    m.add(1,(np.cos(p)+.37*np.sin(2.073*p)+.446*m.noise(m.duration,82,364))*
        np.interp(frame,[1,31,34,36,210],[.861,1.,.32,.0,.0]),-22.,-.517,.399)
    switch(m,32,-18.,-.569,.916)
    high=[2017.,3522.,3911.,2931.,2433.,1728.]
    low=[1844.,2119.,2991.,2174.,3337.,2623.]
    sparrow(m,12.4,.116,low,-25.,.431,1.033)
    sparrow(m,16.3,.179,high,-24.,.472,.912)
    # A compact desk phone. Its electronic ringer is interrupted in
    # the sixth burst by the relay connecting the machine.
    for i,start in enumerate((44.,53.,78.,87.,108.,117.)):
        u=secs(.194 if i==5 else .217)
        ph=TAU*884.*u
        alternating=.5+.5*np.tanh(4.1*np.sin(TAU*21.4*u))
        ring=np.sin(ph)*alternating+(1.-alternating)*np.sin(ph*1.199)
        ring+=.31*np.sin(2.*ph)+.131*np.sin(ph*3.597)
        m.add(start,edge(ring,.009,.031),-18.-1.3*(i%2),-.135,.639)
    for i,at in enumerate((56.,59.,62.,64.,143.,145.6,148.,150.6,153.7)):
        m.scuff(at,.106,-24.+(i%3)*1.54,.318,229,3703,.028,.547)
    for at,k in ((66.,1.),(67.58,.84)):
        m.modal(at,447.*k,.083,-20.,.269,.83,(1.,1.319,2.371),.58)
    for i,at in enumerate((97.,103.,108.)):
        sparrow(m,at,[.139,.114,.177][i],[low,high,low][i],-19.-i,.252,.917+.091*i)
    switch(m,124,-13.,-.161,1.123)
    pulse(m,130,.154,918.,-16.,-.124,.003,.013,.536)
    # Speaker opens onto an unoccupied line. No voice is meant to follow.
    static=m.noise(m.duration,363,2973)+.144*np.sin(TAU*182.*t)
    m.add(1,static*np.interp(frame,[1,136,138,150,151,210],[0.,0.,1.,.96,0.,0.]),-18.,-.126,.374)
    m.fx("dial",151,-12.,-.111,.017,.714,.869,.193,.487)
    m.modal(151.316,238.,.181,-15.,-.111,.183,(1.,1.716,2.356),.59)
    sparrow(m,157,.16,high,-23.,.637,1.03)
    sparrow(m,162,.134,low,-24.,.673,.98)
    sparrow(m,167.4,.341,high,-21.,.649,.991,True)
    m.fx("spring",169,-18.,-.19,.072,.734,.581,.175,.086)
    switch(m,178,-14.,.08,.712,.082)
    m.space(.559,.015,.582,4013)
    m.track*=np.interp(frame,[1,177.7,178.9,182,184,210],[1.,1.,.73,.11,0.,0.])[:,None]


cues={
    'ev_hospitals': ev_hospitals,
    'ev_all_infected': ev_all_infected,
    'ev_collapse': ev_collapse,
    'ev_half_dead': ev_half_dead,
    'ev_graves': ev_graves,
    'ev_anarchy': ev_anarchy,
    'ev_extinction': ev_extinction,
}
