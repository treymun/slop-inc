"""1919. In-camera staging for the historical negatives, before film transfer."""
from math import sin, cos, pi, radians
import bpy
from mathutils import Vector, Matrix
import tape_scene as T

L = T.L
V = Vector


def _empty(name, loc, yaw=0):
    root = bpy.data.objects.new(name, None)
    root.location = loc
    root.rotation_euler.z = radians(yaw)
    bpy.context.scene.collection.objects.link(root)
    return root


def _soft(obj, r=.003):
    edge = obj.modifiers.new("Rolled edge", "BEVEL")
    edge.width, edge.segments = r, 3
    return obj


def _bar(name, a, b, r, m, tip=None):
    d = V(b) - V(a)
    o = L.cyl(name, r, d.length, V(a) + d*.5, m, seg=16, r2=tip)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def _pose(bones, axis, *keys):
    return dict(bones=bones.split(), axis=axis, keys=keys)


def _curve(name, points, mat, width):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth, c.bevel_resolution = width, 2
    s = c.splines.new("POLY")
    s.points.add(len(points)-1)
    for p, co in zip(s.points, points):
        p.co = (*co, 1)
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    return o


def _press_camera(x, y, z, yaw, crank):
    """Hand-cranked wooden motion picture camera with twin daylight magazines."""
    black = L.mat("V vulcanite", (.006,.005,.004), rough=.53)
    brass = L.mat("V patinated", (.24,.13,.056), metal=.68, rough=.35)
    oak = L.mat("V oak", (.104,.047,.019), rough=.46)
    rig = _empty("Actualités", (x,y,z),yaw)
    def box(dimensions, loc, m, r=.003):
        _soft(L.box("joinery", dimensions, loc, m),r).parent = rig
    def rod(a,b,r,m,tip=None):
        _bar("turned",a,b,r,m,tip).parent = rig
    box((.205,.32,.284),(0,0,0),oak,.008)
    box((.213,.302,.251),(0,0,0),black)
    for side in [-1,1]:
        box((.218,.019,.292),(0,side*.14,0),brass)
        for dz in [-.1,0,.1]:
            rod((-.012,.14*side,dz),(-.114,.14*side,dz),.005,black)
        rod((-.082,.119*side,.228),(.082,.119*side,.228),.118,black)
        for j in [-1,1]:
            for r,t,m in [(.113,.084,brass),(.11,.087,black),(.084,.089,black),(.025,.09,brass),(.01,.097,black)]:
                rod((.078*j,.119*side,.228),(t*j,.119*side,.228),r,m)
    for start,end,r,m in [(.16,.185,.085,brass),(.185,.212,.064,black),(.212,.269,.051,brass),(.269,.285,.063,black),(.285,.303,.048,black),(-.16,-.21,.03,brass)]:
        rod((0,start,0),(0,end,0),r,m)
    for k in [-1,1]:
        rod((.14,.136*k,.10),(.14,.16*k,.1),.026,brass)
        rod((.09,.146*k,.09),(.14,.146*k,.10),.012,brass)
    rod((.11,0,0),(.144,0,0),.023,brass)
    spindle = _empty("Crank",(.144,0,0))
    spindle.parent = rig
    _bar("hub",(0,0,0),(0,.098,0),.01,brass).parent=spindle
    _bar("hold",(0,.098,0),(.086,.098,0),.014,black).parent=spindle
    if crank:
        # The hand-cranked camera is worked from the near side. The palm
        # follows the handle without rotating with the shaft. Its elbow stays
        # off frame, articular motion in the sleeve follows the grip.
        hide=L.mat("V glove",(.055,.03,.016),rough=.52)
        serge=L.mat("V sleeve",(.011,.009,.009),rough=.83)
        palm=_empty("Operator",(0,0,0))
        palm.parent=rig
        for r,p,s in [(.041,(0,-.017,.021),(1.05,1,.76)),(.037,(.014,-.051,.013),(.95,1,.79)),
                      (.024,(.005,-.08,.015),(1.26,1,1)),(.017,(-.024,-.012,-.009),(.9,1.52,.92))]:
            L.ball("Glove",r,p,hide,3,scale=s).parent=palm
        for dx in [-.031,-.011,.009,.029]:
            _bar("Finger",(dx,.004,.028),(dx,.024,.006),.011,hide).parent=palm
            _bar("Finger",(dx,.024,.006),(dx,.008,-.016),.011,hide).parent=palm
            L.ball("Knuckle",.012,(dx,.024,.006),hide,2).parent=palm
        sleeve=L.cyl("Operator sleeve",.051,.338,(0,0,0),serge,24,r2=.077)
        sleeve.parent=rig
        for f in range(1,181):
            a=f*.412
            palm.location=V((.19,.098*cos(a),.098*sin(a)))
            wrist=palm.location+V((.013,-.07,.013))
            direction=(V((.264,-.411,-.138))-wrist).normalized()
            sleeve.location=wrist+direction*.159
            sleeve.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
            palm.keyframe_insert("location",frame=f)
            sleeve.keyframe_insert("location",frame=f)
            sleeve.keyframe_insert("rotation_euler",frame=f)
        for f in range(1,181,2):
            spindle.rotation_euler.x = f*.412
            spindle.keyframe_insert("rotation_euler", frame=f)
    rod((0,0,-.143),(0,0,-.224),.088,black)
    rod((0,0,-.19),(0,-.4,-.27),.012,oak)
    for j in range(3):
        a = j*pi*2/3
        for d in [-.023,.023]:
            rod((.07*cos(a)+d*sin(a),.07*sin(a)-d*cos(a),-.21),
                (.54*cos(a)+d*sin(a),.54*sin(a)-d*cos(a),-z),.021,oak,.014)


