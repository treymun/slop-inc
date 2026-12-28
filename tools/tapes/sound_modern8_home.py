"""Domestic camcorders. Shared appliances belong to the same apartment."""
import numpy as np
from field8 import ROOT,edge,secs,TAU,SR,band
from sound_modern8 import pulse,switch


def neighbour(m,source,at,from_s,points,db,pan,through=650.,wet=.765,speaker=False):
    # The original voice tracks in the shipping project are dry. Route
    # them through a small speaker cabinet, the plaster and this room.
    import av
    with av.open(str(ROOT/'assets'/'audio'/'voice'/('desk_modern_'+source+'.ogg'))) as inp:
        cv=av.AudioResampler(format='flt',layout='mono',rate=SR)
        chunks=[x.to_ndarray().reshape(-1) for y in inp.decode(audio=0) for x in cv.resample(y)]
        chunks.extend(x.to_ndarray().reshape(-1) for x in cv.resample(None))
    x=np.concatenate(chunks)[round(from_s*SR):].astype(np.float64)
    t=np.arange(len(x))/SR
    env=np.interp(t*30+at,*zip(*points))
    box=band(x,241.,1224.)+.84*band(x,511.,813.)
    if speaker:
        # Camera beside the set hears consonants above the cabinet resonance.
        box=.387*box+.936*band(x,149.,4482.)
    box+=np.roll(box,371)*.29+np.roll(box,512)*.119
    wall=band(np.tanh(box*3.21),163.,through,3.76)
    m.add(at,edge(wall*env,.091,.109),db,pan,wet)


def compressor(m,f,pan,db,hz=59.41,volts=.867):
    # The first 800 ms run below the usual speed before the motor
    # settles on its rubber mounts. The mounting can rattle loose.
    d=m.duration+(1.-f)/30.
    t=secs(d)
    speed=hz*(1.-.51*np.exp(-t*4.06)+.0134*np.sin(2.51*t)*np.exp(-t*.6))
    theta=np.cumsum(TAU*speed)/SR+.065*np.cos(16.8*t)
    spin=.198*np.sin(theta)+.47*np.cos(2.*theta)+.238*np.sin(4.01*theta)
    vibration=.158*np.sin(TAU*hz*2.014*t)+.19*np.sin(theta*3.98)
    vent=.29*m.noise(d,127.,867.)+m.noise(d,52.,237.)
    pulse_env=1.+.453*np.exp(-t*2.3)+.112*np.sin(5.33*t)
    drive=(spin+vibration)*volts+vent*(1.+.26*np.sin(theta))
    m.add(f,edge(drive*pulse_env,.083,.136),db,pan,.526)
    m.add(f,edge((.51*vent+.22*np.sin(theta))*(.7+.3*np.sin(7.1*t)),.033,.076),db-7.1,-pan,.39)


def sy_sweating(m):
    m.add(1,m.noise(m.duration,88,481)+.142*m.noise(m.duration,684,2381),-25.,-.51,.392)
    m.fx("twill",5,-17.,.27,.099,.942,.717,.301,.36)
    m.fx("inhale",24,-15.,-.04,0.,.859,1.251,.326,.359,235,4763)
    m.fx("coat",35,-17.,.295,.136,.951,1.028,.371,.199)
    m.fx("check",48,-12.,.532,.107,.741,.941,.177,.421)
    m.modal(48.21,227.,.27,-15.,.513,.633,(1.,2.613,3.56),.47)
    compressor(m,53,.593,-16.,49.63)
    m.fx("sleeve",54,-15.,.185,1.277,2.137,1.114,.404,.214,128,4896)
    m.fx("wardbreaths",78,-11.,-.083,13.376,15.128,1.049,.741,.172,156,3861)
    m.fx("tumbler",102,-18.,-.132,2.561,3.33,1.487,.392,.137,243,3876)
    m.fx("leather",108,-21.,.348,.746,1.424,.818,.349,.238)
    m.fx("coat",117,-12.,.062,.044,.812,.682,.282,.432)
    for n,f in enumerate((134.83,136.99,138.65,139.28,140.677,143.17)):
        m.modal(f,164.+(n%2)*62.,.098,-18.+1.3*np.cos(n*.63),.449,.51,(1.,1.4,2.63,4.17),.441)
    m.fx("rattle",138,-19.,.475,1.218,1.943,.463,.291,.495,143,1732)
    m.space(.41,.013,.455,3282)


