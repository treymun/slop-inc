shader_type canvas_item;

uniform sampler2D base_tex : source_color, filter_linear_mipmap;
uniform sampler2D region_id_tex : filter_nearest;
uniform sampler2D border_mask_tex : filter_linear_mipmap;
uniform sampler2D state_tex : filter_nearest;

uniform float time_sec = 0.0;
uniform int map_mode = 0; // 0 = Active Strain, 1 = Historical Reach, 2 = Global Response
uniform float high_contrast = 0.0;
uniform float reduced_motion = 0.0;
uniform float zoom_level = 1.0;

// Fast deterministic value noise for organic cellular pulse inside infected countries
float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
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

float organic_pattern(vec2 uv, float t) {
	float n1 = vnoise(uv * vec2(130.0, 65.0) + vec2(t * 0.14, -t * 0.09));
	float n2 = vnoise(uv * vec2(270.0, 135.0) - vec2(t * 0.11, t * 0.16));
	return n1 * 0.62 + n2 * 0.38;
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
		// Living ocean: subtle deep orbital radar sweep and gentle current shimmer
		if (reduced_motion < 0.5) {
			float sweep = sin((uv.x * 6.28318) - t * 0.18) * 0.5 + 0.5;
			sweep = pow(sweep, 14.0) * 0.032;
			float drift = vnoise(uv * vec2(28.0, 14.0) + vec2(t * 0.025, 0.0)) * 0.022;
			col += vec3(0.08, 0.24, 0.34) * (sweep + drift);
		}
		COLOR = vec4(col, 1.0);
	} else {
		float idx = float(rid - 1);
		float su = (idx + 0.5) / 64.0;
		vec4 s0 = texture(state_tex, vec2(su, 0.25)); // r=active, g=collapsed, b=recovered, a=peak_reach
		vec4 s1 = texture(state_tex, vec2(su, 0.75)); // r=response, g=select_hover, b=arrival_flash, a=intensity

		float active = clamp(s0.r, 0.0, 1.0);
		float collapsed = clamp(s0.g, 0.0, 1.0);
		float recovered = clamp(s0.b, 0.0, 1.0);
		float peak_reach = clamp(s0.a, 0.0, 1.0);

		float response = clamp(s1.r, 0.0, 1.0);
		float sel_hov = clamp(s1.g, 0.0, 1.0);
		float flash = clamp(s1.b, 0.0, 1.0);
		float intensity = clamp(s1.a, 0.0, 1.0);

		float relief = clamp(mask.b * 1.25, 0.45, 1.25);
		float cell = organic_pattern(uv, t);
		float pulse = 0.92 + 0.08 * sin(t * 2.4 + idx * 0.9);

		if (map_mode == 0) {
			// ACTIVE STRAIN MODE
			// Warm amber -> vermilion -> deep crimson based on active intensity
			float vis_active = clamp(intensity * 0.90 + active * 0.35, 0.0, 1.0);
			if (vis_active > 0.005) {
				vec3 c_amber = mix(vec3(1.0, 0.66, 0.16), vec3(1.0, 0.84, 0.22), high_contrast);
				vec3 c_red = mix(vec3(0.98, 0.22, 0.14), vec3(1.0, 0.22, 0.42), high_contrast);
				vec3 c_crimson = vec3(0.76, 0.08, 0.16);

				vec3 heat = mix(c_amber, c_red, smoothstep(0.14, 0.68, vis_active));
				heat = mix(heat, c_crimson, smoothstep(0.68, 1.0, active));
				// Organic vein texture modulated by topographic relief
				float vein = mix(0.88, 1.24, cell) * pulse;
				heat *= clamp(relief * 1.15, 0.65, 1.35) * vein;

				float blend_amt = clamp(vis_active * (0.78 + 0.16 * cell), 0.0, 0.90);
				col = mix(col, heat, blend_amt);
			}

			// Collapsed/stricken overlay: smoldering dark volcanic crimson-ash
			if (collapsed > 0.01) {
				vec3 ash = vec3(0.16, 0.05, 0.08) * relief;
				vec3 ember = vec3(0.45, 0.06, 0.10) * cell;
				col = mix(col, ash + ember * 0.35, clamp(collapsed * 0.82, 0.0, 0.82));
			}

			// Recovery / Countermeasure cooling sheen (Decline & Recovery stage)
			if (recovered > 0.01) {
				vec3 rec_col = mix(vec3(0.18, 0.48, 0.66), vec3(0.26, 0.72, 0.96), high_contrast) * relief;
				float rec_mix = clamp(recovered * 0.66, 0.0, 0.68);
				col = mix(col, rec_col, rec_mix);
			}
		} else if (map_mode == 1) {
			// HISTORICAL REACH MODE
			float reach = clamp(max(peak_reach, active + collapsed + recovered), 0.0, 1.0);
			float log_reach = reach > 0.0005 ? clamp(log(1.0 + reach * 35.0) / log(36.0), 0.0, 1.0) : 0.0;
			if (log_reach > 0.01) {
				vec3 r_low = vec3(0.66, 0.42, 0.14);
				vec3 r_mid = vec3(0.92, 0.28, 0.34);
				vec3 r_hi = vec3(0.74, 0.14, 0.56);
				vec3 r_col = mix(r_low, r_mid, smoothstep(0.0, 0.55, log_reach));
				r_col = mix(r_col, r_hi, smoothstep(0.55, 1.0, log_reach));
				col = mix(col, r_col * relief, clamp(0.25 + log_reach * 0.62, 0.0, 0.85));
			}
		} else {
			// GLOBAL RESPONSE MODE
			if (response > 0.01) {
				vec3 resp_low = vec3(0.10, 0.36, 0.54);
				vec3 resp_hi = vec3(0.24, 0.82, 0.98);
				vec3 resp_col = mix(resp_low, resp_hi, smoothstep(0.0, 1.0, response)) * relief;
				float scan = 0.92 + 0.08 * sin(uv.y * 220.0 - t * 3.0);
				col = mix(col, resp_col * scan, clamp(0.22 + response * 0.65, 0.0, 0.85));
			}
		}

		// Arrival flash shockwave glow inside newly reached country
		if (flash > 0.01) {
			vec3 flash_col = vec3(1.0, 0.78, 0.35);
			col = mix(col, flash_col, clamp(flash * 0.58, 0.0, 0.6));
		}

		// Crisp border and coastline reinforcement
		float edge = clamp(mask.r * 1.05 + mask.g * 0.85, 0.0, 1.0);
		float edge_gain = clamp(1.0 / sqrt(max(zoom_level, 1.0)), 0.55, 1.0);
		if (high_contrast > 0.5) {
			col = mix(col, vec3(0.75, 0.88, 0.96), edge * 0.45);
		}

		// Hover (sel_hov ~ 0.5) and Selection (sel_hov ~ 1.0)
		if (sel_hov > 0.75) {
			col += vec3(0.06, 0.12, 0.16);
			vec3 sel_edge = vec3(0.58, 0.94, 1.0);
			col = mix(col, sel_edge, clamp(edge * 1.35 * edge_gain, 0.0, 0.95));
		} else if (sel_hov > 0.25) {
			col += vec3(0.04, 0.07, 0.09);
			vec3 hov_edge = vec3(0.98, 0.82, 0.45);
			col = mix(col, hov_edge, clamp(edge * 1.15 * edge_gain, 0.0, 0.85));
		}

		COLOR = vec4(col, 1.0);
	}
}
