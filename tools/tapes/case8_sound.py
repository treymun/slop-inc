"""Location mixes for the case shelf. Cues use the 30 Hz performer's clock
including 18 fps film. case8_* scene modules own the corresponding slates.
Only the finished cuts of Ane's existing voice are used in the VHF.
"""
import numpy as np
from field8 import SR, TAU, band, edge, secs, scale, take, mono
from sound_modern8 import phone, ceiling, shoes, switch, rubber
from sound_archive8 import projection


def perform(m):
    {"gr_berth":bearings, "md_hold":hasp, "ea_window":night_train, "br_claim":carousel,
     "ly_gate":two_sundays,"hb_bag":post, "ns_phone":porter, "sf_proof":canal}[m.tid](m)


def engine(m,at,d,hz,db,pan,drift=.22):
    # Slightly off-centre drive through four cylinders. Unstable at idle.
    t=secs(d)
    phase=TAU*np.cumsum(hz+drift*np.sin(t*2.14)+.062*np.cos(7.62*t))/SR
    wind=m.noise(d,42,470)
    out=.63*wind
    for i,a in ((1,.79),(1.5,.23),(2,.56),(3,.29),(4,.2),(4.5,.21),(11,.086)):
        out+=np.sin(phase*i+.24*np.sin(t*i))*a
    out*=.85+.09*np.sin(phase/4)+.17*np.sqrt(np.abs(wind))+.13*np.cos(t*1.17)
    m.add(at,edge(out,.047,.213),db,pan,.17)


def ballast(m,at,d,db,pan):
    switch(m,at,db+2.,pan,1.27)
    t=secs(d)
    a=TAU*(100.117*t+.086*np.sin(t*TAU*3.2))
    lamp=(.46*np.sin(a)+.81*np.sin(2*a)+.27*np.sin(7*a)+.088*np.sin(31*a)+.94*m.noise(d,84,1408))
    m.add(at+1,edge(lamp*(.62+.05*np.cos(17.*t)+.7*np.exp(-8.*t)),.052,.18),db-2.,pan,.42)


def vibration(m,at,d,db,pan,k,cloth=0.):
    t=secs(d)
    rpm=(181+2.7*np.sin(t*8.8)+1.1*np.sin(67*t))*np.minimum(1.,.74+t*9.)*np.minimum(1.,.71+(d-t)*8.)
    a=TAU*np.cumsum(k*rpm)/SR
    v=np.sin(a)+.67*np.sin(2*a)+.19*np.sin(3*a)
    buzz=np.tanh(v*.94)+np.maximum(v-.13,0)*m.noise(d,293,3967)*3.09*(1.-cloth)+.35*np.sin(4*a)
    m.add(at,edge(buzz,.047,.068),db,pan,.35)
    m.modal(at+1,168.*k,.19,db-2.7,pan,.88)
    m.fx('spring',at+1,db-2.-cloth*6.,pan,.117,min(.921,.147+d),1.11,.129,.23,647,6304)


def break_in(m,at,start,end,lead,level,pan):
    # Same take in the archived message, twice intercepted and cut short.
    speech=mono(take("ane"))[round(SR*start):round(SR*end)]
    d=len(speech)/SR
    t=secs(d)
    wave=scale(band(speech,356,2960,3.))
    flap=m.noise(d,700,4860)
    v=np.tanh(3.18*wave)+flap*(.113+.2*np.cos(t*21)**8)
    m.add(at,edge(v,.011,.014),level,pan,.21,lead)
    m.scuff(at-2.61,.217,level-4.3,pan,331,4822,.014,.22)
    m.fx("plastic",at+30*(d-lead),level-3.1,pan,.0,.29,1.08,.08,.51,174,3915)
    m.modal(at-1,2450.,.098,level-7.,pan,.15)