def spoon(m,f,db,pan,pitch=1.):
    m.modal(f,812.*pitch,.422,db,pan,1.145,(1.,1.643,2.585,4.71,6.616),.42)
    m.modal(f+.13,342.*pitch,.097,db-2.3,pan,.554,(1.,2.193,6.17),.581)


def sy_haem_shock(m):
    neighbour(m,"evening",1,.082,[(1,.794),(38,1.),(68,.86),(85,.37)],-23.,-.68,541.)
    compressor(m,-77,.627,-24.3,49.65,.74)
    m.fx("quiet",26,-14.,-.104,.078,.836,.847,.241,.667)
    m.fx("sleeve",47,-15.,-.241,1.547,2.573,.737,.418,.357)
    m.modal(48.7,1732.,.349,-25.,-.29,.24,(1.,1.033,2.91),.517)
    m.scuff(64.4,.141,-18.,-.198,913,5082,.051,.192)
    m.fx("spigot",66,-18.,-.191,2.665,3.241,1.251,.262,.297)
    m.fx("coat",75,-16.,.042,.193,.965,.967,.251,.479)
    spoon(m,78,-10.,-.089)
    m.fx("tins",78,-13.,-.139,.247,.799,1.291,.206,.345)
    spoon(m,84,-14.,-.253,.908)
    m.fx("tins",89,-15.,-.286,.751,2.666,1.469,.337,.316)
    m.scuff(89,.295,-17.,-.323,1150,4295,.054,.537)
    m.fx("strapfall",92,-9.,.087,.122,.727,.71,.179,.321,63,1389)
    m.modal(92.1,78.,.269,-10.,.069,.286,(1.,1.46,3.14),.49)
    m.fx("stumble",98,-11.,.166,.277,.877,.882,.225,.39,72,1787)
    m.scuff(97.57,.231,-9.,.269,51,540,.017,.47)
    m.fx("chair",108,-14.,-.617,.479,1.837,.877,.594,.41)
    for j,x in enumerate((114.5,117.78,119.77,121.1,122.,122.68)):
        spoon(m,x,-18.-2.*j,-.287-j*.016,1.231+np.sin(j)*.141)
    m.fx("twill",147,-23.,-.438,.012,.978,.67,.419,.391)
    m.space(.393,.014,.503,3521)





def filling(m,at,stop,db,pan,pitch,room):
    # The air above rising water in the glass has a shrinking volume.
    # Raise the pitch and let a little spray out around the rim.
    d=(stop-at)/30.
    u=secs(d)/d
    water=m.noise(d,236*pitch,4569*pitch)
    bubbles=m.noise(d,113*pitch,946*pitch)
    hiss=(.219+u**3*.678)*water
    theta=np.cumsum(TAU*pitch*(287.+189./np.sqrt(1.22-u)+21.*bubbles))/SR
    spray=(bubbles+.277*np.sin(theta)*(.56+.41*np.sin(23.6*u))+.093*np.sin(theta*1.979))
    m.add(at,edge(spray+hiss,.031,.122),db-4.,pan,room)
    m.fx("splash",at,db,pan,.381,.381+d*pitch,pitch,.021,room,66,5231)
    m.scuff(stop-1,.173,db-6.,pan,130,2794,.047,room)


def sy_nausea(m):
    t=m.clock
    m.add(1,(m.noise(m.duration,58,291)+.22*m.noise(m.duration,478,3200))*(.56+.48*(t/m.duration)**4),-19.,.63,.423)
    m.fx("splash",1,-18.,.428,.83,4.914,.891,.32,.627,82,1024)
    m.fx("sleeve",24,-14.,-.08,.092,.726,.781,.172,.381)
    m.fx("leather",26,-16.,.167,.276,1.036,.842,.251,.264)
    m.fx("tins",36,-18.,-.496,.343,.677,.837,.112,.491)
    m.modal(36.44,759.,.564,-23.,-.563,.564,(1.,1.203,3.27),.518)
    m.fx("wardbreaths",48,-11.,-.128,9.813,10.857,.773,.263,.359,132,3236)
    m.fx("shiver",51,-16.,-.115,.649,1.709,1.162,.213,.386,64,1532)
    m.fx("envelope",72,-12.,-.465,.951,2.174,.781,.517,.338)
    m.fx("wince",100,-12.,-.261,.073,.938,.834,.289,.32,104,2930)
    m.fx("quiet",104,-13.,-.156,.029,.78,1.071,.28,.378,126,3935)
    m.fx("sleeve",120,-17.,.17,1.679,2.473,1.376,.218,.162)
    m.fx("coat",126,-12.,-.27,.133,.778,.779,.262,.184)
    m.scuff(136,.627,-21.,.369,143,2167,.37,.522)
    m.space(.497,.016,.527,2956)


