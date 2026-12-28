shader_type spatial;
render_mode cull_disabled;
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 color : source_color;
uniform float brows;
uniform float opacity;

void fragment(){
	vec4 strands = texture(sheet,UV);
	if(strands.a < opacity) discard;
	float value = dot(strands.rgb,vec3(.312,.563,.125));
	vec3 hair = color*clamp(.59+value*6.,.15,2.61);
	ALBEDO = hair*COLOR.rgb;
	ROUGHNESS = mix(.47,.81,brows);
	SPECULAR = mix(.21,.035,brows);
	RIM = .07*(1.-brows);
	RIM_TINT = .48;
	EMISSION = .062*hair;
}
