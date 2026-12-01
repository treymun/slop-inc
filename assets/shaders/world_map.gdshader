shader_type canvas_item;

uniform sampler2D base_tex : source_color, filter_linear_mipmap;
uniform sampler2D region_id_tex : filter_nearest;
uniform sampler2D border_mask_tex : filter_linear_mipmap;
uniform sampler2D state_tex : filter_nearest; // 256 x 8 RGBAF (6 interior urban hubs per country!)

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

float fbm3(vec2 p) {
	float v = 0.0;
	float a = 0.54;
	for (int i = 0; i < 3; i++) {
		v += a * vnoise(p);
		p = p * 2.09 + vec2(13.1, 7.7);
		a *= 0.48;
	}
	return v;
}

// Fast Worley/Voronoi cellular ridge detector (creates unmistakable living biological cellular web!)
float cellular_edges(vec2 p) {
	vec2 n = floor(p);
	vec2 f = fract(p);
	float d1 = 8.0;
	float d2 = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 o = hash22(n + g);
			vec2 r = g + (0.18 + 0.64 * o) - f;
			float d = dot(r, r);
			if (d < d1) {
				d2 = d1;
				d1 = d;
			} else if (d < d2) {
				d2 = d;
			}
		}
	}
	float edge = sqrt(d2) - sqrt(d1);
	return 1.0 - smoothstep(0.02, 0.16, edge);
}

float smin(float a, float b, float k) {
	float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
	return mix(b, a, h) - k * h * (1.0 - h);
}

float raw_uv_dist(vec2 uv, vec2 seed) {
	vec2 d = uv - seed;
	if (d.x > 0.5) d.x -= 1.0;
	if (d.x < -0.5) d.x += 1.0;
	return length(vec2(d.x * 1.92, d.y));
}

float wrapped_dist(vec2 uv, vec2 seed, float c_rad) {
	return raw_uv_dist(uv, seed) / max(0.010, c_rad * 1.38);
}