# A fictional first initial, a connected surname, then the long underline.
# Every point is authored in page coordinates. The stylus and the wet mark
# share these samples to avoid "writing" a signature ahead of the fingers.
_INK = .797


def _letter(t,paths):
    # Cubic calligraphy in millimetres. The right hand writes leftwards in
    # camera coordinates with an upstroke, a pause and a descending flourish.
    x=t*(len(paths)-1)
    i=min(len(paths)-2,int(x))
    u=x-i
    a=V(paths[i][0:2])
    b,c,d=[V(paths[i+1][k:k+2]) for k in (2,4,0)]
    p=a*(1-u)**3+b*(3*u*(1-u)**2)+c*(3*u*u*(1-u))+d*u**3
    return V((-p.x*.001,4.51+p.y*.001,_INK))


def _tilt(f):
    """The wrist turns out with the underline and rolls up with the pen."""
    roll=T._keyed([[1,-12],[31,1],[55,3],[108,6],[118,4],[131,-4],[154,14],[180,22]],f)
    pitch=T._keyed([[1,-7],[31,.1],[55,1],[108,.6],[122,1],[131,0],[157,-8],[180,-13]],f)
    return Matrix.Rotation(radians(roll+1.6*sin(f*.47)),3,'Z') @ Matrix.Rotation(radians(pitch+.65*sin(f*.33)),3,'X')


def _stroke(f):
    if f<=31:
        return V(T._keyed([[1,[-.299,4.495,.977]],[15,[-.121,4.492,.899]],
                            [25,[-.025,4.516,.821]],[31,[-.035,4.511,_INK]]],f))
    if f<=57:
        return _letter((f-31)/26,[(35,1),(61,-18,55,-22,61,-31),
            (38,17,62,-4,47,17),(45,10,26,17,34,3),(79,1,60,16,68,21)])
    if f<=63:
        t=(f-57)/6
        return V((-.079-.004*t,4.511-.009*t,_INK+.016*sin(pi*t)))
    if f<=108:
        t=(f-63)/45
        return _letter(t,[(83,-8),(107,-21,82,-22,99,-28),(91,12,120,-17,108,6),
            (103,-4,72,19,79,-7),(121,8,124,-3,103,19),(139,0,139,-13,127,-7),
            (152,-23,159,-7,168,-30),(149,8,141,-18,130,14),(172,-2,176,2,183,-14),
            (184,6,156,9,173,20),(197,-2,205,-14,196,-6),(218,-1,187,23,205,8)])
    if f<=118:
        t=(f-108)/10
        return V((-.218-.01*sin(t*pi),4.509+.03*t,_INK+.012*sin(t*pi)))
    if f<=131:
        t=(f-118)/13
        return V((-.218+.178*t,4.539+.006*sin(pi*t),_INK))
    return V(T._keyed([[131,[-.04,4.539,_INK]],[141,[-.012,4.54,.83]],
                        [157,[-.071,4.501,.962]],[180,[-.306,4.449,.934]]], f))


