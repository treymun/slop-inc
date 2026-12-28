shader_type spatial;
render_mode unshaded;

uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform vec3 point;
uniform float marked;
uniform float power;
varying vec3 location;


void vertex(){
	location = normalize(VERTEX);
}


void fragment(){
	vec3 p = normalize(location);
	float u = atan(p.x,p.z)/6.28318530718+.5;
	float v = (82.5-degrees(asin(clamp(p.y,-1.,1.))))/139.;
	vec2 at = vec2(u,clamp(v,.01,.99));
	vec4 tom = texture(surface,at);
	float paper = tom.a * smoothstep(.0,.061,v) * (1.-smoothstep(.93,1.,v));
	vec2 ruler = abs(fract(vec2(u*24., v*9.267))-.5);
	float edge = smoothstep(.45,.49,max(ruler.x,ruler.y));
	vec3 ocean = vec3(.009,.052,.19);
	vec3 continent = vec3(.18,.57,1.)*(.55+tom.r);
	vec3 ink = mix(ocean,continent,paper);
	float front = max(.0,dot(NORMAL,VIEW));
	ink *= (.36+.63*front);
	ink += vec3(.01,.29,.49)*pow(1.-front,2.);
	ink += .076*edge*vec3(.18,.69,1.);
	float dist = length(p - point);
	float pin = 1.-smoothstep(.035,.05,dist);
	pin += 1.-smoothstep(.012,.023,abs(dist-.094));
	ALBEDO = mix(ink,vec3(1.94,.031,.031),pin*marked)*power;
}
