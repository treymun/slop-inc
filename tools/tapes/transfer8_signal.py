"""Marks from four public feeds. Pixel coordinates on the 960 x 720 transfer.

Generate the keys at double size. The continuity caption is downstream
of the camera, so a damaged contribution feed can break up behind it.
"""
from functools import lru_cache

import cv2 as cv
import numpy as np


PAPER=(244,247,248)
NAVY=(47,27,16)
AMBER=(78,187,245)
AQUA=(216,219,143)


class Key:
    def __init__(self,w,h=38):
        self.p=np.zeros((2*h,2*w,4),np.uint8)

    def block(self,x,y,w,h,c,alpha=255):
        self.p[2*y:2*(y+h),2*x:2*(x+w)]=(*c,alpha)

    def patch(self,corners,c):
        cv.fillConvexPoly(self.p,np.int32(corners)*2,(*c,255),cv.LINE_AA)

    def label(self,x,y,title,c=PAPER,scale=.72,weight=2,font=cv.FONT_HERSHEY_SIMPLEX):
        cv.putText(self.p,title,(2*x,2*y),font,2.*scale,(*c,255),weight,cv.LINE_AA)

    def transfer(self):
        rgb=self.p[:,:,:3].astype('f')
        a=self.p[:,:,3].astype('f')/255.
        def down(x):
            return cv.resize(x,None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)
        return down(rgb*a[:,:,None]),(1.-down(a))[:,:,None]


@lru_cache(64)
def key(tid,num):
    if tid=='hi_blackhole':
        # The other live camera at the press table is marked POOL B.
        k=Key(229)
        k.block(0,0,228,36,NAVY,211)
        k.block(0,0,78,36,(39,38,193))
        k.label(13,26,'LIVE',scale=.74,weight=3)
        k.label(132,25,'POOL B',scale=.632,weight=3)
        for radius,width in ((22,2),(16,3)):
            cv.circle(k.p,(211,36),radius,(*AMBER,255),width,cv.LINE_AA)
        cv.line(k.p,(181,50),(242,21),(*PAPER,255),3,cv.LINE_AA)
        k.block(0,36,78,2,(37,27,112))
        k.block(78,36,150,2,(127,91,38))
    elif tid=='hi_mars':
        k=Key(269)
        k.block(0,0,268,37,(28,23,17),220)
        k.block(0,0,4,37,AMBER)
        k.block(14,14,8,8,(64,62,241))
        k.label(31,25,'LIVE',scale=.622,weight=3)
        k.block(91,7,1,23,(116,114,107))
        k.label(103,25,'EDL',AMBER,.611,3)
        k.label(155,25,('LOOP 01','LANDED','IMAGE 1')[num],PAPER,.574,2)
        for j in range(3):
            k.block(104+54*j,34,50,3,AMBER if num>=j else (83,74,70))
    elif tid=='hi_kickoff':
        # A venue feed. The small event clock starts on the kick.
        k=Key(245)
        k.patch([(0,1),(79,1),(69,37),(0,37)],(55,29,215))
        k.patch([(82,1),(154,1),(144,37),(72,37)],(82,43,49))
        k.patch([(157,1),(243,1),(233,37),(147,37)],(48,30,22))
        k.label(9,26,'LIVE',scale=.68,weight=3)
        k.label(86,26,'0 - 0',scale=.605,weight=3)
        k.label(161,26,'00:%02d'%num,AQUA,.578)
    elif tid=='hi_losangeles':
        k=Key(215)
        k.block(0,0,213,36,(42,21,37),203)
        for i,c in enumerate(((93,81,242),(116,171,244),(230,166,93))):
            k.patch([(7+i*9,7),(14+i*9,7),(28+i*9,30),(21+i*9,30)],c)
        k.label(58,26,'LA 28',PAPER,.694,3)
        k.block(132,7,1,22,(213,192,212))
        k.label(146,26,'LIVE',AMBER,.661,3)
    else:
        k=Key(86)
        k.block(0,0,86,36,(38,34,179))
        k.label(16,26,'LIVE',scale=.738,weight=3)
    return k.transfer()


def place(image,tid,f):
    number=0
    if tid=='hi_mars':
        number=int(f>=53)+int(f>=119)
    if tid=='hi_kickoff':
        number=max(0,(f-39)//30)
    ink,remain=key(tid,number)
    x,y=42,34
    area=image[y:y+ink.shape[0],x:x+ink.shape[1]]
    area[:]=np.minimum(255.,area*remain+ink+.5).astype(np.uint8)



# The two amateur long-lens observers feather the same rocker in
# opposite directions. Match the camera's actual focal length curve.
OPTICS={
    'hi_eclipse':(24,113,37.,[(1,37),(13,44),(23,51),(38,138),(58,303),(71,331),
           (82,282),(89,153),(97,54),(109,29),(127,26),(151,31),(172,34),(180,32)]),
    'hi_liftoff':(42,179,31.,[(1,31),(11,32),(22,41),(35,43),(42,51),
         (61,163),(73,254),(94,309),(111,381),(141,433),(148,401),(164,296),(180,279)]),
    'hi_suez':(93,150,23.,[(1,73),(12,79),(42,77),(64,68),(86,64),(96,64),
          (105,42),(119,25),(135,20),(150,18)])
}


def handset(image,tid,frame):
    f=frame+1
    if tid=='hi_luxor':
        # The witness exported two consecutive clips with the phone
        # clock intact. Real elapsed time jumps by sixteen minutes.
        label=Key(154,38)
        label.block(0,0,152,37,(34,26,18),164)
        label.label(14,25,'12:48 PM' if f<84 else '1:04 PM',PAPER,.72,3)
        ink,left=label.transfer()
        area=image[35:73,764:918]
        area[:]=np.minimum(255.,area*left+ink+.5).astype(np.uint8)
        return
    if tid not in OPTICS:
        return
    begin,end,normal,knots=OPTICS[tid]
    strength=min(1.,(f-begin)/4.,(end-f)/7.)
    if strength<=0.:return
    positions,values=zip(*knots)
    power=np.interp(f,positions,values)/normal
    optic=Key(142,38)
    optic.block(0,0,141,37,(19,19,18),157)
    ink=(96,214,245) if tid=='hi_liftoff' else (242,248,248)
    optic.label(10,26,'%4.1fx'%power,ink,.617,3)
    progress=(power*normal-min(values))/(max(values)-min(values))
    for i in range(8):
        h=10+(i//2)*3
        optic.block(77+i*7,28-h,4,h,ink if i<progress*8 else (127,125,124))
    ink,left=optic.transfer()
    area=image[35:73,775:917]
    area[:]=np.minimum(255.,area*(1.-strength*(1.-left))+ink*strength+.5).astype(np.uint8)

