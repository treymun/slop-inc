"""Ten visits. Dry room, bedside, lock, and examination room perspectives."""
import numpy as np
from field8 import edge,secs,TAU,SR
from sound_modern8 import pulse,rubber,shoes,switch


def circulation(m, points, fan=37., db=-22., pan=.42, rpm=None, rasp=.28):
    # Pitched motor and blade passage. Load on the grille and speed do not
    # necessarily change together. Contactor opens before the blades stop.
    t=m.clock
    env=np.interp(t*30+1,*zip(*points))
    speed=np.interp(t*30+1,*zip(*(rpm or [(1,1.),(200,1.)])))
    rev=np.cumsum(TAU*fan*speed*(1.+.0026*np.sin(t*13.77)))/SR
    line=.35*np.sin(rev*1.99)+.119*np.cos(rev*4.985)
    moving=(1.+.41*np.cos(rev*5.+.118*np.cos(2.91*t)))
    bent=m.noise(m.duration,98,417)+rasp*m.noise(m.duration,511,3010)*moving
    m.add(1,env*(line*.56+bent),db,pan,.437)
    m.add(1,env*(.45*np.sin(rev)+.24*np.sin(rev*5.01)+m.noise(m.duration,45,251)),db-1.9,-pan*.811,.256)


def metronome(m,at,n,interval=30,pan=.49,db=-23,root=831.):
    for j in range(n):
        f=at+j*interval+.111*np.sin(1.91*j)
        m.modal(f,root*(1.-(j%2)*.31),.056,db+(j%2)*1.9,pan,.86,(1.,1.32,2.16,3.18),.454)
        m.modal(f+.227,root*.361,.06,db-1.2,pan,.77,(1.,1.37,2.31),.432)


def siphon(m,start,level,pan,dur,pitch=1.,power=1.):
    # Short electric pneumatic cycle with a spring valve return. Arrives
    # through an enclosure, one strong early reflection at the rear.
    u=secs(dur)/dur
    valve=(.28+.72*np.sin(np.pi*np.clip((u-.09)/.7,0.,1.))**2.2)
    tone=np.cumsum(TAU*(127.-14.*valve+3.*np.cos(u*11.8))*pitch)/SR
    foam=.31*np.sin(tone)+.19*np.sin(tone*2.006)+.15*np.sin(tone*3.)
    hiss=m.noise(dur,523*pitch,3256*pitch)+.73*m.noise(dur,109,647)
    m.add(start,edge((foam+.78*power*hiss)*valve,.137,.287),level,pan,.46)
    m.modal(start+.7,156.*pitch,.086,level-1.,pan,.64,(1.,3.64,5.99),.37)
    m.modal(start+dur*30-3.47,368.*pitch,.101,level-.84,pan,.34,(1.,1.08,4.02),.54)


def sy_immune_supp(m):
    circulation(m,[(1,.74),(26,1.),(50,.71),(73,.478),(90,.704),(116,.8),(127,.72),
                   (130,.49),(135,.402),(148,.071),(157,.02),(180,.01)],
                43.1,-14.7,.712,[(1,.79),(17,.96),(38,.93),(79,.77),(125,.93),(131,.81),(152,.19),(161,.1)],.41)
    m.add(1,m.noise(m.duration,50,491),-31.,.087,.398)
    m.fx("wheel",9,-24.,-.54,.039,.72,.578,.226,.89,187,1413)
    m.fx("membrane",25,-17.5,.418,.03,3.09,1.093,.32,.41,92,3960)
    m.fx("membrane",52,-17.,.564,6.69,8.429,1.274,.651,.219,629,7420)
    m.fx("leather",66,-22.,.29,.196,1.24,.884,.52,.218,288,2789)
    # The visitor is on our side. The patient's answer is filtered
    # through the wall, followed by a bracelet against the screen.
    m.modal(78,345.,.136,-11.,-.178,1.24,(1.,1.686,4.121),.357)
    m.fx("stamp",78,-15.,-.177,3.137,3.778,.71,.215,.347,129,3020)
    m.fx("membrane",78.6,-18.,-.218,7.902,8.613,1.516,.215,.366,276,5814)
    m.fx("breathing",93,-15.,-.044,.161,1.41,.89,.284,.681,174,1193)
    m.fx("gown",101,-22.,-.19,.77,1.531,1.09,.591,.663,71,1227)
    m.modal(114,211.,.174,-16.,-.29,.48,(1.,2.146,4.),.563)
    m.fx("membrane",115,-16.,-.25,4.63,5.738,1.056,.419,.335,148,3028)
    m.fx("lock",129,-13.,.587,.061,.601,.739,.177,.687,137,2863)
    m.scuff(134,.494,-19.,.31,41,470,.043,.268)
    m.fx("membrane",157,-12.,.34,9.91,10.887,.613,.288,.374,116,3483)
    m.fx("membrane",161,-13.,.17,12.87,14.771,1.167,.597,.27,66,6824)
    m.fx("recover",170,-17.,-.13,1.429,2.185,.907,.223,.143,143,5711)
    m.space(.435,.013,.58,2590)


