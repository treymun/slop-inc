shader_type canvas_item;

uniform sampler2D base_tex : source_color, filter_linear_mipmap;
uniform sampler2D region_id_tex : filter_nearest;
uniform sampler2D border_mask_tex : filter_linear_mipmap;
uniform sampler2D state_tex : filter_nearest;       // 256 x 8 RGBAF per-country summary & urban hubs
uniform sampler2D spread_grid_tex : filter_nearest; // 400 x 200 RGBA8 live spatial cellular grid (R=inf, G=dead, B=cure, A=frontier_flash)
uniform sampler2D spread_id_tex : filter_nearest;   // 400 x 200 R8 country ID per cell for border-clean 4-tap interpolation

uniform float time_sec = 0.0;
uniform int map_mode = 0; // 0 = Active Infection, 1 = Historical Reach, 2 = Cure & Response
uniform float high_contrast = 0.0;
uniform float reduced_motion = 0.0;
uniform float zoom_level = 1.0;

const vec2 GRID_SZ = vec2(400.0, 200.0);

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

// Worley/Voronoi cellular ridge detector for organic branching vascular membranes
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

float raw_uv_dist(vec2 uv, vec2 seed) {
	vec2 d = uv - seed;
	if (d.x > 0.5) d.x -= 1.0;
	if (d.x < -0.5) d.x += 1.0;
	return length(vec2(d.x * 1.92, d.y));
}

// Crisp sparkling pinpoint biological case dots (signature Plague Inc micro-constellations!)
float dot_layer(vec2 uv, vec2 grid_scale, float density, float seed_off, float t) {
	if (density <= 0.008) return 0.0;
	vec2 grid = uv * grid_scale;
	vec2 cell = floor(grid);
	vec2 f = fract(grid);
	vec2 rnd = hash22(cell + vec2(seed_off, seed_off * 1.63));
	if (rnd.x > density * 0.90) return 0.0;
	vec2 center = 0.18 + rnd * 0.64;
	float d = length(f - center);
	float pulse = 0.80 + 0.20 * sin(t * 5.0 + rnd.y * 28.0);
	float dot_r = mix(0.12, 0.25, rnd.y) * pulse;
	return smoothstep(dot_r, dot_r * 0.14, d);
}

