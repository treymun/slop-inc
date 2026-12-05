shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// Frosted backdrop for full-screen menus over the map: the live map behind, softly blurred, darkened into the
// era's backdrop colours, with the same corner glow and vignette as ui_backdrop. The map stays visible as a soft
// glow, so you never lose your place.
//
// The blur is a 16-tap golden-angle disc on a mid mip level (smooth, no blocky mip blobs), the map's HDR
// highlights are tone-mapped down first and the colour is partly drained, so a bright outbreak reads as a warm
// haze behind frosted glass rather than a red smear.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec4 col_center : source_color = vec4(0.072, 0.070, 0.072, 1.0);
uniform vec4 col_edge : source_color = vec4(0.026, 0.026, 0.029, 1.0);
uniform vec4 accent_glow : source_color = vec4(0.42, 0.06, 0.09, 0.10);
uniform float opacity : hint_range(0.0, 1.0) = 0.84;   // how much of the backdrop colour covers the map
uniform float lod = 3.0;
uniform float radius = 46.0;          // blur disc radius in screen pixels
uniform float drain = 0.45;           // how much colour the frosted map loses
uniform float linear_out = 1.0;

vec3 to_linear(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 lo = c / 12.92;
	vec3 hi = pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4));
	return mix(hi, lo, step(c, vec3(0.04045)));
}

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	vec2 uv = UV;
	// golden-angle disc: even coverage, no directional streaks; a per-pixel twist hides the tap pattern
	float twist = hash12(FRAGCOORD.xy) * 6.2831;
	vec3 m = vec3(0.0);
	float wsum = 0.0;
	for (int i = 0; i < 16; i++) {
		float fi = float(i) + 0.5;
		float r = sqrt(fi / 16.0);
		float a = fi * 2.39996 + twist;
		vec2 o = vec2(cos(a), sin(a)) * r * radius * SCREEN_PIXEL_SIZE;
		float w = 1.0 - 0.55 * r;
		vec3 s = textureLod(screen_tex, SCREEN_UV + o, lod).rgb;
		m += s / (1.0 + s) * w;   // tone-map HDR bloom before averaging, so hot spots do not dominate
		wsum += w;
	}
	m /= wsum;
	float luma = dot(m, vec3(0.2126, 0.7152, 0.0722));
	m = mix(m, vec3(luma), drain);
	float dist = length((uv - vec2(0.46, 0.40)) * vec2(1.25, 1.0));
	vec3 base = mix(col_center.rgb, col_edge.rgb, smoothstep(0.0, 1.05, dist));
	float glow = 1.0 - smoothstep(0.0, 0.95, length((uv - vec2(0.10, 0.06)) * vec2(1.3, 1.0)));
	base += accent_glow.rgb * accent_glow.a * 1.6 * glow * glow;
	// screen colour is already linear; the backdrop colours are authored in sRGB
	vec3 b_lin = linear_out > 0.5 ? to_linear(base) : base;
	vec3 col = mix(m * 0.85, b_lin, opacity);
	float vig = 1.0 - 0.35 * smoothstep(0.55, 1.15, dist);
	// a whisper of grain, like real frosted glass, which also kills banding in the dark gradient
	col += (hash12(FRAGCOORD.xy * 1.7 + 11.0) - 0.5) * 0.006;
	COLOR = vec4(col * vig, 1.0);
}