def sy_pneumonia(m):
    m.add(1,m.noise(m.duration,47,294)+.178*m.noise(m.duration,431,1670),-24.,-.337,.314)
    metronome(m,3,6,30.167,-.41,-25.,1108.)
    for i,f in enumerate((2,22,84,151)):
        m.modal(f,326.+i*39.,.173,-22.,.492,.21,(1.,2.53,3.021,3.87),.577)
    m.fx("hinge",19,-17.,-.231,.064,1.182,1.226,.497,.461,374,3529)
    m.fx("gown",28,-19.,.34,2.051,3.02,1.042,.541,.224,157,6173)
    m.fx("wardbreaths",34,-9.,.096,4.058,4.536,.881,.27,.464,138,5031)
    m.fx("wardbreaths",46,-15.,.057,13.938,14.91,1.078,.382,.259)
    m.fx("land",58,-14.,-.16,.05,.673,.622,.19,.318,72,1329)
    m.fx("sleeve",58,-15.,-.19,1.625,2.788,.795,.49,.287)
    m.fx("wardbreaths",73,-9.,-.261,4.564,5.18,.892,.217,.435,157,4951)
    m.modal(90,561.,.278,-17.,.528,.571,(1.,1.41,2.556),.487)
    m.fx("rattle",91,-20.,.513,1.778,2.396,1.162,.133,.323,517,7460)
    m.fx("sleeve",97,-13.,.256,.05,1.137,1.126,.426,.156,169,6207)
    m.fx("wardbreaths",109,-12.,-.286,7.926,9.052,.864,.441,.391,172,3876)
    m.fx("gown",118,-19.,-.113,.833,1.969,1.021,.56,.199)
    m.fx("wardbreaths",132,-8.,-.067,9.056,10.886,.914,.358,.492,116,4280)
    m.fx("spring",161,-18.,.649,.041,.953,.786,.206,.528,267,4173)
    m.scuff(159,.445,-15.,-.119,70,748,.085,.327)
    m.space(.555,.01,.578,3970)


