shader_type canvas_item;
render_mode unshaded;
uniform int edition;
uniform vec2 span;
uniform vec3 panel : source_color;
uniform vec3 ruling : source_color;
uniform float amount;

float hash(vec2 p) {
    vec3 t=fract(vec3(p.xyx)*vec3(.177,.1287,.1819));
    t+=dot(t,t.yxz+17.83);
    return fract((t.x+t.z)*t.y);
}
float noise2(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
#include "res://assets/shaders/plate_ink.gdshaderinc"

void fragment() {
    vec2 p=(UV-.5)*span;
    vec2 st=abs(fract(p/21.+.5)-.5)*21.;
    vec2 major=abs(fract(p/105.+.5)-.5)*105.;
    float grain = hash(floor(FRAGCOORD.xy));
    float cotton = noise2(p*vec2(.023,.49));
    float edge=1.-smoothstep(.0,18.,min((.5-abs(UV.x-.5))*span.x,(.5-abs(UV.y-.5))*span.y));
    vec3 color=panel;
    if(edition==1){
        color*=.96+.065*grain+.044*cotton-.091*edge;
        color -= vec3(.019,.025,.031)*noise2(p*.017);
    }else{
        color*=.99+grain*.094-edge*.22;
    }
    float grid=(1.-smoothstep(.0,.85,min(st.x,st.y)))*.048;
    grid+=(1.-smoothstep(.26,.77,min(major.x,major.y)))*.094;
    grid+=.18*(1.-smoothstep(.51,1.67,length(st)));
    if(edition==0)grid*=.54;
    vec2 offset=vec2(engraving==4?.148:.0,.0);
    float scale=max(1.,min(span.y*.451,span.x*(engraving==4?.257:.362)));
    vec2 stp=(p-span*offset)/scale;
    float ink=clamp(impression(stp,1./scale),.0,1.);
    if(edition==1){
        ink*=.74+.38*grain;
    }else if(edition==2){
        ink*=.89+.11*cos(FRAGCOORD.y*1.931);
    }
    color=mix(color,ruling,amount*grid);
    COLOR=vec4(mix(color,wash,print_level*ink),1.);
}
