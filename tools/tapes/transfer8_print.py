"""Physical damage to a surviving print.

A scratch is a long groove from a roller, shared across adjoining frames.
Shallow, interrupted contact can expose just the edges of a line. Dust on
the gate shivers through several exposures. Dirt on the film travels with it.
All coordinates are in final picture pixels. Designed for a 960x720 transfer.
"""
import math

import cv2 as cv
import numpy as np


def _smooth(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3.-2.*x)


class PrintWear:
    def __init__(self, width, height, frames, cfg):
        self.w, self.h = width, height
        self.rng = rng = np.random.default_rng(cfg['seed'] + 184)
        self.y = np.arange(height, dtype='f')
        self.x = np.arange(width, dtype='f')
        self.columns = np.arange(-4,5,dtype='f')
        self.joins = cfg.get('joins',[])
        self.splice_strength = min(1.85,max(0.,cfg.get('splice_strength',1.)))
        self.scores = []
        self.grade = cfg.get('wear',1.)
        self.side = False
        self.burn = cfg.get('burn_at',1e4)*cfg.get('rate',18)
        self.burn_frames = max(6., frames-self.burn)
        self.fog = 7. if cfg.get('dark_stock') else 0.
        self.torn = True
        self.hair = True
        # One long light score and a companion, two dark scores and some
        # shorter hairlines. Position the wear at the sides of the frame
        # through the join to the close-up of the signature.
        beds = [(0.,.49,.789,83,1.20), (.02,.23,.798,51,.69),
                (.045,.30,.254,-62,1.17),(.21,.82,.078,96,.92),
                (.35,.79,.912,-73,1.27),(.60,.95,.294,86,1.08),
                (.78,1.0,.697,-64,1.14),(.83,1.0,.187,67,.73)]
        if cfg.get('origin'):
            # A different length of stock for every reel. Grooves run in
            # the direction the reel was wound. News prints have clean
            # margins. Hard-used trench prints have perforation damage.
            self.side = bool(rng.integers(2))
            self.torn = self.grade>1.08 or bool(rng.random()<.19)
            self.hair = self.grade>1. or bool(rng.random()<.33)
            beds = beds[:round(self.grade*7)]
            if self.grade>1.16:
                beds.append((.09,.44,.948,-63,1.07))
            if self.grade>1.24:
                beds.append((.71,.96,.106,91,1.42))
            beds = [(max(0.,a+rng.uniform(-.10,.08)),
                     min(1.,b+rng.uniform(-.08,.13)),
                     (1.-x if self.side else x)+rng.uniform(-.029,.029),
                     d*self.grade*rng.uniform(.88,1.09),w)
                    for a,b,x,d,w in beds]
        for start,end,x,density,width_px in beds:
            phase = rng.uniform(.0,math.tau)
            self.scores.append((round(start*frames),round(end*frames),
                                (x+rng.uniform(-.018,.018))*width,
                                density,width_px,phase,rng.uniform(-.34,.34)))
        self.edge = self._gate(rng)
        self.fibre = (rng.uniform(.10,.22)*width,round(.40*frames),round(.54*frames))
        self.flaw = (round(.72*frames),round(.82*frames))

    def _gate(self, rng):
        # Uneven corners of the aperture. Cracks in the border catch light
        # along their exposed edges. Leave the central picture clear.
        w,h=self.w,self.h
        y,x = np.mgrid[0:h,0:w].astype('f')
        xa, ya = np.minimum(x,w-x-1), np.minimum(y,h-y-1)
        depth = np.maximum(88.-xa,0.)**2 + np.maximum(81.-ya,0.)**2
        out = np.zeros((h,w),np.uint8)
        for j in range(4):
            upper, left = j<2, j%2==0
            xs = slice(0,132) if left else slice(w-132,w)
            ys = slice(0,113) if upper else slice(h-113,h)
            local = depth[ys,xs]**.5
            noise = cv.resize(rng.normal(size=(13,17)).astype('f'),(132,113))
            noise += .26*rng.normal(size=(113,132))
            distance = local + (1.4+j*.36)*noise - (90.,85.,88.,87.)[j]
            out[ys,xs] = np.clip(_smooth((distance+2.3)/4.)*255.,0,255)
        # Worn side rail. Dust stays on the lip but moves slightly under
        # the intermittent pull of the film through the gate.
        for column in [out[:,:11], out[:,-11:][:,::-1]]:
            strip = cv.resize(rng.normal(3.,1.6,(48,1)).astype('f'),(1,h))
            strip += rng.normal(0,.74,(h,1))
            column[:] = (_smooth((strip-self.x[None,:11]+1.)/2.2)*255).astype('B')
        return out

    def _score(self, mono, k, line):
        start,end,base,density,width,phase,drift=line
        if not start<=k<end:
            return
        rng=self.rng
        # The score winds vertically through a single continuous length
        # of celluloid. A dark ridge forms beside the white furrow.
        s = k + self.y/self.h
        xy = 1.52*np.sin(.67*s+phase)+.55*np.sin(1.63*s+2.1*phase)
        xy += .17*np.sin(11*s+phase)*np.sin(.8*s)
        center = base+drift*(k-start)+float(rng.normal(0,.26))
        x0 = int(center)
        if x0<4 or x0>=self.w-4:return
        distance = self.columns[None,:] - (xy + center-x0)[:,None]
        strength = .76+.22*np.sin(3.84*s+phase)+.17*np.sin(13.8*s)
        strength += cv.resize(rng.normal(0,.18,(52,1)).astype('f'),(1,self.h)).ravel()
        # Sections where the roller lifted. These voids move relative
        # to the lens, unlike an artificial line glued to the glass.
        segment = np.sin(11.3*s+phase)+.55*np.cos(s*29.1+phase)+.23*np.sin(61*s)
        opening = _smooth((segment+.93)/.47)
        strength *= .10 + .90*opening
        strength *= _smooth((s-start)/.81)*_smooth((end-s)/.6)
        spread = width*(1.+.22*np.sin(2.71*s+phase))
        groove = np.exp(-((distance/spread[:,None])**2))
        lip = np.exp(-((distance-1.75)/.83)**2)
        window = mono[:,x0-4:x0+5]
        delta = (groove-.23*lip)*(density*strength[:,None])
        cv.add(window, delta, dst=window, dtype=cv.CV_8U)

    def _splice(self, mono, k, join):
        offset = k-join
        if offset not in (-1,0,1):return
        # The edge of a cement join creeps through the gate on a loose
        # loop, then clears it. Never covers the page with a blank frame.
        y0 = (self.h*.951,self.h*.174,self.h*.035)[offset+1]
        scale = (.68,1.0,.41)[offset+1]*self.splice_strength
        grain = cv.resize(self.rng.normal(size=(1,35)).astype('f'), (self.w,1)).ravel()
        y = y0+.008*(self.x-self.w*.5)+grain*1.14
        b = int(y0)
        region = mono[b-16:b+16]
        distance = self.y[b-16:b+16,None]-y[None,:]
        opacity = .66+.24*np.sin(self.x*.019+join)+.10*grain
        light = np.exp(-((distance-2.25)/1.04)**2)*67.
        shadow = np.exp(-(distance/2.47)**2)*43.
        cv.add(region, (light-shadow)*(opacity*scale)[None,:], dst=region, dtype=cv.CV_8U)

    def _dirt(self, mono, k):
        rng=self.rng
        # Loose bits of emulsion. A handful large enough to catch in a
        # 280-pixel preview, the remainder just points against the sky.
        for j in range(int(rng.poisson(8.3*self.grade))):
            x, y = int(rng.integers(7,self.w-7)), int(rng.integers(7,self.h-7))
            a,b = (int(rng.integers(3,7)),int(rng.integers(2,4))) if j==0 else (int(rng.integers(1,4)),1)
            val = int(rng.integers(6,31)) if rng.random()<.62 else int(rng.integers(164,227))
            cv.ellipse(mono,(x,y),(a,b),int(rng.integers(0,180)),0,360,val,-1,cv.LINE_AA)
            if j==0:
                cv.circle(mono,(x+2,y-2),2,val,-1,cv.LINE_AA)
                cv.circle(mono,(x+6,y-6),1,val,-1,cv.LINE_AA)
        x0,begin,end = self.fibre
        if self.hair and begin<=k<end:
            width = .86+.13*math.sin(.41*k)
            sway = 1.2*math.sin(.97*k)
            pts=[(round(x0+width*(.018*j*j-1.46*j)+sway),round(j+.009*j*j)) for j in range(53)]
            cv.polylines(mono,[np.array(pts,np.int32)],False,16,2,cv.LINE_AA)
        # Small crescent of coating caught at the lower right.
        if self.torn and self.flaw[0]<=k<self.flaw[1]:
            x,y=self.w-81,self.h-18
            cv.ellipse(mono,(x,y),(32,7),-22,112,299,18,2,cv.LINE_AA)
        if self.torn and (k<5 or self.flaw[0]-1<=k<self.flaw[0]+3):
            # Frayed emulsion at a torn corner. Irregular light lip lets
            # the support beneath it catch a trace of the projector lamp.
            base = 6. + 1.8*math.sin(k)
            pts = np.asarray([(int(base+1.25*j+3.*math.sin(.59*j)+rng.normal(0,1.7)), self.h-91+j) for j in range(76)],np.int32)
            cv.polylines(mono,[pts],False,174,2,cv.LINE_AA)
            pts[:,0]-=3
            cv.fillPoly(mono,[np.vstack((pts,[[0,self.h],[0,self.h-91]])).astype(np.int32)],8,cv.LINE_AA)

    def _blister(self, mono, frame):
        # Localised emulsion shrinkage at the lamp, never a whole white
        # frame. The scorched perforation leaves a darkened centre and a
        # narrow line of exposed base at the advancing edge.
        q = min(1.,(frame-self.burn+1.)/self.burn_frames)
        x = self.x[None,:] if self.side else self.w-self.x[None,:]
        y = self.y[:,None]-(.27 if self.side else .72)*self.h
        edge = np.sqrt(x*x + .65*y*y)
        edge += np.sin(y*.057)*7. + np.cos(x*.092+y*.034)*3.
        d = edge - (13.+244.*q)
        ember = 43.*np.exp(-(d/32.)**2)+67.*np.exp(-(d/5.)**2)
        charred = _smooth((12.+d)/21.)
        cv.add((mono-8.)*charred,8.+ember,dst=mono,dtype=cv.CV_8U)

    def expose(self, mono, k):
        if k>=self.burn:
            self._blister(mono,k)
        if self.fog:
            cv.convertScaleAbs(mono, dst=mono, alpha=.978, beta=self.fog)
        for score in self.scores:
            self._score(mono,k,score)
        for join in self.joins:
            self._splice(mono,k,int(join))
        self._dirt(mono,k)
        # Small silver clumps remain even in an unprojected scan. The
        # faster grain and weave are generated on the machine at playback.
        grain=self.rng.normal(0,3.25*self.grade,(self.h//3,self.w//3)).astype('f')
        cv.add(mono,cv.resize(grain,(self.w,self.h)),dst=mono,dtype=cv.CV_8U)
        cv.multiply(mono,cv.bitwise_not(self.edge),dst=mono,scale=1./255.)

