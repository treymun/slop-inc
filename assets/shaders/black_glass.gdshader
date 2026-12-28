shader_type canvas_item;
render_mode unshaded;

uniform vec3 ink : source_color = vec3(.1,.15,.14);
uniform vec3 light : source_color = vec3(.8,.52,.27);
uniform vec2 span;
uniform float r;
uniform float tick;
uniform int edition;

float grain(vec2 p) {
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    q += dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}

float mottle(vec2 cell){
    vec2 j=floor(cell);
    vec2 t=fract(cell);
    t=t*t*(3.-2.*t);
    return mix(mix(grain(j),grain(j+vec2(1,0)),t.x),mix(grain(j+vec2(0,1)),grain(j+vec2(1,1)),t.x),t.y);
}

float motes(vec2 pos,float scale,float t) {
    pos = pos*scale + vec2(t*.065,t*.037);
    vec2 p=floor(pos), z=fract(pos)-.5;
    float a=grain(p);
    float b=grain(p.yx+1.78);
    z+=.28*vec2(cos(22.*a+t*.21),sin(11.*b+t*.11));
    float radius=.023+.137*a*a;
    float len=length(z)/radius;
    return (1.-smoothstep(.15,1.,len))*pow(b,2.)*(.53+.47*abs(sin(t*.2+a*6.3))) * (1.-a*.72);
}

void fragment(){
    vec2 px=UV*span;
    vec2 d=(px-span*.5)/max(r,1.);
    float l=length(d);
    float dust=grain(floor(FRAGCOORD.xy));
    float vapour=.25*mottle(d*16.)+.75*mottle(d*4.+.016*tick);
    vec3 hue=mix(light,vec3(.29,.53,.5),.69);
    vec3 under=ink*(.38+dust*.11+vapour*.16);
    if(edition==1){
        float lean=sin(2.*atan(d.y,d.x)-.3)*.5+.5;
        float brushed=grain(vec2(floor(l*r),0.));
        float metal=.23+lean*lean*.57+.13*brushed;
        under*=.6+grain(floor(vec2(3.*px.x, px.y*.035)))*.18;
        under+=vec3(.53,.32,.16)*metal*(smoothstep(1.04,1.05,l)-smoothstep(1.15,1.16,l));
    }else{
        float pitch=edition==2 ? 24. : 19.;
        float grid=max(step(.972,fract(d.x*r/pitch)),step(.972,fract(d.y*r/pitch)));
        under+=ink*(grid*.20+.08*sin(3.14*px.y));
    }
    vec3 fluid=vec3(.011,.016,.021) + hue*(1.-smoothstep(.16,1.25,l))*(.041+.052*vapour);
    float depth=.64*motes(d,12.,tick)+.29*motes(d+8.1,6.2,tick*.41)+.32*motes(d,4.,tick*.65);
    fluid+=light*(depth*.5+pow(vapour,4.)*.064);
    fluid+=hue*.15*pow(max(0.,l),4.)*(.85+.27*dust);
    fluid+=hue*exp(-34.*abs(l-.965))*.19;
    fluid+=vec3(.02*dust);
    COLOR=vec4(mix(fluid,under,smoothstep(.996,1.,l)),1.);
}
