shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// Quarantine Ledger backdrop: warm ink with a faint ruled-paper texture, film grain,
// a soft signal-red bloom in one corner and a heavy vignette. No engineering grid.

uniform vec4 col_center : source_color = vec4(0.072, 0.070, 0.072, 1.0);
uniform vec4 col_edge : source_color = vec4(0.026, 0.026, 0.029, 1.0);
uniform vec4 accent_glow : source_color = vec4(0.42, 0.06, 0.09, 0.10);
uniform float rule_alpha = 0.022;

uniform float linear_out = 1.0;

// The project renders 2D in HDR (for bloom). Godot then treats custom shader output as linear,
// so colours authored in sRGB are converted here; HDR values above 1 keep growing (and bloom).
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
	float dist = length((uv - vec2(0.46, 0.40)) * vec2(1.25, 1.0));
	vec3 col = mix(col_center.rgb, col_edge.rgb, smoothstep(0.0, 1.05, dist));

	// Signal bloom, upper-left, warm and diffuse
	float glow = 1.0 - smoothstep(0.0, 0.95, length((uv - vec2(0.10, 0.06)) * vec2(1.3, 1.0)));
	col += accent_glow.rgb * accent_glow.a * 1.6 * glow * glow;

	// Ruled lines (ledger paper), fading toward the edges
	float rows = SCREEN_PIXEL_SIZE.y > 0.0 ? 1.0 / SCREEN_PIXEL_SIZE.y / 28.0 : 38.0;
	float r = abs(fract(uv.y * rows) - 0.5);
	float rule = 1.0 - smoothstep(0.0, 0.035, 0.5 - r);
	col += vec3(0.925, 0.900, 0.855) * rule * rule_alpha * (1.0 - smoothstep(0.25, 1.0, dist));

	// Margin rule: one thin red vertical line, like a ledger margin
	float margin = 1.0 - smoothstep(0.0, 0.0012, abs(uv.x - 0.035));
	col += vec3(0.86, 0.20, 0.16) * margin * 0.10 * smoothstep(0.0, 0.005, rule_alpha);

	// Film grain to kill banding
	col += vec3((hash12(FRAGCOORD.xy + fract(TIME) * 61.0) - 0.5) * 0.020);

	COLOR = vec4(linear_out > 0.5 ? to_linear(col) : col, 1.0);
}