def tx_blood(m):
    # This camera wanders. The squeak that seems to come from her
    # sleeve at the first pull comes out of the stand on the second.
    circulation(m,[(1,.811),(57,.935),(76,.605),(119,.742),(170,.6)],31.8,-24.,-.46,rasp=.72)
    for i,f in enumerate((6,19,32,45,58,71,84,97,110,123,136,149,162)):
        pulse(m,f,.059,936.,np.interp(f,[6,49,80,120,163],[-31.,-24.,-27.,-33.,-37.]),.637,.009,.027,.653)
    m.fx("hollow",2,-13.,-.477,.116,1.59,.818,.359,.519,117,4727)
    m.modal(2,176.,.294,-17.,-.35,.522,(1.,2.36,3.67))
    m.fx("enamel",19,-12.,-.429,.022,.675,.689,.068,.47)
    m.fx("strapfall",19,-15.,-.177,.024,.647,.87,.277,.214)
    m.fx("splash",38,-18.,.159,5.594,6.407,.643,.648,.33,93,1322)
    m.fx("membrane",47,-19.,.098,5.046,6.13,.752,.403,.44,322,3713)
    m.fx("plastic",69,-13.,.18,.042,.718,1.217,.389,.41,219,6712)
    m.fx("quiet",76,-15.,-.47,.131,1.537,1.149,.37,.267,182,3719)
    for k,f in enumerate((91,127)):
        # A brief rubber tension impulse, followed by ringing tubing
        # as the slack falls from the outside of its bend.
        d=.197-.031*k
        x=secs(d)/d
        freq=(122+27*k)+129*(1.-x)**2.31+16*np.sin(x*23.638)
        phase=np.cumsum(TAU*freq)/SR
        y=.348*np.sin(phase)+.22*np.sin(phase*2.023)+.62*m.noise(d,210,1024)
        m.add(f,edge(y*np.exp(-x*2.84),.007,.021),-18.,.125+k*.23,.4)
        m.modal(f+.29,382.-46.*k,.17,-15.,.178,.428,(1.,1.563,3.29),.374)
        m.fx("gown",f,-15.,.245+k*.24,.105+k*1.16,.874+k*1.17,.963+k*.193,.542-k*.086,.299,126,4804)
    m.fx("rattle",97,-14.,.592,.91,2.202,.877,.597,.544,147,4007)
    m.modal(97,194.,.727,-15.,.537,.792,(1.,1.464,2.619,3.799),.58)
    m.fx("catch",118,-11.,-.057,1.409,2.802,1.11,.769,.477,166,4402,channel=1)
    m.fx("check",132,-17.,.63,.768,1.534,.537,.206,.537,126,3360)
    m.fx("leather",150,-16.,.633,.016,.94,.979,.362,.268)
    m.fx("sleeve",151,-18.,.557,1.64,2.728,1.372,.475,.431)
    m.modal(153,467.,.182,-18.,.64,.833,(1.,1.087,3.111),.57)
    m.space(.413,.013,.497,4053)


def sy_systemic_inf(m):
    m.add(1,m.noise(m.duration,69,379)+.28*m.noise(m.duration,250,3394),-25.1,.492,.29)
    for f in (-17,43,103):
        siphon(m,f,-17.,.635,1.291,.976,1.377)
    m.fx("twill",21,-20.,-.113,.006,.708,.817,.186,.633)
    shoes(m,28,-17.,-.31,0,.771)
    m.fx("leather",30,-19.,-.181,.14,1.212,.8,.342,.571)
    m.fx("sleeve",37,-17.,-.427,.02,.937,.737,.11,.611)
    for i,f in enumerate((41.99,42.57,43.9,45.38,45.69)):
        m.modal(f,771.+i*134,.107,-17.-i*.73,-.21-i*.078,.92,(1.,1.072,1.893,3.611),.694)
    m.fx("wearyworker",48,-21.,-.214,3.647,4.345,1.134,.22,.42,223,2584)
    shoes(m,61,-13.,-.15,4,.84)
    rubber(m,62.7,.56,-16.,-.187,.234)
    m.fx("gown",70,-18.,-.167,2.19,3.104,1.183,.416,.41,147,4720)
    m.fx("catchdry",72,-12.,-.233,.146,.807,.92,.331,.432,136,4382)
    m.fx("sleeve",79,-14.,-.543,.463,1.692,.94,.569,.39,233,3835)
    m.modal(80,161.,.38,-17.,-.71,.48,(1.,1.76,5.3),.664)
    shoes(m,85,-16.,.127,3,1.18)
    m.fx("lid",98,-17.,.521,.403,1.532,.79,.281,.668,121,3202)
    m.fx("coat",105,-15.,.375,.113,.844,1.361,.278,.213)
    m.scuff(105,.113,-13.,.42,65,1130,.013,.211)
    m.fx("stamp",111,-7.,.192,1.09,1.631,.669,.134,.267,41,2957)
    m.modal(111,104.,.187,-10.,.13,.39,(1.,1.346,2.881),.249)
    m.scuff(112,.166,-10.,.112,62,1237,.043,.109)
    m.fx("buckles",117,-10.,-.192,.122,.784,1.341,.258,.315,117,7116)
    m.fx("strap",122,-9.,.39,.014,.971,.943,.562,.278,57,1178)
    m.fx("enamel",126,-8.,.621,.02,.722,.473,.07,.544)
    m.modal(126,162.,.44,-13.,.442,1.274,(1.,1.711,2.793,4.962),.658)
    m.fx("strapfall",136,-6.,-.428,.016,.742,.801,.285,.35)
    m.modal(136,77.,.286,-8.,-.381,1.17,(1.,1.56,3.096),.619)
    m.space(.713,.016,.547,3308)