def tx_water(m):
    m.add(1,m.noise(m.duration,74,411)+.245*m.noise(m.duration,397,1782),-26.,-.374,.428)
    filling(m,1,53,-12.,-.171,1.138,.36)
    m.modal(18,1183.,.581,-22.,-.347,.14,(1.,1.29,2.121),.286)
    m.fx("spigot",54,-15.,.612,4.098,4.976,.86,.264,.421)
    m.modal(56,136.,.503,-14.,.504,.468,(1.,1.143,4.526),.479)
    m.fx("splash",61,-17.,.546,6.26,7.372,1.061,.375,.431)
    m.fx("drip",64,-17.,.494,.653,1.191,1.17,.279,.352)
    m.fx("sleeve",72,-16.,-.212,.286,.971,.937,.129,.177)
    m.fx("china",86,-15.,-.261,.133,.789,1.348,.251,.213)
    m.modal(86.,1687.,.227,-19.,-.193,.321,(1.,1.116,2.631),.347)
    m.fx("tumbler",99,-11.,-.069,.097,1.327,.834,.579,.241,89,4113)
    m.fx("tumbler",114,-13.,-.109,6.806,7.693,.927,.411,.217,96,3685)
    m.fx("wearyworker",129,-11.,-.053,5.641,6.62,1.136,.371,.289,109,3476)
    m.fx("twill",139,-11.,.176,.046,.831,.876,.138,.318)
    m.fx("tumbler",141,-17.,.293,5.634,6.461,.758,.336,.247)
    m.fx("glassdrop",153,-6.,.051,4.654,8.397,1.061,.269,.467)
    m.modal(153,263.,.168,-9.,.087,.761,(1.,1.361,4.713),.436)
    m.fx("glassdrop",159,-12.,-.419,11.57,12.994,.834,.08,.619)
    m.fx("splash",157,-14.,.169,.016,.621,.614,.163,.274)
    m.scuff(158,.334,-17.,.419,1577,6781,.053,.322)
    m.fx("strapfall",169,-11.,-.166,.082,.784,.857,.218,.473)
    m.modal(170.6,104.,.166,-13.,-.261,.412,(1.,1.78,3.614),.436)
    m.fx("wearyworker",173,-11.,.119,6.83,7.866,.937,.222,.527,121,3818)
    m.fx("sleeve",179,-13.,.223,1.394,2.38,1.417,.267,.26)
    m.fx("envelope",190,-16.,.632,3.192,4.416,.88,.671,.528)
    m.space(.468,.013,.527,3867)





def sy_hypersens(m):
    t=m.clock
    m.add(1,m.noise(m.duration,53,436)+m.noise(m.duration,138,2883)*.273,-27.6,.31,.373)
    envelope=np.interp(t*30+1,[1,36,58,79,94,99,102,104,105],[.21,.356,.76,.841,.785,1.,.55,.04,0])
    # A cold filament emits a very light hiss near the socket. Rising
    # mains noise rattles a filament support before the fuse opens.
    drift=.38*np.sin(t*25.14)*envelope
    line=TAU*t*99.94+drift
    dust=m.noise(m.duration,971,3954)*(.61+.39*np.sin(line)**6.)
    contact=np.sin(line)+.267*np.cos(line*4.031)+.14*np.sin(13.*line)+1.68*dust
    m.add(1,contact*envelope,-16.,.687,.328)
    m.fx("twill",21,-17.,-.359,.04,.943,1.147,.141,.243)
    m.fx("coat",25,-16.,-.12,.179,1.095,1.159,.216,.316)
    m.fx("sleeve",46,-14.,.223,1.277,2.524,1.037,.543,.286)
    m.fx("sleeve",49,-17.,-.217,.212,1.047,.864,.241,.458)
    m.fx("wardbreaths",77,-10.,-.161,.074,.874,1.036,.214,.417,96,5339)
    m.fx("wince",82,-17.,-.127,.313,.934,1.13,.161,.371,186,1447)
    switch(m,91,-16.,.617,1.286,.375)
    m.fx("bulb",103,-8.,.598,.12,1.601,.82,.516,.459,140,7987)
    m.modal(103.41,493.,.77,-17.,.623,.379,(1.,1.475,2.927),.469)
    m.fx("quiet",117,-17.,-.042,.937,1.77,1.023,.421,.423)
    m.fx("hinge",141,-19.,-.524,.164,.947,.53,.332,.378,97,1356)
    m.fx("twill",149,-20.,.303,.436,.973,.737,.234,.247)
    m.fx("recover",167,-12.,-.046,.084,.93,1.184,.284,.222,143,3687)
    m.space(.436,.012,.487,3764)


