shader_type canvas_item;

// Subtle dark-field machined charcoal & micro-grid backdrop for full-screen menus & modals.
// Eliminates flat solid-color SaaS backgrounds with understated commercial depth.

uniform vec4 col_center : source_color = vec4(0.088, 0.100, 0.122, 1.0);
uniform vec4 col_edge : source_color = vec4(0.042, 0.048, 0.060, 1.0);
uniform vec4 accent_glow : source_color = vec4(0.42, 0.06, 0.09, 0.10);
uniform float grid_alpha = 0.045;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	vec2 uv = UV;
	vec2 centered = (uv - vec2(0.5, 0.42)) * vec2(1.35, 1.0);
	float dist = length(centered);

	// Soft radial studio vignette
	vec3 col = mix(col_center.rgb, col_edge.rgb, smoothstep(0.05, 1.15, dist));

	// Subtle top-left warm bio-crimson ambient falloff
	float top_glow = 1.0 - smoothstep(0.0, 0.85, length((uv - vec2(0.18, 0.10)) * vec2(1.4, 1.0)));
	col += accent_glow.rgb * accent_glow.a * top_glow;

	// Ultra-fine precision architectural grid (48px-feel lines, barely perceptible)
	vec2 g = fract(uv * vec2(32.0, 18.0));
	float gx = 1.0 - smoothstep(0.0, 0.022, min(g.x, 1.0 - g.x));
	float gy = 1.0 - smoothstep(0.0, 0.028, min(g.y, 1.0 - g.y));
	float grid = max(gx, gy) * (1.0 - smoothstep(0.2, 1.1, dist));
	col += vec3(0.45, 0.52, 0.62) * grid * grid_alpha;

	// Subtle organic matte film-grain to kill digital banding
	float grain = (hash12(FRAGCOORD.xy) - 0.5) * 0.016;
	col += vec3(grain);

	COLOR = vec4(col, 1.0);
}