// Crisp sparkling pinpoint biological case dots (Plague Inc signature red micro-speckles!)
float dot_layer(vec2 uv, vec2 grid_scale, float density, float seed_off, float t) {
	if (density <= 0.008) return 0.0;
	vec2 grid = uv * grid_scale;
	vec2 cell = floor(grid);
	vec2 f = fract(grid);
	vec2 rnd = hash22(cell + vec2(seed_off, seed_off * 1.63));
	if (rnd.x > density * 0.88) return 0.0;
	vec2 center = 0.18 + rnd * 0.64;
	float d = length(f - center);
	float pulse = 0.80 + 0.20 * sin(t * 5.2 + rnd.y * 30.0);
	float dot_r = mix(0.13, 0.26, rnd.y) * pulse;
	return smoothstep(dot_r, dot_r * 0.15, d);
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
		// Deep maritime ocean with subtle living currents
		if (reduced_motion < 0.5) {
			float drift = vnoise(uv * vec2(34.0, 17.0) + vec2(t * 0.016, 0.0)) * 0.016;
			col += vec3(0.05, 0.14, 0.24) * drift;
		}
		COLOR = vec4(col, 1.0);
	} else {
		float idx = float(rid - 1);
		float su = (idx + 0.5) / 256.0;

		// Sample all 8 rows of per-country multi-cluster state texture
		vec4 s0 = texture(state_tex, vec2(su, 0.0625)); // active_r, dead_r, rec_r, peak_r
		vec4 s1 = texture(state_tex, vec2(su, 0.1875)); // response, sel_hov, flash, r0
		vec4 s2 = texture(state_tex, vec2(su, 0.3125)); // seed0.u, seed0.v, main_rad, dead_front
		vec4 s3 = texture(state_tex, vec2(su, 0.4375)); // dot_dens, cure_front, log_active, is_origin
		vec4 s4 = texture(state_tex, vec2(su, 0.5625)); // seed1.u, seed1.v, r1, seed2.u
		vec4 s5 = texture(state_tex, vec2(su, 0.6875)); // seed2.v, r2, seed3.u, seed3.v
		vec4 s6 = texture(state_tex, vec2(su, 0.8125)); // r3, seed4.u, seed4.v, r4
		vec4 s7 = texture(state_tex, vec2(su, 0.9375)); // seed5.u, seed5.v, r5, alive_share

		float active = clamp(s0.r, 0.0, 1.0);
		float dead = clamp(s0.g, 0.0, 1.0);
		float recovered = clamp(s0.b, 0.0, 1.0);
		float peak_reach = clamp(s0.a, 0.0, 1.0);

		float response = clamp(s1.r, 0.0, 1.0);
		float sel_hov = clamp(s1.g, 0.0, 1.0);
		float flash = clamp(s1.b, 0.0, 1.0);
		float r0 = clamp(s1.a, 0.0, 2.2);

		vec2 p0 = s2.rg;
		float c_rad = max(0.012, s2.b);
		float dead_front = clamp(s2.a, 0.0, 2.2);

		float dot_dens = clamp(s3.r, 0.0, 1.0);
		float cure_front = clamp(s3.g, 0.0, 2.2);
		float log_act = clamp(s3.b, 0.0, 1.0);

		// Sculpted mountain topography stays sharp & dimensional under biological webs!
		float relief = mix(0.68, 1.24, clamp(mask.b, 0.0, 1.0));

		if (map_mode == 0) {
			bool has_spread = (r0 > 0.002 || dead_front > 0.002 || cure_front > 0.002);
			if (has_spread) {
				// 1. Multi-Cluster Smooth-Min Metaball Field across up to 6 real interior urban hubs!
				float raw0 = raw_uv_dist(uv, p0);
				float d0 = wrapped_dist(uv, p0, c_rad);
				float phi = d0 - r0;
				float min_raw_d = d0;

				if (s4.b > 0.004) {
					float d1 = wrapped_dist(uv, s4.rg, c_rad);
					phi = smin(phi, d1 - s4.b, 0.16);
					min_raw_d = min(min_raw_d, d1);
				}
				if (s5.g > 0.004) {
					float d2 = wrapped_dist(uv, vec2(s4.a, s5.r), c_rad);
					phi = smin(phi, d2 - s5.g, 0.16);
					min_raw_d = min(min_raw_d, d2);
				}
				if (s6.r > 0.004) {
					float d3 = wrapped_dist(uv, s5.ba, c_rad);
					phi = smin(phi, d3 - s6.r, 0.16);
					min_raw_d = min(min_raw_d, d3);
				}
				if (s6.a > 0.004) {
					float d4 = wrapped_dist(uv, s6.gb, c_rad);
					phi = smin(phi, d4 - s6.a, 0.16);
					min_raw_d = min(min_raw_d, d4);
				}
				if (s7.b > 0.004) {
					float d5 = wrapped_dist(uv, s7.rg, c_rad);
					phi = smin(phi, d5 - s7.b, 0.16);
					min_raw_d = min(min_raw_d, d5);
				}

				// 2. 2-Stage Domain-Warped Ridged Capillary + Voronoi Biological Web!
				vec2 np = uv * vec2(175.0, 87.5);
				vec2 warp = vec2(
					fbm3(np * 0.44 + vec2(idx * 0.31, 1.7)),
					fbm3(np * 0.44 + vec2(5.3, -idx * 0.27))
				) - 0.5;
				float n_mid = fbm3(np + warp * 2.5);
				float n_fine = fbm3(np * 2.6 - warp * 1.6 + vec2(t * 0.032, -t * 0.024));

				// Sharp branching arterial capillary filaments + Voronoi cellular membranes!
				float rv1 = 1.0 - abs(fbm3(np * 1.35 + warp * 2.3) * 2.0 - 1.0);
				float rv2 = 1.0 - abs(fbm3(np * 3.10 - warp * 1.4) * 2.0 - 1.0);
				float veins = pow(clamp(rv1, 0.0, 1.0), 3.6) * 0.90 + pow(clamp(rv2, 0.0, 1.0), 4.2) * 0.52;
				float cells = cellular_edges(uv * vec2(210.0, 105.0) + warp * 1.8);
				float bio_net = clamp(veins * 0.85 + cells * 0.52, 0.0, 1.0);

				// Overseas territory fallback saturation when mainland is >70% affected
				float sat_floor = smoothstep(0.68, 0.96, active + dead);

				// Feathery branching capillary tendrils shoot ahead of the main body!
				float warp_amp = min(0.38, r0 * 0.72);
				float bio_phi = phi + (n_mid - 0.5) * warp_amp - bio_net * (warp_amp * 0.72);

				// === LIVING DARK-FIELD ARTERIAL COLONIZATION (HIGH CONTRAST, NEVER FLAT!) ===
				if (r0 > 0.002) {
					// Tiny ultra-sharp Patient Zero pinpoint seed (absolute UV scale when <1,000 cases!)
					float pz_seed = 1.0 - smoothstep(0.0022, 0.0068, raw0);
					float colony = max(1.0 - smoothstep(-0.04, 0.045, bio_phi), sat_floor);
					// Suppress oversized colony blob when country is still tiny Patient Zero (<0.0005% infected)
					float early_gate = smoothstep(0.06, 0.24, log_act);
					colony = max(colony * early_gate, pz_seed);

					float rim = smoothstep(-0.15, 0.0, bio_phi) * colony * early_gate;
					float ahead_zone = (1.0 - smoothstep(-0.02, 0.24, bio_phi)) * early_gate;
					float tendril_tips = smoothstep(0.32, 0.78, bio_net) * ahead_zone * clamp(r0 * 1.5, 0.0, 1.0);

					// HIGH-CONTRAST PURE ARTERIAL BLOOD-CRIMSON PALETTE (Strictly ruby/scarlet, zero lava-orange!)
					vec3 c_garnet = vec3(0.24, 0.010, 0.032);
					vec3 c_crimson = mix(vec3(0.58, 0.022, 0.052), vec3(0.76, 0.10, 0.06), high_contrast);
					vec3 c_artery = mix(vec3(0.95, 0.055, 0.088), vec3(1.00, 0.34, 0.12), high_contrast);
					vec3 c_hot_tip = mix(vec3(1.00, 0.14, 0.13), vec3(1.00, 0.48, 0.16), high_contrast);

					float pulse = 0.94 + 0.06 * sin(t * 2.8 + idx * 0.75 - min_raw_d * 5.0);
					vec3 tissue = mix(c_garnet, c_crimson, 0.25 + n_fine * 0.75);
					// Crisp glowing capillary arteries & cellular filaments contrast sharply against deep dark ruby!
					tissue = mix(tissue, c_artery, clamp(bio_net * 0.82, 0.0, 0.88));
					tissue = mix(tissue, c_hot_tip, clamp(rim * 0.65 + pz_seed * (1.0 - early_gate) * 0.85, 0.0, 0.84));
					tissue = clamp(tissue * relief * pulse, vec3(0.0), vec3(1.0, 0.26, 0.22));

					// Semi-translucent dark-field blend so silver mountain relief stays sculpted underneath!
					float body_alpha = clamp(colony * (0.48 + 0.34 * clamp(log_act * 0.75 + active * 0.45, 0.0, 1.0) + bio_net * 0.14), 0.0, 0.86);
					col = mix(col, tissue, body_alpha);

					// Delicate luminous crimson capillary filaments creeping ahead over healthy silver terrain!
					if (tendril_tips > 0.02) {
						vec3 t_col = clamp(mix(c_artery, c_hot_tip, veins) * relief * pulse, vec3(0.0), vec3(1.0, 0.24, 0.20));
						col = mix(col, t_col, clamp(tendril_tips * 0.80, 0.0, 0.86));
					}

					// Multi-scale sparkling pinpoint red case dots (signature Plague Inc living micro-dots!)
					if (dot_dens > 0.008 && log_act > 0.01) {
						float pz_halo = 1.0 - smoothstep(0.003, 0.018 + r0 * 0.03, raw0);
						float vanguard = (1.0 - smoothstep(-0.06, 0.42, phi)) * early_gate;
						float dot_field = clamp(max(colony * 0.90 + vanguard * 0.68, pz_halo * 0.78), 0.0, 1.0);
						float d_macro = dot_layer(uv, vec2(340.0, 170.0), dot_dens * dot_field * 0.82, idx * 0.17, t);
						float d_micro = dot_layer(uv, vec2(680.0, 340.0), dot_dens * dot_field * 0.94, idx * 0.41 + 9.2, t * 1.15);
						float sparks = clamp(d_macro * 0.92 + d_micro * 0.76, 0.0, 1.0);
						if (sparks > 0.01) {
							vec3 spark_col = mix(vec3(1.0, 0.09, 0.11), vec3(1.0, 0.36, 0.24), sparks * 0.42 + high_contrast * 0.40);
							col = mix(col, spark_col, clamp(sparks * 0.92, 0.0, 0.95));
						}
					}
				}

				// === BIOLUMINESCENT SURGICAL CYAN CURE WAVEFRONT (ONLY when Cure 100% is actively curing!) ===
				if (cure_front > 0.004 && recovered > 0.005) {
					float c_dist = (s4.b > 0.004) ? wrapped_dist(uv, s4.rg, c_rad) : d0;
					float c_phi = c_dist - cure_front + (n_mid - 0.5) * 0.24 - veins * 0.10;
					float cure_floor = smoothstep(0.65, 0.94, recovered);
					float c_mask = max(1.0 - smoothstep(-0.05, 0.055, c_phi), cure_floor);
					float c_rim = smoothstep(-0.16, 0.02, c_phi) * c_mask;
					vec3 cure_col = mix(vec3(0.10, 0.48, 0.80), vec3(0.24, 0.78, 0.98), n_fine * 0.82 + cells * 0.14) * relief;
					vec3 cure_edge = vec3(0.58, 0.98, 1.0);
					cure_col = mix(cure_col, cure_edge, clamp(c_rim * 0.78, 0.0, 0.90));
					float cure_alpha = clamp(c_mask * smoothstep(0.005, 0.35, recovered) * 0.88, 0.0, 0.90);
					col = mix(col, cure_col, cure_alpha);
				}

				// === STARK CHARRED OBSIDIAN NECROTIC DEAD FRONT (Expands cleanly from p0 so red & blue stay vivid beside it!) ===
				if (dead_front > 0.004 && dead > 0.002) {
					float d_phi = d0 - dead_front + (n_mid - 0.5) * 0.28 - bio_net * 0.16;
					float dead_floor = smoothstep(0.84, 0.97, dead);
					float d_mask = max(1.0 - smoothstep(-0.045, 0.055, d_phi), dead_floor);
					float d_rim = smoothstep(-0.15, 0.02, d_phi) * d_mask;

					vec3 obsidian = mix(vec3(0.045, 0.052, 0.068), vec3(0.095, 0.052, 0.065), n_fine * 0.55) * relief;
					// Glowing smoldering arterial-crimson fractures along active dying edge!
					vec3 ember_veins = vec3(1.0, 0.16, 0.10) * clamp(bio_net * 1.30 + 0.25, 0.0, 1.35) * d_rim * clamp(active * 6.0, 0.0, 1.0);
					float dead_alpha = clamp(d_mask * (0.64 + dead * 0.34), 0.0, 0.96);
					col = mix(col, obsidian, dead_alpha);
					col += ember_veins * 0.52;
				}
			}
		} else if (map_mode == 1) {
			// HISTORICAL REACH MODE
			float reach = clamp(max(peak_reach, active + dead + recovered), 0.0, 1.0);
			float lr = reach > 0.0001 ? clamp(log(1.0 + reach * 80.0) / log(81.0), 0.0, 1.0) : 0.0;
			if (lr > 0.01) {
				vec3 r_col = mix(vec3(0.96, 0.52, 0.14), vec3(0.84, 0.06, 0.22), lr) * relief;
				col = mix(col, r_col, clamp(0.28 + lr * 0.62, 0.0, 0.88));
			}
		} else {
			// CURE & GLOBAL RESPONSE MODE
			if (response > 0.01) {
				vec3 resp_col = mix(vec3(0.16, 0.52, 0.82), vec3(0.12, 0.86, 1.0), response) * relief;
				col = mix(col, resp_col, clamp(0.28 + response * 0.62, 0.0, 0.86));
			}
		}

		// Arrival flash crimson-gold burst on first arrival
		if (flash > 0.01) {
			col = mix(col, vec3(1.0, 0.36, 0.16), clamp(flash * 0.62, 0.0, 0.68));
		}

		// Re-crisp coastlines & internal borders through overlays so real country outlines ALWAYS stay razor sharp!
		float border_line = clamp(mask.g * 0.80 + mask.r * 0.98, 0.0, 1.0);
		float edge_w = clamp(1.0 / sqrt(max(zoom_level, 1.0)), 0.55, 1.0);
		col = mix(col, vec3(0.05, 0.09, 0.14), border_line * 0.50);

		// Hover & Selection crisp white-gold highlight frame
		if (sel_hov > 0.75) {
			col += vec3(0.08, 0.10, 0.12);
			col = mix(col, vec3(1.0, 0.98, 0.92), clamp(border_line * 1.48 * edge_w, 0.0, 0.96));
		} else if (sel_hov > 0.25) {
			col += vec3(0.05, 0.06, 0.08);
			col = mix(col, vec3(0.95, 0.88, 0.72), clamp(border_line * 1.18 * edge_w, 0.0, 0.85));
		}

		COLOR = vec4(col, 1.0);
	}
}
