// Central impressions for the four editions of the control plate.
// All lengths are in units of the imprint radius. The square stock,
// registration screws and numbered contacts are drawn separately.
uniform int engraving;
uniform vec2 sight;
uniform vec3 wash : source_color;
uniform float print_level;
uniform vec2 origin;
uniform sampler2D coast : repeat_disable, filter_nearest;

mat2 spin(float a) {
    return mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
}
float stroke(float d,float w,float s) {
    return 1.-smoothstep(max(0.,w-s*.65),w+s*.60,abs(d));
}
float angle(vec2 p) {
    return atan(p.y,p.x+.000001);
}
float graduations(float a,float r,float n,float w,float s) {
    float d=abs(fract(a*n/TAU+.5)-.5)*r*TAU/n;
    return stroke(d,w,s);
}
float hairlines(float pos,float n,float ratio) {
    return 1.-smoothstep(ratio-.10,ratio+.10,abs(fract(pos*n)-.5));
}
float dial(vec2 p,float s) {
    float a=angle(p);
    float r=length(p);
    if(r<.774||r>1.067)return 0.;
    float t=.34*stroke(r-.876,.002,s)+.76*stroke(r-.887,.004,s);
    t+=.68*stroke(r-.979,.002,s)+.63*stroke(r-.964,.002,s);
    t+=stroke(r-.922,.015,s)*graduations(a,r,180.,.0018,s)*.7;
    t+=stroke(r-.919,.028,s)*graduations(a,r,36.,.0045,s);
    t+=stroke(r-.909,.047,s)*graduations(a,r,12.,.006,s);
    t+=stroke(r-1.006,.005,s)*graduations(a,r,48.,.005,s);
    t+=stroke(r-.975,.088,s)*graduations(a,r,4.,.002,s);
    return t;
}

// An orthographic chart centered on the campaign's point of departure.
// Only the coastline is read here. The diagram is safe in observer games.
float chart(vec2 p,float s) {
    float r=length(p);
    float a=angle(p);
    float t=dial(p,s);
    if(r<.833) {
        vec2 v=p/.833;
        float z=sqrt(max(0.,1.-dot(v,v)));
        float l=origin.y+.18*sight.y;
        float lat=asin(clamp(z*sin(l)-v.y*cos(l),-.99999,.99999));
        float lon=origin.x+atan(v.x+.00001,z*cos(l)+v.y*sin(l))-.23*sight.x;
        vec2 q=vec2(fract(lon/TAU+.5),(82.5-degrees(lat))/139.);
        float hatching=hairlines(p.y-.2*z+.035*p.x,53.,.164);
        float land=0.;
        if(q.y>=0.&&q.y<=1.) {
            land=step(.0019,texture(coast,q).r);
            vec2 h=vec2(s*.27,s*.41);
            float shift=step(.0019,texture(coast,q+h).r)+step(.0019,texture(coast,q-h).r);
            t+=.75*abs(2.*land-shift);
        }
        float f=1.-z;
        float meridian=graduations(lon,.63,24.,.003,s);
        float parallel=graduations(lat,.63,24.,.003,s);
        t+=land*(.17+.43*hatching+.18*f);
        t+=(.39+.18*land)*max(meridian,parallel);
        t+=.54*f*hairlines(p.x+p.y*.38,39.,.21);
    }
    t+=.78*stroke(r-.833,.0035,s);
    return t;
}

float paper_spiral(vec2 p,float s) {
    float r=length(p);
    float a=angle(p);
    float t=dial(p,s);
    if(r<.856) {
        float ridge=.60+.038*sin(a*7.+.8)+.039*sin(a*3.-.6);
        float hair=sin(a*21.+.55*sin(a*5.))+.31*sin(a*58.+1.23)+.17*sin(a*139.);
        float delta=r-ridge-.041*hair-.038*sight.x;
        float hatch=hairlines(delta+.038*sin(a*2.)+.017*a/TAU,53.,.156);
        t+=stroke(delta,.126,.078)*(.068+.34*hatch);
        t+=stroke(delta,.004,s)*.84;
        t+=stroke(delta-.037,.002,s)*.51;
        t+=stroke(r-.836,.002,s)*.42;
        t+=stroke(r-.309,.002,s)*.36;
        t+=graduations(a,r,72.,.002,s)*stroke(r-.792,.019,s)*.53;
    }
    return t;
}

// Strip recorder with three deflections and a slightly uneven baseline.
float stylus(float x) {
    float l=mod(x+.58,1.16)-.58;
    float v=.012*sin(x*43.)+.006*sin(x*101.);
    v+=.068*exp(-pow(abs(l+.258)*20.,2.));
    v+=.111*exp(-pow(abs(l-.304)*9.,2.));
    v-=.094*exp(-pow(abs(l+.073)*36.,2.));
    v+=.39*exp(-pow(abs(l)*31.,2.));
    v-=.18*exp(-pow(abs(l-.077)*34.,2.));
    return v;
}
float pulse(vec2 p,float s) {
    float t=paper_spiral(p,s);
    float z=p.x-sight.x*.041;
    float y=stylus(z)*(.98-.18*sight.y);
    float slope=abs(stylus(z+s)-stylus(z-s))/(2.*s);
    float gap=(p.y+y)/sqrt(1.+slope*slope);
    float edge=1.-smoothstep(1.23,1.78,abs(z));
    t+=edge*stroke(gap,.0046,s);
    t+=edge*stroke(gap-.019,.0015,s)*.35;
    return t;
}