def sy_coma(m):
    # Four separate visits one to six weeks apart. The shared room never
    # drops to absolute zero. It changes perspective under each cut.
    t=m.clock
    m.add(1,m.noise(m.duration,33,220)+.197*m.noise(m.duration,390,1239),-30.,.237,.173)
    x=secs(1.5)
    for j,at in enumerate((1,46,91,136)):
        rpm=[94.62,102.61,115.19,83.28][j]
        az=[-.49,.227,-.533,-.278][j]
        moving=TAU*rpm*x+.678*np.cos(x*8.49)
        bed=.352*np.sin(moving)+.124*np.sin(moving*1.998)+.168*np.sin(moving*4.996)
        bed+=m.noise(1.5,103.,(427,2088,297,1038)[j])
        m.add(at,edge(bed,.013,.019),(-20.,-21.,-25.,-18.)[j],az,.26)
        if j:
            m.modal(at,181.+16*j,.087,-17.-j*.8,.016,.78,(1.,2.18,6.71),.286)
            m.scuff(at,.13,-22.+j,.016,807,6561,.017,.24)
    m.fx("booth",1,-21.,-.116,.608,2.424,1.218,.037,.463)
    for j,f in enumerate((6,16,27,39)):
        shoes(m,f,-24.+2.7*(j%3),-.68+.18*j,2+j,.72+.14*(j%2))
    m.fx("hatchrain",46,-19.,.434,.19,1.598,.956,.007,.622,302,5098)
    metronome(m,53,2,29.88,.369,-18.,1284.)
    m.fx("gown",64,-18.,-.23,1.113,1.891,.819,.296,.265,159,3370)
    m.fx("plastic",69,-14.,.511,.158,.911,.893,.273,.422)
    m.modal(70,477.,.351,-20.,.537,.628,(1.,1.39,2.76),.487)
    m.fx("recover",94,-13.,-.154,.084,1.299,.975,.21,.222,122,5263)
    m.fx("buckles",117,-13.,-.474,.19,.619,1.438,.19,.493,51,3429)
    m.fx("wardbreaths",119,-13.,-.143,13.985,14.987,1.057,.335,.145,142,4282)
    m.fx("extractor",136,-17.,.546,4.978,6.961,1.371,.037,.432)
    # Very near the camera. The paper sound belongs to a small dry petal
    # dropping from the last remaining bunch, not to another footfall.
    m.fx("writing",154,-14.,.296,1.36,1.658,1.629,.10,.194,619,7584)
    m.scuff(155,.183,-22.,.31,731,4371,.038,.16)
    m.modal(156,1686.,.053,-25.,.316,.1,(1.,1.98),.156)
    pulse(m,175.5,.234,771.,-21.,-.651,.041,.047,.79)
    m.space(.544,.016,.467,2910)


def cot(m,at,db,pan,pitch=1.):
    # A coiled spring takes the first load and a looser one resonates
    # against the frame when the patient changes her weight.
    m.fx("spring",at,db,pan,.097,1.395,.727*pitch,.15,.382,144,5413)
    m.modal(at+.42,139.*pitch,.37,db-1.,pan,.381,(1.,1.523,4.178),.248)
    u=secs(.457)/.457
    hz=577.+(1.-u)**1.47*337.+22.*np.sin(29.71*u)
    theta=np.cumsum(hz*TAU*pitch)/SR
    chip=np.sin(theta)+.31*np.sin(theta*1.018)+.571*m.noise(.457,477,1736)
    m.add(at+1.4,edge(chip*(.7+.3*np.cos(20.*u))*np.exp(-u*2.5),.023,.112),db-11.,pan+.036,.248)


