shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// Old cinema film over whatever is behind this rect (1919 era): sepia, crushed contrast, grain,
// gate flicker, the odd vertical scratch and dust speck, and a soft vignette.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float amount : hint_range(0.0, 1.0) = 1.0;
// A documentary can inset an already projected print. Exclude it from
// this background plate so its black level, colour and grain stay intact.
uniform vec4 projected_print = vec4(0.0);
uniform float time_sec = 0.0;
uniform float motion = 1.0; // 0 with reduced motion: no flicker, frozen grain

float h21(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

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
	vec3 c_lin = max(texture(screen_tex, SCREEN_UV).rgb, vec3(0.0));
	vec3 c = to_srgb(c_lin);
	float frame = floor(time_sec * 18.0) * motion;
	float l_in = dot(c, vec3(0.299, 0.587, 0.114));
	float black_gate = smoothstep(0.004, 0.045, l_in);
	float l = smoothstep(0.015, 0.92, l_in);                      // crushed blacks, rolled-off highlights
	vec3 sep = l * vec3(1.10, 0.95, 0.72) + vec3(0.025, 0.018, 0.008) * black_gate;
	float flick = 1.0 + (h21(vec2(frame, 3.1)) - 0.5) * 0.09 * motion;
	float grain = (h21(UV * vec2(911.0, 613.0) + frame * 0.137) - 0.5) * 0.085;
	// Scratches: a couple of thin bright lines that jump between frames, only on some frames
	float scr = 0.0;
	for (int i = 0; i < 2; i++) {
		float fi = float(i);
		float on = step(0.62, h21(vec2(frame * 0.5, fi + 9.0)));
		float x = h21(vec2(floor(frame * 0.5) + fi * 17.0, fi));
		scr += on * (1.0 - smoothstep(0.0, 0.0011, abs(UV.x - x)));
	}
	// Dust: rare dark specks
	vec2 cell = floor(UV * vec2(64.0, 36.0));
	float dust = step(0.9985, h21(cell + frame)) * (1.0 - smoothstep(0.1, 0.45, length(fract(UV * vec2(64.0, 36.0)) - 0.5)));
	vec2 d = UV - 0.5;
	float vig = clamp(1.0 - dot(d, d) * 1.25, 0.0, 1.0);
	vec3 o = (sep * flick + grain * black_gate) * vig + (vec3(0.92, 0.86, 0.74) * scr * 0.22 - dust * 0.35) * black_gate;
	vec2 inside = step(projected_print.xy, UV) * step(UV, projected_print.zw);
	float blend = amount * (1.0 - inside.x * inside.y);
	COLOR = vec4(mix(c_lin, to_linear(max(o, vec3(0.0))), blend), 1.0);
}