def bearings(m):
    m.fx("wheelhouse",1,-17.,-.37,.11,9.81,.91,.0,.19)
    engine(m,1,m.duration,54.7,-22.,.32)
    m.fx("splash",15,-29.,.71,.61,7.78,.51,.24,.21,90,790)
    m.modal(4,91.,.836,-18.,.55,.33,(1.,1.66,2.27,3.04))
    break_in(m,11,.015,1.361,.172,-9.8,-.18)
    m.fx("leather",19,-18.,-.37,.04,.726,.79,.221)
    m.fx("keychain",40,-15.,.41,.067,.697,.848,.143,.21)
    m.fx("intake",51,-17.,.09,.0,.84,.91,.334,.27,166,4260)
    m.fx("sleeve",69,-18.,-.29,.508,1.57,.768,.532,.16)
    m.scuff(79,.57,-21.,-.17,510,2977,.174)
    m.modal(84,723.,.142,-20.,-.27,.56)
    break_in(m,114,1.57,2.385,.163,-10.4,-.11)
    for i,f in enumerate([119,123,126,128,131,134,135]):
        m.modal(f,451.+i*37,.089,-18.-(i%3)*2,-.418,.91)
    m.fx("case",135,-17.,-.42,.05,.623,1.4,.131,.21,174,3900)
    m.fx("envelope",169,-18.,.21,.19,.94,.931,.269,.31)
    m.scuff(176,.697,-20.,.03,399,7010,.219,.19)
    m.fx("twill",181,-19.,.27,.11,.968,1.04,.066)
    m.modal(204,468.,.206,-14.,.21,.681)
    m.fx("gate",227,-19.,.61,.031,.54,.596,.107,.62,47,676)
    m.modal(231.,81.,.541,-19.,.53,.46)
    switch(m,237,-16.6,-.44,.667)
    m.space(.379,.011,.51,3160)


def night_train(m):
    # The overhead microphone has a different noise floor and much less
    # reflected carriage rumble. It takes over at the switch to the table.
    t=m.clock
    air=.84-.56*np.clip((t-3.75)*8.,0.,1.)
    bed=(m.noise(m.duration,42,606)+.24*m.noise(m.duration,335,1611))
    train=np.sin(TAU*t*54.)+.45*np.sin(TAU*t*110.7)
    m.add(1,(bed*.56+.154*train)*air,-17.,-.26,.37)
    m.fx("railpane",1,-18.,.52,.57,9.96,.963,.07,.38,74,4720)
    m.fx("motor",1,-25.,.44,.43,7.43,.747,0.,.34,96,673)
    for i,f in enumerate([1,5,12,17,26,32,44,53,69]):
        m.modal(f,89.-.617*i,.27,-16.+i%2,-.59+.136*i,.54,(1.,2.71,3.34,4.77),.61)
    m.fx("wheel",27,-17.,-.24,.11,.82,.68,.156,.88,283,2930)
    m.fx("dial",43,-15.,-.16,.016,.676,1.07,.185)
    m.fx("tins",59,-14.,-.43,.178,1.47,.764,.405,.62)
    m.scuff(65,.915,-15.,.59,829,6514,.063,.79)
    m.fx("gate",68,-16.,.49,.449,1.37,1.12,.39)
    m.fx("gown",85,-23.,-.15,.94,2.491,1.07,.78,.37)
    m.fx("clunk",103,-15.,.41,.341,1.317,.897,.379,.72)
    m.scuff(117,.082,-21.,-.11,206,6435,.01,.24)
    m.fx("envelope",146,-18.,.11,.018,.754,1.16,.41,.12)
    m.scuff(158,.153,-18.,.17,584,5122,.015,.19)
    for f,k,db in [(164,1.,-13.),(170,1.036,-20.)]:
        m.modal(f,601.*k,.387,db,.024,.37,(1.,1.377,1.833,2.75,4.02),.25)
        m.fx("twill",f,db-1.3,-.09,.053,.45,1.49,.139,.21,259,5570)
    m.fx("lock",195,-23.,.462,.04,.73,.642,.25,.68)
    m.fx("slam",227,-18.,-.53,.098,.918,.714,.278,.88,60,1970)
    m.space(.784,.014,.68,3118)


