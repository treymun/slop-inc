shader_type canvas_item;
render_mode unshaded;

// A centre chosen from the printed dispatch. No current simulation
// texture goes into the locator of an earlier edition.
uniform sampler2D relief : filter_linear_mipmap, repeat_enable;
uniform vec2 pin;
uniform vec2 paper_size;
uniform int stock;
uniform float hdr;

float dotplate(vec2 xy) {
    vec2 p = fract(vec2(xy.x+xy.y,xy.x-xy.y)/4.3)-.5;
    return smoothstep(.18,.42,length(p));
}

void fragment(){
    vec2 at = UV * paper_size;
    vec2 p = at - paper_size*vec2(.434,.451);
    // Local cylindrical projection. Clip the vertical extent at the edge of
    // the survey and wrap over the date line without duplicating Antarctica.
    float lat = radians(82.5-pin.y*139.);
    vec2 scale = vec2(360.*max(.43,cos(lat)),139.)*7.2;
    vec2 uv = pin+p/scale;
    vec2 off = vec2(.83,1.07)/scale;
    float chart = step(.001,uv.y)*step(uv.y,.999);
    uv.y = clamp(uv.y,.001,.999);
    vec4 sample1 = texture(relief,uv);
    float land = smoothstep(.28,.62,sample1.a)*chart;
    float shore = abs(texture(relief,uv+vec2(off.x,0.)).a-texture(relief,uv-vec2(off.x,0.)).a);
    shore += abs(texture(relief,uv+vec2(0.,off.y)).a-texture(relief,uv-vec2(0.,off.y)).a);
    shore = clamp(shore,0.,1.)*chart;
    float light = clamp((sample1.r-.48)*1.55+.48,0.,1.);
    // Ten-degree crosses and finely ruled chart paper.
    vec2 cell = scale/vec2(36.,13.9);
    vec2 sector = uv*vec2(36.,13.9)-vec2(.0,.25);
    vec2 sep = abs(fract(sector+.5)-.5)*cell;
    float grid = 1.-smoothstep(.27,1.21,min(sep.x,sep.y));
    float tick = 1.-smoothstep(2.,4.4,max(sep.x,sep.y));
    vec3 shade;
    if(stock==0){
        float wash = dotplate(at)*.058+.034*sin(at.y*1.71);
        vec3 water = vec3(.755,.687,.545)+wash;
        vec3 bank = vec3(.93,.858,.703)+vec3(.19*(light-.5)-.029*dotplate(at));
        shade = mix(water,bank,land)-vec3(.35,.32,.29)*shore;
        shade -= .111*grid+.17*tick;
    }else{
        vec3 sea = stock==1 ? vec3(.039,.151,.306) : vec3(.044,.094,.094);
        vec3 bank = stock==1 ? vec3(.226,.506,.779) : vec3(.213,.414,.394);
        shade = mix(sea,bank*(.57+.67*light),land);
        shade += .31*shore*vec3(.77,.91,1.);
        shade += (.077*grid+.14*tick)*vec3(.79,.931,.99);
        shade *= .95+.05*cos(at.y*2.29);
    }
    shade = mix(shade,vec3(.35),.67*(1.-chart));
    shade = clamp(shade,vec3(0.),vec3(1.));
    COLOR = vec4(mix(shade,pow(shade,vec3(2.2)),hdr),1.);
}
