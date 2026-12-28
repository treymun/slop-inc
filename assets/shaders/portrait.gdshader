shader_type spatial;
render_mode cull_disabled, diffuse_burley;

// Vertex colour carries local occlusion and falloff from jaw to neck.
// Work in mesh space before the presenter leans. Eyes, brows, teeth,
// hair and headphones all inherit this rotation from the head.
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic;
uniform mat3 head = mat3(1.0);
uniform vec3 warmth : source_color = vec3(1.0);
uniform vec3 underlay : source_color = vec3(.1,.08,.07);
uniform float hem = 0.0;
uniform float fill = 0.04;
varying vec3 rest;

void vertex() {
	rest = VERTEX;
	float joint = COLOR.a;
	VERTEX = mix(VERTEX, head * VERTEX, joint);
	NORMAL = normalize(mix(NORMAL, head * NORMAL, joint));
}

void fragment(){
	vec3 source = texture(skin, UV).rgb;
	vec3 tone = source * warmth * COLOR.rgb;
	float shine = clamp(dot(NORMAL,VIEW),0.0,1.0);
	float edge = -rest.y - hem + rest.x*rest.x*7.;
	if (hem>0. && rest.z<.16 && abs(rest.x)<.079) {
		vec3 cloth = underlay * (1.0-.25*smoothstep(.003,.004,edge)+.024*sin(rest.x*950.0));
		tone = mix(tone,cloth*COLOR.rgb,smoothstep(-.0005,.001,edge));
	}
	ALBEDO = tone;
	SPECULAR = 0.223;
	ROUGHNESS = 0.546 + shine * .106;
	RIM = .033;
	RIM_TINT = .62;
	EMISSION = tone * vec3(1.,.65,.56) * fill;
}