def downpour(m,at,d,db,pan,k=.75):
    stamp=secs(d)
    rain=(m.noise(d,186,2331)+.6*m.noise(d,953,6866))
    m.add(at,edge(rain*(.79+.21*np.cos(stamp*5.4*k)+.23*np.sin(stamp*2.17)),.047,.26),db,pan,.31)
    for i in range(int(d*15*k)):
        f=at+30*m.rng.uniform(.0,d)
        freq=m.rng.uniform(500,3290.)
        p=m.rng.uniform(-.89,.89)
        m.modal(f,freq*k,.017+.057*m.rng.random(),db-7.-9*m.rng.random(),p,.46,(1.,2.69,3.04),.21)


def hasp(m):
    m.fx("hatchrain",1,-19.,.29,.37,10.275,.978,.27,.35)
    downpour(m,1,m.duration,-23.,-.43)
    downpour(m,220,1.21,-18.,.43,1.09)
    m.fx("intake",15,-20.,-.54,.143,.927,.942,.218,.15)
    m.fx("gate",29,-17.,-.47,.046,.483,1.23,.091,.32)
    m.fx("leather",39,-14.,-.27,.086,.833,1.066,.189,.12)
    # The answer lands on exactly beat five. A different strike, below
    # the deck inside, with no simultaneous skin contact or sleeve.
    for i,f in enumerate([60,77,128,145,162,213]):
        inside=i%3==2
        if inside:
            m.modal(f,88.6,1.132,-8.2,.61,.14,(1.,1.414,1.693,2.34,4.3),.96)
            m.fx("slam",f,-14.,.41,.086,.926,.659,.294,.86,41,649)
            m.modal(f+1.,193.,.77,-15.6,.47,.183,(1.,1.27,1.973),.88)
            m.fx("keychain",f+3,-14.,.65,1.188,2.09,.918,.269,.57)
        else:
            m.fx("gown",f-2,-23.,-.239,1.343,2.17,1.24,.37,.17)
            m.modal(f,187.-(i%3)*8.,.391,-11.,-.17,.91,(1.,1.698,2.36,3.881),.54)
            m.fx("plastic",f,-17.,-.062,.126,.846,.649,.319,.34)
    m.fx("drip",177,-20.,.546,.26,1.271,1.264,.67,.22)
    m.fx("quiet",196,-20.,-.15,.677,1.598,.93,.61,.24)
    m.fx("shiver",221,-12.,-.37,.242,1.65,.946,.618,.21)
    shoes(m,227,-19.,-.52,2,.85)
    m.space(.892,.014,.623,3320)


def carousel(m):
    m.fx("hallbags",1,-23.,-.36,.122,10.71,1.017,.07,.53)
    # Annular plates crossing the return. Switch to a narrow field at
    # both document camera cuts. The second pass is missing every 3rd plate.
    t=m.clock
    speed=np.interp(t*30,[0,51,65,104,118,151,157,170,250,267],[1.,1.,.24,.21,1.,.96,.05,.35,.3,.87])
    a=TAU*np.cumsum(speed*82.+13.)/SR
    bed=m.noise(m.duration,62,455)+.4*np.sin(a)+.21*np.sin(1.96*a)
    m.add(1,bed*(.16+speed),-20.,.35,.44)
    f=2
    for i in range(39):
        if f>=282:break
        k=speed[min(len(speed)-1,round(SR*f/30.))]
        if i%3!=0 or f<155:
            m.modal(f,156.+(i%2)*29.,.227,-26.+k*7.,.21-.246*(i%2),.71)
        f+=6.47/max(k,.27)
    m.fx("wheel",13,-21.,-.59,.04,.702,.662,.216,.74)
    m.fx("satchel",31,-18.,-.11,.02,.764,.799,.244,.31)
    m.fx("leather",43,-13.,.13,.874,2.188,.87,.485,.26)
    m.fx("lock",60,-15.,.293,.124,.683,.726,.161,.54)
    ballast(m,63,1.714,-20.,-.34)
    m.fx("keychain",94,-16.,.32,.114,.799,1.275,.102,.24)
    m.modal(115,131.,.678,-16.,.46,.66)
    m.fx("intake",126,-16.,-.03,.08,.809,1.03,.28,.22)
    m.fx("strap",139,-16.,.41,.299,1.33,.965,.288,.43)
    m.fx("rattle",159,-16.,-.21,2.144,3.54,.91,.355,.36,177,2711)
    for f,d in [(174,.336),(194,.56),(236,.647)]:
        vibration(m,f,d,-16.,.424,.94,.58)
        m.fx("chain",f+.54,-19.,-.53,1.152,1.846,.99,.265,.22)
    switch(m,221,-18.,.04,.886)
    m.fx("clunk",271,-12.,-.17,.099,1.067,.94,.628,.65)
    m.space(.926,.021,.66,3870)