// A mechanical orrery. The planetary rings turn with the selector.
float bands(vec2 p,float theta,float width,float tilt,float s) {
    vec2 q=spin(theta)*p;
    float r=length(vec2(q.x,q.y/tilt));
    float a=angle(vec2(q.x,q.y/tilt));
    float v=length(vec2(cos(a),sin(a)/tilt));
    float d=(r-width)/max(v,1.);
    float mark=graduations(a,r,80.,.0018,s);
    float rim=stroke(d,.018,s)*.22;
    rim+=stroke(d+.014,.0032,s)+.54*stroke(d-.014,.0025,s);
    rim+=mark*stroke(d,.0105,s)*.93;
    return rim;
}
float wheel(vec2 p,float s) {
    float r=length(p);
    float a=angle(p);
    float t=dial(p,s);
    float n=.47+.065*sight.x;
    t+=.93*bands(p,n,.83,.42,s);
    t+=.69*bands(p,n-1.47,.84,.38+.054*sight.y,s);
    t+=.81*bands(p,n-.996,.82,.82,s);
    vec2 bob=spin(n-.84)*p;
    t+=stroke(bob.x,.003,s)*stroke(r-.154,.875,s);
    t+=stroke(bob.x,.012,s)*stroke(r-1.02,.047,s);
    vec2 g=spin(-1.67+n)*p;
    t+=stroke(g.y,.002,s)*stroke(r-.12,.83,s);
    t+=.72*stroke(r-.212,.003,s);
    t+=.89*stroke(r-.18,.004,s);
    if(r<.176) {
        float z=sqrt(max(0.,.176*.176-r*r));
        t=.21+.65*hairlines(g.x+z*1.25,52.,.22)+.2*r/.17;
    }
    vec2 v=vec2(g.x-.609,g.y);
    float m=length(v);
    t+=stroke(m-.074,.0024,s);
    t+=stroke(m-.106,.002,s)*.36;
    if(m<.069)t=.19+.64*hairlines(v.y+1.61*v.x,33.,.19);
    t+=graduations(a,r,108.,.002,s)*stroke(r-.293,.052,s)*.32;
    return t;
}

// An optical shutter with a living iris. The engraved fibres stay still
// when animations are reduced. No time-based flashes or full-screen pulses.
float iris(vec2 p,float s) {
    p*=.953;
    p.x+=.031;
    float x=abs(p.x);
    float top=.526*(p.x*p.x-.941)+.037*sin(p.x*4.-.5);
    float low=.373*(1.061-x*x)+.039*sin(p.x*4.+1.);
    float t=0.;
    vec2 q=p-sight*.091+vec2(.024,.09);
    float r=length(q);
    float u=angle(q);
    if(x<1.114) {
        t+=stroke(p.y-top+.010,.013,s)*.81;
        t+=stroke(p.y-top+.043,.005,s)*.61;
        t+=stroke(p.y-low,.006,s)*.73;
        t+=stroke(p.y-low-.041,.003,s)*.46;
        float lid=(top-p.y);
        float upper=stroke(lid-.124,.060,.107)*(.21+.59*hairlines(lid+.031*sin(p.x*4.),48.,.183));
        t+=upper*(1.-smoothstep(.75,1.10,x));
        float cheek=stroke(p.y-low-.115,.039,.083)*(.11+.52*hairlines(p.y-low+.073*p.x,47.,.159));
        t+=cheek*(1.-smoothstep(.58,.99,x));
        float dark=1.-smoothstep(.0,.199,p.y-top);
        if(p.y>top&&p.y<low) {
            float shadow=smoothstep(.473,1.,x)*.57+.51*dark;
            t+=shadow*(.42+.58*hairlines((p.y-low)*.52+p.x,58.,.25));
            if(r<.493) {
                vec2 grain=vec2(u*59.+2.19*sin(67.*u)+.74*sin(2.*u+24.*r),r*8.);
                float f=noise2(grain);
                float d=noise2(grain*vec2(1.6,.66));
                float ring=r-.294-.025*sin(31.*u)-.026*f;
                float fibers=.066+.66*f*f+.42*d*d;
                fibers+=stroke(r-.48,.012,s)*.68;
                fibers+=stroke(ring,.003,.012)*.84;
                fibers+=stroke(r-.219,.023,.045)*.58;
                fibers+=.26*hairlines(r-.015*f,61.,.17);
                if(r<.199)fibers=edition==1?.96:.017;
                t+=fibers;
                if(length(q-vec2(-.111,-.149))<.058||length(q-vec2(-.021,-.217))<.022)t=edition==1?.0:1.;
            }
        }
    }
    float rim=length(p);
    t+=stroke(rim-.731,.0018,s)*smoothstep(.328,.685,abs(p.y))*.65;
    t+=stroke(rim-.764,.011,s)*graduations(angle(p),rim,96.,.003,s)*smoothstep(.397,.603,abs(p.y))*.61;
    t+=stroke(rim-.809,.0026,s)*smoothstep(.483,.81,abs(p.y))*.48;
    return t*(1.-smoothstep(.843,1.101,x));
}
float impression(vec2 p,float s) {
    if(engraving==1)return chart(p,s);
    if(engraving==2)return pulse(p,s);
    if(engraving==3)return wheel(p,s);
    if(engraving==4)return iris(p,s);
    return 0.;
}

