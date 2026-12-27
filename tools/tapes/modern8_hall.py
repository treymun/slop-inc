"""Working latches, folding trolley, wheel casters and floor tools."""
from modern8_practical import *


def steel():
    return M("8 Stainless",(.236,.254,.271),metal=.743,rough=.224)


def rubber():
    return M("8 Rubber",(.025,.028,.028),rough=.523)


def leaf(i,origin,times,dark=False):
    """North wing's wire-glass door, opening toward the witness. Angles
    in degrees measured into the hall, origin at the hinge foot."""
    suffix=(".%03d"%i) if i else ""
    labels=("door","door_handle","door_glass","dm_door_wire","dm_closer","dm_kick")
    for name in labels:
        obj=bpy.data.objects.get(name+suffix)
        if obj:obj.hide_render=True
    metal=steel()
    black=rubber()
    tobacco=M("8 Door paint",(.106,.071,.029) if dark else (.217,.219,.176),rough=.47)
    rim=M("8 Old paint",(.141,.128,.093),rough=.64)
    dim=M("8 Window grime",(.066,.125,.11),alpha=.31,rough=.268)
    side=-1 if origin[0]>0 else 1
    door=empty("8 Hinge",origin)
    for low,high,z,z2 in [(0,.265,.01,2.021),(.688,.918,.01,2.021),(.264,.69,.01,1.118),(.264,.69,1.852,2.021)]:
        box("8 Panel",(.052,high-low,z2-z),(0,(low+high)/2,(z+z2)/2),tobacco,.004,parent=door)
    box("8 Window",(.003,.429,.745),(0,.476,1.487),dim,.0007,parent=door)
    for edge in (.272,.679):
        box("8 Stile",(.054,.028,.742),(0,edge,1.486),rim,.003,parent=door)
        box("8 Glazing",(.034,.027,.712),(0,edge+(.019 if edge<.5 else -.019),1.486),black,.003,parent=door)
    for z in (1.129,1.841):
        box("8 Cap",(.056,.417,.022),(0,.476,z),rim,.003,parent=door)
    for j in range(11):
        u=.301+.035*j
        rod("8 Mesh",(0,u,1.124),(0,u,1.85),.00093,black,6,parent=door)
    for j in range(20):
        z=1.148+.035*j
        rod("8 Mesh",(0,.277,z),(0,.681,z),.00093,black,6,parent=door)
    for j in (-1,1):
        box("8 Push plate",(.003,.112,.471),(.026*j,.818,1.155),metal,parent=door)
        box("8 Kick plate",(.004,.87,.24),(.026*j,.459,.166),metal,parent=door)
        for z in (.96,1.347):
            for y in (.781,.855):
                sphere("8 Philips head",(.028*j,y,z),.0041,black,(.58,1.,1.),door)
        rod("8 Handle",(.026*j,.805,1.023),(.086*j,.805,1.023),.022,metal,parent=door)
        rod("8 Lever",(.086*j,.805,1.023),(.086*j,.681,1.023),.016,metal,parent=door)
        box("8 Closer",(.086,.317,.066),(.069*j,.27,1.946),metal,parent=door)
    for z in (.276,.993,1.802):
        rod("8 Pivot",(0,0,z-.069),(0,0,z+.069),.017,metal,parent=door)
    for z in (.985,1.042):
        box("8 Latch",(.028,.016,.027),(0,.917,z),metal,parent=door)
    box("8 Worn edge",(.019,.008,1.495),(.012,.919,1.191),rim,.001,parent=door)
    key(door,"rotation_euler",[(f,(0,0,radians(-angle*side))) for f,angle in times])
    return door


def cart(p,rot=0.,trays=2,packs=True):
    metal,black=steel(),rubber()
    mint=M("8 Surgical enamel",(.282,.349,.318),rough=.29)
    frame=empty("8 Utility cart",p)
    frame.rotation_euler.z=rot
    wheels=[]
    for i in (-1,1):
        for j in (-1,1):
            x=.221*i
            y=.346*j
            rod("8 Tube",(x,y,.12),(x,y,.914),.014,metal,parent=frame)
            swivel=empty("8 Swivel",(x,y,.128))
            swivel.parent=frame
            swivel.rotation_euler.z=radians(5*i+19*j)
            cylinder("8 Cup",.028,.025,(0,0,.008),metal,16).parent=swivel
            wheel=empty("8 Castor",(0,.032,-.075))
            wheel.parent=swivel
            for sign in (-1,1):
                rod("8 Brace",(.018*sign,0,.003),(.018*sign,.031,-.077),.009,metal,parent=swivel)
                rod("8 Axle",(0,0,0),(.029*sign,0,0),.011,metal,parent=wheel)
            rod("8 Disk",(-.014,0,0),(.014,0,0),.041,mint,32,parent=wheel)
            ring("8 Tyre",(0,0,0),.041,.012,black,(1,0,0),wheel,32)
            for angle in (0.,2.094,4.188):
                rod("8 Stud",(-.015,.029*cos(angle),.029*sin(angle)),(.015,.029*cos(angle),.029*sin(angle)),.004,black,parent=wheel)
            wheels.append(wheel)
        rod("8 End rail",(-.222,.345*i,.912),(.222,.345*i,.912),.015,metal,parent=frame)
    for k in range(trays):
        z=.722-.421*k
        box("8 Tray",(.464,.724,.025),(0,0,z),mint,.006,parent=frame)
        for sign in (-1,1):
            rod("8 Tray rail",(.217*sign,-.339,z+.077),(.217*sign,.339,z+.077),.006,metal,parent=frame)
            box("8 Tray lip",(.013,.702,.034),(.229*sign,0,z+.019),mint,parent=frame)
            box("8 Tray lip",(.449,.013,.033),(0,.357*sign,z+.019),mint,parent=frame)
    if packs:
        light=M("8 Clean gauze",(.49,.537,.486))
        teal=M("8 Sealing tape",(.04,.196,.234))
        for j in range(8):
            x=(-1 if j%2 else 1)*.086
            z=.761+(j//2)*.051
            box("8 Packet",(.145,.172,.052),(x,.184,z),light,.01,(.02,.016,sin(j)*.12),frame)
            box("8 Tape",(.148,.023,.053),(x,.184,z),teal,.006,(.02,.016,sin(j)*.12),frame)
    return frame,wheels


def move_cart(cart,wheels,positions):
    key(cart,"location",[(f,p) for f,p,_ in positions])
    key(cart,"rotation_euler",[(f,(0,0,a)) for f,_,a in positions])
    for j,w in enumerate(wheels):
        key(w,"rotation_euler",[(f,((p[1]-positions[0][1][1])*17.*(1.+j*.037),0,0)) for f,p,_ in positions])
        key(w.parent,"rotation_euler",[(f,(0,0,j*.081+sin(j+a*12.)*.36)) for f,p,a in positions])