def two_sundays(m):
    m.fx("hallbags",1,-17.,-.31,.014,10.79,.872,.005,.49)
    m.add(1,m.noise(m.duration,61,587),-24.,.316,.43)
    m.fx("rollers",1,-22.,-.67,.138,1.913,1.18,.203,.46,116,2911)
    switch(m,11,-15.,-.493,1.52)
    m.fx("case",13,-18.,.379,.066,.56,1.72,.11,.31)
    for j,f in enumerate([16,17.4,18.6,20,21.3,22.3,23.7,24.6,26,29,30.67,32,36.4,39,254,257,262.4,265.1]):
        m.modal(f,390.+(j%3)*228.,.063,-17.-(j%4),.38,.863,(1.,1.45,2.4,3.46),.483)
        m.modal(f+.24,165.+(j%2)*26.,.078,-15.,.39,.37,(1.,1.98,3.23),.38)
    m.fx("stopper",39,-19.,.364,.085,.585,1.169,.144,.32,138,2309)
    shoes(m,53,-21.6,-.67,3,1.2)
    m.fx("twill",75,-18.,-.22,.057,.644,.94,.127,.26)
    m.fx("envelope",88,-16.,-.12,.167,.807,.723,.279,.31)
    m.scuff(97,.729,-23.,.089,215,4531,.15,.28)
    m.modal(117,386.,.046,-19.,-.134,.7)
    m.fx("envelope",126,-15.,-.057,.722,1.551,.692,.25,.174)
    m.scuff(137,.112,-18.,.13,1261,5972,.017)
    m.fx("sleeve",147,-19.,-.54,.476,1.34,.901,.563)
    vibration(m,155,.281,-14.6,.53,1.21)
    vibration(m,178,.488,-15.,.54,1.218)
    m.fx("case",192,-17.,.477,.61,.875,1.56,.109,.41)
    m.fx("quiet",204,-14.,-.04,.416,1.898,1.09,.878,.22,192,4361)
    # An announcement contact opens into the blur of the hall.
    switch(m,219,-23.,-.61,.612,.84)
    m.scuff(220,.747,-22.,-.31,313,2251,.103,.68)
    m.fx("wheel",232,-24.,-.56,.057,.639,.64,.207,.7)
    m.space(1.04,.033,.813,3176)