def sy_cysts(m):
    circulation(m,[(1,.62),(31,.78),(56,.37),(92,.59),(108,.41),(149,.75)],32.,-24.,-.555,rasp=.127)
    m.fx("chain",4,-20.,.44,.031,1.3,.819,.417,.319,215,3873)
    m.fx("twill",7,-15.,.138,0.,.957,.764,.168,.378)
    m.modal(19,412.,.129,-14.5,-.44,.564,(1.,1.357,2.73),.347)
    m.fx("envelope",19,-12.,-.398,1.177,2.201,1.243,.28,.261)
    m.fx("wardbreaths",38,-9.,-.133,8.,8.783,1.067,.208,.39,168,4273)
    m.fx("gown",44,-14.,.292,.238,.99,.752,.419,.226,180,3091)
    cot(m,51,-13.,.481)
    m.fx("leather",58,-17.,.482,.02,.93,1.37,.388,.39)
    m.fx("gown",66,-12.,.26,2.931,3.96,.876,.412,.318)
    m.fx("quiet",75,-20.,-.119,.078,.899,1.069,.208,.366)
    m.fx("wardbreaths",96,-13.,-.246,10.013,11.148,.921,.179,.331,194,3702)
    m.fx("sleeve",101,-14.,.305,.613,1.573,.868,.379,.262)
    cot(m,108,-16.,-.583,.69)
    m.scuff(107.2,.316,-15.,-.402,77,357,.041,.212)
    m.fx("twill",122,-17.,-.319,.523,.99,.783,.174,.234)
    m.fx("sleeve",136,-15.,.569,1.541,2.412,1.214,.487,.41)
    # Fingertips brush the footboard. No call ever sounds.
    m.modal(139.5,242.,.187,-15.,.56,.514,(1.,1.74,2.14,5.31),.385)
    m.modal(140.77,282.,.092,-18.,.563,.685,(1.,2.06),.342)
    m.space(.39,.012,.413,3428)


def sy_skin_lesions(m):
    t=m.clock
    # The answer signal comes past the bend in the corridor. One cot
    # receives an answer, the visitor's quiet turn receives none.
    m.add(1,m.noise(m.duration,44,317)+.4*m.noise(m.duration,333,1109),-24.,-.5,.568)
    m.add(1,np.sin(TAU*59.988*t)+.43*np.sin(TAU*240.113*t),-33.,.217,.47)
    metronome(m,4,6,29.86,.57,-17.,1014.)
    for f in (7,15.51):
        pulse(m,f,.112,633.,-26.,-.748,.008,.043,.81)
        pulse(m,f+.6,.153,1071.,-30.,-.692,.022,.047,.94)
    shoes(m,19,-14.,-.17,3,1.067)
    m.fx("sleeve",30,-20.,-.231,.6,1.419,.716,.301,.396)
    m.fx("twill",48,-14.,.178,.019,.922,1.203,.233,.242)
    m.fx("dial",68,-15.,-.38,0.,.831,.892,.205,.082,202,6583)
    m.fx("leather",69,-21.,-.455,.119,.841,1.483,.274,.158)
    m.fx("sleeve",83,-13.,.175,1.596,2.361,.818,.259,.287)
    shoes(m,92,-15.,-.222,2,1.017)
    rubber(m,93.17,.711,-19.,-.191,.102)
    m.scuff(97,.376,-18.,-.128,418,3296,.162,.495)
    m.fx("twill",119,-18.,-.116,.502,1.009,.714,.148,.521)
    m.fx("recover",143,-11.,-.19,.071,1.274,.959,.326,.317,92,4025)
    switch(m,161,-12.5,.248,1.427,.138)
    m.space(.643,.019,.562,2882)


