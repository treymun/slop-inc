shader_type canvas_item;
render_mode blend_mul;

// Full-screen film grain over the whole game (UI and map alike), so every screen reads as one
// printed / filmed surface instead of flat vector panels. Multiplicative, so it is equally faint in
// dark and bright areas (the project blends in linear HDR). Static with Reduced Motion.

uniform float strength = 0.07;
uniform float motion = 1.0;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	float frame = floor(TIME * 24.0) * motion;
	float n = hash12(floor(FRAGCOORD.xy) + vec2(frame * 17.0, frame * 31.0)) - 0.5;
	n += (hash12(floor(FRAGCOORD.xy * 0.5) + vec2(frame * 7.0, frame * 3.0)) - 0.5) * 0.5;
	COLOR = vec4(vec3(1.0 + n * strength), 1.0);
}
