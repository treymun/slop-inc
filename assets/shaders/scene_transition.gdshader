shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// Screen changes in each era's manner (GameState.goto_scene drives `progress`, 0 = clear, 1 = covered):
//   mode 0  modern  the screen blurs out and sinks into ink, and the next one sharpens up out of it
//   mode 1  2019    a rolling-news wipe: a dark panel with a red leading edge slides across, skewed like a
//                   chyron, and carries on off the far side to uncover the next screen
//   mode 2  1919    an iris: the picture closes to a soft circle like an old film and opens again

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform int mode = 0;
uniform bool leaving = true;           // covering the old screen (true) or uncovering the new one (false)
uniform vec4 ink : source_color = vec4(0.020, 0.020, 0.024, 1.0);
uniform vec4 edge_col : source_color = vec4(0.86, 0.10, 0.12, 1.0);
uniform vec2 aspect = vec2(1.7778, 1.0);

vec3 to_linear(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 lo = c / 12.92;
	vec3 hi = pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4));
	return mix(hi, lo, step(c, vec3(0.04045)));
}

void fragment() {
	vec2 uv = UV;
	vec3 ink_l = to_linear(ink.rgb);
	float p = clamp(progress, 0.0, 1.0);
	if (mode == 2) {
		// iris: a soft-edged circle around the centre; the outside is ink, with a hint of the film's vignette
		vec2 d = (uv - 0.5) * aspect;
		float r = length(d);
		float rad = mix(1.08, 0.0, p * p * (3.0 - 2.0 * p));
		float a = smoothstep(rad - 0.018, rad + 0.018, r);
		float vig = smoothstep(rad - 0.20, rad, r) * 0.45 * step(0.001, p);
		COLOR = vec4(ink_l, clamp(max(a, vig), 0.0, 1.0));
	} else if (mode == 1) {
		// skewed wipe; the panel's leading edge carries a red stripe and a thin white line
		float x = uv.x + (1.0 - uv.y) * 0.16 - 0.08;
		float e = mix(-0.12, 1.12, p * p * (3.0 - 2.0 * p));
		float cov = leaving ? step(x, e) : step(1.0 - e, x);
		float lead = leaving ? (e - x) : (x - (1.0 - e));
		vec3 c = ink_l;
		c = mix(c, to_linear(edge_col.rgb), step(lead, 0.03) * step(0.0, lead));
		c = mix(c, vec3(0.85), step(lead, 0.006) * step(0.0, lead));
		COLOR = vec4(c, cov);
	} else {
		// blur and sink: the screen behind softens on coarser mip levels and darkens into ink
		float lod = p * 5.5;
		vec2 px = SCREEN_PIXEL_SIZE * (2.0 + p * 22.0);
		vec3 m = textureLod(screen_tex, SCREEN_UV, lod).rgb * 0.4;
		m += textureLod(screen_tex, SCREEN_UV + vec2(px.x, px.y * 0.5), lod).rgb * 0.15;
		m += textureLod(screen_tex, SCREEN_UV - vec2(px.x, px.y * 0.5), lod).rgb * 0.15;
		m += textureLod(screen_tex, SCREEN_UV + vec2(-px.x * 0.5, px.y), lod).rgb * 0.15;
		m += textureLod(screen_tex, SCREEN_UV - vec2(-px.x * 0.5, px.y), lod).rgb * 0.15;
		float k = smoothstep(0.25, 1.0, p);
		COLOR = vec4(mix(m, ink_l, k), smoothstep(0.0, 0.08, p));
	}
}
