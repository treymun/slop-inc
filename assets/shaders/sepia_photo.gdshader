shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// 1919: a picture printed like an old photograph (sepia, soft contrast, darker corners).
uniform float amount : hint_range(0.0, 1.0) = 1.0;

vec3 to_srgb(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 a = max(c, vec3(0.0));
	vec3 lo = a * 12.92;
	vec3 hi = 1.055 * pow(a, vec3(1.0 / 2.4)) - 0.055;
	return mix(hi, lo, step(a, vec3(0.0031308)));
}

vec3 to_linear(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 a = max(c, vec3(0.0));
	vec3 lo = a / 12.92;
	vec3 hi = pow((a + 0.055) / 1.055, vec3(2.4));
	return mix(hi, lo, step(a, vec3(0.04045)));
}

void fragment() {
	vec4 c = texture(TEXTURE, UV) * COLOR;
	vec3 cs = to_srgb(c.rgb);
	float l = dot(cs, vec3(0.299, 0.587, 0.114));
	float black_gate = smoothstep(0.004, 0.045, l);
	vec3 sep = vec3(l * 1.12 + 0.04 * black_gate, l * 0.96 + 0.025 * black_gate, l * 0.72 + 0.01 * black_gate);
	vec2 d = UV - 0.5;
	sep *= clamp(1.0 - dot(d, d) * 0.9, 0.0, 1.0);
	COLOR = vec4(mix(c.rgb, to_linear(sep), amount), c.a);
}