def sy_abscesses(m):
    m.add(1,m.noise(m.duration,112,437)+.27*m.noise(m.duration,57,2207),-27.,-.142,.173)
    m.fx("extractor",3,-26.,-.611,1.439,7.372,1.077,.237,.489,75,1781)
    m.fx("envelope",4,-15.,-.321,.431,1.316,.798,.326,.23)
    m.fx("envelope",22,-13.,-.263,2.751,3.657,1.046,.637,.216)
    m.fx("envelope",33,-10.,-.128,3.711,4.306,1.182,.151,.256)
    m.fx("writing",37,-15.,-.08,.565,.984,1.382,.163,.194,511,5813)
    m.scuff(36,.418,-17.,-.102,307,3146,.192,.417)
    shoes(m,44,-13.,.36,0,.928)
    rubber(m,44.55,.871,-16.,.375,.093)
    # The falling packet is almost inaudible under the visitor's sleeve.
    m.modal(51,743.,.066,-17.,-.322,.635,(1.,1.54,2.65),.34)
    m.fx("envelope",51.31,-16.,-.294,1.311,1.829,1.147,.146,.61)
    m.fx("gown",62,-16.,-.443,1.241,2.084,.853,.377,.218)
    m.fx("sleeve",65,-12.,.321,.134,1.109,.738,.285,.19)
    m.fx("wearyworker",83,-12.,-.14,5.735,6.632,1.14,.287,.264,143,2938)
    m.fx("twill",99,-17.,.423,.043,.718,1.287,.133,.142)
    for k,f in enumerate((113.,118.5,124.26)):
        a=.203-k*.064
        m.scuff(f-.42,.116,-18.-k,a,224,2047,.022,.14)
        m.modal(f,191.+27.*k,.062,-23.+k,a,.093,(1.,1.57,4.796),.163)
    m.fx("shiver",137,-13.,-.076,.312,1.396,.866,.57,.336)
    m.space(.342,.012,.473,3831)


def ab_prion(m):
    # Two walking feet and the folding chair. The therapist, holding
    # the camera, drops one extra footfall as the chair goes sideways.
    t=m.clock
    rasp=m.noise(m.duration,297,988)*.326+m.noise(m.duration,56,374)
    m.add(1,rasp*np.interp(t*30,[1,111,160,189],[.76,1.,.83,.31]),-23.,.51,.371)
    metronome(m,4.,9,22.29,-.414,-20.,674.)
    shoes(m,17,-13.,-.484,1,.807)
    m.scuff(18,.359,-17.,-.421,76,3491,.188,.429)
    m.fx("sleeve",24,-17.,-.352,.032,1.368,.989,.413,.473)
    m.fx("wardbreaths",34,-12.,-.235,.077,.873,.832,.185,.488,184,3911)
    m.fx("leather",51,-18.,-.042,.143,.968,.861,.383,.344)
    shoes(m,70,-15.,-.19,0,.947)
    rubber(m,71.5,.41,-19.,-.218,.141)
    m.fx("gown",87,-18.,-.103,1.349,2.159,1.037,.366,.418)
    m.fx("twill",93,-14.,-.227,.046,.771,.891,.143,.283)
    m.fx("chair",103,-11.,.609,.398,1.594,1.34,.668,.539,113,4780)
    m.modal(103.4,211.,.658,-18.,.556,.543,(1.,1.576,3.47,7.14),.693)
    rubber(m,106,.378,-15.,.581,.227)
    m.fx("inhale",116,-12.,-.149,.039,.85,1.057,.24,.414,113,3485)
    m.fx("sleeve",117,-16.,-.227,1.413,2.477,1.281,.489,.496)
    m.fx("lid",132,-12.,.718,.4,1.597,.87,.283,.724,165,4202)
    m.modal(132.7,368.,.627,-13.,.694,.841,(1.,2.73,5.74),.578)
    shoes(m,145,-16.,.58,4,.77)
    shoes(m,158,-11.,-.156,1,1.134)
    m.fx("stumble",162,-17.,-.18,.015,.727,1.172,.278,.48)
    m.fx("gown",165,-14.,-.14,.266,1.196,1.261,.385,.286)
    for j,(f,pan,db) in enumerate(((171,.03,-9.),(172.48,.12,-10.),(180.84,-.31,-7.5),(183.41,-.15,-9.))):
        m.modal(f,(110.,99.,73.,145.)[j],.172+.026*(j%3),db-1.4,pan,.65,(1.,1.79,2.724),.338)
        m.scuff(f,.193,db,pan,44,476+j*137,.009,.336)
    m.fx("strapfall",171,-9.,-.022,.04,.763,.876,.261,.361)
    m.fx("stamp",181,-12.,-.314,3.203,3.723,.683,.142,.387,64,1405)
    m.fx("breathing",193,-12.,-.266,.615,1.788,.941,.394,.298)
    m.space(.496,.014,.515,3656)