def porter(m):
    ceiling(m,-24.,49.8,.54)
    m.fx("rollers",1,-18.,-.416,.187,1.138,.897,.033,.49,47,2100)
    shoes(m,7,-18.5,-.5,0,.86)
    rubber(m,16,.79,-24.,-.22,.094)
    m.fx("bulb",23,-13.,.06,.27,1.18,.94,.35,.477,93,4260)
    ballast(m,24,5.271,-19.,.09)
    m.scuff(25,.156,-16.,.11,220,5030,.008,.27)
    m.modal(28,121.,.227,-14.,.267,.89)
    m.fx("clunk",34,-15.,-.19,.324,1.219,.87,.39,.48)
    # Band limit the two kitchen impulses as heard through the grille.
    m.fx("whistle",53,-23.,-.04,4.101,7.308,.85,.736,.539,550,3760)
    m.fx("earthenware",74,-18.,.14,.319,1.081,1.236,.212,.32,292,4811)
    m.fx("earthenware",98,-16.,.17,1.21,2.756,1.184,1.033,.377,297,4997)
    m.fx("hinge",123,-24.,.221,.323,1.192,.76,.159,.39,155,2437)
    for f,p,db in [(131,.456,-12.),(158,.217,-11.),(249,.371,-17.)]:
        m.fx("lock",f-1,db-4.,p,.04,.493,1.193,.249,.46)
        phone(m,f,db,p)
    m.scuff(181,.188,-18.,-.457,417,6184,.017,.31)
    m.fx("case",186,-16.,-.38,.04,.62,.673,.141,.49)
    shoes(m,192,-17.,-.71,3,.653)
    m.fx("rollers",202,-13.,.237,1.57,2.579,.893,.152,.479,94,2677)
    m.modal(211,271.,.268,-12.,.29,.61,(1.,1.74,2.65,2.94))
    m.fx("tins",212,-19.,.17,.324,1.032,.627,.273,.26)
    m.fx("keychain",229,-16.,-.124,1.15,1.616,.992,.308,.437,655,6400)
    m.modal(230,1447.,.268,-19.,-.114,.3,(1.,2.23,4.07))
    m.space(.871,.017,.685,3640)


def wall_bell(m):
    # The buzzer on extension 407 has two very short strokes. The second
    # call arrives through a brick wall, at the other end of the table.
    for at,pan,db,filt in ((151,.471,-14.,3710.),(191,-.496,-18.,1067.)):
        t=secs(.798)
        v=np.zeros_like(t)
        for b in (0.,.364):
            for k in range(6):
                p=t-b-k*.0345
                a=np.maximum(.0,p)
                z=TAU*(841.+102.*(k%2))*a
                v+=(np.sin(z)+.493*np.sin(z*2.216)+.364*np.sin(z*3.264))*np.exp(-a*14.)
        m.add(at,band(edge(v,.003,.047),165.,filt),db,pan,.746)


def canal(m):
    m.fx("hatchrain",1,-21.,.48,.155,10.26,.933,.13,.293)
    downpour(m,1,m.duration,-27.,.408,1.368)
    m.fx("motor",4,-22.,-.39,.11,7.363,.684,.338,.48,44,982)
    for f in range(3,267,16):
        m.modal(f,83.,.29,-25.,-.382,.45,(1.,2.,2.49),.771)
    m.fx("spring",12,-22.,-.51,.053,1.15,.741,.211,.65)
    m.fx("quiet",24,-19.,.028,.27,1.818,1.14,1.016,.39)
    switch(m,29,-13.,-.51,1.182)
    ballast(m,32,7.46,-21.,.03)
    m.fx("envelope",41,-17.,.35,.09,.75,.961,.298,.181)
    m.fx("twill",47,-15.,-.22,.079,.782,1.047,.11,.151)
    m.fx("dial",58,-22.,.12,.071,.649,.752,.141,.24)
    m.fx("envelope",76,-14.,-.239,.044,.901,.527,.362,.191)
    m.fx("sleeve",89,-16.,.387,1.74,2.869,1.058,.46,.117)
    t=secs(.846)
    arc=np.sin(TAU*201*t)+.36*np.sin(TAU*1203.*t)+1.13*m.noise(.846,341,2115)
    m.add(98,edge(arc,.362,.21),-19.,.022,.486)
    m.fx("envelope",121,-11.,.097,1.489,2.198,1.13,.412,.231)
    m.modal(121,272.,.147,-15.,.074,.88)
    m.scuff(137,.303,-25.,-.313,1409,6270,.023)
    wall_bell(m)
    m.fx("plastic",163,-17.,.47,.14,.817,.963,.299,.347)
    m.fx("gown",176,-21.,.342,.947,2.718,1.18,.751,.256)
    m.modal(207,584.,.607,-22.,-.61,.113,(1.,1.365,2.07),.945)
    m.fx("chair",227,-16.,.219,.44,1.15,.97,.644,.474,66,2860)
    m.fx("gate",237,-13.,-.608,.049,.629,.514,.077,.747,71,1240)
    m.modal(237,115.,.571,-16.,-.52,.22)
    m.fx("intake",250,-16.,.032,.13,.58,1.13,.241,.19)
    m.fx("case",267,-19.,-.58,.014,.387,.56,.17,.62)
    m.space(.719,.014,.646,3107)