def ab_heat(m):
    # Shaft angles per picture match the three-bladed mesh in
    # modern8_heat. The hum goes first, air and bearings coast down.
    t=m.clock
    f=t*30+1
    step=np.interp(f,[1,17,34,56,69,78,96,111,124,132,145],
                      [.921,.881,.71,.748,.69,.53,.119,.048,.018,.001,0.])
    spin=np.cumsum((step+.003*np.cos(f*.381))*30./SR)
    power=np.interp(f,[1,61,68,72,74,75],[1.,.85,1.,.79,.15,0])
    distance=np.interp(f,[1,14,27,46,64,86,112],[.91,1.,.557,.41,.43,.79,.88])
    mains=np.sin(TAU*t*50.1)+.63*np.sin(TAU*t*99.89)+.37*np.cos(TAU*t*249.7+.47*np.cos(spin))
    turbulence=m.noise(m.duration,46,313)+.27*m.noise(m.duration,481,2205)
    blades=.46+.39*np.sin(3.*spin)+.13*np.cos(6.*spin)+.146*np.sin(spin)
    m.add(1,edge((.281*mains*power+blades*turbulence*step)*distance,.011,.073),-13.,.421,.29)
    m.add(1,m.noise(m.duration,188,1248)*(step*step*(.81+.19*np.sin(3.*spin+.96))),-17.6,-.126,.331)
    m.add(1,m.noise(m.duration,76,417),-29.,-.26,.246)
    m.fx("tumbler",19,-15.,-.365,10.198,11.99,.917,.74,.341,162,2893)
    m.fx("twill",42,-12.,-.265,.031,.918,.89,.247,.267)
    m.fx("dial",65,-12.,.514,.106,.463,.76,.103,.39)
    m.modal(74.,185.,.164,-14.,.428,.62,(1.,1.21,3.37),.437)
    for k,at in enumerate((78.,81.85,86.26,91.32,98.67,109.11,132.)):
        m.modal(at,308.+19.*(k%2),.081,-21.+3.*(k==6),.446,.472,(1.,2.851,4.167),.344)
    m.fx("breathing",91,-16.,-.33,.043,.663,1.041,.146,.346)
    for k,at in enumerate((102.8,103.7,104.134,107.,107.811,111.8)):
        m.modal(at,691.+117.*(k%3),.285,-13.-1.17*k,.47,.827,(1.,1.081,1.63,2.831),.412)
    m.fx("rattle",104,-16.,.517,.073,.746,.794,.191,.41)
    m.fx("chair",108,-17.,.624,.472,1.694,1.368,.608,.384,58,1502)
    m.fx("sleeve",122,-15.,.17,.283,1.194,.773,.322,.19)
    m.fx("shudder",143,-12.,-.423,2.098,3.303,1.022,.367,.382)
    m.space(.384,.012,.424,2956)





def crt(m,points,db,pan,hz):
    t=m.clock
    load=np.interp(t*30+1,*zip(*points))
    hum=TAU*hz*t+.028*np.cos(39.*t)+.137*np.sin(7.1*t)
    hiss=m.noise(m.duration,403,4503)+.39*m.noise(m.duration,2801,7530)
    scan=.21*np.sin(hum*4.)+.156*np.cos(hum*8.)+.07*np.sin(16.*hum)
    m.add(1,load*(hiss*(1.+.138*np.cos(hum*2.))+.28*scan),db,pan,.381)


