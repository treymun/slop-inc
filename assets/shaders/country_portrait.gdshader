shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// Live country portrait. The rendered night view drifts slowly like a camera on a long lens, and
// every town's lights live on their own: they twinkle while healthy, turn red one by one as the
// infection spreads, flicker out as people die, burn under drifting smoke in anarchy, and relight
// once the Cure arrives. A soft bottom fade keeps the title readable.

uniform sampler2D lights_tex : filter_linear; // where the lights are (tools/portrait_light_masks.py)
uniform float has_mask = 0.0;
uniform float infected = 0.0; // 0..1, already log-scaled for visibility
uniform float dead = 0.0;     // share of the population dead
uniform float cured = 0.0;    // share recovered after the Cure is released
uniform float anarchy = 0.0;
uniform float motion = 1.0;   // 0 with Reduced Motion
uniform float old_world = 0.0; // 1.0 in 1919: warm sepia archival plate grade

uniform float linear_out = 1.0;

// The project renders 2D in HDR (for bloom). Godot then treats custom shader output as linear,
// so colours authored in sRGB are converted here; HDR values above 1 keep growing (and bloom).
vec3 to_linear(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 lo = c / 12.92;
	vec3 hi = pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4));
	return mix(hi, lo, step(c, vec3(0.04045)));
}

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x), mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	float t = TIME * motion;
	// Slow drift and breathing zoom
	float z = 1.07 + 0.025 * sin(t * 0.045);
	vec2 drift = vec2(sin(t * 0.031), cos(t * 0.023)) * 0.014;
	vec2 uv = (UV - 0.5) / z + 0.5 + drift;
	vec3 c = texture(TEXTURE, uv).rgb;
	float lum = dot(c, vec3(0.299, 0.587, 0.114));
	float light = has_mask > 0.5 ? texture(lights_tex, uv).r
		: smoothstep(0.30, 0.75, max(c.r, c.g)) * smoothstep(0.0, 0.10, c.r - c.b);

	// Each town is a cell with its own threshold, so changes happen light by light
	vec2 cell = floor(uv * vec2(150.0, 72.0));
	float h = hash21(cell);
	float h2 = hash21(cell + 31.7);
	float twinkle = 0.88 + 0.12 * sin(t * (1.2 + h2 * 2.6) + h * 40.0);

	// Healthy lights twinkle
	c += c * light * (twinkle - 1.0) * 0.8;

	// Infection: towns below the infected share burn red, the next few flicker as they turn
	float inf_on = smoothstep(h - 0.025, h + 0.005, infected);
	float turning = (1.0 - smoothstep(0.0, 0.035, abs(infected - h))) * step(0.5, fract(t * (3.0 + h2 * 5.0) + h));
	float red_amt = clamp(inf_on + turning * 0.7, 0.0, 1.0);
	vec3 red = vec3(1.0, 0.17, 0.10) * (0.40 + lum * 1.30) * (0.88 + 0.12 * sin(t * 2.2 + h * 6.0));
	c = mix(c, red, light * red_amt);
	c = mix(c, c * vec3(1.10, 0.86, 0.84), infected * 0.32);

	// The dead: towns go dark one at a time, with a last flicker; the ground drains of colour
	float dd = clamp(dead * 1.15, 0.0, 1.0);
	float out_l = smoothstep(h - 0.02, h + 0.005, dd);
	float dying = (1.0 - smoothstep(0.0, 0.03, abs(dd - h))) * step(0.45, fract(t * (4.0 + h2 * 6.0)));
	c = mix(c, vec3(lum) * 0.55, dd * 0.55);
	c *= 1.0 - light * clamp(out_l - dying * 0.6, 0.0, 1.0) * 0.9;

	// Anarchy: fires flare in burning towns and smoke drifts across
	if (anarchy > 0.5) {
		float fire_cell = step(0.72, h2);
		float flick = vnoise(vec2(h * 50.0, t * 7.0)) * 0.7 + vnoise(vec2(h * 91.0, t * 13.0)) * 0.3;
		c += vec3(1.0, 0.46, 0.12) * light * fire_cell * smoothstep(0.35, 0.9, flick) * 1.1;
		vec2 sq = uv * vec2(6.0, 3.0) + vec2(t * 0.035, -t * 0.020);
		float smoke = smoothstep(0.42, 0.85, vnoise(sq) * 0.6 + vnoise(sq * 2.3 + 4.1) * 0.4);
		c = mix(c, vec3(0.16, 0.14, 0.13), smoke * 0.45);
	} else if (dd > 0.25) {
		// Thin haze over a dying country
		vec2 sq = uv * vec2(5.0, 2.5) + vec2(t * 0.02, -t * 0.012);
		c = mix(c, vec3(0.12, 0.11, 0.11), smoothstep(0.5, 0.9, vnoise(sq)) * 0.25 * dd);
	}

	// Cure: survivors' towns relight, steady and cool
	float cure_on = smoothstep(h - 0.03, h + 0.005, cured);
	c = mix(c, c * vec3(0.80, 1.02, 1.12) + vec3(0.03, 0.08, 0.10) * light, cure_on * light * 0.7);

	// Era-authentic recon plate grade: sepia vignette & archival grain in 1919, subtle optical scan texture in modern/2019
	float vig = smoothstep(0.32, 0.92, length((UV - 0.5) * vec2(1.15, 1.35)));
	if (old_world > 0.01) {
		float l_old = dot(c, vec3(0.299, 0.587, 0.114));
		vec3 sep = l_old * vec3(1.12, 0.94, 0.72);
		float grain = (hash21(floor(UV * vec2(320.0, 180.0)) + floor(t * 4.0) * 1.7) - 0.5) * 0.045;
		c = mix(c, sep + vec3(grain), old_world * 0.62);
		c *= 1.0 - vig * 0.34 * old_world;
	} else {
		float scan = sin(UV.y * 240.0) * 0.014;
		c *= (1.0 - vig * 0.22) + scan;
	}

	// Legibility fade at the bottom
	float fade = smoothstep(0.38, 1.0, UV.y);
	c *= 1.0 - fade * 0.78;
	COLOR = vec4(linear_out > 0.5 ? to_linear(c) : c, 1.0);
}