def steam(m,f,db,k,pan):
    t=secs(1.2)
    a=TAU*np.cumsum(k*(272.+6.3*np.sin(19*t)-11.*np.exp(-12*t)-7.*t))/SR
    whistle=np.sin(a)+.58*np.sin(1.472*a)+.37*np.sin(2.*a)+.21*np.sin(2.486*a)
    m.add(f,edge(whistle+.48*m.noise(1.2,171,1850),.14,.59),db,pan,.763)


def post(m):
    # Archive accompaniment from the projection box. Halyards and water
    # under the first turning sound. The torus rolls directly past the mic.
    projection(m,-17.6,.842,.281)
    m.fx("shipquay",1,-18.,-.391,.14,9.817,1.032,.33,.241)
    engine(m,1,m.duration,58.6,-26.,-.69,.453)
    m.fx("leather",10,-18.,.514,.054,.986,.861,.212,.282)
    m.fx("strap",12,-19.,.45,.25,.92,1.07,.327,.468)
    steam(m,16,-19.,.937,-.581)
    m.fx("twill",41,-18.,-.254,.054,.798,.776,.14,.354)
    m.fx("case",63,-18.,-.247,.01,.624,.687,.172,.481)
    m.fx("chain",78,-14.,-.123,2.814,3.554,.765,.338,.338)
    m.modal(79,1128.,.263,-16.,-.063,.437,(1.,1.52,3.07))
    m.scuff(90,.401,-17.,.237,401,1716,.238)
    m.fx("buckles",96,-17.,.22,.051,.618,.692,.331,.28)
    m.modal(102,558.,.119,-9.,.116,1.221,(1.,1.41,2.847,4.63),.463)
    m.fx("strapfall",103,-13.,-.039,.109,.721,1.478,.201,.28)
    m.modal(107,208.,.219,-14.,-.47,.782)
    for f,p,k,db in [(113,.33,.946,-18.),(129,-.397,.803,-13.),(146,.17,.646,-17.)]:
        m.fx("envelope",f,db,p,.018,.822,k,.392,.226,96,4867)
    m.modal(166,1726.,.277,-19.,.221,.322,(1.,1.78,2.915))
    for f,db,p in [(185,-9.6,.29),(191,-13.,.24),(194,-17.,.229),(196,-19.,.197)]:
        m.modal(f,1228.,.27,db,p,.407,(1.,1.89,2.67,3.5),.479)
        m.modal(f,224.,.119,db-2.,p,.79,(1.,1.85),.417)
    m.fx("hollow",199,-13.,.076,.164,1.324,1.049,.171,.297,161,6070)
    for j in range(19):
        s=(j/19.)**.54
        m.modal(199+s*17.,846.+s*71.,.061,-28.+2*np.sin(np.pi*s),.205-.481*s,.44,(1.,1.836),.343)
    for i,f in enumerate([228,232]):
        m.modal(f,1490.+i*77.,.774,-18.,-.69,.28,(1.,1.621,2.27,3.57),.682)
    steam(m,251,-23.,.73,.59)
    m.space(.761,.022,.554,3017)