def _versailles(spec):
    o = spec['set_opts']
    o.update(fill=[-1.2,2.,3.3,52,2.2],fill_tilt=54,ambient=.11,win_light=284)
    o['table'].pop('inkstand')
    o['table']['c']=[.034,.077,.061]
    o['table']['blotter']=[-.1,4.48]
    o['table']['papers'].pop(0)
    o['clones'][0]['at']=[[-2.35,6.7,68,19,.94],[3.77,8.43,-107,11,.96],
        [.35,8.4,71,25,.95],[-1.02,8.1,-38,21,1.05],[3.07,10.3,-65,7,.93],
        [-3.05,8.7,10,12,1.02],[1.45,9.3,65,18,.97]]
    for i,c in enumerate(o['crowd']):
        c.update(n=7,rows=2,far=[[7,.23]],scale=[.9,1.07],yaw_jit=49,
                 mix=[['extra2',2,[None,None,'bowler']],['extra3',1],['extra5',1]],
                 tints=[[.65,.54,.41],[1,1,1],[1.6,1.6,1.7]])
        if i<2:
            c['to'][1]=19
    spec['cam']=dict(pos=[0,2,1.2],target=[0,4.7,1.1])
    spec['outfit'].pop('hold')
    for a in [spec]+spec['extras']:
        for item in ('collar','moustache','frock'):
            a['outfit'].pop(item,None)
    o['clones'].pop()
    o['clones'][1]['at'][1]=[2.99,7.74,-126,11,.935]
    o['clones'][0]['hats']=['homburg',None,None,'topper']
    spec.update(pos=[-.023,4.638,-.11],
        pose_add=[_pose('Spine','x',(1,-13),(32,-8),(133,-7),(165,-18)),
                  _pose('neck','x',(1,-5),(32,-1),(133,-3),(165,-6)),
                  _pose('neck','z',(1,0),(140,0),(159,5.5),(177,3.5)),
                  _pose('Head','x',(1,8),(30,11),(111,12),(134,6),(161,-17),(180,-12)),
                  _pose('Head','y',(1,4),(51,-2),(106,-11),(137,0),(168,42),(180,41)),
                  _pose('Head','z',(1,0),(137,0),(161,3.8),(180,2.5)),
                  _pose('Spine02','x',(1,-9),(35,4),(106,7),(132,1),(167,-12)),
                  _pose('Spine02','z',(1,2),(35,-4),(106,5),(130,-4),(168,4))],
        reach=[dict(bone='RightForeArm', keys=[[f,list(_stroke(f)+_tilt(f)@V((-.089,.075,.068))),1.] for f in range(1,181)]),
               dict(bone='LeftForeArm',keys=[[1,[.23,4.61,.854],1.],[33,[.141,4.611,.819],1.],
                                            [140,[.141,4.611,.819],1.],[180,[.266,4.64,.844],1.]])],
        acting=dict(identity=6,cut='short04',hands=False,expression="dread",beats=[[1,.27],[32,.65],[124,.8],[170,.4]],
                    gaze=[[1,-.6,-.9],[29,.1,-.9],[110,-.5,-.9],[136,0,-.96],[152,1,.2]],
                    blink=[26,123,171],gripL=[[1,.18],[35,.05],[160,.1]],gripR=[[1,.72],[180,.72]]))
    for i, (actor, shade, who) in enumerate(zip(spec['extras'],[.108,.044,.024,.063,.02,.059],[5,12,9,1,14,2])):
        costume=actor["outfit"]
        if 'paint' in costume:
            costume["paint"]["arms"]=costume["paint"]["torso"]=[shade*1.05,shade,shade*.86]
        if i==4:
            costume['hat']='peaked'
        if i==5:
            costume['hat']='bowler'
        actor.update(acting=dict(identity=who,expression=['speak','dread','calm','numb','still','anger'][i],
                     beats=[[1,.01],[42,.1],[112,.04],[151,.68],[163,.13],[173,.58],[180,.08]],
                     blink=[12+i*17,148+i*6],hat=i>3),
                     pose_add=[_pose('Head','y',(1,13),(20+i*10,-14+i*3),(125,2-i*5),(141+i*6,-23+i*9)),
                               _pose('Head','x',(1,2),(54+i*11,12),(131,12),(159+i*3,0))])
    witness=spec['extras'][0]
    spec['extras'][1].update(yaw=54,pos=[-.81,5.15,0])
    spec['extras'][3].update(yaw=-74,pos=[2.29,5.87,0])
    spec['extras'][4].update(yaw=-53,pos=[3.93,7.38,0])
    spec['extras'][5].update(pos=[3.55,6.06,0],yaw=-63)
    witness['pos']=[.649,4.965,0]
    witness['acting'].update(hands='R',gaze=[[1,-.55,-.65],[111,-.2,-.9],[142,.03,-.95],[158,-.9,.4],[174,-1,.1]])
    witness['reach'][1]['keys']=[[f,list(_seal(f)+V((.086,.051,.106))),1.] for f in range(1,181)]
    witness['pose_add']=[_pose('Spine02','x',(1,-17),(34,-7),(117,13),(139,9),(166,-6)),
                         _pose('Spine','x',(1,-13),(81,-7),(139,-7),(161,-14)),
                         _pose('neck','x',(1,-6),(81,-3),(139,-3),(161,-7)),
                         _pose('Head','x',(1,4),(71,6),(121,4),(156,-19),(175,-18)),
                         _pose('Head','y',(1,14),(91,8),(140,-6),(171,-24))]
    spec['scan8'] = dict(medium='film',note='Pool camera at press rail. Cut in on wet ink, then back to the flash and the witness.')
    spec['sound8']=[[1,'cranking camera close by'],[31,'pen touches page'],[63,'scratch of nib across paper'],
                    [118,'fast underline'],[137,'plate shutter'],[142,'brass seal on the second copy'],
                    [149,'second plate shutter'],[163,'witness whispers']]


