shader_type canvas_item;

uniform sampler2D base_tex : source_color, filter_linear_mipmap;
uniform sampler2D region_id_tex : filter_nearest;
uniform sampler2D border_mask_tex : filter_linear_mipmap;
uniform sampler2D state_tex : filter_nearest; // 256 x 4 RGBAF

uniform float time_sec = 0.0;
uniform int map_mode = 0; // 0 = Active Infection, 1 = Historical Reach, 2 = Cure & Response
uniform float high_contrast = 0.0;
uniform float reduced_motion = 0.0;
uniform float zoom_level = 1.0;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

vec2 hash22(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.xx + p3.yz) * p3.zy);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.52;
	for (int i = 0; i < 4; i++) {
		v += a * vnoise(p);
		p = p * 2.07 + vec2(13.1, 7.7);
		a *= 0.5;
	}
	return v;
}

// Sparkling pinpoint biological case dots inside infected territories (Plague Inc aesthetic!)
float case_dots(vec2 uv, float density, float seed_off, float t) {
	if (density <= 0.01) return 0.0;
	vec2 grid = uv * vec2(460.0, 230.0);
	vec2 cell = floor(grid);
	vec2 f = fract(grid);
	vec2 rnd = hash22(cell + vec2(seed_off, seed_off * 1.7));
	// Threshold controls how many micro-cells ignite with glowing red dots
	if (rnd.x > density * 0.88) return 0.0;
	vec2 center = 0.22 + rnd * 0.56;
	float d = length(f - center);
	float pulse = 0.85 + 0.15 * sin(t * 4.5 + rnd.y * 24.0);
	float dot_r = mix(0.16, 0.28, rnd.y) * pulse;
	return smoothstep(dot_r, dot_r * 0.25, d);
}