def sy_paralysis(m):
    # Two sides of the handset. A damaged contact restores the last
    # few pulses of a busy line before her fingers get anywhere near it.
    crt(m,[(1,.934),(21,.53),(52,.617),(109,.72),(142,.31),(174,1.)],-22.,.692,49.89)
    m.add(1,m.noise(m.duration,61,298),-26.,-.246,.186)
    m.fx("plastic",24,-15.,.374,.164,.826,1.44,.232,.174,164,3872)
    for j,f in enumerate((26,55.97,85.94,115.91)):
        for hz in (476.3,619.12):
            pulse(m,f,.392,hz,-31.-2*j,.367,.018,.072,.231)
    m.fx("coat",38,-18.,-.286,.195,.933,.848,.329,.218)
    m.scuff(44,.64,-14.,-.41,47,1146,.13,.19)
    m.fx("leather",49,-12.,-.41,.153,1.331,.738,.411,.267)
    m.fx("wince",74,-13.,-.286,.048,.958,.824,.313,.217,163,2670)
    m.fx("quiet",79,-17.,-.264,1.148,2.446,1.078,.186,.212)
    m.fx("gown",95,-16.,.19,2.974,3.928,.683,.369,.181)
    m.fx("buckles",99,-14.,.242,.119,.617,1.37,.261,.172,313,5653)
    m.fx("envelope",125,-12.,.166,1.171,2.217,.75,.287,.291)
    m.fx("twill",128,-13.,.276,.054,.984,1.286,.157,.174)
    m.modal(134.7,384.,.125,-15.,.301,.487,(1.,1.486,4.278),.237)
    m.scuff(141,.214,-13.,.226,65,638,.028,.161)
    m.fx("wardbreaths",158,-16.,-.32,9.856,10.78,.753,.224,.318,154,1773)
    m.fx("breathing",166,-17.,-.289,.083,.837,1.013,.481,.31,135,2938)
    m.space(.364,.012,.317,2824)


def sy_anaemia(m):
    # Same room later in the day. A programme about arriving passengers
    # comes back as the operator crosses in front of the speaker.
    crt(m,[(1,.19),(55,.22),(76,.36),(91,.94),(136,.74),(170,.387)],-26.,-.723,49.9)
    mix=[(1,.28),(45,.32),(78,.235),(89,1.),(112,.483),(123,.643),(141,.69),(168,.39)]
    neighbour(m,"packet_held",-13,.737,mix,-16.7,-.623,1061.,.567)
    m.add(1,m.noise(m.duration,64,326),-28.,.361,.271)
    m.fx("chair",17,-17.,.127,.664,1.466,1.14,.409,.261,101,2561)
    m.fx("shiver",39,-14.,.068,.154,1.376,.967,.711,.322)
    m.fx("sleeve",54,-17.,-.132,1.49,2.445,.877,.483,.196)
    m.fx("earthenware",62,-10.,-.217,.522,1.52,.971,.356,.231,81,6337)
    m.modal(62,227.,.149,-12.,-.198,.537,(1.,2.67,4.173),.296)
    m.fx("china",68,-12.,-.139,.176,.873,.877,.18,.281)
    m.modal(69,1348.,.394,-18.,-.18,.571,(1.,1.036,2.04),.339)
    m.fx("leather",87,-16.,-.481,.251,.973,1.182,.293,.164)
    m.fx("coat",108,-11.,.119,.033,1.023,1.376,.392,.134)
    m.fx("twill",119,-18.,.399,.018,.977,1.148,.389,.214)
    m.modal(143,287.,.123,-16.,.328,.291,(1.,1.44,2.631),.367)
    m.fx("envelope",144,-19.,.411,.876,1.171,1.134,.166,.328)
    m.fx("recover",163,-11.,.063,.087,1.049,1.071,.279,.366)
    m.space(.424,.018,.438,3250)


cues={
    'sy_sweating': sy_sweating,
    'sy_haem_shock': sy_haem_shock,
    'sy_nausea': sy_nausea,
    'tx_water': tx_water,
    'sy_hypersens': sy_hypersens,
    'ab_heat': ab_heat,
    'sy_paralysis': sy_paralysis,
    'sy_anaemia': sy_anaemia,
}