def _seal(f):
    return V(T._keyed([[1,[.511,4.704,1.014]],[18,[.502,4.66,.994]],
                        [51,[.458,4.602,.921]],[112,[.45,4.576,.905]],
                        [129,[.438,4.562,.884]],[137,[.438,4.562,.851]],
                        [142,[.438,4.562,.7905]],[147,[.438,4.562,.7905]],
                        [155,[.446,4.565,.861]],[169,[.469,4.609,.918]],[180,[.489,4.656,.925]]],f))


def _attestation(n):
    from period8_scribe import _skin
    import random
    # An office seal makes the witness an active registrar. Its base,
    # the sculpted grasp and the IK wrist all follow the same 3-D arc.
    brass=L.mat("V bright",(.78,.47,.21),metal=.7,rough=.28)
    bronze=L.mat("V bronze",(.235,.119,.04),metal=.68,rough=.29)
    ebony=L.mat("V ebonite",(.019,.011,.009),rough=.18)
    ink=L.mat("V rubber",(.174,.015,.012),rough=.8)
    paper=L.mat("V cotton",(.795,.733,.644),rough=.9)
    skin=L.mat("V registrar",(.598,.354,.213),rough=.57,spec=.26)
    nail=L.mat("V registrar nail",(.68,.393,.31),rough=.41)
    green=L.mat("V ledger",(.043,.069,.044),rough=.75)
    seal=_empty("Registrar stamp",(0,0,0))
    for z,h,r,r2,m in [(0,.003,.036,.036,ink),(.003,.009,.039,.039,brass),
                        (.012,.015,.037,.022,bronze),(.027,.004,.025,.025,brass),
                        (.031,.012,.024,.014,bronze),(.043,.006,.019,.019,brass),
                        (.049,.007,.014,.014,bronze),(.056,.031,.014,.018,ebony),
                        (.087,.04,.018,.019,ebony),(.127,.006,.021,.021,brass),
                        (.133,.009,.019,.024,ebony),(.142,.005,.025,.024,brass)]:
        _soft(L.cyl("Die",r,h,(0,0,z+h/2),m,32,r2=r2),.0008).parent=seal
    L.ball("Rosewood",.024,(0,0,.152),ebony,3,scale=(1,1,.79)).parent=seal
    L.ball("Button",.009,(0,0,.169),brass,3,scale=(1,1,.4)).parent=seal
    fist=_skin("Registrar grip",skin,[
        ((81,48,108),(27,33,28)),((58,37,105),(29,31,34)),
        ((36,15,101),(26,35,41)),((32,-3,98),(22,26,34))
    ],[
        [(62,51,119,16),(28,42,120,14),(-3,32,127,12),(-23,15,127,10)],
        [(37,-2,124,14),(15,-26,122,12),(-13,-26,120,10),(-27,-7,117,8.8)],
        [(37,-6,105,13),(11,-31,102,12),(-17,-26,101,10.5),(-28,-4,99,9)],
        [(37,-4,86,12),(11,-28,82,11),(-16,-23,82,9),(-26,-4,81,8)],
        [(32,-3,69,10),(14,-21,65,9),(-8,-20,64,8),(-20,-8,64,7)]
    ])
    fist.parent=seal
    for x,y,z in [(-34,-12,118),(-36,-10,100),(-33,-10,81),(-26,-10,64)]:
        L.ball('Nail',.0055,(x*.001,y*.001,z*.001),nail,3,scale=(.24,1.34,.85)).parent=seal
    _soft(L.cyl('Gold band',.0116,.005,(.027,-.014,.084),brass,28,rot=(0,90,43)),.001).parent=seal
    for f in range(1,n+1):
        seal.location=_seal(f)
        seal.keyframe_insert('location',frame=f)

    # A duplicate beneath the die, beyond the delegate's fingertips.
    _soft(L.box("Duplicate cover",(.272,.32,.007),(.441,4.514,.7835),green),.002)
    for j in range(3):
        L.box("Duplicate",(.257,.298,.001),(.438,4.516,.7877+j*.001),paper,rot=(0,0,1.2-j*.6))
    rng=random.Random(19)
    for j in range(9):
        width=.151+rng.uniform(.002,.038)
        _bar('Letterpress',(.545,4.4+j*.012,.79043),(.545-width,4.4+j*.012,.79043),.00046,bronze)
    _bar('Footline',(.338,4.614,.79044),(.535,4.614,.79044),.00053,bronze)
    symbols=[]
    for radius,r in [(.032,.001),(.028,.00053),(.018,.00047)]:
        symbols.append(_curve("Seal impression",[(.438+radius*cos(i*pi/24),4.562+radius*sin(i*pi/24),.79071)
                                                     for i in range(49)],ink,r))
    for i in range(8):
        symbols.append(L.ball("Seal fleur",.002,(.438+.023*sin(pi*i/4),4.562+.023*cos(pi*i/4),.79072),
                              ink,2,scale=(1,1,.12)))
    for ob in symbols:
        for f,v in [(141,True),(142,False)]:
            ob.hide_render=v
            ob.keyframe_insert("hide_render",frame=f)



