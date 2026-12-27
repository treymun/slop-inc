shader_type spatial;
render_mode unshaded, cull_disabled;

// A dark-field material. The fine structure stays attached as the slide turns.
uniform vec4 dye : source_color;
uniform vec4 edge : source_color;
uniform float activity = 0.0;
varying vec3 p;

float hash(vec3 v){
    v = fract(v * vec3(.1031,.11369,.13787));
    v += dot(v, v.yzx + 19.19);
    return fract((v.x + v.y) * v.z);
}
float noise(vec3 v){
    vec3 a = floor(v), f = fract(v);
    f = f*f*(3.0-2.0*f);
    vec3 k = vec3(1,0,0);
    return mix(mix(mix(hash(a),hash(a+k),f.x),mix(hash(a+k.yxz),hash(a+k.xxy),f.x),f.y),
               mix(mix(hash(a+k.yyx),hash(a+k.xyx),f.x),mix(hash(a+k.yxx),hash(a+1.0),f.x),f.y),f.z);
}
void vertex(){
    p = VERTEX;
}
void fragment(){
    vec3 n=normalize(NORMAL), v=normalize(VIEW);
    vec3 l=normalize(vec3(-.57,.72,.47));
    float rim = pow(1.0-clamp(abs(dot(n,v)),0.0,1.0),2.2);
    float front = max(0.,.25+.75*dot(n,l));
    float back = max(0.,dot(n,normalize(vec3(.6,-.32,-.43))));
    float spec = pow(max(0.,dot(n,normalize(v+l))),29.);
    float cell = noise(p*15.0 + 2.2*noise(p*5.5));
    float detail = noise(p*89.);
    float freckle = smoothstep(.64,.83,detail * .65 + cell*.35);
    float depth = smoothstep(-1.0,.88,VERTEX.z+4.0);
    vec3 base = mix(dye.rgb,edge.rgb,COLOR.r * .72);
    vec3 rgb = base * (.18+front*.75+cell*.35+detail*.09);
    rgb += edge.rgb * ((.47+cell*.39)*rim + .17*back + freckle*(.34+activity*.76));
    rgb += mix(edge.rgb,vec3(1.),.57) * spec * (.25+detail*.58);
    ALBEDO = rgb * (.39+.86*depth);
}