def rail(m,at,db,pan,count,slow=1.):
    for n in range(count):
        level=db-abs(1-n)*2.
        m.modal(at,1373.+67.*n,.11,level,pan,.67,(1.,1.39,2.71,4.576),.524)
        m.modal(at+.43,428.-22.*n,.233,level-3.,pan,.47,(1.,2.18,2.563),.646)
        m.scuff(at-.58,.134,level-4.,pan,1337,5672,.048,.32)
        at+=(1.71+.219*n)*slow
        pan*=.86


def sy_pulm_oedema(m):
    # First the curtain at the lens, then the far one. The brighter
    # sounds inside the ward are revealed between the rings.
    t=m.clock
    m.add(1,m.noise(m.duration,80,466),-25.,.429,.416)
    air=m.noise(m.duration,536,2630)
    m.add(1,air*np.interp(t*30,[1,22,47,62,133,149],[.046,.16,.177,1.,.87,.34]),-27.,-.56,.44)
    m.fx("rattle",3,-16.,-.623,.093,.952,.742,.169,.257)
    rail(m,4.,-18.,-.59,4,.787)
    m.fx("gown",23,-17.,-.383,.21,1.08,.762,.441,.135)
    m.fx("intake",33,-14.,.214,.041,.824,1.12,.318,.68,131,2408)
    m.fx("sleeve",49,-18.,.548,.698,1.586,.773,.391,.35)
    rail(m,54.,-16.,.647,2,1.48)
    switch(m,57,-10.,.54,.923,.51)
    m.add(57,edge(np.sin(t*TAU*120.121)+.37*np.cos(t*TAU*482.),.04,.05),-36.,.72,.411)
    m.fx("catch",65,-13.,.084,.032,.76,1.20,.238,.366,143,2776,channel=1)
    m.fx("recover",67,-12.,.139,.09,1.174,1.172,.264,.276,137,4272)
    m.fx("gown",81,-14.,.132,2.248,3.166,1.223,.355,.239)
    m.fx("sleeve",84,-18.,-.354,1.744,2.838,.843,.419,.182)
    m.fx("wardbreaths",110,-10.,.183,7.936,8.845,.826,.38,.218,104,4683)
    m.fx("expire",121,-12.,.169,.436,1.599,.854,.529,.31,237,3987)
    m.fx("twill",134,-17.,.432,.037,.871,.705,.149,.299)
    rail(m,142.,-16.,.587,3,1.271)
    m.fx("rattle",145,-19.,.492,2.183,3.368,.89,.342,.262)
    m.space(.631,.017,.558,3891)


cues={
    'sy_immune_supp': sy_immune_supp,
    'sy_pneumonia': sy_pneumonia,
    'tx_blood': tx_blood,
    'sy_systemic_inf': sy_systemic_inf,
    'sy_coma': sy_coma,
    'sy_cysts': sy_cysts,
    'sy_skin_lesions': sy_skin_lesions,
    'sy_abscesses': sy_abscesses,
    'ab_prion': ab_prion,
    'sy_pulm_oedema': sy_pulm_oedema,
}