def _bureau():
    from pathlib import Path
    import random
    gilt=L.mat("V bright",(.78,.47,.21),metal=.7,rough=.28)
    bronze=L.mat("V bronze",(.235,.119,.04),metal=.68,rough=.29)
    wax=L.mat("V sealing wax",(.39,.024,.012),rough=.34)
    paper=L.mat("V cotton",(.795,.733,.644),rough=.9)
    cream=L.mat("V edge",(.613,.519,.388),rough=.9)
    black=L.mat("V ebonite",(.019,.011,.009),rough=.18)
    ink=L.mat("V litho",(.053,.037,.019))
    binding=L.mat("V calf",(.126,.046,.028),rough=.68)
    ribbon=L.mat("V silk",(.153,.038,.046),rough=.32)
    # Morocco folder with laid pages and a fine double rule.
    _soft(L.box("Binding",(.475,.326,.002),(-.1,4.49,.793),binding),.00046)
    _soft(L.box("Book block",(.451,.303,.0012),(-.1,4.49,.7945),cream),.00027)
    for j in range(3):
        L.box("Leaf",(.443,.30,.00026),(-.1,4.49,.7952+j*.00036),paper,rot=(0,0,(2-j)*.65))
    for margin,r in [(0,.00082),(.005,.0003)]:
        x,y=.199-margin,.127-margin
        _curve("Rule",[(u*x-.1,v*y+4.49,.79629)
            for u,v in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))],ink,r)
    def text(line,x,y,size,bold=False):
        style="Bold" if bold else "Regular"
        font=bpy.data.fonts.load(str(Path('assets/fonts/OldStandard-'+style+'.ttf').resolve()),check_existing=True)
        c=bpy.data.curves.new('Letterpress','FONT')
        c.font=font
        c.body=line
        c.size=size
        c.align_x='CENTER'
        c.align_y='CENTER'
        c.materials.append(ink)
        o=bpy.data.objects.new('Imprint',c)
        bpy.context.scene.collection.objects.link(o)
        o.rotation_euler.z=pi
        o.location=(x,y,.79645)
    text("T R A I T É   D E   P A I X",-.1,4.386,.021,True)
    text("VERSAILLES    ·    LE  28  JUIN  1919",-.1,4.411,.0105)
    text("En foi de quoi les délégués ont signé le présent acte.",-.1,4.441,.0115)
    text("Fait en un seul exemplaire, déposé aux archives.",-.1,4.455,.0115)
    text("Les plénipotentiaires",-.12,4.48,.01,True)
    text("ACTE FINAL",-.1,4.585,.0085)
    _bar("Underline",(-.244,4.554,.7963),(-.011,4.554,.7963),.00036,ink)
    # Red silk ribbons fall off the fore-edge, weighted by a wax medallion.
    for j in (-1,1):
        for stripe in [-.006,0,.006]:
            _curve("Ribbon",[(.047+stripe,4.51,.7973),(.046+stripe-j*.011,4.419,.7975),
                (.044+stripe-j*.014,4.34,.797),(.044+stripe-j*.015,4.322,.7936),
                (.044+stripe-j*.018,4.271,.7936),(.044+stripe-j*.019,4.263,.786),
                (.044+stripe-j*.021,4.225,.7828)],ribbon if stripe!=0 else cream,.00314)
    for r,z,m in [(.030,.802,wax),(.025,.805,gilt),(.022,.807,wax)]:
        _soft(L.cyl("Seal",r,.005,(.045,4.498,z),m,48),.001)
    for j in range(16):
        a=j*pi/8
        L.ball('Petal',.003,(.045+.014*cos(a),4.498+.014*sin(a),.81),wax,2)
    text("Nº  1",-.269,4.585,.008)
    # A matching pair of fluted desk wells with a pen tray, hinged turned
    # covers, and feet lifting the casting off the velvet.
    rng=random.Random(28)
    for base_x,base_y in ((-.542,4.22),(.572,4.25)):
        for w,d,h,z,m in [(.288,.17,.011,.796,bronze),(.281,.157,.006,.805,gilt),(.271,.148,.008,.812,black)]:
            _soft(L.box("Tray",(w,d,h),(base_x,base_y,z),m),.003)
        for dx in [-.11,.11]:
            for dy in [-.058,.058]:
                L.ball("Foot",.011,(base_x+dx,base_y+dy,.791),gilt,3)
        for dx in [-.076,.076]:
            x,y=base_x+dx,base_y+.019
            for r,h,z,m in [(.053,.009,.818,bronze),(.048,.004,.826,gilt),(.041,.058,.857,black),
                            (.044,.006,.887,gilt),(.038,.006,.894,bronze),(.041,.006,.902,gilt),
                            (.032,.005,.908,bronze),(.024,.006,.914,gilt)]:
                _soft(L.cyl("Collar",r,h,(x,y,z),m,32),.0018)
            L.ball("Finial",.012,(x,y,.924),gilt,3,scale=(.72,.72,1.08))
            for j in range(12):
                u=x+.041*cos(j*pi/6)
                v=y+.041*sin(j*pi/6)
                _bar("Reed",(u,v,.83),(u,v,.886),.0018,bronze)
        _bar("Reservoir",(base_x-.105,base_y-.046,.824),(base_x+.09,base_y-.046,.824),.006,bronze)
        _bar("Point",(base_x+.09,base_y-.046,.824),(base_x+.117,base_y-.046,.824),.006,gilt,.001)
    for x,y in [(.32,3.92),(-.47,3.84),(-1.1,4.312),(1.04,4.45)]:
        width=rng.uniform(.21,.24)
        _soft(L.box("Dossier",(width+.028,.339,.031),(x,y,.797),binding),.007)
        for j in range(3):
            L.box("Form",(width,.313,.00068),(x+rng.uniform(-.004,.004),y,.814+.0009*j),paper if j==2 else cream,
                  rot=(0,0,rng.uniform(-4,4)))
        L.box("Tie",(.024,.343,.002),(x+width*.26,y,.818),ribbon)
    # Two rows of brass tacks, stretched piping and fringe on the table apron.
    for h,m in [(.774,gilt),(.754,bronze)]:
        _bar('Piping',(-2.3,3.597,h),(2.3,3.597,h),.004,m)
    for j in range(-23,24):
        L.ball("Stud",.007,(j*.094,3.595,.743),gilt,2)