// Country-masked 4-tap bilinear sampling of the 400x200 live spatial cellular contagion grid:
// Gives silky smooth spatial waves with ZERO ocean dilution and ZERO bleed across country borders!
vec4 sample_spatial_country(vec2 uv, int rid, out float valid_w) {
	vec2 gpos = uv * GRID_SZ - vec2(0.5);
	vec2 g0 = floor(gpos);
	vec2 gf = fract(gpos);

	vec4 acc = vec4(0.0);
	float wsum = 0.0;

	for (int dy = 0; dy <= 1; dy++) {
		float wy = (dy == 0) ? (1.0 - gf.y) : gf.y;
		float gy = clamp(g0.y + float(dy), 0.0, GRID_SZ.y - 1.0);
		for (int dx = 0; dx <= 1; dx++) {
			float wx = (dx == 0) ? (1.0 - gf.x) : gf.x;
			float gx = mod(g0.x + float(dx) + GRID_SZ.x, GRID_SZ.x);
			vec2 tuv = (vec2(gx, gy) + vec2(0.5)) / GRID_SZ;
			int tid = int(floor(texture(spread_id_tex, tuv).r * 255.0 + 0.5));
			if (tid == rid) {
				float w = wx * wy;
				acc += texture(spread_grid_tex, tuv) * w;
				wsum += w;
			}
		}
	}
	valid_w = wsum;
	if (wsum > 0.001) {
		return acc / wsum;
	}
	return vec4(0.0);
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
		// Deep precision maritime ocean with ultra-subtle cartographic graticule & living currents
		vec2 grat = abs(fract(uv * vec2(12.0, 6.0) + 0.5) - 0.5);
		float gx = 1.0 - smoothstep(0.0, 0.0048 / max(zoom_level * 0.65, 0.8), grat.x);
		float gy = 1.0 - smoothstep(0.0, 0.0048 / max(zoom_level * 0.65, 0.8), grat.y);
		float grid_line = max(gx, gy) * 0.055;
		col += vec3(0.18, 0.34, 0.48) * grid_line;

		// Subtle shallow-water continental shelf contour along coastlines
		float shelf = clamp(mask.r * 0.65, 0.0, 1.0);
		col += vec3(0.05, 0.14, 0.22) * shelf * 0.42;

		if (reduced_motion < 0.5) {
			float drift = vnoise(uv * vec2(32.0, 16.0) + vec2(t * 0.015, 0.0)) * 0.015;
			col += vec3(0.05, 0.14, 0.24) * drift;
		}
		COLOR = vec4(col, 1.0);
	} else {
		float idx = float(rid - 1);
		float su = (idx + 0.5) / 256.0;

		vec4 s0 = texture(state_tex, vec2(su, 0.0625)); // active_r, dead_r, rec_r, peak_r
		vec4 s1 = texture(state_tex, vec2(su, 0.1875)); // response, sel_hov, flash, r0
		vec4 s2 = texture(state_tex, vec2(su, 0.3125)); // seed0.u, seed0.v, main_rad, dead_front
		vec4 s3 = texture(state_tex, vec2(su, 0.4375)); // dot_dens, cure_front, log_active, is_origin

		float active = clamp(s0.r, 0.0, 1.0);
		float dead = clamp(s0.g, 0.0, 1.0);
		float recovered = clamp(s0.b, 0.0, 1.0);
		float peak_reach = clamp(s0.a, 0.0, 1.0);

		float response = clamp(s1.r, 0.0, 1.0);
		float sel_hov = clamp(s1.g, 0.0, 1.0);
		float flash = clamp(s1.b, 0.0, 1.0);
		float r0 = clamp(s1.a, 0.0, 2.2);

		vec2 p0 = s2.rg;
		float dead_front = clamp(s2.a, 0.0, 2.2);
		float dot_dens = clamp(s3.r, 0.0, 1.0);
		float cure_front = clamp(s3.g, 0.0, 2.2);
		float log_act = clamp(s3.b, 0.0, 1.0);

		// Sculpted mountain topography stays dimensional & crisp beneath biological layers
		float relief = mix(0.68, 1.26, clamp(mask.b, 0.0, 1.0));

		if (map_mode == 0) {
			bool has_spread = (r0 > 0.002 || dead_front > 0.002 || cure_front > 0.002);
			if (has_spread) {
				// 1. Sample Live Real-Time Spatial Cellular Contagion Field (border-clean 4-tap!)
				float sp_w = 0.0;
				vec4 sp = sample_spatial_country(uv, rid, sp_w);

				// Micro-island fallback for sub-cell Pacific/Caribbean specks
				if (sp_w < 0.001) {
					sp.r = clamp(pow(active + dead, 0.45), 0.0, 1.0);
					sp.g = clamp(pow(dead, 0.65), 0.0, 1.0);
					sp.b = clamp(pow(recovered, 0.45), 0.0, 1.0);
					sp.a = flash * 0.6;
				}

				float inf_field = clamp(sp.r, 0.0, 1.0);
				float dead_field = clamp(sp.g, 0.0, 1.0);
				float cure_field = clamp(sp.b, 0.0, 1.0);
				float live_spark = clamp(sp.a, 0.0, 1.0);

				// 2. 4K High-Resolution Arterial Capillary & Voronoi Cellular Filigree
				vec2 np = uv * vec2(185.0, 92.5);
				vec2 warp = vec2(
					fbm3(np * 0.42 + vec2(idx * 0.31, 1.7)),
					fbm3(np * 0.42 + vec2(5.3, -idx * 0.27))
				) - 0.5;
				float n_mid = fbm3(np + warp * 2.4);
				float n_fine = fbm3(np * 2.8 - warp * 1.5 + vec2(t * 0.028, -t * 0.022));

				float rv1 = 1.0 - abs(fbm3(np * 1.45 + warp * 2.4) * 2.0 - 1.0);
				float rv2 = 1.0 - abs(fbm3(np * 3.30 - warp * 1.3) * 2.0 - 1.0);
				float veins = pow(clamp(rv1, 0.0, 1.0), 3.8) * 0.95 + pow(clamp(rv2, 0.0, 1.0), 4.4) * 0.56;
				float cells = cellular_edges(uv * vec2(225.0, 112.5) + warp * 1.7);
				float bio_net = clamp(veins * 0.88 + cells * 0.54, 0.0, 1.0);

				float raw0 = raw_uv_dist(uv, p0);

				// === LIVING SPATIAL CONTAGION: VASCULAR WEB + 3-SCALE SPARKLING CASE DOTS + INCANDESCENT FRONTIER ===
				if (r0 > 0.002 && (inf_field > 0.005 || log_act > 0.01)) {
					// Razor-sharp Patient Zero pinpoint seed at exact arrival/origin city (< 1,000 cases)
					float pz_seed = 1.0 - smoothstep(0.0018, 0.0062, raw0);
					float early_gate = smoothstep(0.05, 0.22, log_act);

					// 4K capillary edge perturbation sharpens the live spatial cellular wave into branching organic tendrils!
					float edge_env = smoothstep(0.02, 0.32, inf_field);
					float bio_inf = inf_field + (bio_net - 0.34) * 0.30 * edge_env + (n_mid - 0.5) * 0.18 * edge_env;
					float colony = max(smoothstep(0.16, 0.58, bio_inf) * early_gate, pz_seed);

					// Advancing outer capillary filaments shooting ahead of the colonized zone
					float vanguard = smoothstep(0.015, 0.22, inf_field) * (1.0 - smoothstep(0.26, 0.72, inf_field)) * early_gate;
					float tendril_tips = smoothstep(0.32, 0.76, bio_net) * vanguard;

					// Incandescent advancing wavefront (newly colonized frontier pixels glow bright crimson-scarlet!)
					float front_band = smoothstep(0.10, 0.28, bio_inf) * (1.0 - smoothstep(0.28, 0.54, bio_inf)) * early_gate;
					float front_glow = clamp(live_spark * 1.15 + front_band * 0.78, 0.0, 1.0);

					// High-contrast sculptural arterial crimson palette (deep ruby valleys, bright scarlet veins — never flat!)
					vec3 c_garnet  = vec3(0.19, 0.009, 0.028);
					vec3 c_crimson = mix(vec3(0.52, 0.018, 0.044), vec3(0.74, 0.10, 0.05), high_contrast);
					vec3 c_artery  = mix(vec3(0.95, 0.055, 0.088), vec3(1.00, 0.34, 0.10), high_contrast);
					vec3 c_spark   = mix(vec3(1.00, 0.22, 0.17),  vec3(1.00, 0.54, 0.18), high_contrast);

					float pulse = 0.94 + 0.06 * sin(t * 2.8 + idx * 0.75 - inf_field * 6.0);
					vec3 tissue = mix(c_garnet, c_crimson, 0.22 + n_fine * 0.72);
					tissue = mix(tissue, c_artery, clamp(bio_net * 0.86, 0.0, 0.90));
					tissue = mix(tissue, c_spark, clamp(front_glow * 0.72 + pz_seed * (1.0 - early_gate) * 0.85, 0.0, 0.88));
					tissue = clamp(tissue * relief * pulse, vec3(0.0), vec3(1.0, 0.30, 0.24));

					// Disciplined dark-field translucency keeps mountain relief & capillary texture alive even at 100% infection!
					float density_w = clamp(0.36 + 0.34 * inf_field + 0.16 * bio_net + 0.10 * front_glow, 0.0, 0.82);
					col = mix(col, tissue, colony * density_w);

					// Branching luminous scarlet capillaries racing ahead across healthy silver terrain
					if (tendril_tips > 0.02) {
						vec3 t_col = clamp(mix(c_artery, c_spark, veins * 0.75 + live_spark * 0.4) * relief * pulse, vec3(0.0), vec3(1.0, 0.28, 0.22));
						col = mix(col, t_col, clamp(tendril_tips * 0.86, 0.0, 0.90));
					}

					// 3-Scale Sparkling Pinpoint Case Constellations (iconic Plague Inc crisp red micro-dots!)
					if (dot_dens > 0.008 && log_act > 0.01) {
						float pz_halo = 1.0 - smoothstep(0.002, 0.016 + inf_field * 0.02, raw0);
						float dot_mask = clamp(max(smoothstep(0.02, 0.35, inf_field) * early_gate + vanguard * 0.65, pz_halo * 0.85), 0.0, 1.0);
						float d_macro = dot_layer(uv, vec2(260.0, 130.0), dot_dens * dot_mask * 0.76, idx * 0.17, t);
						float d_mid   = dot_layer(uv, vec2(540.0, 270.0), dot_dens * dot_mask * 0.92, idx * 0.41 + 7.1, t * 1.12);
						float d_fine  = dot_layer(uv, vec2(1040.0, 520.0), dot_dens * dot_mask * clamp(0.45 + zoom_level * 0.24, 0.45, 0.98), idx * 0.73 + 19.4, t * 1.25);
						float sparks = clamp(d_macro * 0.95 + d_mid * 0.82 + d_fine * 0.65, 0.0, 1.0);
						if (sparks > 0.01) {
							vec3 spark_col = mix(vec3(1.0, 0.08, 0.11), vec3(1.0, 0.40, 0.26), sparks * 0.44 + front_glow * 0.32 + high_contrast * 0.35);
							col = mix(col, spark_col, clamp(sparks * 0.95, 0.0, 0.97));
						}
					}
				}

				// === STARK CHARRED OBSIDIAN NECROTIC DEAD FRONT (Organic spatial collapse with smoldering fractures!) ===
				float d_mask_saved = 0.0;
				if (dead_front > 0.004 && dead > 0.002 && dead_field > 0.005) {
					float bio_dead = dead_field + (bio_net - 0.35) * 0.24 + (n_mid - 0.5) * 0.16;
					float d_mask = smoothstep(0.18, 0.58, bio_dead);
					d_mask_saved = d_mask;
					float d_rim = smoothstep(0.10, 0.28, bio_dead) * (1.0 - smoothstep(0.28, 0.56, bio_dead));

					vec3 obsidian = mix(vec3(0.042, 0.048, 0.064), vec3(0.095, 0.046, 0.060), n_fine * 0.52) * relief;
					vec3 ember_veins = vec3(1.0, 0.17, 0.11) * clamp(bio_net * 1.35 + 0.22, 0.0, 1.38) * d_rim * clamp(active * 6.5, 0.0, 1.0);
					float dead_alpha = clamp(d_mask * (0.58 + dead * 0.36), 0.0, 0.94);
					col = mix(col, obsidian, dead_alpha);
					col += ember_veins * 0.62;
				}

				// === BIOLUMINESCENT SURGICAL CYAN CURE WAVEFRONT (Sweeps vividly across surviving infected zones!) ===
				if (cure_front > 0.004 && recovered > 0.005 && cure_field > 0.005) {
					float bio_cure = cure_field + (n_mid - 0.5) * 0.18 + veins * 0.12;
					float c_mask = smoothstep(0.14, 0.52, bio_cure) * (1.0 - d_mask_saved * clamp(dead * 1.15, 0.0, 0.88));
					float c_rim = smoothstep(0.08, 0.26, bio_cure) * (1.0 - smoothstep(0.26, 0.54, bio_cure)) * (1.0 - d_mask_saved * 0.72);
					vec3 cure_col = mix(vec3(0.08, 0.48, 0.84), vec3(0.24, 0.84, 1.0), n_fine * 0.78 + cells * 0.16) * relief;
					vec3 cure_edge = vec3(0.72, 0.99, 1.0);
					cure_col = mix(cure_col, cure_edge, clamp(c_rim * 0.88 + live_spark * 0.32, 0.0, 0.94));
					float cure_alpha = clamp(c_mask * smoothstep(0.004, 0.24, recovered) * 0.90, 0.0, 0.92);
					col = mix(col, cure_col, cure_alpha);

					// Crisp sparkling surgical-blue vaccine micro-dots strictly on the advancing living Cure front
					float c_dots = dot_layer(uv, vec2(480.0, 240.0), clamp(c_rim * 1.3, 0.0, 0.80), idx * 0.53 + 31.0, t * 1.3);
					if (c_dots > 0.02) {
						col = mix(col, vec3(0.76, 0.99, 1.0), c_dots * 0.88);
					}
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

		// Arrival flash crimson-scarlet burst on first arrival
		if (flash > 0.01) {
			col = mix(col, vec3(1.0, 0.28, 0.16), clamp(flash * 0.58, 0.0, 0.64));
		}

		// Re-crisp coastlines & internal country borders through overlays so real geography stays razor sharp!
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