void fragment() {
	vec2 uv = UV;
	vec3 base_col = texture(base_tex, uv).rgb;
	vec4 mask = texture(border_mask_tex, uv); // r=coast, g=border, b=relief, a=land
	float rid_f = texture(region_id_tex, uv).r * 255.0;
	int rid = int(floor(rid_f + 0.5));

	float t = time_sec * (1.0 - reduced_motion);
	vec3 col = base_col;

	if (rid <= 0) {
		// Subtle living oceanic shimmer
		if (reduced_motion < 0.5) {
			float drift = vnoise(uv * vec2(32.0, 16.0) + vec2(t * 0.018, 0.0)) * 0.018;
			col += vec3(0.05, 0.14, 0.22) * drift;
		}
		COLOR = vec4(col, 1.0);
	} else {
		float idx = float(rid - 1);
		float su = (idx + 0.5) / 256.0;
		vec4 s0 = texture(state_tex, vec2(su, 0.125)); // r=active, g=dead, b=recovered, a=peak_reach
		vec4 s1 = texture(state_tex, vec2(su, 0.375)); // r=response, g=select_hover, b=arrival_flash, a=spread_radius_norm
		vec4 s2 = texture(state_tex, vec2(su, 0.625)); // r=epi_u, g=epi_v, b=uv_radius, a=dead_front_norm
		vec4 s3 = texture(state_tex, vec2(su, 0.875)); // r=dot_density, g=cured_front, b=port_flags, a=is_origin

		float active = clamp(s0.r, 0.0, 1.0);
		float dead = clamp(s0.g, 0.0, 1.0);
		float recovered = clamp(s0.b, 0.0, 1.0);
		float peak_reach = clamp(s0.a, 0.0, 1.0);

		float response = clamp(s1.r, 0.0, 1.0);
		float sel_hov = clamp(s1.g, 0.0, 1.0);
		float flash = clamp(s1.b, 0.0, 1.0);
		float spread_norm = clamp(s1.a, 0.0, 1.35);

		vec2 epi = s2.rg;
		float c_rad = max(0.006, s2.b);
		float dead_front = clamp(s2.a, 0.0, 1.35);
		float dot_dens = clamp(s3.r, 0.0, 1.0);

		float relief = clamp(mask.b * 1.12, 0.62, 1.18);

		// Compute aspect-corrected normalized distance from country's outbreak epicenter
		vec2 diff = uv - epi;
		// Handle horizontal antimeridian wrap cleanly
		if (diff.x > 0.5) diff.x -= 1.0;
		if (diff.x < -0.5) diff.x += 1.0;
		float dist_norm = length(vec2(diff.x * 1.85, diff.y)) / (c_rad * 1.65);

		// Multi-octave organic biological tendril warp scaled by spread radius so Patient Zero stays tight!
		vec2 w_uv = uv * vec2(115.0, 57.5);
		float warp_n = fbm(w_uv + vec2(idx * 0.37, -idx * 0.21));
		float fine_n = fbm(w_uv * 2.4 - vec2(t * 0.06, -t * 0.04));
		float warp_amp = min(0.50, spread_norm * 0.85);
		float organic_dist = dist_norm + (warp_n - 0.5) * warp_amp + (fine_n - 0.5) * (warp_amp * 0.32);

		if (map_mode == 0) {
			// === ACTIVE INFECTION MODE (Plague Inc-inspired Organic Creeping Crimson + Ash Dead + Blue Cure) ===
			if (spread_norm > 0.005) {
				// Soft creeping capillary front mask (0 outside colony, 1 inside colony)
				float front = 1.0 - smoothstep(spread_norm - 0.16, spread_norm + 0.06, organic_dist);
				// Burning hot bright-red rim right along the active spreading perimeter!
				float rim = smoothstep(spread_norm - 0.22, spread_norm - 0.04, organic_dist) * front;

				// Deep arterial crimson core + bright scarlet leading edge + organic veined texture
				vec3 c_vein = mix(vec3(0.62, 0.04, 0.08), vec3(0.88, 0.09, 0.12), fine_n);
				vec3 c_hot = mix(vec3(1.0, 0.18, 0.14), vec3(1.0, 0.36, 0.14), high_contrast);
				vec3 inf_col = mix(c_vein, c_hot, rim * 0.72 + (1.0 - active) * 0.22);
				float pulse = 0.94 + 0.06 * sin(t * 2.8 + idx * 0.7);
				inf_col *= relief * pulse;

				// Blend infection vividly over cool silver-slate healthy terrain
				float inf_alpha = clamp(front * (0.48 + 0.46 * clamp(active * 1.6 + 0.32, 0.0, 1.0)), 0.0, 0.92);
				col = mix(col, inf_col, inf_alpha);

				// Sparkling pinpoint glowing red case dots inside the infected footprint + sparse pioneers ahead!
				float dot_zone = clamp(front + 0.28 * (1.0 - smoothstep(spread_norm, spread_norm + 0.38, organic_dist)), 0.0, 1.0);
				float dots = case_dots(uv, dot_dens * dot_zone, idx * 0.13, t);
				if (dots > 0.01 && active > 0.0000001) {
					vec3 dot_col = mix(vec3(1.0, 0.14, 0.12), vec3(1.0, 0.55, 0.20), high_contrast);
					col = mix(col, dot_col, clamp(dots * 0.92, 0.0, 0.95));
				}
			}

			// DEAD / COLLAPSED FRONT: stark chilling blackened charcoal-ash creeping over fallen regions!
			if (dead > 0.005) {
				float d_mask = 1.0 - smoothstep(dead_front - 0.18, dead_front + 0.08, organic_dist + (fine_n - 0.5) * 0.22);
				vec3 ash_col = mix(vec3(0.10, 0.11, 0.13), vec3(0.18, 0.09, 0.11), fine_n) * relief;
				col = mix(col, ash_col, clamp(d_mask * (0.55 + dead * 0.42), 0.0, 0.92));
			}

			// CURED / RECOVERED WAVE: surgical medical cyan-blue cooling active infection back down!
			if (recovered > 0.008) {
				vec3 cure_col = mix(vec3(0.14, 0.62, 0.92), vec3(0.30, 0.85, 1.0), fine_n) * relief;
				col = mix(col, cure_col, clamp(recovered * 0.78, 0.0, 0.82));
			}
		} else if (map_mode == 1) {
			// HISTORICAL REACH MODE
			float reach = clamp(max(peak_reach, active + dead + recovered), 0.0, 1.0);
			float lr = reach > 0.0002 ? clamp(log(1.0 + reach * 50.0) / log(51.0), 0.0, 1.0) : 0.0;
			if (lr > 0.01) {
				vec3 r_col = mix(vec3(0.95, 0.52, 0.15), vec3(0.76, 0.06, 0.24), lr) * relief;
				col = mix(col, r_col, clamp(0.30 + lr * 0.60, 0.0, 0.88));
			}
		} else {
			// CURE & GLOBAL RESPONSE MODE
			if (response > 0.01) {
				vec3 resp_col = mix(vec3(0.18, 0.54, 0.82), vec3(0.10, 0.84, 1.0), response) * relief;
				col = mix(col, resp_col, clamp(0.28 + response * 0.62, 0.0, 0.86));
			}
		}

		// Arrival flash crimson-gold burst on first arrival
		if (flash > 0.01) {
			col = mix(col, vec3(1.0, 0.36, 0.18), clamp(flash * 0.65, 0.0, 0.68));
		}

		// Re-crisp coastlines & internal borders through overlays so real country outlines ALWAYS stay razor sharp!
		float border_line = clamp(mask.g * 0.75 + mask.r * 0.95, 0.0, 1.0);
		float edge_w = clamp(1.0 / sqrt(max(zoom_level, 1.0)), 0.55, 1.0);
		col = mix(col, vec3(0.08, 0.13, 0.19), border_line * 0.42);

		// Hover & Selection crisp white-cyan highlight frame
		if (sel_hov > 0.75) {
			col += vec3(0.08, 0.10, 0.12);
			col = mix(col, vec3(1.0, 0.98, 0.92), clamp(border_line * 1.45 * edge_w, 0.0, 0.96));
		} else if (sel_hov > 0.25) {
			col += vec3(0.05, 0.06, 0.08);
			col = mix(col, vec3(0.95, 0.88, 0.72), clamp(border_line * 1.15 * edge_w, 0.0, 0.85));
		}

		COLOR = vec4(col, 1.0);
	}
}