def _pen():
    brass=L.mat("V bright",(.89,.63,.26),metal=.7,rough=.25)
    ink=L.mat("V lacquer",(.009,.008,.011),rough=.27)
    pen=_empty("Waterman",(0,0,0))
    for a,b,r,t,m in [(0,.024,.0006,.0058,brass),(.024,.074,.007,.008,ink),(.074,.079,.008,.008,brass),
                      (.079,.172,.008,.007,ink),(.172,.177,.007,.006,brass),(.177,.18,.006,.004,ink)]:
        _bar('barrel',(0,0,a),(0,0,b),r,m,t).parent=pen
    for f in range(1,181):
        pen.location=_stroke(f)
        pen.rotation_euler=(_tilt(f)@V((-.63,.19,.79))).to_track_quat('Z','Y').to_euler()
        pen.keyframe_insert('location',frame=f)
        pen.keyframe_insert('rotation_euler',frame=f)
    for a,b in [(31,57),(63,108),(118,131)]:
        pts = [_stroke(f) for f in range(a,b+1)]
        wet=_curve("Signature",pts,ink,.00101)
        wet.data.bevel_factor_mapping_end='SEGMENTS'
        for f,v in [(a,0),(b,1)]:
            wet.data.bevel_factor_end=v
            wet.data.keyframe_insert('bevel_factor_end',frame=f)
        for fc in L._fcurves(wet.data.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation='LINEAR'


def _camera(cam,n):
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.data.dof.use_dof=True
    cam.data.dof.aperture_fstop=3.4
    for f in range(1,n+1):
        if f<52 or f>131:
            a=V((-.91,1.59,1.39))
            b=V((.0,4.665,1.207))
            lens=41
            if f>131:
                a=V((-.39,2.16,1.35))
                b=V((.109,4.659,1.143+max(0,f-130)*.00285))
                lens=48
        else:
            a=V((.083,3.58,1.391))
            b=V((-.084-.00089*(f-52),4.47,.844))
            lens=54
        b+=.002*V((sin(f*.43),0,sin(f*.17)))
        cam.location=a
        cam.rotation_quaternion=(b-a).to_track_quat('-Z','Y')
        cam.data.lens=lens
        cam.data.dof.focus_distance=(a-b).length
        for o,prop in [(cam,'location'),(cam,'rotation_quaternion'),(cam.data,'lens'),(cam.data.dof,'focus_distance')]:
            o.keyframe_insert(prop,frame=f)


def prepare(tid, spec):
    if tid == 'hi_versailles':
        _versailles(spec)
    else:
        import period8_patrol as field
        if tid in field.ROLL:
            field.prepare(tid,spec)


def direct(tid, spec, scene, actors, n):
    if tid!='hi_versailles':
        import period8_patrol as field
        if tid in field.ROLL:
            field.direct(tid,spec,scene,actors,n)
        return
    if tid == 'hi_versailles':
        _camera(scene.camera,n)
        import period8_palace
        period8_palace.dress(spec['set_opts'])
        _press_camera(-1.166,2.68,1.06,-35,True)
        _press_camera(1.68,3.09,1.34,52,False)
        _pen()
        _bureau()
        _attestation(n)
        import period8_scribe
        period8_scribe.signing(actors,_stroke,_tilt,n)
        import period8_tailor
        for i,(name,a) in enumerate(actors.items()):
            if a['spec']['char']=='office':
                period8_tailor.fit(a,[.031,.073,.023,.052,.037,.061,.023][i],i)
        light=L.light("North window","AREA",(2.7,4.5,3.5),(.89,.91,1.),225,1.3,2.1)
        light.rotation_euler=(V((0,4.7,1.2))-light.location).to_track_quat('-Z','Y').to_euler()
        # Reflected light from the press side. Flag it to the near delegate
        # so that printing him brighter does not wash out the handwriting.
        bounce=L.light("Press reflector","SPOT",(-.549,4.22,1.745),(1.,.958,.892),
                       18.,size=.235,spot=33,shadow=False)
        bounce.rotation_euler=(V((-.753,5.12,1.574))-bounce.location).to_track_quat('-Z','Y').to_euler()
        bounce.data.spot_blend=.74
        # This frontal exposure lasts a single film frame. Keep the steady
        # window key in the shadow atlas as the flash rises and falls.
        flash=L.light("Plate","POINT",(.75,1.9,2.25),(1.,.87,.68),0,.12,shadow=False)
        for f,v in [(136,0),(137,1950),(139,0),(148,0),(149,2300),(151,0)]:
            flash.data.energy=v
            flash.data.keyframe_insert('energy',frame=f)


def postcast(tid, spec, scene, actors, n):
    if tid in ("tx_barn","ev_first_death"):
        from period8_billet import band
        band(actors["patient"])
    if tid=="ev_cure":
        from period8_billet import band
        from period8_counterfoil import ease
        for name in ("patient","extra0","extra3"):
            band(actors[name])
            ease(actors[name])
    if tid=="ab_lab":
        from period8_vigil import squeeze
        squeeze(actors["patient"])
    if tid in ("ev_discovered","ev_cure_half"):
        from period8_vigil import close_hand
        close_hand(actors["patient"],"Right",[
             [(1,0,0),(2,-3,2),(5,.39,12)],[(0,-1,0),(-1,-4,-1),(-4,-9.27,-2)],
             [(0,1,0),(0,3,-1),(-2,4.7,-7)],[(0,3,0),(-2,7,-2),(-4,13,-4)],
             [(0,5,0),(-1,10,-1),(-6,19,-4)]],[(1,1.),(n,1.)])
    if tid=="sy_pneumonia":
        from period8_gutter import comb
        comb(actors["patient"])
    if tid=="sy_necrosis":
        from period8_billet import band
        from period8_boots import cold
        for a in actors.values():
            band(a)
        cold(actors['patient'])
    if tid in ("sy_coma","sy_pneumonia","sy_abscesses","tx_blood","ab_spore","sy_pulm_oedema","ab_drug","sy_immune_supp","ab_lab","ev_discovered","ev_research","ev_cure_half","ev_spread"):
        from period8_billet import band
        for a in actors.values():
            band(a)
            if a.get("tippet"):
                from period8_ward import throat
                throat(a)
    if tid in ("ab_lab","sy_immune_supp","ev_cure_half"):
        from period8_counterfoil import ease
        ease(actors["patient"],tid=="ab_lab")
    if tid in ("ab_horde","ab_heat"):
        from period8_stave import nape
        from period8_runner import underchin
        for a in actors.values():
            underchin(a)
            nape(a)
    if tid == "sy_insomnia":
        from period8_billet import band
        for a in actors.values():
            band(a)
    if tid == "tx_air":
        from period8_billet import band
        from period8_berth import reclined
        from period8_stave import nape
        for name,a in actors.items():
            (band if name in ("extra1","extra2") else nape)(a)
        reclined(actors['extra1'])
    if tid == "tx_insect":
        from period8_seam import pinch
        pinch(actors["patient"])
    if tid == "sy_diarrhoea":
        from period8_duck import overcast
        overcast(actors["patient"])
    if tid == "sy_cysts":
        from period8_postcard import grip
        grip(actors["patient"])
    if tid == "sy_skin_lesions":
        from period8_glass import silver
        silver(actors["patient"])
    if tid in ("sy_systemic_inf","ab_risen"):
        from period8_runner import underchin
        underchin(actors["patient"])
    if tid in ("sy_organ_failure","sy_pulm_fibrosis"):
        from period8_gong import shade
        shade(actors["patient"])
    if tid in ("sy_fever","sy_skin_lesions","sy_rash","tx_insect"):
        from period8_billet import band
        band(actors["patient"])
    if tid in ("tx_water","sy_paralysis","sy_haem_shock","sy_seizures","sy_insanity","sy_cysts","sy_organ_failure","sy_pulm_fibrosis","sy_systemic_inf","ab_risen"):
        from period8_stave import nape
        nape(actors["patient"])
    if tid in ("hi_suffrage","hi_peace_day"):
        from period8_assembly import line
        line(n,tid=="hi_peace_day")
        if tid=="hi_suffrage":
            from period8_manifest import ranks
            ranks()
    elif tid == 'ab_prion':
        from period8_enamel import taper
        taper(actors["patient"])
    elif tid == 'sy_sweating':
        from period8_runner import damp_skin
        damp_skin(actors["patient"],n)
    elif tid == 'ab_risen':
        from period8_breach import gauntlet
        gauntlet(actors["patient"],n)
