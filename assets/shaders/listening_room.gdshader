shader_type canvas_item;
render_mode unshaded;

uniform sampler2D receive : filter_linear, repeat_disable;
uniform vec2 sheet_size = vec2(1600.0,900.0);
uniform float age = 1.;
uniform float running : hint_range(0.,1.) = 1.;
uniform float quiet = 0.;
uniform float room_light = 1.;
uniform vec2 lean = vec2(0.);
uniform float hdr = 1.;

float hash(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    p3 += dot(p3,p3.yzx + 33.33);
    return fract((p3.x+p3.y)*p3.z);
}
vec2 plate(vec2 p) {
    // Calibrated to a photographed 19.5 x 9 frame. Extend the blackout in
    // the wings on scope monitors, keeping the CRT and the menu in view.
    float r = sheet_size.x / max(1.,sheet_size.y);
    float scale = clamp(r / (19.5/9.), .716, 1.085);
    vec2 q = (p-.5)*vec2(scale,scale*(19.5/9.)/r)+.5;
    if (r<1.55) q.x+=.013*(1.55-r);
    q+=lean*.0013*running;
    return q;
}
vec2 face(vec2 p){
    vec3 q=vec3(p,1.);
    float d=dot(q,vec3(-.18854766,-.09713008,1.));
    vec2 a=vec2(dot(q,vec3(4.235401,.01542609,-2.26155165)),dot(q,vec3(.190054,2.55091,-.84115823)))/d;
    vec2 b=a*2.-1.;
    return a+vec2(-.0105,.0135)*dot(b,b)+b*.0057*dot(b,b);
}
float glass(vec2 uv) {
    vec2 d=abs(uv-.5)*vec2(1.334,1.)-vec2(.557,.389);
    float f=min(max(d.x,d.y),0.)+length(max(d,0.))-.092;
    return 1.-smoothstep(-.014,.006,f);
}
float glow(vec2 p, vec2 c, vec2 falloff) {
    vec2 t=(p-c)*falloff;
    return exp(-dot(t,t));
}
float dust(vec2 uv,float t,float z){
    vec2 p=uv*vec2(26.,14.)*z+vec2(-.07,-.1)*t;
    vec2 i=floor(p);
    vec2 d=fract(p)-.5;
    float f=hash(i);
    d+=vec2(sin(f*31.+t*.7),cos(f*89.+t*.3))*.37;
    return (1.-smoothstep(.0,.034/z,length(d)))*smoothstep(.67,.98,f);
}
void fragment() {
    vec2 pos=plate(UV);
    float t=TIME*running;
    float r=sheet_size.x/max(sheet_size.y,1.);
    vec3 base=texture(TEXTURE,clamp(pos,vec2(0.),vec2(1.))).rgb;
    vec3 art=mix(pow(max(vec3(0.),base),vec3(2.2)),base,hdr);
    float edge=1.-smoothstep(.468,.502,abs(pos.x-.5));
    art*=edge;
    float seed=hash(floor(UV*sheet_size)+floor(16.*t));
    float light=1.+(1.-quiet)*running*(.017*sin(t*4.017)+.009*cos(t*13.));
    vec2 p=face(pos);
    float mask=glass(p);
    if(mask>.001) {
        float line=hash(vec2(floor(p.y*248.),floor(15.*t)))-.5;
        vec2 q=p;
        q.x+=.00139*line*running;
        q=clamp((q-.5)*1.063+.5,vec2(.001),vec2(.999));
        vec3 source=texture(receive,q).rgb;
        float shift=texture(receive,q+vec2(.003,.0)).r;
        source.r=mix(source.r,shift,.38);
        float l=dot(source,vec3(.26,.63,.11));
        float spread=clamp(length(p-.5),.0,.714);
        // The tube warms in from the centre with no white flash.
        float wake=smoothstep(-.41,.16,age*1.07-abs(p.y-.5));
        vec3 tint=mix(source,l*vec3(.51,1.11,.927),.47);
        float scan=.962+.038*cos(6.283185*p.y*144.);
        float bar=1.-.116*(1.-quiet)*running*smoothstep(.35,.49,cos(p.y*6.283-t*.85));
        vec3 phosphor=(tint*tint*.998+vec3(.0053,.019,.0161)+vec3(.018,.036,.039)*seed)*scan*bar;
        art+=mask*phosphor*(1.3-spread*.74)*wake;
    }
    float neon=glow(pos,vec2(.759,.138),vec2(12.,14.));
    float lamp=glow(pos,vec2(.431,.441),vec2(12.,13.));
    float cone=glow(pos,vec2(.439,.631),vec2(7.,3.8));
    float shade=glow(pos,vec2(.620,.464),vec2(7.,4.2));
    art+=vec3(.127,.009,.0041)*neon*light;
    art+=vec3(.249,.095,.025)*lamp*light;
    art+=vec3(.016,.008,.002)*cone*light;
    art+=vec3(.007,.018,.024)*shade;
    if(running>.5) {
        float motes=dust(pos,t,1.)+.5*dust(pos+.19,t*.63,1.73);
        art+=vec3(.82,.68,.43)*motes*cone*.36;
    }
    float across=mix(.391,.292,smoothstep(1.75,2.4,r));
    float black=1.-smoothstep(across-.21,across+.139,UV.x);
    float v=smoothstep(.24,.75,length((UV-.514)*vec2(.89,1.14)));
    art=mix(art,vec3(.0028,.0053,.004),.933*black);
    art*=1.0-v*.639;
    art=art*room_light+vec3(.0016,.0021,.0018);
    art+=max(vec3(.045),sqrt(max(art,vec3(0.))))*(seed-.5)*.027;
    COLOR=vec4(mix(pow(max(art,vec3(.0)),vec3(.454545)),art,hdr),1.);
}

