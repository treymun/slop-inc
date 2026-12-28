shader_type canvas_item;
render_mode unshaded;

// The display photographed on the console and the smaller studio monitors
// share this camera. Intersect two different radii so cloud lines separate
// from the coast towards the limb without a second 3D render pass.
uniform sampler2D terrain : filter_linear_mipmap, repeat_enable;
uniform sampler2D regions : filter_nearest, repeat_disable;
uniform sampler2D record : filter_nearest, repeat_disable;
uniform mat3 basis;
uniform float aspect = 1.3333;
uniform float radius = .411;
uniform float elapsed = .0;
uniform float age = .0;
uniform float cloud = 1.;
uniform float hdr = .0;
uniform vec3 sun = vec3(.771,.451,-.442);
uniform vec3 site = vec3(0.,0.,0.);
uniform float indicated = 0.;

float dice(vec2 p) {
    vec3 h = fract(p.xyx * vec3(.1031,.113,.0973));
    h += dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}
float cloudlet(vec2 xy) {
    vec2 cell = floor(xy);
    vec2 p = fract(xy);
    p = p*p*(3.-2.*p);
    return mix(mix(dice(cell),dice(cell+vec2(1,0)),p.x),
               mix(dice(cell+vec2(0,1)),dice(cell+vec2(1,1)),p.x),p.y);
}
float cloud_banks(vec3 p) {
    // Each belt curls at its western end. Use tangent planes to
    // avoid an artificial vertical seam at 180 degrees longitude.
    vec2 q = vec2(p.x+p.z*.73, p.y*1.68-p.z*.31);
    q.x += elapsed*.00163 + .117*sin(18.*p.y+p.x*7.);
    q.y += .052*sin(p.z*19.-p.x*11.+elapsed*.009);
    vec2 swirl = q*6.81;
    float w = cloudlet(swirl);
    swirl = mat2(vec2(1.84,1.76),vec2(-1.76,1.84))*swirl + w;
    w += cloudlet(swirl)*.62;
    w += cloudlet(swirl*2.13)*.45;
    w += cloudlet(swirl*6.61)*.303;
    w += cloudlet(swirl*13.26)*.187;
    return smoothstep(1.433,1.951,w);
}
vec3 plate(vec3 p, float light) {
    float u = atan(p.x,p.z)/6.28318530718+.5;
    float v = (82.5-degrees(asin(clamp(p.y,-1.,1.))))/139.;
    vec2 uv = vec2(u, clamp(v,.002,.998));
    vec2 u2 = uv+vec2(.5,.0);
    u2.x = fract(u2.x);
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    vec2 ex=dFdx(u2),ey=dFdy(u2);
    vec4 land = textureGrad(terrain,uv,dot(dx,dx)<dot(ex,ex)?dx:ex,dot(dy,dy)<dot(ey,ey)?dy:ey);
    float rid = floor(texture(regions,uv).r*255.+.5);
    vec3 state = texture(record,vec2((rid+.5)/256.,.5)).rgb;
    float edges = smoothstep(.0,.016,v)*(1.-smoothstep(.993,1.,v));
    float polar = smoothstep(.93,.989,abs(p.y)+.033*cloudlet(p.xz*28.));
    vec3 low = mix(vec3(.66,.525,.362),vec3(.211,.35,.277),smoothstep(.056,.689,land.g));
    vec3 rock = mix(low,vec3(.851,.915,.967),smoothstep(.571,.855,land.r));
    rock *= clamp(.12+land.r*1.77,.18,1.64);
    rock = mix(rock,vec3(.535,.085,.061),state.r*.7);
    rock = mix(rock,vec3(.161,.146,.143),state.b*.78);
    vec3 sea = vec3(.036,.103,.181);
    vec3 base = mix(sea,rock,land.a*edges);
    base = mix(base,vec3(.659,.76,.808),polar);
    vec3 old = vec3(.939,.767,.554)*dot(base,vec3(.29,.59,.12));
    base = mix(base,old,age*.95);
    float night = 1.-smoothstep(-.174,.055,light);
    vec3 lit = base*mix(vec3(.315,.4,.528),vec3(1.02,1.,1.04),smoothstep(-.22,.5,light));
    float power = land.b*(1.-state.g)*(1.-.79*age)*edges;
    vec3 lamps = mix(vec3(.973,.714,.371),vec3(.971,.988,.867),smoothstep(.1,.5,power));
    lit += lamps*power*night*1.473;
    return lit;
}
void fragment() {
    vec2 uv = (UV-.5)*vec2(aspect,-1.)/radius;
    float h = dot(uv,uv);
    float limb = max(.002,fwidth(h));
    vec3 bg = vec3(.004,.012,.022);
    float star = dice(floor(UV*vec2(785.,617.)));
    bg += vec3(.38,.51,.56)*smoothstep(.998,1.,star)*.47;
    vec3 n = vec3(uv,sqrt(max(0.,1.-h)));
    vec3 world = basis*n;
    float light = dot(n,sun);
    float day = smoothstep(-.24,.31,light);
    float path = 1.-n.z;
    vec3 haze = mix(vec3(.19,.535,.949),vec3(.727,.538,.24),age);
    vec3 color = plate(world,light);
    if (h<1.014 && cloud>.0) {
        vec3 air = basis*vec3(uv,sqrt(max(.0,1.0193-h)))*.99049;
        float fog = cloud_banks(air);
        color = mix(color,vec3(.81,.866,.929),fog*(.19+.567*day));
    }
    vec3 scattered = haze*day + vec3(.86,.414,.179)*exp(-abs(light)*12.3);
    color *= 1.-pow(path,3.)*.31;
    color += scattered*(.14*path+.437*pow(path,3.));
    color += vec3(.67,.926,1.)*pow(path,9.)*(.123+.838*day);
    if (indicated>.001) {
        float d = length(world-site);
        float ring = 1.-smoothstep(.002,.009,abs(d-.044));
        color = mix(color,vec3(1.,.267,.105),indicated*max(ring,1.-smoothstep(.009,.025,d)));
    }
    vec3 halo = mix(haze,scattered,.666)*exp(-max(0.,h-1.)*18.)*(.056+.43*day);
    vec3 ink = mix(color,bg+halo,smoothstep(1.-limb*.52,1.+limb*.52,h));
    ink = clamp(ink,vec3(.0),vec3(1.));
    COLOR = vec4(mix(ink,pow(ink,vec3(2.2)),hdr),1.);
}

