shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// Slop Inc world renderer — "night earth" contagion.
// Healthy land is a dark tactical surface lit by real settlement lights. Infection
// creeps outward along precomputed geodesic arrival ranks (cities and roads first),
// turning lights red behind a glowing front. Dead zones go dark; the Cure sweeps cyan.

// WebGL gives a canvas shader only 8 texture slots, so the Compatibility renderer (the web build) reads packed
// copies from assets/map/web (tools/make_web_maps.py): region ids in base_tex.a, spread ids in rank_tex.a (first
// 800 rows), and relief / rivers / sea depth / sea-floor shade in one 8k texture. Desktop keeps the 12 full textures.
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
#define WEB_PACKED
#endif

#ifdef WEB_PACKED
// No source_color here: WebGL can't switch off a texture's sRGB decode, so the hint would hand the shader linear
// (far too dark) colours. Desktop OpenGL and Vulkan pass this texture through as sRGB either way.
uniform sampler2D base_tex : filter_linear_mipmap;
#else
uniform sampler2D base_tex : source_color, filter_linear_mipmap;
#endif
#ifndef WEB_PACKED
uniform sampler2D region_id_tex : filter_nearest;
#endif
uniform sampler2D border_mask_tex : filter_linear_mipmap;
uniform sampler2D pop_tex : filter_linear_mipmap;     // R density, G settlement lights, B transport network
#ifdef WEB_PACKED
// world_terrain.png has no mipmaps: WebGL treats a mipmap filter on it as an incomplete texture and reads black
uniform sampler2D terrain_tex : filter_linear; // R hillshade, G elevation (NASA GEBCO 08)
#else
uniform sampler2D terrain_tex : filter_linear_mipmap; // R hillshade, G elevation (NASA GEBCO 08)
#endif
uniform sampler2D state_tex : filter_nearest;         // 256 x 8 RGBAF per-country state
#ifndef WEB_PACKED
uniform sampler2D spread_id_tex : filter_nearest;     // 1600 x 800 R8 country index + 1
#endif
uniform sampler2D rank_tex : filter_nearest;          // 1600 x 13600 RG8 16-bit arrival ranks: 0-7 entry cities, 8 Cure, 9-16 entry along each land border
uniform sampler2D detail_tex : filter_linear_mipmap;  // 16384 x 8192: R night lights (Black Marble 2016), G roads/rail, B urban footprint, A land
#ifndef WEB_PACKED
uniform sampler2D habitat_tex : filter_linear_mipmap;   // RG weights from Natural Earth I land cover (tools/build_habitat.gd)
uniform sampler2D relief_hd_tex : filter_linear_mipmap; // 16384 x 8192 BC4: hillshade from NOAA ETOPO 2022 (~2 km), same scale as terrain_tex.r
uniform sampler2D river_hd_tex : filter_linear_mipmap;  // 8192 x 4096 BC4: Natural Earth 10m rivers, brighter = larger
uniform sampler2D bathy_tex : filter_linear_mipmap;     // 8192 x 4096 BC5: R sea depth (log, 0 coast .. 1 = 8 km), G sea-floor hillshade (flat 0.63)
#endif
#ifdef WEB_PACKED
uniform sampler2D hd_pack_tex : filter_linear_mipmap; // 8192 x 4096: R relief, G rivers, B sea depth, A sea-floor hillshade
#define REGION_TEXEL(p) texelFetch(base_tex, p, 0).a
#define SPREAD_TEXEL(p) texelFetch(rank_tex, p, 0).a
#define RELIEF_HD(uv) texture(hd_pack_tex, uv).r
#define RIVER_HD(uv) tex_bicubic(hd_pack_tex, uv, vec2(8192.0, 4096.0)).g
#define BATHY(uv) texture(hd_pack_tex, uv).ba
#else
#define REGION_TEXEL(p) texelFetch(region_id_tex, p, 0).r
#define SPREAD_TEXEL(p) texelFetch(spread_id_tex, p, 0).r
#define RELIEF_HD(uv) texture(relief_hd_tex, uv).r
#define RIVER_HD(uv) tex_bicubic(river_hd_tex, uv, vec2(8192.0, 4096.0)).r
#define BATHY(uv) texture(bathy_tex, uv).rg
#endif
// nearest region id at a uv (clamped at the edges, as the nearest-filtered texture is)
#define REGION_AT(uv) REGION_TEXEL(clamp(ivec2((uv) * vec2(4096.0, 2048.0)), ivec2(0), ivec2(4095, 2047)))
uniform float emissive_gain = 1.0;
uniform float weather = 1.0;       // clouds follow the season, cyclones, snow cover
uniform vec4 storms[4];            // u, v, radius (uv), strength; strength 0 = inactive // > 1 when bloom is on: lights and fronts go past white and glow

uniform float time_sec = 0.0;
uniform int map_mode = 0; // 0 = Active Infection, 1 = Historical Reach, 2 = Cure & Response
uniform float high_contrast = 0.0;
uniform int cb_mode = 0;          // colour-blind palettes for the data lenses: 1 red-green (blue to yellow), 2 blue-yellow (grey to red)
uniform float replay_lift = 0.0; // end-of-game broadcast and results replay: the dead read as lit rust, the night side and the whole map sit lighter
uniform float old_world = 0.0;    // 1 in the 1919 era: a light sepia grade
// Healthy street lights by era: 1919 dim gaslight amber, 2019 sodium orange, modern day white LED
uniform vec3 light_tint = vec3(1.00, 0.80, 0.52);
uniform float light_gain = 1.0;
uniform float reduced_motion = 0.0;
uniform float reduce_flash = 0.0;
uniform vec3 eye_local = vec3(0.0);  // globe camera in planet space; zero for the flat atlas
uniform float zoom_level = 1.0;
uniform float sodium = 0.; // 2019 amber sodium vapour street lamps
uniform float map_brightness = 1.0; // Options > Graphics > Map Brightness
uniform float screen_vignette = 1.0; // Options > Graphics > Screen Vignette
uniform float map_detail = 1.0; // Options > Graphics > Close-up Detail: smooth country edges, crisp borders and rivers, 2 km relief
uniform float globe_mode = 0.0;
uniform vec4 atlas_window = vec4(0.,0.,1.,1.);
uniform float projection_roll = 1.0;
uniform float sun_lon = 0.0;   // subsolar longitude (radians), driven by the game clock
uniform float sun_dec = 0.0;   // solar declination (radians), follows the date
uniform float daynight = 1.0;  // 0 = always night // 1 while rendering into the globe's offscreen texture (no screen vignette)

const ivec2 GRID = ivec2(1600, 800);
const float GRID_PER_TEXEL = 1600.0 / 4096.0; // spread cells per atlas texel
const int CURE_LAYER = 8;

uniform float linear_out = 1.0; // 0 when rendering into the (non-HDR) globe texture
uniform vec2 map_px = vec2(0.0); // the whole map's size on screen in pixels (0 = unknown: estimated from derivatives)

// The project renders 2D in HDR (for bloom). Godot then treats custom shader output as linear,
// so colours authored in sRGB are converted here; HDR values above 1 keep growing (and bloom).
// Soft shoulder above white so a few very bright pixels can glow but never blow out into a halo
vec3 hdr_shoulder(vec3 c) {
	vec3 over = max(c - vec3(1.0), vec3(0.0));
	return min(c, vec3(1.0)) + 0.55 * (vec3(1.0) - exp(-over / 0.55));
}

vec3 to_linear(vec3 c) {
	c = hdr_shoulder(c);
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

// hash21 repeats every 10 cells for whole-number inputs; use this one for integer cell coordinates
#include "res://assets/shaders/world_front.gdshaderinc"
vec2 hash22(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.xx + p3.yz) * p3.zy);
}

// Screen vignette: frames the map like a monitor in a dark ops room (1919: an old print, darker and browner
// toward the edges of the sheet)
vec3 vignette(vec2 suv) {
	if (globe_mode > 0.5 || screen_vignette < 0.5) return vec3(1.0);
	vec2 d = (suv - 0.5) * vec2(1.25, 1.1);
	float v = smoothstep(0.95, 0.25, length(d));
	vec3 edge = mix(vec3(0.70), vec3(0.60, 0.55, 0.48), old_world);
	return mix(edge, vec3(1.0), v);
}

// Triangular dither of one 8-bit step: the dark ocean, shelf glow and vignette are long, shallow gradients
// that band visibly once the frame is written out at 8 bits per channel
float dither8(vec2 fc) {
	return (hash_cell(fc) + hash_cell(fc + vec2(17.0, 59.0)) - 1.0) / 255.0;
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

float vnoise5(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// 2D gradient (Perlin-style) noise: organic, with none of value noise's grid-aligned blocks
vec2 grad2(vec2 i) {
	float a = hash21(i) * 6.2831853;
	return vec2(cos(a), sin(a));
}

float gnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float n00 = dot(grad2(i), f);
	float n10 = dot(grad2(i + vec2(1.0, 0.0)), f - vec2(1.0, 0.0));
	float n01 = dot(grad2(i + vec2(0.0, 1.0)), f - vec2(0.0, 1.0));
	float n11 = dot(grad2(i + vec2(1.0, 1.0)), f - vec2(1.0, 1.0));
	return 0.5 + 0.7 * mix(mix(n00, n10, u.x), mix(n01, n11, u.x), u.y);
}

// ---------------------------------------------------------------------------------------------------------
// Close-up detail. The atlas is 4096 wide (about 10 km a texel); at full zoom a texel covers ~7 screen pixels.
// ---------------------------------------------------------------------------------------------------------

// Uniform cubic B-spline weights for the four taps around a sample point (fraction t)
vec4 bspline_w(float t) {
	float t2 = t * t;
	float t3 = t2 * t;
	return vec4((1.0 - t) * (1.0 - t) * (1.0 - t), 3.0 * t3 - 6.0 * t2 + 4.0, -3.0 * t3 + 3.0 * t2 + 3.0 * t + 1.0, t3) / 6.0;
}

// Smooth bicubic (B-spline) filtering from four bilinear taps: no diamond-shaped bilinear facets when magnified
vec4 tex_bicubic(sampler2D tex, vec2 uv, vec2 res) {
	vec2 p = uv * res - 0.5;
	vec2 f = fract(p);
	p -= f;
	vec4 xw = bspline_w(f.x);
	vec4 yw = bspline_w(f.y);
	vec4 c = p.xxyy + vec2(-0.5, 1.5).xyxy;
	vec4 sw = vec4(xw.xz + xw.yw, yw.xz + yw.yw);
	vec4 off = (c + vec4(xw.yw, yw.yw) / sw) / res.xxyy;
	vec4 s0 = textureLod(tex, off.xz, 0.0);
	vec4 s1 = textureLod(tex, off.yz, 0.0);
	vec4 s2 = textureLod(tex, off.xw, 0.0);
	vec4 s3 = textureLod(tex, off.yw, 0.0);
	float sx = sw.x / (sw.x + sw.y);
	float sy = sw.z / (sw.z + sw.w);
	return mix(mix(s3, s2, sx), mix(s1, s0, sx), sy);
}

#ifdef WEB_PACKED
// The same, for terrain_tex: Godot wants every texture passed to one sampler argument to share its filter hint
vec4 tex_bicubic_t(sampler2D tex, vec2 uv, vec2 res) {
	vec2 p = uv * res - 0.5;
	vec2 f = fract(p);
	p -= f;
	vec4 xw = bspline_w(f.x);
	vec4 yw = bspline_w(f.y);
	vec4 c = p.xxyy + vec2(-0.5, 1.5).xyxy;
	vec4 sw = vec4(xw.xz + xw.yw, yw.xz + yw.yw);
	vec4 off = (c + vec4(xw.yw, yw.yw) / sw) / res.xxyy;
	vec4 s0 = textureLod(tex, off.xz, 0.0);
	vec4 s1 = textureLod(tex, off.yz, 0.0);
	vec4 s2 = textureLod(tex, off.xw, 0.0);
	vec4 s3 = textureLod(tex, off.yw, 0.0);
	float sx = sw.x / (sw.x + sw.y);
	float sy = sw.z / (sw.z + sw.w);
	return mix(mix(s3, s2, sx), mix(s1, s0, sx), sy);
}
#define TERRAIN_BICUBIC(uv) tex_bicubic_t(terrain_tex, uv, vec2(4096.0, 2048.0))
#else
#define TERRAIN_BICUBIC(uv) tex_bicubic(terrain_tex, uv, vec2(4096.0, 2048.0))
#endif

// Which country a point belongs to, decided by a B-spline-weighted vote of the 4x4 nearest country texels, so
// borders and the edge of an outbreak run as smooth curves instead of 7-pixel stair steps. `margin` is the
// winner's lead over the runner-up (0 right on a border), `runner` the runner-up's id (0 = sea / none).
int region_vote(vec2 uv, out float margin, out int runner) {
	vec2 res = vec2(4096.0, 2048.0);
	vec2 p = uv * res - 0.5;
	vec2 ip = floor(p);
	vec2 f = p - ip;
	vec4 wx = bspline_w(f.x);
	vec4 wy = bspline_w(f.y);
	int labs[16];
	float acc[16];
	int n = 0;
	for (int j = 0; j < 4; j++) {
		int cy = int(clamp(ip.y + float(j) - 1.0, 0.0, res.y - 1.0));
		for (int i = 0; i < 4; i++) {
			int cx = int(mod(ip.x + float(i) - 1.0, res.x));
			int l = int(floor(REGION_TEXEL(ivec2(cx, cy)) * 255.0 + 0.5));
			float w = wx[i] * wy[j];
			bool found = false;
			for (int k = 0; k < 16; k++) {
				if (k >= n) break;
				if (labs[k] == l) { acc[k] += w; found = true; break; }
			}
			if (!found) { labs[n] = l; acc[n] = w; n++; }
		}
	}
	int best = 0;
	float bw = -1.0;
	int sec = 0;
	float sw2 = 0.0;
	for (int k = 0; k < 16; k++) {
		if (k >= n) break;
		if (acc[k] > bw) { sec = best; sw2 = max(bw, 0.0); best = labs[k]; bw = acc[k]; }
		else if (acc[k] > sw2) { sec = labs[k]; sw2 = acc[k]; }
	}
	margin = bw - sw2;
	runner = sec;
	// sea won but there is land in the vote: report the strongest country as runner-up so a caller that knows
	// (from the hi-res land mask) that this pixel is land can take it
	if (best == 0 && sec == 0 && n > 1) {
		float b2 = -1.0;
		for (int k = 0; k < 16; k++) {
			if (k >= n) break;
			if (labs[k] > 0 && acc[k] > b2) { b2 = acc[k]; runner = labs[k]; }
		}
	}
	return best;
}

// 1919: an old print. Weighted away from saturated colours, so infection reds and the Cure's cyan stay vivid
// while the land and sea turn to a toned sepia, with the faint uneven toning (foxing) of an old sheet.
vec3 era_grade(vec3 c, vec2 uv) {
	if (old_world <= 0.001) return c;
	float mx = max(c.r, max(c.g, c.b));
	float sat = (mx - min(c.r, min(c.g, c.b))) / max(mx, 1e-4);
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	vec3 sep = l * vec3(1.20, 0.98, 0.70) + vec3(0.004, 0.003, 0.0);
	vec3 g = mix(c, sep, old_world * 0.80 * (1.0 - smoothstep(0.18, 0.45, sat)));
	float fox = gnoise_w(uv * vec2(36.0, 18.0), 36.0) * 0.6 + gnoise_w(uv * vec2(118.0, 59.0), 118.0) * 0.4;
	return g * (1.0 + (fox - 0.5) * 0.12 * old_world);
}

// One "light" per small patch of town (one per street block at close zoom): each one switches off as its
// country dies, and back on behind the Cure, at its own moment. Cell edges are warped (by the front breakup
// noise the land branch already has, so this costs no extra noise) so towns don't go dark in grid squares.
// `seed` picks a different order. Range 0.03..0.97: level 0 leaves every light on, level 1 turns all off.
float light_hash(vec2 uv, vec2 warp, float seed, float blocks, float bid) {
	vec2 lq = uv * vec2(2048.0, 1024.0) + (warp - 0.5) * 1.1;
	// The breakup noise only bends cell edges over several cells, so up close the dark and lit patches were still
	// little squares: a warp on the scale of the cells themselves makes them irregular patches instead
	lq += (vec2(gnoise(lq * 0.43 + 1.7), gnoise(lq * 0.43 + 8.3)) - 0.5) * 1.3;
	float h = hash_cell(floor(lq) + vec2(seed * 17.0, seed * 31.0));
	h = mix(h, fract(bid + seed * 0.618), step(0.5, blocks));
	return 0.03 + 0.94 * h;
}

// Cosine of the sun's zenith angle: > 0 on the day side
float sun_cz(vec2 uv) {
	float lat = radians(82.5 - uv.y * 139.0);
	float lon = (uv.x - 0.5) * 6.28318530718;
	return sin(lat) * sin(sun_dec) + cos(lat) * cos(sun_dec) * cos(lon - sun_lon);
}

// Golden hour: a narrow warm band right on the terminator, over land and sea alike
vec3 terminator_glow(vec2 uv, float on_land) {
	if (daynight < 0.5) return vec3(0.0);
	float cz = sun_cz(uv);
	// Light through the long path at sunset and the cooler blue hour on
	// the opposite side. Keep this out of the analytical lenses.
	float gold = (cz - 0.05) / mix(0.106, 0.078, on_land);
	float blue = (cz + 0.12) / 0.14;
	vec3 warm = mix(vec3(0.047, 0.034, 0.020), vec3(0.147, 0.072, 0.020), on_land);
	vec3 cool = vec3(0.008, 0.026, 0.058) * (1.0 - old_world);
	return (warm * exp(-gold * gold) + cool * exp(-blue * blue)) * (1.0 - 0.55 * old_world)
		* (map_mode == 0 ? 1.0 : 0.20) * (1.0 - 0.50 * high_contrast);
}

// 1 on the sunlit side, 0 at night, soft twilight in between
float day_factor(vec2 uv) {
	float lat = radians(82.5 - uv.y * 139.0);
	float lon = (uv.x - 0.5) * 6.28318530718;
	float cz = sin(lat) * sin(sun_dec) + cos(lat) * cos(sun_dec) * cos(lon - sun_lon);
	return smoothstep(-0.10, 0.18, cz) * daynight;
}

// Synoptic plate. Contours follow the same pressure troughs sampled in
// the streets. The moving grain is a family of wind tracers aligned to
// the field tangent. All spacing is measured in atlas coordinates.
vec3 weather_chart(vec3 col, vec2 uv, float t, float px) {
	if (observation != 1 || weather < .01) return col;
	float p = front_field(uv);
	float lat = radians(82.5-139.*uv.y);
	float cold = smoothstep(28.,54.,abs(degrees(lat))-46.8*sin(lat)*sin(sun_dec));
	float monsoon = cloud_climate(uv).y;
	float rain = smoothstep(.41-.13*monsoon,.934,p);
	vec2 tangent = vec2(-dFdy(p),dFdx(p));
	float force = clamp(length(tangent)*135./max(.35,px),.0,1.);
	tangent = normalize(tangent + vec2(.00072,.00013)) * (lat > .0 ? 1. : -1.);

	// Cyclone ephemeris, including storms crossing the date line.
	float vortex = .0;
	for(int k=0; k<4; k++) {
		vec4 storm = storms[k];
		if (storm.w < .002) continue;
		vec2 d = vec2((fract(uv.x-storm.x+.5)-.5)*2.,uv.y-storm.y);
		float r = length(d)/max(storm.z,.001);
		float w = storm.w*(1.-smoothstep(.71,2.15,r))*smoothstep(.03,.19,r);
		vortex = max(vortex,w);
		tangent = mix(tangent,normalize(vec2(d.y,-d.x)+vec2(.00001,0.))*(lat>.0 ? 1. : -1.),w);
	}
	vec3 air = mix(vec3(.043,.287,.459),vec3(.19,.79,.72),smoothstep(.13,.864,p));
	air = mix(air,vec3(.966,.72,.29),smoothstep(.814,1.,rain));
	air = mix(air,vec3(.671,.752,1.),cold);
	air = mix(air,vec3(.991,.448,.241),vortex);
	if (cb_mode != 0) air = mix(vec3(.15,.27,.56),vec3(1.,.86,.28),max(rain,vortex));
	if (old_world > .0) air = mix(air,vec3(.75,.62,.38),.44);
	float wash = max(.044+.349*rain,.51*vortex);
	float minor = p*6.+.391;
	float thin = clamp(fwidth(minor),.002,.15);
	float contour = 1.-smoothstep(.21*thin,1.33*thin,abs(fract(minor)-.5));
	contour *= smoothstep(.0,.088,p)*(1.-smoothstep(.977,1.,p));
	vec3 ice = mix(vec3(.706,.854,.93),vec3(.849,.713,.551),old_world);
	col *= .836;
	col += air * wash * (.978-.37*high_contrast);
	col += ice * contour * (.195+.123*force);

	if (reduced_motion < .5 && map_detail > .5) {
		// Wandering heads with asymmetric tails. Fade before leaving the
		// cell and reserve a quiet band around the eye.
		vec2 a = uv*vec2(116.,58.);
		vec2 id = floor(a);
		float seed = hash_cell(id+42.);
		vec2 z = fract(a)-.5;
		z += vec2(-tangent.y,tangent.x)*(seed-.5)*.34;
		float phase = fract(seed*76.1-t*(.11+.29*force+.65*vortex));
		float len = dot(z,tangent)+.63*(phase-.5);
		float dist = abs(dot(z,vec2(tangent.y,-tangent.x)));
		float width = .014+px*.012;
		float thread = 1.-smoothstep(.003,width,dist);
		thread *= smoothstep(-.24,-.029,len)*(1.-smoothstep(-.006,.052,len));
		thread *= smoothstep(.0,.32,phase)*(1.-smoothstep(.816,1.,phase));
		col += ice * thread * (.09+.44*force+.3*vortex)*smoothstep(.0,.133,.5-max(abs(z.x),abs(z.y)));
	}
	return col;
}

vec3 apply_clouds(vec3 col, vec2 uv, float t, float px) {
	col = weather_chart(col,uv,t,px);
	if (weather < 0.01) return col;
	// Fade clouds out as you zoom in so country detail stays readable
	// By zoom, not by texels per pixel (that made clouds vanish at world zoom on a 4K screen); gone by country zoom,
	// where the weather has no detail left and only reads as fog. Full on the globe. Gone by zoom 2.9 (the
	// continent view): past that it was a faint veil that still cost the whole cloud stack.
	float roll = globe_mode > .5 ? projection_roll : .0;
	float near_fade = 1.-.84*smoothstep(1.24,3.62,zoom_level)*(1.-roll);
	float visibility = observation == 0 ? near_fade : (observation == 1 ? .817 : .08);
	float vis = visibility * weather * (map_mode == 0 ? .928 : .31) * (1.-.62*high_contrast);
	if (map_detail < .5 && zoom_level >= 3.2 && observation != 1 && globe_mode < .5) return col;
	if (vis <= 0.001) return col;
	vec2 cw = cloud_warp(uv);
	vec2 clim = weather > 0.5 ? cloud_climate(uv) : vec2(0.0);
	// When sampling the orbit texture the luminous body lives on the
	// second sphere. Only its cast shadow belongs on the ground.
	float lifted = dot(eye_local,eye_local)>1. ? smoothstep(.68,.994,roll) : .0;
	bool shell = lifted >= .9999;
	float c = shell ? .0 : cloud_density(uv, t, cw, clim.x, 1.0)*(1.-lifted);
	// Project the sun onto the local east/north basis. Near dusk the same
	// storm casts a longer shadow and the high cirrus stay lit a little longer.
	float lat = radians(82.5 - uv.y * 139.0);
	float h = sun_lon - (uv.x - 0.5) * 6.28318530718;
	float mu = sun_cz(uv);
	vec2 east_south = vec2(cos(sun_dec) * sin(h), sin(lat) * cos(sun_dec) * cos(h) - cos(lat) * sin(sun_dec));
	vec2 sun_offset = east_south * vec2(0.0035 / max(cos(lat), 0.55), 0.0075) / (1.0 + 4.0 * max(mu, 0.0));
	float sh = cloud_density(uv + sun_offset, t, cw, clim.x, 0.0);
	float dayc = day_factor(uv);
	col *= 1.-sh*.274*vis*dayc;
	if (shell) return col;
	// Sunlit tops: brighter where the cloud thickens toward the light, greyer on the far side, so a cloud
	// reads as a body with form, not a flat grey smear
	float form = clamp((c - sh) * 2.2, -1.0, 1.0);
	vec3 day_c = vec3(0.80, 0.86, 0.94) * (0.80 + 0.28 * form);
	// At night a cloud is not a grey veil: it hides the lights under it and its top catches a little moonlight
	vec3 night_c = col * 0.30 + vec3(0.030, 0.036, 0.048) * (0.85 + 0.35 * form);
	vec3 cc = mix(night_c, day_c, smoothstep(-0.16, 0.18, mu) * daynight);
	float sunset = (1.0 - smoothstep(0.02, 0.18, abs(mu))) * daynight;
	cc = mix(cc, vec3(1.0, 0.53, 0.27) * (0.62 + 0.35 * form), 0.82 * sunset);
	// Slow lightning inside deep cloud. Local, faint and infrequent even
	// when several cells coincide. Both accessibility switches disable it.
	if (reduce_flash < 0.5 && c > 0.45 && dayc < 0.6 && map_mode == 0) {
		vec2 cell = uv * vec2(58.0, 29.0);
		float pulse = fract(t * 0.084 + hash_cell(floor(cell)));
		float light = 1.0 - smoothstep(0.0, 0.052, abs(pulse - 0.5));
		vec2 r = fract(cell) - 0.5;
		cc += vec3(0.35, 0.48, 0.68) * light * exp(-dot(r,r) * 24.0)
			* smoothstep(0.50, 0.98, c) * (1.0 - dayc);
	}
	// Monsoon season: heavy grey rain cloud, with fine rain streaks falling through it
	float mw = clim.y;
	if (mw > 0.02) {
		cc = mix(cc, cc * vec3(0.58, 0.60, 0.66), mw * 0.7);
		vec2 fc = uv * vec2(4096.0, 2048.0) / max(px, 0.05); // ~screen pixels (FRAGCOORD isn't available here)
		float rph = fract((fc.x * 0.32 + fc.y) / 7.0 + t * 2.6 + gnoise_w(uv * vec2(300.0, 150.0), 300.0) * 3.0);
		float rw = fwidth((fc.x * 0.32 + fc.y) / 7.0);
		float rain = smoothstep(0.78 - rw, 0.78 + rw, rph) * (1.0 - smoothstep(0.97, 1.0, rph)); // antialiased streaks
		col = mix(col, vec3(0.42, 0.47, 0.55) * (0.5 + 0.5 * dayc), rain * smoothstep(0.35, 0.8, c) * mw * 0.16 * vis);
		c = min(1.0, c * (1.0 + 0.35 * mw));
	}
	return mix(col, cc, c * mix(0.46, 0.36, dayc) * vis);
}

// Curtains over the Arctic, centred on a tilted magnetic pole. Latitude
// and longitude are continuous across the International Date Line.
vec3 polar_air(vec2 uv, float t) {
	if (uv.y > 0.26 || weather < 0.5 || old_world > 0.5 || map_mode != 0 || high_contrast > 0.5)
		return vec3(0.0);
	float night = 1.0 - smoothstep(-0.48, -0.05, sun_cz(uv));
	if (night <= 0.0) return vec3(0.0);
	float phi = uv.x * 6.2831853;
	float lat = 82.5 - uv.y * 139.0;
	float bend = 5.5 * cos(phi - 1.96) + 1.5 * sin(phi * 6.0 + t * 0.08)
		+ 0.75 * sin(phi * 17.0 - t * 0.19 + sin(phi * 5.0));
	float y = lat - 69.0 + bend;
	float w = gnoise_w(vec2(uv.x * 32.0 + t * 0.09, y * 0.22), 32.0);
	float folds = y + (w - 0.5) * 3.0;
	float ribbon = exp(-abs(folds) * 1.18) + 0.46 * exp(-abs(folds - 2.2));
	float activity = smoothstep(0.12, 0.85, 0.50 + 0.36 * sin(phi * 3.0 + t * 0.09) + (w - 0.5));
	return mix(vec3(0.018,0.20,0.15),vec3(0.10,0.07,0.18),smoothstep(0.0,3.5,folds))
		* ribbon * activity * night * (1.0 - smoothstep(2.0, 4.0, zoom_level) * (1.0-globe_mode));
}

vec4 st(int idx, int row) {
	return texelFetch(state_tex, ivec2(idx, row), 0);
}

// Country-masked bilinear sample of a 16-bit rank layer. Taps belonging to other
// countries are dropped so fronts never bleed across borders or into the sea.
float sample_rank(vec2 uv, int rid, int layer, out float valid) {
	vec2 gpos = uv * vec2(GRID) - vec2(0.5);
	vec2 g0 = floor(gpos);
	vec2 gf = fract(gpos);
	float acc = 0.0;
	float wsum = 0.0;
	for (int dy = 0; dy <= 1; dy++) {
		float wy = (dy == 0) ? (1.0 - gf.y) : gf.y;
		int gy = clamp(int(g0.y) + dy, 0, GRID.y - 1);
		for (int dx = 0; dx <= 1; dx++) {
			float wx = (dx == 0) ? (1.0 - gf.x) : gf.x;
			int gx = (int(g0.x) + dx + GRID.x) % GRID.x;
			int tid = int(floor(SPREAD_TEXEL(ivec2(gx, gy)) * 255.0 + 0.5));
			if (tid == rid) {
				vec3 e = texelFetch(rank_tex, ivec2(gx, gy + layer * GRID.y), 0).rgb;
				float r = (floor(e.r * 255.0 + 0.5) * 256.0 + floor(e.g * 255.0 + 0.5)) / 65535.0;
				float w = wx * wy + 1e-4;
				acc += r * w;
				wsum += w;
			}
		}
	}
	if (wsum < 0.05) {
		// Coasts and borders: the 2x2 taps belong to the sea or a neighbour. Borrow the nearest cells
		// of this country from a 4x4 ring so the edge follows the coastline instead of grid steps.
		for (int dy = -1; dy <= 2; dy++) {
			int gy = clamp(int(g0.y) + dy, 0, GRID.y - 1);
			for (int dx = -1; dx <= 2; dx++) {
				if (dx >= 0 && dx <= 1 && dy >= 0 && dy <= 1) continue;
				int gx = (int(g0.x) + dx + GRID.x) % GRID.x;
				int tid = int(floor(SPREAD_TEXEL(ivec2(gx, gy)) * 255.0 + 0.5));
				if (tid == rid) {
					vec3 e = texelFetch(rank_tex, ivec2(gx, gy + layer * GRID.y), 0).rgb;
					float r = (floor(e.r * 255.0 + 0.5) * 256.0 + floor(e.g * 255.0 + 0.5)) / 65535.0;
					vec2 dd = vec2(float(dx), float(dy)) - gf;
					float w = exp(-dot(dd, dd) * 1.2) * 0.25;
					acc += r * w;
					wsum += w;
				}
			}
		}
	}
	valid = wsum;
	return wsum > 0.0 ? acc / wsum : 1.0;
}

// Close-up Detail: the same country-masked lookup over the 4x4 cells around the point, with cubic B-spline weights,
// so fronts come out as round curves instead of following the 25 km spread cells in steps. Which of the 16 cells
// belong to this country is fetched once per pixel (a bit mask) and shared by every outbreak layer.
int spread_mask(vec2 uv, int rid, out vec2 g0, out vec2 gf) {
	vec2 gpos = uv * vec2(GRID) - vec2(0.5);
	g0 = floor(gpos);
	gf = gpos - g0;
	int m = 0;
	for (int dy = -1; dy <= 2; dy++) {
		int gy = clamp(int(g0.y) + dy, 0, GRID.y - 1);
		for (int dx = -1; dx <= 2; dx++) {
			int gx = (int(g0.x) + dx + GRID.x * 2) % GRID.x;
			int tid = int(floor(SPREAD_TEXEL(ivec2(gx, gy)) * 255.0 + 0.5));
			if (tid == rid) m |= 1 << ((dy + 1) * 4 + dx + 1);
		}
	}
	return m;
}

float sample_rank_m(vec2 g0, vec2 gf, int m, int layer, out float valid) {
	vec4 wx = bspline_w(gf.x);
	vec4 wy = bspline_w(gf.y);
	float acc = 0.0;
	float wsum = 0.0;
	for (int dy = 0; dy < 4; dy++) {
		int gy = clamp(int(g0.y) + dy - 1, 0, GRID.y - 1);
		for (int dx = 0; dx < 4; dx++) {
			if (((m >> (dy * 4 + dx)) & 1) == 0) continue;
			int gx = (int(g0.x) + dx - 1 + GRID.x * 2) % GRID.x;
			vec3 e = texelFetch(rank_tex, ivec2(gx, gy + layer * GRID.y), 0).rgb;
			float r = (floor(e.r * 255.0 + 0.5) * 256.0 + floor(e.g * 255.0 + 0.5)) / 65535.0;
			float w = wx[dx] * wy[dy];
			acc += r * w;
			wsum += w;
		}
	}
	// B-spline weights sum to 1 over all 16 cells: half of them in this country is as good as all of them
	valid = clamp(wsum * 2.0, 0.0, 1.0);
	return wsum > 1e-5 ? acc / wsum : 1.0;
}

float sample_rank_any(vec2 uv, int rid, int layer, bool smooth_r, out float valid) {
	if (!smooth_r) return sample_rank(uv, rid, layer, valid);
	vec2 g0;
	vec2 gf;
	int m = spread_mask(uv, rid, g0, gf);
	return sample_rank_m(g0, gf, m, layer, valid);
}

// Open water: real depth (NOAA ETOPO 2022): lit shallow shelves falling away down the continental slope to dark
// abyssal plains, the sea floor's ridges and trenches shaded under it; faint graticule, slow swell, lit by day
vec3 ocean_color(vec2 uv, float t, float px) {
	float shelf = texture(pop_tex, uv).a;
	float sh3 = shelf * shelf * (3.0 - 2.0 * shelf);
	vec2 bt = BATHY(uv);
	// log depth: 0.33 is the shelf edge (~200 m), 0.75 the foot of the slope (~2 km), 0.9 the abyss (~4.7 km)
	float shallow = 1.0 - smoothstep(0.22, 0.80, bt.r);
	shallow = max(shallow * shallow * (0.6 + 0.4 * shallow), sh3 * 0.30);
	float trench = smoothstep(0.90, 0.985, bt.r);
	vec3 col = vec3(0.015, 0.042, 0.087) + vec3(0.032, 0.134, 0.156) * shallow;
	col *= 1.0 - 0.38 * trench;
	// sea-floor relief: a quiet shading, a little stronger close up where the ridges have room to read
	float sea_hs = clamp((bt.g - 0.63) * mix(0.70, 1.05, 1.0 - smoothstep(0.6, 1.6, px)), -0.30, 0.30);
	col *= 1.0 + sea_hs * (1.0 - 0.25 * shallow);
	vec3 grat_c = vec3(0.10, 0.18, 0.26);
	vec2 grat = abs(fract(uv * vec2(18.0, 9.0) + 0.5) - 0.5);
	float gw = 0.0016 * px;
	float gl = max(1.0 - smoothstep(0.0, gw, grat.x), 1.0 - smoothstep(0.0, gw * 2.0, grat.y));
	if (old_world > 0.5) {
		// 1919: the sea of an old chart. Sepia ink instead of navy, a warm wash over the shallows, a brass
		// graticule, and water-lines: the engraver's thin parallel lines that follow the shore out to sea
		col = (vec3(0.060, 0.056, 0.048) + vec3(0.086, 0.072, 0.048) * sh3) * (1.0 + sea_hs * 0.55); // dark umber, not black: still paper under the ink
		grat_c = vec3(0.34, 0.27, 0.15);
		float wl_u = shelf * 9.0;
		float wl_w = max(fwidth(wl_u), 1e-4);
		float wl_d = abs(fract(wl_u + 0.5) - 0.5);            // distance to the nearest line, in line units
		float wl = 1.0 - smoothstep(wl_w * 0.45, wl_w * 1.35, wl_d);
		wl *= smoothstep(0.28, 0.42, shelf) * (1.0 - smoothstep(0.86, 0.95, shelf)); // a band of lines off the coast
		wl *= 1.0 - smoothstep(0.16, 0.30, wl_w);              // gone before they crowd into a grey smear
		col += vec3(0.20, 0.165, 0.11) * wl * (0.25 + 0.75 * shelf) * 0.55;
	}
	col += grat_c * gl * 0.10;
	if (reduced_motion < 0.5) {
		// Slow open-ocean swell: drifting gradient noise, very faint (a sine product made a checkerboard)
		vec2 oq = vec2(uv.x * 44.0, uv.y * 22.0);
		float sw = gnoise_w(oq + vec2(t * 0.020, t * 0.012), 44.0) * 0.6 + gnoise_w(oq * 2.0 - vec2(t * 0.015, 0.0) + vec2(0.0, 3.3), 88.0) * 0.4 - 0.5;
		col += vec3(0.004, 0.010, 0.015) * sw * (1.0 - shelf);
	}
	if (weather > 0.5) {
		// Seasonal sea ice: furthest out late in winter, pulled back toward the pole in late summer. The Gulf
		// Stream keeps the Norwegian and Barents seas open, so the edge sits far further north there.
		float latd = 82.5 - uv.y * 139.0;
		float lond = uv.x * 360.0 - 180.0;
		float decd = degrees(sun_dec);
		float icen = gnoise_w(uv * vec2(260.0, 130.0), 260.0) * 0.6 + gnoise_w(uv * vec2(900.0, 450.0), 900.0) * 0.4;
		float gulf = soft_box(lond, -32.0, 62.0, latd, 48.0, 90.0, 10.0);
		float n_line = 70.5 + decd * 0.42 + gulf * 9.5;
		float ice = smoothstep(n_line - 0.8, n_line + 1.2, latd + (icen - 0.5) * 5.0);
		float s_line = -(58.5 + decd * 0.30);
		ice += 1.0 - smoothstep(s_line - 1.2, s_line + 0.8, latd + (icen - 0.5) * 5.0);
		// Pack ice: pale floes split by darker leads of open water, not a soft grey band
		float leads = 1.0 - smoothstep(0.015, 0.05, abs(gnoise_w(uv * vec2(700.0, 350.0), 700.0) - 0.5));
		vec3 ice_c = mix(vec3(0.24, 0.30, 0.36), vec3(0.29, 0.27, 0.23), old_world) * (0.80 + 0.45 * icen) * (1.0 - 0.35 * leads * clamp(1.6 - px * 0.5, 0.0, 1.0));
		col = mix(col, ice_c, clamp(ice, 0.0, 1.0) * 0.78);
	}
	float dayo = day_factor(uv);
	col = mix(col, col * 1.55 + vec3(0.004, 0.016, 0.030), dayo * 0.85);
	// Pale coastal suspended sediment and reef lagoon colour, broken
	// along the actual bathymetry rather than a constant coastline glow.
	if (old_world < .5 && high_contrast < .5 && map_mode == 0) {
		float tropics = 1.-smoothstep(25.,52.,abs(82.5-uv.y*139.));
		float lagoon = shallow*(.51+.61*tropics)*(.154+.846*dayo);
		vec3 shoal = mix(vec3(.035,.221,.271),vec3(.031,.419,.435),tropics);
		float silk = gnoise_w(uv*vec2(93.,46.)+vec2(.0,t*.007),93.);
		col += lagoon*shoal*(.06+.231*silk);
		col *= 1.-.14*trench;
	}
	// Broken sunlight on water. The half-vector follows the real camera
	// when the globe turns and the subsolar point on the flat map.
	if (dayo > 0.01 && old_world < 0.5 && map_mode == 0 && high_contrast < 0.5) {
		float mer = (uv.x - 0.5) * 6.28318530718;
		float lat = radians(82.5 - uv.y * 139.0);
		vec3 n = vec3(sin(mer) * cos(lat), sin(lat), cos(mer) * cos(lat));
		vec3 l = vec3(sin(sun_lon) * cos(sun_dec), sin(sun_dec), cos(sun_lon) * cos(sun_dec));
		bool sphere = dot(eye_local, eye_local) > 1.0 && globe_mode > 0.5;
		vec3 eye = sphere ? normalize(eye_local - n) : n;
		float spec = max(0.0, dot(reflect(-l, n), eye));
		if (spec > 0.6) {
			float shimmer = gnoise_w(uv * vec2(232.0, 342.0) + vec2(t * 0.08, t * 0.21), 232.0);
			float a = 0.12 * pow(spec, 16.0) + 0.54 * pow(spec, 102.0) * shimmer;
			vec3 ray = mix(vec3(1.0,0.69,0.39), vec3(0.73,0.93,1.0), smoothstep(0.0,0.6,dot(l,n)));
			col += ray * a * dayo * (sphere ? 1.0 : 0.40) * (1.0 - smoothstep(54.0, 74.0, abs(degrees(lat))));
		}
	}
	if (old_world > 0.5) {
		// 1919: the engraver's shoreline, a dark ink rim a few pixels wide on the water side of every coast (from a
		// blurred land mask whose mip follows the zoom). Late in a game ash and old infection darken the land to the
		// sea's own umber, and the lit shallows alone no longer told land from water.
		float lb = textureLod(border_mask_tex, uv, clamp(log2(max(px, 0.25)) + 1.2, 0.0, 4.5)).a;
		col = mix(col, vec3(0.016, 0.013, 0.010), smoothstep(0.03, 0.32, lb) * 0.72);
	}
	return col;
}

void fragment() {
	vec2 uv = atlas_window.xy + UV * atlas_window.zw;
	// The origin is texel-aligned even when this crosses the date line.
	uv.x = fract(uv.x);
	// Cull only the hemisphere hidden beyond the tangent point. There
	// is a full horizon margin even at the farthest camera position.
	// The plane needs all longitudes while wrapping around the viewer.
	if (globe_mode > .5 && projection_roll >= 1. && dot(eye_local,eye_local)>1.) {
		float phi = radians(82.5 - uv.y*139.);
		float longitude = (uv.x-.5)*6.28318530718;
		vec3 axis = vec3(sin(longitude)*cos(phi),sin(phi),cos(longitude)*cos(phi));
		if (dot(eye_local,axis) < -.106) discard;
	}
	vec3 base = texture(base_tex, uv).rgb;
	vec4 mask = texture(border_mask_tex, uv); // r=coast, g=border, b=relief, a=land
	int rid = int(floor(REGION_AT(uv) * 255.0 + 0.5));
	float t = time_sec * (1.0 - reduced_motion);
	float px = max(fwidth(UV.x) * atlas_window.z * 4096.0, 0.25); // atlas texels per screen pixel
	// The country map is nearest-sampled; the land mask is smooth. Where the mask says land but the
	// id texel is sea, take the neighbouring country so close-zoom coastlines are curves, not steps.
	// Close zoom: the 16384-wide antialiased coastline (detail alpha) replaces the 4096 land mask
	float land_a = mask.a;
	float dzc = clamp((1.7 - px) / 1.3, 0.0, 1.0) * map_detail;
	if (dzc > 0.001) {
		land_a = mix(mask.a, texture(detail_tex, uv).a, dzc);
	}
	// Close zoom: the country comes from a smooth vote of the nearest texels (see region_vote), so a border, and
	// the edge of an outbreak stopped at it, is a curve rather than a staircase of 7-pixel steps
	float hd_c = dzc * map_detail;
	float vote_margin = 1.0;
	int vote_runner = 0;
	bool vote_on = hd_c > 0.15;
	if (vote_on) {
		int rv = region_vote(uv, vote_margin, vote_runner);
		if (rv <= 0 && vote_runner > 0 && land_a > 0.05) {
			rv = vote_runner;     // the hi-res land mask says land here: take the country, the shoreline blends it
			vote_runner = 0;
			vote_margin = 1.0;    // and draw no border on the coast
		}
		rid = rv;
	}
	float fw_vm = fwidth(vote_margin);
	if (rid <= 0 && land_a > 0.45) {
		vec2 ts = vec2(1.0 / 4096.0, 1.0 / 2048.0) * (dzc > 0.5 ? 1.5 : 1.0);
		for (int k = 0; k < 8; k++) {
			vec2 o = vec2(float((k == 0) ? 1 : ((k == 1) ? -1 : ((k < 4) ? 0 : ((k == 4 || k == 6) ? 1 : -1)))),
				float((k == 2) ? 1 : ((k == 3) ? -1 : ((k < 2) ? 0 : ((k == 4 || k == 7) ? 1 : -1)))));
			int r2 = int(floor(REGION_AT(uv + o * ts) * 255.0 + 0.5));
			if (r2 > 0) { rid = r2; break; }
		}
	}

	if (rid <= 0) {
		vec3 col = ocean_color(uv, t, px);
		col += terminator_glow(uv, 0.0);
		col = apply_clouds(col, uv, t, px);
		col += polar_air(uv, t);
		col *= 1.0 + 0.14 * replay_lift;
		col = era_grade(col, uv) * vignette(SCREEN_UV) * map_brightness;
		col = max(col + dither8(FRAGCOORD.xy), vec3(0.0));
		COLOR = vec4(linear_out > 0.5 ? to_linear(col) : col, 1.0);
	} else {
		int idx = rid - 1;
		vec4 s0 = st(idx, 0); // active_r, dead_r, rec_r, peak_r
		vec4 s1 = st(idx, 1); // response, sel_hov, flash, active_share
		vec4 s2 = st(idx, 2); // seed.u, seed.v, entry_layer, is_origin
		vec4 s3 = st(idx, 3); // inf_cov, dead_cov, cure_cov, walking dead share of the dead (Revenant)
		vec4 s4 = st(idx, 4); // anarchy (0/1), hospital strain, quarantine (0/1), spread speed 0..1
		vec4 s5 = st(idx, 5); // outbreak 1 layer, outbreak 1 coverage, outbreak 2 layer, outbreak 2 coverage
		vec4 s6 = st(idx, 6); // fresh band width per outbreak, district outage fraction
		vec4 s7 = st(idx, 7); // border closed, lockdown, strictest lockdown, Cure rolling out
		float dayf = day_factor(uv);

		// Heat shimmer: sun-baked, infected land wavers (its lights and fronts are read through a moving ripple)
		float latd0 = 82.5 - uv.y * 139.0;
		float heat_zone = (1.0 - smoothstep(16.0, 30.0, abs(latd0 - degrees(sun_dec) * 0.6))) * (1.0 - smoothstep(30.0, 40.0, abs(latd0)));
		heat_zone *= 0.35 + 0.65 * clamp((base.r - base.b) * 4.0, 0.0, 1.0);
		float shimmer_w = heat_zone * clamp(s0.r * 6.0, 0.0, 1.0) * step(0.5, weather) * (1.0 - reduced_motion) * float(map_mode == 0);
		vec2 suv = uv;
		if (shimmer_w > 0.01) {
			float wv = sin(uv.y * 5200.0 + t * 7.0 + gnoise(uv * vec2(900.0, 450.0)) * 6.0);
			suv.x += wv * shimmer_w * 0.00022 * clamp(px, 0.3, 2.0);
		}

		vec4 pop = texture(pop_tex, suv);
		float dens = pop.r;
		float lights = pop.g;
		float roads = pop.b;
		// Town density blurred over a few km: fronts follow settlements as patches, not pixel speckle
		float lights_soft = clamp(textureLod(pop_tex, suv, 2.2).g * 1.5, 0.0, 1.0);

		// --- Close zoom: real 3 km lights, the full road web, and city blocks ---
		float dz = dzc;
		float urban = 0.0;
		float street = 0.0;
		float bid = 0.5;
		float blocks = 0.0;
		if (dz > 0.001) {
			vec3 det = texture(detail_tex, uv).rgb;
			float hdd = dz * map_detail;
			float soft_roads = 0.55;
			if (hdd > 0.001) {
				// Close-up Detail: B-spline lights (round glows, not bilinear squares) and roads re-sharpened from
				// the smoothed web into thin, even lines; the blurred far-zoom road glow is mostly let go
				vec3 detc = tex_bicubic(detail_tex, uv, vec2(textureSize(detail_tex, 0))).rgb;
				float frd = max(fwidth(detc.g), 0.01);
				float road_c = smoothstep(0.36 - frd, 0.36 + frd, detc.g) * (0.55 + 0.45 * smoothstep(0.45, 0.85, detc.g));
				det = mix(det, vec3(detc.r, max(road_c, detc.g * 0.25), detc.b), hdd);
				soft_roads = mix(0.55, 0.22, hdd);
			}
			lights = mix(lights, max(lights * 0.45, det.r), dz);
			roads = mix(roads, max(roads * soft_roads, det.g * 0.85), dz);
			urban = det.b;
			float bz = clamp((1.05 - px) / 0.55, 0.0, 1.0); // blocks only once they are a few pixels wide
			if (bz > 0.001 && urban > 0.02) {
				// Organic street web: a jittered cell pattern (Voronoi) on a warped domain, so blocks come in
				// uneven sizes and every orientation like real towns. The old square grid read as graph paper.
				vec2 gq = uv * vec2(3200.0, 1600.0);
				gq += vec2(gnoise(uv * vec2(900.0, 450.0)), gnoise(uv * vec2(900.0, 450.0) + 7.7)) * 1.6
					+ vec2(gnoise(gq * 0.37 + 3.1), gnoise(gq * 0.37 + 9.4)) * 0.55; // cell-scale bend: no grid-aligned rows
				vec2 ip = floor(gq);
				vec2 fp = fract(gq);
				float d1 = 9.0;
				float d2 = 9.0;
				vec2 cid = ip;
				for (int j = -1; j <= 1; j++) {
					for (int i = -1; i <= 1; i++) {
						vec2 g = vec2(float(i), float(j));
						vec2 o = g + 0.03 + 0.94 * hash22(ip + g) - fp;
						float dd = dot(o, o);
						if (dd < d1) { d2 = d1; d1 = dd; cid = ip + g; } else if (dd < d2) { d2 = dd; }
					}
				}
				float edge = (sqrt(d2) - sqrt(d1)) * 0.5; // about the distance to the street between two blocks
				float lw = px * 0.78; // cells per screen pixel (no derivatives inside this branch)
				street = 1.0 - smoothstep(lw * 0.30, lw * 1.10, edge);
				bid = hash21(cid + 13.7);
				blocks = smoothstep(0.02, 0.35, urban) * bz;
			}
		}

		// --- Healthy terrain: dark graphite shaded by real elevation (NASA GEBCO) ---
		float lum = dot(base, vec3(0.299, 0.587, 0.114));
		vec4 ter = texture(terrain_tex, uv);
		float relief = clamp((ter.r - 0.30) / 0.55, 0.0, 1.0);
		float river_v = ter.b;
		float hd = dz * map_detail;
		if (hd > 0.001) {
			// Close-up ground: real ~2 km relief (NOAA ETOPO 2022) in place of the 10 km atlas hillshade, elevation
			// smoothed bicubically, and rivers traced as crisp narrow channels from a 5 km river layer
			vec4 terc = TERRAIN_BICUBIC(uv);
			// (contrast lifted about flat ground, 0.595: the finer relief is gentler per texel than the old 10 km layer's)
			float relief_h = clamp(0.595 + ((RELIEF_HD(uv) - 0.30) / 0.55 - 0.595) * 1.55, 0.0, 1.0);
			relief = mix(relief, relief_h, hd);
			ter.g = mix(ter.g, terc.g, hd);
			float rb = RIVER_HD(uv);
			float fwr = max(fwidth(rb), 0.004);
			float main_r = smoothstep(0.30 - fwr, 0.30 + fwr, rb);
			float minor_r = smoothstep(0.06, 0.30, rb) * 0.35;
			river_v = mix(ter.b, max(main_r * (0.70 + 0.30 * smoothstep(0.30, 0.65, rb)), minor_r), hd);
		}
		float elev = ter.g;
		vec3 tint = (base - vec3(lum)) * 0.55;
		vec3 land = vec3(0.140, 0.160, 0.178) * (0.70 + 0.55 * relief) + tint * 0.18;
		land += vec3(0.05, 0.055, 0.06) * smoothstep(0.45, 0.85, elev); // high ground reads paler
		land += vec3(0.05, 0.035, 0.02) * dens * 0.35; // populated basins read slightly warmer
		// Seasonal snow moves with latitude and elevation. Preserve the
		// coverage for the local material even when the base changes tone.
		float snowfall = 0.0;
		if (weather > 0.5) {
			float latd = 82.5 - uv.y * 139.0;
			float decd = degrees(sun_dec);
			float nh_line = 55.0 + decd * 0.75;
			float sh_line = -(55.0 - decd * 0.55);
			float alt = smoothstep(0.35, 0.95, elev) * 32.0;
			float sn = smoothstep(nh_line - 4.0, nh_line + 4.0, latd + alt) + (1.0 - smoothstep(sh_line - 4.0, sh_line + 4.0, latd - alt));
			sn = clamp(sn, 0.0, 1.0) * (0.55 + 0.45 * gnoise(uv * vec2(380.0, 190.0)));
			snowfall = sn;
			land = mix(land, vec3(0.30, 0.33, 0.37) * (0.75 + 0.45 * relief), clamp(sn, 0.0, 1.0) * 0.62);
		}
		// Sunlit side: the same ground, lifted and slightly warmer
		land = mix(land, land * 1.6 + vec3(0.020, 0.018, 0.012), dayf);
		// Weight the seasonal palette using satellite-derived land cover.
		// Neither country borders nor the spread textures participate.
		vec2 field = vec2(0.44,0.56);
#ifndef WEB_PACKED
		field = texture(habitat_tex,uv).rg;
#endif
		float vegetation = field.x;
		float substrate = field.y;
		// A safe colour at small islands below the reference raster's
		// resolution, and no coastal stripe over an unclassified pixel.
		if (field.x < 0.0025) {
			vegetation = 0.44;
			substrate = 0.56;
		}
		float glacier = (1.-smoothstep(.055,.162,substrate))*smoothstep(33.,56.,abs(latd0)+elev*34.);
		float sand = 1.-smoothstep(.106,.389,vegetation);
		float trees = smoothstep(.481,.905,vegetation);
		float grass = smoothstep(.303,.561,vegetation);
		float stone = max(1.-smoothstep(.139,.429,substrate),smoothstep(.453,.913,elev));
		stone *= 1.-.82*trees;
		// Local illumination. Sample a short terrain profile towards the
		// rising sun. Quantised slopes soften before the night lights
		// come up. Relief and drainage stay anchored to the source data.
		if (map_mode == 0 && high_contrast < .5) {
			float meridian = sun_lon-(uv.x-.5)*6.28318530718;
			float lat0 = radians(latd0);
			float cz = sun_cz(uv);
			float snowline = clamp((abs(latd0)-degrees(sun_dec)*sign(latd0)*.7-40.+elev*29.)/20.,.0,1.);
			float sunset = (1.-smoothstep(.02,.42,abs(cz-.08)))*daynight;
			if (old_world < .5) {
				// Winter snowline, harvest, and the broad seasonal flush
				// of colour over grassland have different spatial limits.
				float summer = sign(latd0)*cos((campaign_days-101.)*.0172142);
				float leaf = sign(latd0)*sin((campaign_days-101.)*.0172142);
				float temperate = smoothstep(16.,39.,abs(latd0))*(1.-snowline*.69);
				float autumn = smoothstep(.31,.96,leaf)*temperate;
				float late_summer = smoothstep(.18,.813,leaf+.24*summer)*temperate;
				float growing = smoothstep(-.74,.52,summer+.28*leaf)*temperate;
				float verdure = 1.-.55*temperate+.55*growing;
				float harvest = smoothstep(.529,.95,substrate)*late_summer;
				vec3 sandsea = mix(vec3(.581,.433,.309),vec3(.512,.321,.19),smoothstep(.387,.844,substrate));
				vec3 steppe = mix(vec3(.421,.363,.231),vec3(.354,.368,.217),verdure*.46);
				vec3 meadow = mix(vec3(.364,.328,.222),vec3(.248,.365,.226),verdure);
				meadow = mix(meadow,vec3(.454,.362,.177),harvest*.84);
				vec3 canopy = mix(vec3(.166,.247,.194),vec3(.096,.245,.166),smoothstep(.62,.89,vegetation));
				canopy = mix(canopy,vec3(.432,.266,.125),autumn*.69);
				vec3 soil = mix(mix(steppe,sandsea,sand),meadow,grass);
				soil = mix(soil,canopy,trees);
				soil = mix(soil,vec3(.359,.319,.28)+.084*elev,stone*.86);
				soil = mix(soil,vec3(.384,.363,.325),urban*.51);
				soil = mix(soil,vec3(.684,.75,.798),max(.825*glacier,snowfall*.766));
				float shade = .548+.828*relief+.074*summer*temperate;
				float lit = smoothstep(-.09,.759,cz)*daynight;
				vec3 exposed = soil*shade*(.86+.224*lit);
				vec3 moonlit = vec3(.018,.049,.081)+soil*shade*vec3(.161,.225,.292);
				land = mix(land,mix(moonlit,exposed,dayf),mix(.38,.834,dayf));
				land = mix(land,land*vec3(1.136,1.064,.958),sodium*.69);
				land += vec3(.114,.048,.014)*sunset*(.45+.55*relief);
				land *= mix(vec3(.67,.815,.939),vec3(1.074,1.038,1.01),dayf);
				if (map_detail > .5 && dayf > .021) {
					vec2 light = vec2(cos(sun_dec)*sin(meridian),sin(lat0)*cos(sun_dec)*cos(meridian)-cos(lat0)*sin(sun_dec));
					vec2 step_uv = light*vec2(.000329,.00067)*max(1.,px);
					float ridge = texture(terrain_tex,uv+step_uv).g;
					float foot = texture(terrain_tex,uv-step_uv).g;
					float shadow = texture(terrain_tex,uv+step_uv*3.6).g;
					float face = clamp((foot-ridge)*3.9,-.63,.74);
					float valley = smoothstep(.013,.132,shadow-elev-max(.0,cz)*.172);
					land *= 1.+dayf*(face*.42-.219*valley);
					land += face*vec3(.121,.056,.023)*sunset;
				}
			} else {
				// Engraved hachures migrate from fine strokes at country
				// zoom to shallow layered wash at the scale of a continent.
				float axis = uv.x*1508.-uv.y*345.+elev*1.371;
				float width = max(.06,fwidth(axis));
				float ink = (1.-smoothstep(.05,.071+width,abs(fract(axis)-.5)))*(1.-smoothstep(.11,.49,width));
				float slope = smoothstep(.136,.61,elev)*(1.-smoothstep(.27,.82,relief));
				float band = fract(elev*9.);
				float layers = (1.-smoothstep(.016,.022+fwidth(band),abs(band-.5)))*smoothstep(.11,.4,elev);
				land *= 1.-.476*ink*slope-.132*layers+.144*sand-.101*trees+.192*glacier;
				land += vec3(.131,.089,.056)*relief*relief*.79;
			}
		}
		// End-of-game broadcast and results replay: the night side is lifted part of the way too, so the whole
		// world reads at a glance (1919 has no city lights, and its night land was nearly black)
		land = mix(land, land * 1.6 + vec3(0.020, 0.018, 0.012), (1.0 - dayf) * (0.55 + 0.25 * old_world) * replay_lift);
		vec3 col = land;

		// Light colour/intensity are resolved at the end from the state masks.
		float healthy_w = 1.0;
		float inf_w = 0.0;
		float dead_w = 0.0;
		float cure_w = 0.0;
		float front_glow = 0.0;
		float dead_rim = 0.0;
		float cure_rim = 0.0;
		float ahead = 0.0;
		float dead_edge = -1.0;   // distance inside the death front (rank units); -1 = no dead here
		float cure_edge = 0.0;    // distance inside the Cure sweep
		// Lights out, lights back on: per-light state (see light_hash)
		float l_hash = 0.5;
		float light_alive = 1.0;  // 0 once this light has gone dark in a dying country
		float light_fail = 0.0;   // 0..1 just before it goes: the light browns out and sputters
		float light_ember = 0.0;  // just after it goes: the town smoulders a while as an ember
		float cure_lit = 1.0;     // 0 until the Cure has relit this light
		float relit_glow = 0.0;   // a relit light's warm surge, settling over a few seconds
		float relit_cool = 0.0;   // a light that has only just come back still carries the sweep's cyan

		// Organic front breakup; the finest octave fades out when zoomed out so edges stay clean
		vec2 q = uv * vec2(2.0, 1.0);
		mat2 rot = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80));
		float n0 = vnoise(q * 210.0);
		float n1 = vnoise(rot * q * 560.0 + 3.1);
		float n2 = vnoise(rot * rot * q * 1500.0 + 7.3);
		float fine = clamp((0.75 - px) / 0.30, 0.0, 1.0); // gone before its cells shrink under ~2 px (they shimmered)
		n1 = mix(n1, 0.5, smoothstep(1.2, 2.0, px));         // likewise the middle octave at world zoom
		float breakup = (n0 * 0.45 + n1 * 0.40 + n2 * 0.15 * fine) / (0.85 + 0.15 * fine) - 0.5;

		// --- Outbreaks: up to three per country, each growing from its own landing city ---
		float best_thr = -1.0;
		float best_rk = 1.0;
		float best_w = 0.0;  // fresh band width of the outbreak that owns this pixel
		float fresh = 0.0;   // 1 = infected just now, 0 = infected weeks ago
		float g_cell = 0.02;
		float amp = 0.02;
		float bw = 0.01;
		float aa = 0.001;
		float dead_thr = -1.0;
		float inf_cov = s3.r;
		float dead_frac = s3.g;
		float cure_cov = s3.b;
		float share = clamp(s1.a, 0.0, 1.0);
		bool any_out = (inf_cov > 0.0002 || s5.g > 0.0002 || s5.a > 0.0002);
		if ((map_mode == 0 || map_mode == 3) && any_out) {
			float crawl = sin(t * 0.8 + n0 * 6.283) * 0.18 * (1.0 - reduced_motion);
			// Warp the spread-grid lookup by up to ~0.7 cell so contours bend organically instead of following grid steps
			// The warp's wavelength must stay several pixels long: the 3400-wide noise alone was ~1 px per cell from
			// continent zoom out, so the front jumped about pixel by pixel (speckle that crawled along every lit
			// front as the map moved). Zoomed out it switches to a 4x coarser noise, and weakens at world zoom.
			float w_hi = 1.0 - smoothstep(0.35, 0.60, px);
			vec2 wn = vec2(0.5);
			if (w_hi > 0.001) wn = vec2(gnoise(uv * vec2(3400.0, 1700.0)), gnoise(uv * vec2(3400.0, 1700.0) + 5.3));
			if (w_hi < 0.999) wn = mix(vec2(gnoise(uv * vec2(850.0, 425.0) + 2.1), gnoise(uv * vec2(850.0, 425.0) + 7.9)), wn, w_hi);
			vec2 ruv = uv + (wn - 0.5) * (1.0 - 0.7 * smoothstep(1.3, 2.4, px)) * vec2(1.4 / 1600.0, 1.4 / 800.0);
			float v_min = 1.0;
			bool smooth_r = map_detail > 0.5 && px < 1.0;
			vec2 sg0 = vec2(0.0);
			vec2 sgf = vec2(0.0);
			int smask = 0;
			if (smooth_r) smask = spread_mask(ruv, rid, sg0, sgf);
			if (inf_cov > 0.0002) {
				float v0 = 0.0;
				float rk0 = smooth_r ? sample_rank_m(sg0, sgf, smask, clamp(int(s2.b + 0.5), 0, 16), v0) : sample_rank(ruv, rid, clamp(int(s2.b + 0.5), 0, 16), v0);
				v_min = min(v_min, v0);
				if (v0 < 0.001) rk0 = 1.0 - clamp(inf_cov * 1.4, 0.0, 1.0) + 0.001;
				g_cell = clamp(fwidth(rk0) / max(px * GRID_PER_TEXEL, 0.02), 0.0005, 0.25);
				best_thr = inf_cov - rk0;
				best_rk = rk0;
				best_w = s6.r;
				dead_thr = inf_cov * dead_frac - rk0;
			}
			if (s5.g > 0.0002 && s5.r > -0.5) {
				float v1 = 0.0;
				float rk1 = smooth_r ? sample_rank_m(sg0, sgf, smask, clamp(int(s5.r + 0.5), 0, 16), v1) : sample_rank(ruv, rid, clamp(int(s5.r + 0.5), 0, 16), v1);
				if (v1 > 0.001) {
					if (inf_cov <= 0.0002) g_cell = clamp(fwidth(rk1) / max(px * GRID_PER_TEXEL, 0.02), 0.0005, 0.25);
					float th1 = s5.g - rk1;
					if (th1 > best_thr) { best_thr = th1; best_rk = rk1; best_w = s6.g; }
					dead_thr = max(dead_thr, s5.g * dead_frac - rk1);
				}
			}
			if (s5.a > 0.0002 && s5.b > -0.5) {
				float v2 = 0.0;
				float rk2 = smooth_r ? sample_rank_m(sg0, sgf, smask, clamp(int(s5.b + 0.5), 0, 16), v2) : sample_rank(ruv, rid, clamp(int(s5.b + 0.5), 0, 16), v2);
				if (v2 > 0.001) {
					float th2 = s5.a - rk2;
					if (th2 > best_thr) { best_thr = th2; best_rk = rk2; best_w = s6.b; }
					dead_thr = max(dead_thr, s5.a * dead_frac - rk2);
				}
			}
			float cov_max = max(inf_cov, max(s5.g, s5.a));
			amp = min(clamp(g_cell * 2.6, 0.003, 0.075), cov_max * 0.35 + 0.0015);
			bw = min(clamp(g_cell * 1.6, 0.0025, 0.028), cov_max * 0.6 + 0.002);
			// Infection reaches dense settlements and transport corridors a little earlier
			float settle = lights_soft;
			best_thr += (roads * 0.6 + dens * 0.35 + settle * 0.7 - 0.30 + breakup + crawl) * amp;
			// Tendrils: right at the front the infection runs on ahead along roads and rivers into clean country
			float river = texture(terrain_tex, uv).b;
			float near_front = smoothstep(-amp * 5.0, 0.0, best_thr) * (1.0 - smoothstep(0.0, amp * 2.0, best_thr));
			best_thr += (roads * 2.6 + river * 1.8) * amp * near_front * (1.0 - smoothstep(0.92, 1.0, cov_max));
			// A fully infected country is covered edge to edge: the ragged-edge noise must not leave gaps
			// Towns and corridors are reached well ahead of empty land, so fronts arrive in patches, not as a disc
			best_thr += (settle - 0.35) * 0.06 * smoothstep(0.0, 0.08, cov_max);
			best_thr += smoothstep(0.92, 1.0, cov_max) * (amp * 1.6 + 0.04);
			// Near borders only some grid taps belong to this country: soften there so no steps show
			aa = max(max(fwidth(best_thr) * 1.4, 0.0008), (1.0 - clamp(v_min, 0.0, 1.0)) * 0.018);
			// Age: distance in from the edge, measured against how far the edge moved this past week.
			// A broken, slightly noisy falloff so the fresh rim reads as a wave, not a painted band.
			float band = max(best_w, 0.0035);
			float depth = best_thr + (n1 - 0.5) * band * 0.35;
			fresh = 1.0 - smoothstep(0.0, band, depth);
			fresh *= fresh * (3.0 - 2.0 * fresh);
		}

		if (map_mode == 0) {
			float heat = 0.0;
			float risen_share = clamp(s3.a, 0.0, 1.0);
			if (any_out) {
				float thr = best_thr;
				// Inside cities the outbreak takes whole blocks at a time, so the edge follows the streets
				float thr_b = thr + (bid - 0.5) * max(amp, 0.004) * 2.4 * step(0.01, blocks) * (1.0 - street); // eased to 0 on the streets, so block edges are not hard steps
				float covered = smoothstep(-aa, aa, thr_b);
				float behind = clamp(thr / 0.20, 0.0, 1.0);
				float advancing = 1.0 - step(0.997, max(inf_cov, max(s5.g, s5.a)));
				float band = 1.0 - smoothstep(0.0, bw + aa, abs(thr));
				front_glow = band * advancing * (0.55 + 0.45 * share);
				ahead = roads * smoothstep(-bw * 3.0, 0.0, thr) * (1.0 - covered) * advancing;
				ahead *= clamp(1.4 - px * 0.35, 0.35, 1.0);

				inf_w = covered;
				healthy_w = 1.0 - covered;
				float dist_cells = thr / max(bw, 0.0001);
				float ripple = (0.5 + 0.5 * sin(dist_cells * 1.9 - t * 2.6)) * (1.0 - smoothstep(1.0, 7.0, dist_cells)) * covered * advancing;

				// Settled ground is a deep, quiet maroon; freshly infected ground is hot and bright
				// Infected ground: a deep, saturated red that varies like a heat map (denser where people
				// live, mottled by slow noise) instead of a flat pink wash; fresh ground runs hotter
				float mottle = 0.80 + 0.40 * gnoise(uv * vec2(320.0, 160.0) + 2.7) * (0.6 + 0.4 * mix(0.5, gnoise(uv * vec2(1100.0, 550.0)), 1.0 - smoothstep(0.9, 1.6, px)));
				// Empty land takes a light tint; the strong red sits where people live
				float wash = covered * (0.31 + 0.18 * fresh + 0.42 * clamp(dens * 1.3 + lights_soft * 0.5, 0.0, 1.0)) * (0.58 + 0.42 * share);
				vec3 blood_old = mix(vec3(0.165, 0.018, 0.028), vec3(0.305, 0.030, 0.038), dens) * mottle;
				vec3 blood_new = mix(vec3(0.420, 0.048, 0.034), vec3(0.620, 0.082, 0.045), dens) * mottle;
				vec3 blood = mix(blood_old, blood_new, fresh);
				blood = mix(blood, vec3(0.54, 0.13, 0.05), high_contrast * 0.6);
				// Ground taken weeks ago settles back a little, so the land's relief reads through it and the eye goes to
				// the moving fronts (a half-infected world was one flat slab of red)
				// The red is laid over the ground's own shading (hillshade range widened under it), so mountains, valleys
				// and the 2 km close-up relief all stay readable through an infected country
				col = mix(col, blood * (0.34 + 1.12 * relief), clamp(wash * (1.0 + 0.24 * dayf), 0.0, mix(0.74, 0.88, fresh)));
				// The fresh rim glows faintly by itself, strongest where people live
				col += vec3(0.30, 0.045, 0.025) * fresh * covered * (0.10 + 0.35 * dens + 0.25 * lights) * (0.4 + 0.6 * share) * advancing;
				col += vec3(0.55, 0.05, 0.06) * roads * covered * (0.17 + 0.13 * fresh) * share;
				col += vec3(0.40, 0.05, 0.04) * ripple * (0.10 + 0.25 * dens) * share * (1.0 - reduced_motion);

				// Quarantine line: a pale barrier just ahead of a stalled front, flickering where it's breached
				if (s4.b > 0.5 && advancing > 0.5) {
					float lane = 1.0 - smoothstep(0.0, bw * 0.55 + aa, abs(thr + bw * 2.4));
					float breach = smoothstep(0.58, 0.70, n1 + 0.10 * sin(t * 1.7 + n0 * 9.0));
					float dash = step(0.35, fract((best_rk * 90.0) + n0 * 0.5));
					col = mix(col, vec3(0.86, 0.88, 0.80), lane * (1.0 - breach) * dash * 0.55 * (1.0 - covered));
					col += vec3(1.0, 0.25, 0.12) * lane * breach * 0.55 * (0.6 + 0.4 * sin(t * 6.0));
				}

				// Dead: a dark core growing inside each outbreak
				if (dead_frac > 0.0002) {
					float lsd = clamp(textureLod(pop_tex, uv, 2.2).g * 1.5, 0.0, 1.0);
					float thr_d = dead_thr + (breakup * 1.3 + dens * 0.3 + lsd * 0.8 - 0.35) * amp;
					// Cities die first and empty country last: a broad, patchy death front instead of a round core
					thr_d += (lsd + dens * 0.4 - 0.45) * 0.12 * smoothstep(0.0, 0.1, dead_frac);
					thr_d += smoothstep(0.92, 1.0, dead_frac * max(inf_cov, max(s5.g, s5.a))) * (amp * 1.6 + 0.07);
					float aad = max(max(fwidth(thr_d) * 1.4, 0.0008), bw * 0.9);
					float dcov = smoothstep(-aad, aad, thr_d) * covered;
					dead_w = dcov;
					dead_edge = thr_d;
					// Lights go out one by one: a death level rises from a little ahead of the ash edge to well
					// inside it (plus a scatter over the whole outbreak as the dead share of its people grows), and
					// each light goes dark once the level passes its own hash, browning out just before it does
					float lband = max(bw * 10.0, 0.16);
					// dead share of everyone the outbreak touched (the cured count too, so the Cure can't raise it)
					float dshare = clamp(s0.g / max(s0.r + s0.g + s0.b, 0.0001), 0.0, 1.0);
					float lev = max(smoothstep(-lband * 0.35, lband, thr_d), dshare * 0.6);
					lev = mix(lev, 1.0, step(0.997, dead_frac)) * covered;
					l_hash = light_hash(uv, vec2(n1, n0), 0.0, blocks, bid);
					float l_off = smoothstep(l_hash - 0.012, l_hash + 0.012, lev);
					light_alive = 1.0 - l_off;
					light_fail = smoothstep(l_hash - 0.07, l_hash, lev) * light_alive;
					light_ember = l_off * (1.0 - smoothstep(l_hash + 0.012, l_hash + 0.11, lev));
					dead_rim = (1.0 - smoothstep(0.0, bw * 0.8 + aad, abs(thr_d))) * step(dead_frac, 0.997) * clamp(share * 4.0, 0.0, 1.0) * covered;
					float smoke = vnoise(q * 95.0 + vec2(t * 0.025, -t * 0.012)) * 0.6 + vnoise(rot * q * 260.0 - vec2(t * 0.04, 0.0)) * 0.4;
					// octaves finer than ~3 px fall back to a coarser one / the mean: they were per-pixel grain
					// over every dead country at world zoom that crawled when the map moved
					float sf1 = 1.0 - smoothstep(0.9, 1.7, px);
					float sf2 = 1.0 - smoothstep(0.30, 0.60, px);
					float soot = mix(gnoise(uv * vec2(420.0, 210.0) + 1.3), gnoise(uv * vec2(1400.0, 700.0) + vec2(t * 0.01, 0.0)), sf1) * 0.6
						+ mix(0.5, gnoise(uv * vec2(4200.0, 2100.0)), sf2) * 0.4;
					float lg = dot(land, vec3(0.30, 0.59, 0.11));
					// Ash: cold obsidian-charcoal ash with sculpted topographic relief so dead continents stay unmistakable
					// on both day and night sides (clearly separate from pale healthy land, dark ocean, and living crimson)
					vec3 ash_base = mix(vec3(0.088, 0.082, 0.094), vec3(0.086, 0.075, 0.066), old_world);
					vec3 ash = ash_base * (0.48 + 1.18 * relief) + vec3(lg) * mix(vec3(0.46, 0.45, 0.52), vec3(0.56, 0.49, 0.44), old_world) * 0.24 + vec3(0.012, 0.010, 0.014) * smoke;
					ash *= 0.80 + 0.40 * soot;
					// Drifts of pale ash and charred patches, so dead land has texture instead of reading as a hole
					ash = mix(ash, vec3(0.165, 0.158, 0.172) * (0.60 + 0.62 * relief), smoothstep(0.60, 0.86, soot) * 0.38);
					ash = mix(ash, vec3(0.036, 0.033, 0.038), (1.0 - smoothstep(0.12, 0.30, soot)) * 0.42);
					ash = mix(ash, ash * 1.85 + vec3(0.016, 0.015, 0.018), dayf * 0.54);
					// Night-side sculpted relief lift so dead regions never collapse into flat ocean darkness
					ash += mix(vec3(0.019, 0.017, 0.024), vec3(0.017, 0.014, 0.011), old_world) * (0.48 + 0.92 * relief) * (1.0 - dayf);
					// A smouldering scorched band just inside the dead edge, where the last of the infected burned out
					float scorch = smoothstep(0.0, bw * 3.2, thr_d) * (1.0 - smoothstep(bw * 3.2, bw * 9.5, thr_d));
					ash = mix(ash, vec3(0.220, 0.064, 0.028) * (0.72 + 0.55 * relief), scorch * 0.52 * step(dead_frac, 0.997));
					// A won game ends with nearly every country dead: in the end-of-game broadcast and the results
					// replay the ash is lifted to a relief-lit rust, so the dead world stays readable (and reads as the
					// plague's) instead of going black
					// (lifted from the ash's own grey, not its cool tint: tinting the bluish ash red made a pastel mauve)
					float ash_l = dot(ash, vec3(0.30, 0.59, 0.11));
					// (rust-red, not tan: a tan lift read as a healthy sepia satellite map under "HUMANITY IS GONE")
					vec3 rust = vec3(ash_l) * 1.30 + mix(vec3(0.138, 0.050, 0.034), vec3(0.128, 0.068, 0.040), old_world) * (0.45 + 1.10 * relief);
					rust += vec3(0.30, 0.075, 0.015) * smoothstep(0.80, 0.97, soot) * 0.45;   // the odd ember still glowing
					ash = mix(ash, rust, replay_lift);
					col = mix(col, ash, dcov * 0.92);
					// Revenant: where the dead walk, the ash crawls with a sickly phosphor green that drifts as they move
					if (risen_share > 0.001) {
						// Gradient noise on the wrapping lattice (value noise on hash21 showed as grid-aligned blocks), slowly
						// drifting and domain-warped so the swarm streams; it gathers on cities and roads, where the people were
						vec2 qd = q + vec2(t * 0.0021, t * 0.0013);
						vec2 wq = vec2(gnoise_w(qd * 38.0, 1.0e6), gnoise_w(qd * 38.0 + 17.3, 1.0e6)) - 0.5;
						float sw1 = gnoise_w((qd + wq * 0.018) * 120.0, 1.0e6);
						float sw2 = mix(0.5, gnoise_w(rot * (qd - vec2(t * 0.0016, 0.0)) * 340.0 + 5.1, 1.0e6), sf1);
						float sw3 = mix(0.5, gnoise_w(rot * rot * qd * 900.0 - vec2(t * 0.09, t * 0.05), 1.0e6), sf2);
						float swarm = sw1 * 0.55 + sw2 * 0.30 + sw3 * 0.15;
						float pull = lsd * 0.55 + roads * 0.35 + dens * 0.25;
						float r_amt = clamp(risen_share * 1.4 + 0.10, 0.0, 1.0);
						float thr_r = swarm + pull * 0.32 - (0.86 - r_amt * 0.34);
						float aar = max(fwidth(thr_r) * 1.2, 0.004);
						float r_core = smoothstep(-aar, aar + 0.05, thr_r);
						float r_halo = smoothstep(-0.20, 0.04, thr_r);
						float pulse = 0.85 + 0.15 * sin(t * 1.7 + sw1 * 9.0) * (1.0 - reduced_motion);
						vec3 g_dim = vec3(0.10, 0.16, 0.035) * (0.80 + 0.40 * relief);
						vec3 g_hot = mix(vec3(0.26, 0.42, 0.07), vec3(0.64, 0.90, 0.30), smoothstep(0.08, 0.30, thr_r)) * pulse;
						float night = 1.0 - dayf;
						col = mix(col, g_dim, r_halo * dcov * 0.45);
						col = mix(col, g_hot * mix(0.85, 1.25, night), r_core * dcov * 0.70);
						col += vec3(0.05, 0.10, 0.01) * r_halo * night * dcov * r_amt;   // a faint phosphor glow over them at night
					}
				}

				// Cure sweep: cyan wave from the capital outward over surviving cells
				if (cure_cov > 0.0002) {
					float vc = 0.0;
					float rc = sample_rank_any(uv, rid, CURE_LAYER, map_detail > 0.5 && px < 1.0, vc);
					if (vc < 0.001) rc = 1.0 - clamp(cure_cov * 1.4, 0.0, 1.0) + 0.001;
					float gc = clamp(fwidth(rc) / max(px * GRID_PER_TEXEL, 0.02), 0.0005, 0.25);
					float ampc = clamp(gc * 2.6, 0.003, 0.075);
					// Doses travel by road to the towns first, so the front reaches ahead along roads and cities
					// and lags in empty land: the sweep's edge stops being a smooth ring around the capital.
					float logistics = (roads * 1.6 + dens * 1.1 - 0.55) * clamp(ampc * 5.0, 0.02, 0.10) * (1.0 - smoothstep(0.9, 1.0, cure_cov));
					float thr_c = cure_cov - rc + breakup * ampc * 1.8 + logistics;
					float aac = max(fwidth(thr_c) * 1.4, 0.0008);
					float ccov = smoothstep(-aac, aac, thr_c) * (1.0 - dead_w);
					cure_w = ccov;
					cure_edge = thr_c;
					cure_rim = (1.0 - smoothstep(0.0, clamp(gc * 1.6, 0.0025, 0.028) + aac, abs(thr_c))) * step(cure_cov, 0.997) * (1.0 - dead_w);
					// Lights come back one by one behind the sweep (in their own order, not the dying order): each
					// relights a little behind the edge, arrives with the sweep's cyan, then glows warm and a little
					// brighter than before while the sweep moves on (a few seconds at normal speed) and settles
					float rband = clamp(gc * 1.6, 0.0025, 0.028) * 3.0 + 0.05;
					float lhc = light_hash(uv, vec2(n0, n1), 1.0, blocks, bid);
					float since = thr_c - lhc * rband;
					float done = smoothstep(0.985, 0.999, cure_cov); // a fully cured country is fully lit and settled
					cure_lit = smoothstep(0.0, 0.004, since);
					float gl = 1.0 - smoothstep(0.0, 0.15, since);
					relit_glow = cure_lit * gl * gl * (1.0 - done);
					relit_cool = cure_lit * (1.0 - smoothstep(0.0, 0.02, since)) * (1.0 - done);
					cure_lit = mix(cure_lit, 1.0, done);
					vec3 calm = vec3(0.052, 0.210, 0.265) * (0.82 + 0.44 * relief) + vec3(0.055, 0.145, 0.180) * dens;
					calm = mix(calm, vec3(0.085, 0.255, 0.365) * (0.85 + 0.40 * relief), high_contrast * 0.45);
					col = mix(col, calm, ccov * 0.87);
				}
			}
			if (heat > 0.01) {
				col += vec3(0.30, 0.04, 0.03) * heat * (0.5 + 0.5 * sin(t * 3.0)) * 0.25 * (1.0 - dead_w);
			}
		} else {
			// Data lenses (Spread, Reach, Cure) share one quiet base, so only the data carries colour: the land
			// desaturated and dimmed with its relief kept, then one sequential ramp per lens that gets brighter and
			// more saturated as the value rises, all over the same range of brightness (no flat pink or pale-blue
			// wash that outshines the other lenses).
			float lg0 = dot(col, vec3(0.30, 0.59, 0.11));
			col = mix(col, vec3(lg0) * vec3(0.97, 0.98, 1.02), 0.70) * 0.72;
			float shade = 0.50 + 0.62 * relief;
			if (map_mode == 3) {
				// SPREAD: where each outbreak is (a muted plum for ground it holds) and how fast its front moves
				// (amber to hot orange), with a bright leading edge and bands flowing outward on moving fronts
				float rate = clamp(s4.a, 0.0, 1.0);
				if (any_out) {
					float covered = smoothstep(-aa, aa, best_thr);
					float moving = smoothstep(0.04, 0.55, rate);
					vec3 fast = mix(vec3(0.88, 0.56, 0.16), vec3(1.0, 0.30, 0.10), smoothstep(0.35, 0.9, rate));
					vec3 hold_c = vec3(0.36, 0.21, 0.29);
					if (cb_mode == 1) {
						fast = mix(vec3(0.90, 0.78, 0.22), vec3(1.0, 0.95, 0.60), smoothstep(0.35, 0.9, rate));
						hold_c = vec3(0.20, 0.26, 0.46);
					} else if (cb_mode == 2) {
						fast = mix(vec3(0.95, 0.40, 0.48), vec3(1.0, 0.18, 0.28), smoothstep(0.35, 0.9, rate));
						hold_c = vec3(0.30, 0.30, 0.33);
					}
					vec3 fill = mix(hold_c, fast * 0.64, moving);
					col = mix(col, fill * shade, covered * mix(0.72, 0.80, moving));
					float edge_l = 1.0 - smoothstep(0.0, bw * 0.7 + aa * 1.5, abs(best_thr));
					col += fast * edge_l * (0.12 + 0.70 * moving) * (1.0 - step(0.997, max(inf_cov, max(s5.g, s5.a))));
					float near = smoothstep(-0.02, 0.0, best_thr) * (1.0 - smoothstep(0.05, 0.30, best_thr));
					float bph = best_thr * 26.0;
					// bands thinner than a few pixels would alias into crawling noise: fade them as they crowd
					float bfade = 1.0 - smoothstep(0.12, 0.35, fwidth(bph));
					float flow = smoothstep(0.80, 1.0, fract(bph - t * (0.25 + 1.6 * rate))) * bfade;
					col += fast * flow * near * moving * 0.85 * (1.0 - reduced_motion * 0.7);
					if (s4.b > 0.5) {
						float lane2 = 1.0 - smoothstep(0.0, bw * 0.6 + aa, abs(best_thr + bw * 2.4));
						col = mix(col, vec3(0.86, 0.88, 0.80), lane2 * 0.6);
					}
				}
				healthy_w = 0.22;
			} else if (map_mode == 1) {
				// REACH: dim ochre for a light touch, amber, then crimson for a country the plague has swept
				float reach = clamp(max(s0.a, s0.r + s0.g + s0.b), 0.0, 1.0);
				float lr = reach > 0.0001 ? clamp(log(1.0 + reach * 80.0) / log(81.0), 0.0, 1.0) : 0.0;
				if (lr > 0.01) {
					vec3 rc0 = vec3(0.46, 0.33, 0.15);
					vec3 rc1 = vec3(0.78, 0.43, 0.14);
					vec3 rc2 = vec3(0.58, 0.10, 0.12);
					if (cb_mode == 1) { rc0 = vec3(0.22, 0.30, 0.52); rc1 = vec3(0.16, 0.58, 0.62); rc2 = vec3(0.92, 0.86, 0.32); }
					else if (cb_mode == 2) { rc0 = vec3(0.45, 0.32, 0.36); rc1 = vec3(0.85, 0.35, 0.40); rc2 = vec3(0.78, 0.10, 0.16); }
					vec3 r_col = mix(rc0, rc1, smoothstep(0.0, 0.5, lr));
					r_col = mix(r_col, rc2, smoothstep(0.45, 1.0, lr));
					col = mix(col, r_col * shade, 0.34 + 0.44 * smoothstep(0.0, 0.35, lr));
				}
				healthy_w = 0.25;
			} else {
				// CURE: how hard each government is fighting back, slate to a clear cyan
				float response = clamp(s1.r, 0.0, 1.0);
				if (response > 0.01) {
					vec3 cc0 = vec3(0.15, 0.24, 0.30);
					vec3 cc1 = vec3(0.10, 0.40, 0.50);
					vec3 cc2 = vec3(0.17, 0.56, 0.66);
					if (cb_mode == 2) { cc0 = vec3(0.22, 0.24, 0.28); cc1 = vec3(0.50, 0.55, 0.62); cc2 = vec3(0.90, 0.92, 0.96); }
					vec3 resp_col = mix(cc0, cc1, smoothstep(0.0, 0.55, response));
					resp_col = mix(resp_col, cc2, smoothstep(0.55, 1.0, response));
					col = mix(col, resp_col * shade, 0.34 + 0.44 * smoothstep(0.0, 0.35, response));
				}
				healthy_w = 0.25;
			}
		}

		// --- Settlement lights ---
		float tw = 0.86 + 0.28 * vnoise(uv * vec2(900.0, 450.0) + vec2(t * 0.9, -t * 0.6));
		float share_l = clamp(s1.a, 0.0, 1.0);
		vec3 warm = vec3(1.00, 0.80, 0.52);
		// Colourblind colours keep the infection a pure, strong red; the healthy lights go paper-white instead
		// (red against warm yellow lights is what merges with red-green colour blindness)
		vec3 red = mix(vec3(1.00, 0.13, 0.09), vec3(1.0, 0.08, 0.10), high_contrast);
		vec3 cyan = vec3(0.55, 0.95, 1.00);
		// Infected towns stay lit on the ash until their own light goes out (light_alive), not all at once
		float inf_only = max(inf_w - cure_w, 0.0) * light_alive;
		float lights_c = lights * lights * (3.0 - 2.0 * lights); // crisper cores, softer halos
		// Pseudo-bloom: a wider, softer copy of the lights from a coarser mip level
		float halo_lod = clamp(log2(max(px, 0.25)) + 2.4, 0.0, 8.0);
		float halo = textureLod(pop_tex, uv, halo_lod).g;
		// Zoomed in past the atlas resolution: crisp procedural settlements so cities never go mushy
		// One town per atlas texel, drawn as an antialiased dot at least a pixel wide (brightness scaled down to
		// keep its energy) and only once its cell is ~2.5 px: the old 8192-wide lattice drew 0.1-0.3 px specks
		// that popped in and out of pixels and crawled while panning.
		float micro = 0.0;
		if (px < 0.62) {
			vec2 g = uv * vec2(4096.0, 2048.0);
			vec2 cell = floor(g);
			float h = hash21(cell + 17.0);
			if (h < dens * 0.80) {
				float mfw = px; // cells per screen pixel
				vec2 o = hash22(cell) - 0.5;
				float d = length(fract(g) - 0.5 - o * 0.2); // kept near the middle so the soft edge never meets the cell wall
				float mr = max(0.16, mfw * 0.60);
				micro = (1.0 - smoothstep(mr - mfw * 0.5, mr + mfw * 0.5, d)) * min(1.0, 0.0256 / (mr * mr) * 1.6)
					* (0.35 + 0.65 * hash21(cell * 1.7)) * (1.0 - smoothstep(0.40, 0.62, px));
			}
		}
		vec3 hot = mix(red * 0.75, vec3(1.0, 0.58, 0.32), clamp(lights_c * lights_c * 1.3, 0.0, 1.0) * (0.35 + 0.65 * fresh));
		hot *= 0.62 + 0.55 * fresh; // settled cities smoulder, newly infected ones flare
		// A failing light browns out and sputters: dimmer, oranger, dipping at its own irregular rhythm. Slow
		// (under ~3 dips a second) and out of step with its neighbours, so a dying region shimmers, never strobes;
		// with Reduced Motion it only dims.
		float l_flk = 1.0;
		if (light_fail > 0.001) {
			hot = mix(hot, vec3(0.80, 0.36, 0.12) * 0.72, light_fail * 0.75);
			float fl = vnoise(vec2(t * (1.4 + 1.4 * fract(l_hash * 17.3)) + l_hash * 53.0, l_hash * 91.0));
			float dip = smoothstep(0.80 - 0.40 * light_fail, 0.97 - 0.30 * light_fail, fl);
			l_flk = 1.0 - light_fail * 0.30 - dip * 0.80 * light_fail * (1.0 - reduce_flash) * clamp(2.4 - px, 0.35, 1.0);
		}
		// Towns the Cure has relit: warm (cool white in Colourblind Colours, well clear of the infection's red),
		// a touch brighter than before, with the sweep's cyan on them for a moment as they come back
		vec3 restored = mix(mix(light_tint, warm, 0.55) * light_gain, vec3(0.84, 0.95, 1.0), high_contrast);
		vec3 surge = mix(vec3(1.0, 0.70, 0.36), vec3(0.92, 0.98, 1.0), high_contrast);
		vec3 rest_c = mix(mix(restored * 0.92, surge * 1.6, relit_glow), cyan * 1.15, relit_cool * 0.75);
		// healthy and Cure-relit towns (soft-knee bloom below) / infected towns (full bloom)
		// Neighbourhood circuits retain their own lamp stock. The transition
		// to cool white is concentrated along the busiest modern arterials.
		float sodium_lamp = mix(.41,.12,sodium)*(1.-old_world)*(1.-high_contrast);
		float led = smoothstep(.36,.74,n1+.29*street)*sodium_lamp;
		vec3 lamp_stock = mix(light_tint,vec3(.686,.914,.994),led);
		lamp_stock *= mix(vec3(1.),vec3(1.062,.86,.68),sodium*(1.-high_contrast));
		vec3 lcol_h = lamp_stock * healthy_w * .683 * light_gain + rest_c * cure_w * cure_lit * .80;
		vec3 lcol = hot * inf_only * (0.55 + 0.65 * share_l) * tw * (0.45 + 0.55 * lights_c) * l_flk;
		float lmul = (1.0 - (1.0 - light_alive) * 0.985) // a light that has gone out leaves no glow
			* (1.0 - 0.82 * dayf); // city lights only really show at night
		// Economic collapse takes whole districts off the grid, even beyond
		// the ash. Adjacent generators share a slow rolling schedule. Recovery
		// relights these districts along with the return of the economy.
		float power = 1.;
		if (s6.a > 0.001 && (map_mode == 0 || observation == 2)) {
			vec2 area = uv * vec2(380.0,190.0) + vec2(n0,n1) * 0.55;
			float circuit = gnoise_w(area + float(idx), 380.0);
			float phase = sin(t * 0.29 + circuit * 12.5 + n0 * 3.0) * (1.0 - reduce_flash);
			float tier = clamp((circuit - 0.5) * 1.6 + 0.50 + phase * 0.085, 0.045, 0.955);
			float outage = smoothstep(tier - 0.044, tier + 0.044, s6.a);
			power = 1.-outage;
			if (map_mode == 0) {
				lmul *= 1.-outage*(.975-.23*cure_w);
				col *= 1.-.208*outage*(1.-dayf)*(1.-dead_w);
			}
		}
		// City blocks at close zoom: lit streets, some blocks glowing, sparkle along avenues
		float city = 0.0;
		if (blocks > 0.001) {
			// Streets lit along their length with one brightness per block (a per-pixel 24000-wide noise here
			// was pure sub-pixel sparkle), and only the odd block lit inside: half of them glowing fused a city
			// into one blown-out white blob.
			float spark = street * (0.70 + 0.30 * fract(bid * 13.7));
			float lit_blk = (1.0 - street) * step(0.86, bid) * 0.35 * max(lights, urban * 0.5);
			city = (spark * 0.80 + lit_blk) * blocks * (0.30 + 0.85 * max(lights, urban * 0.6));
			micro *= 1.0 - blocks;
		}
		// The pseudo-bloom halo fades as the real streets come in, or it fogs over the very detail it stands in for
		float lsum = mix(lights, lights_c, 0.6) + micro * (0.35 + 0.65 * dens) + halo * 0.30 * (1.0 - 0.6 * dz) + city * 0.75;
		// Highlight roll-off: past 0.6 the sum eases towards ~1.35 instead of climbing to 2+, so dense metros keep
		// their street pattern instead of clipping to a white disc
		float lsum_t = lsum < 0.6 ? lsum : 0.6 + 0.75 * (1.0 - exp(-(lsum - 0.6) / 0.75));
		// Bloom lifts healthy and recovered lights past white only in the brightest cores (soft knee). A flat x1.5
		// clipped every lit coast and metro (Lisbon-Porto, New York, Tokyo, a Cured Europe) into a featureless white
		// smear with a halo over the sea; this keeps their towns and streets while the cores still glow as before.
		// Infected lights keep the full gain.
		float knee_gain = 1.0 + (emissive_gain - 1.0) * smoothstep(0.80, 1.30, lsum_t);
		col += (lcol_h * knee_gain + lcol * emissive_gain) * lmul * lsum_t;
		// The sweep leaves warmth behind: a soft glow over the relit towns, strongest while they surge back
		if (cure_w > 0.01) {
			vec3 warm_g = mix(vec3(0.40, 0.21, 0.07), vec3(0.18, 0.22, 0.24), high_contrast);
			col += warm_g * halo * cure_w * (0.15 + 0.85 * relit_glow) * (1.0 - 0.8 * dayf);
		}
		// Where the lights have gone out only the odd survivor's light is left
		if (dead_w > 0.01 && map_mode == 0) {
			// a soft dot at least a pixel wide in a coarse cell (6000-wide single-cell specks were sub-pixel
			// and flickered as the map moved)
			vec2 sg = uv * vec2(2048.0, 1024.0);
			vec2 sc8 = floor(sg);
			float sfw = px * 0.5; // cells per screen pixel (derivatives are not taken inside the branch below)
			if (hash_cell(sc8) > 0.990) {
				float sr = max(0.10, sfw * 0.3);
				float sdd = length(fract(sg) - (0.42 + 0.16 * hash22(sc8 + 3.1)));
				float survivor = (1.0 - smoothstep(sr - sfw * 0.3, sr + sfw * 0.3, sdd)) * step(0.15, dens + lights) * (0.5 + 0.5 * vnoise(sc8 * 0.37 + t * 0.4));
				col += warm * survivor * dead_w * (1.0 - light_alive) * 0.75 * (1.0 - 0.82 * dayf) * (1.0 - step(0.9995, dead_frac)) * clamp((1.7 - px) / 0.6, 0.0, 1.0);
			}
		}
		col += vec3(0.06, 0.045, 0.03) * roads * healthy_w * 0.55 * (1.0 - 0.5 * dayf); // faint healthy transport grid
		col += mix(vec3(0.05, 0.10, 0.15), vec3(-0.035, -0.035, -0.040), old_world) * river_v * (0.6 + 0.6 * dayf) * (1.0 - dead_w * 0.7); // rivers (1919: inked darker lines, not modern blue)
		col += red * roads * ahead * 0.55 * tw;                   // contagion racing ahead along roads
		float ember_fl = 0.55 + 0.45 * vnoise(uv * vec2(1800.0, 900.0) + vec2(t * 2.2, t * 1.3));
		col += vec3(0.32, 0.08, 0.03) * (lights + micro * 0.5) * dead_w * 0.07 * ember_fl;   // smouldering embers in the dead
		// A light that has just gone out cools through orange to a dull red over the next stretch of the death front
		if (light_ember > 0.001) {
			float e_fl = 0.70 + 0.30 * vnoise(vec2(t * 1.3 + l_hash * 61.0, l_hash * 37.0)) * (1.0 - reduced_motion);
			vec3 e_col = mix(vec3(0.55, 0.10, 0.03), vec3(1.0, 0.40, 0.10), light_ember);
			col += e_col * light_ember * clamp(lights_c * 1.2 + micro * 0.6 + city * 0.5, 0.0, 1.0) * e_fl * (1.0 - 0.80 * dayf) * 0.55 * emissive_gain;
		}
		col += vec3(0.20, 0.23, 0.28) * lights_c * dead_w * 0.07 * (1.0 - dayf); // ghost of the cities that were there

		// Anarchy: city fires flicker and smoke drifts over the country
		float anarchy = step(0.5, s4.r) * float(map_mode == 0);
		if (anarchy > 0.0) {
			float flick = vnoise(uv * vec2(1100.0, 550.0) + vec2(t * 3.1, -t * 2.3));
			float fire = lights_c * smoothstep(0.45, 0.85, flick) * (1.0 - dead_w * 0.55) * (1.0 - cure_w) * (1.0 - smoothstep(0.75, 0.98, s0.g));
			col += vec3(1.0, 0.45, 0.12) * fire * 1.4;
			vec2 sq = vec2(uv.x * 2.0, uv.y) * 160.0 + vec2(t * 0.25, -t * 0.40);
			float smoke = smoothstep(0.45, 0.85, gnoise(sq) * 0.6 + gnoise(sq * 2.3 + 3.7) * 0.4) * (0.35 + 0.65 * dens);
			col = mix(col, vec3(0.17, 0.15, 0.14), smoke * 0.32 * (1.0 - reduced_motion * 0.5));
		}
		// Overwhelmed hospitals: a slow, uneasy red pulse over lit cities
		float strain = clamp(s4.g, 0.0, 1.0) * float(map_mode == 0) * (1.0 - dead_w);
		col += vec3(0.6, 0.06, 0.05) * lights_c * strain * (0.5 + 0.5 * sin(t * 2.0 + float(idx))) * 0.5;

		// --- Life inside an infected country ---
		if (map_mode == 0) {
			float infl = max(inf_w - dead_w, 0.0) * (1.0 - cure_w);
			if (infl > 0.01) {
				float settled = 1.0 - fresh;
				// Crimson miasma drifting slowly over the land
				vec2 mq = vec2(uv.x * 2.0, uv.y) * 85.0 + vec2(t * 0.030, -t * 0.018);
				float mia = smoothstep(0.48, 0.92, gnoise(mq) * 0.6 + gnoise(mq * 2.1 + 3.3) * 0.4);
				col += vec3(0.20, 0.018, 0.016) * mia * infl * (0.20 + 0.25 * settled);
				// Pulses flowing along the road and rail network, like a bloodstream
				float ph = gnoise(uv * vec2(420.0, 210.0)) * 18.0 + gnoise(uv * vec2(1300.0, 650.0)) * 4.0;
				float pulse = smoothstep(0.78, 1.0, 0.5 + 0.5 * sin(ph - t * 2.2));
				col += vec3(0.95, 0.14, 0.07) * roads * pulse * infl * (0.24 + 0.18 * fresh) * emissive_gain;
				// The whole country throbs very slightly, out of step with its neighbours
				col *= 1.0 + 0.05 * sin(t * 1.9 + float(idx) * 1.7) * infl * settled;
			}
			// --- Ruins: smoke from former cities, fires that die out with the last of the living ---
			if (dead_w > 0.01) {
				vec2 sq2 = vec2(uv.x * 2.0, uv.y) * 150.0 + vec2(t * 0.055, -t * 0.032);
				float plume = smoothstep(0.50, 0.92, gnoise(sq2) * 0.55 + gnoise(sq2 * 2.4 + 1.7) * 0.45);
				plume *= 0.25 + 0.75 * clamp(dens * 1.2 + lights, 0.0, 1.0);
				col = mix(col, vec3(0.095, 0.085, 0.082), plume * dead_w * 0.30);
				// Smoke columns: rise from the burnt cities and lean downwind, visible from mid zoom
				float src = textureLod(pop_tex, uv - vec2(0.0035, -0.0008), 3.2).g;
				vec2 sq3 = vec2(uv.x * 2.0, uv.y) * vec2(70.0, 240.0) - vec2(t * 0.05, -t * 0.012);
				float streak = gnoise(sq3) * 0.6 + gnoise(sq3 * 2.1 + 4.4) * 0.4;
				float column = smoothstep(0.42, 0.80, streak) * clamp(src * 2.4 + lights_soft * 0.8, 0.0, 1.0);
				vec3 smoke_c = mix(vec3(0.20, 0.185, 0.175), vec3(0.34, 0.31, 0.29), dayf);
				col = mix(col, smoke_c, column * dead_w * 0.42 * (1.0 - reduced_motion * 0.4));
				// Only a few blocks of the bigger towns burn at once, and they die down as the last people die
				// each fire is a soft blob in a coarse cell flickering on its own clock (a 3200-wide spatial noise
				// cut into 2400-wide cells made sub-pixel orange speckle at mid zoom)
				vec2 fg = uv * vec2(1200.0, 600.0);
				vec2 fcell = floor(fg);
				float fsel = step(0.86, hash21(fcell + floor(t * 0.05) * 7.3));
				float fblob = 1.0 - smoothstep(0.10, 0.48, length(fract(fg) - 0.5 - (hash22(fcell) - 0.5) * 0.35));
				float fh = hash21(fcell + 5.0);
				float flick = vnoise(vec2(t * 2.6 + fh * 40.0, fh * 71.0)) * 0.7 + vnoise(uv * vec2(900.0, 450.0) + t * 0.7) * 0.3;
				float alive_left = 1.0 - clamp(dead_frac, 0.0, 1.0);
				float burn = dead_w * smoothstep(0.35, 0.8, lights_c) * fsel * fblob * smoothstep(0.40, 0.85, flick) * (0.08 + 0.92 * alive_left * alive_left);
				col += vec3(1.0, 0.46, 0.13) * burn * 0.85 * emissive_gain;
				col += vec3(0.25, 0.08, 0.03) * burn * 0.6; // glow on the smoke above the fire
				// Embers: the scars breathe a faint orange where towns burned, dimming as the fires run out
				float scar = clamp(lights_soft * 1.6 + dens * 0.6, 0.0, 1.0);
				float breathe = 0.55 + 0.45 * gnoise(uv * vec2(700.0, 350.0) + vec2(t * 0.35, t * 0.21));
				col += vec3(0.55, 0.16, 0.05) * scar * scar * breathe * dead_w * (0.04 + 0.14 * alive_left) * emissive_gain;
			}
		}

		// Fronts
		vec3 front_col = mix(vec3(1.0, 0.20, 0.10), vec3(1.0, 0.55, 0.22), clamp(dens + lights, 0.0, 1.0));
		// a lit city the front is crossing flares warm; soft-capped so a big coastal city (Lisbon) can't
		// blow out into a white disc with a bloom halo the size of the country
		float flare = front_glow * lights_c * 1.6;
		col += vec3(1.0, 0.72, 0.48) * (flare / (1.0 + flare * 1.4)) * (1.0 - dead_w) * min(emissive_gain, 1.4);
		// rolled off above 0.6 so a front crossing a dense, lit region (the Low Countries, the Ruhr) stays an orange
		// band with towns in it instead of a solid cream-white stripe
		float fk = front_glow * (0.30 + 0.55 * dens + 0.6 * lights);
		fk = fk < 0.6 ? fk : 0.6 + 0.55 * (1.0 - exp(-(fk - 0.6) / 0.55));
		col += front_col * fk * (1.0 - dead_w) * mix(1.0, emissive_gain, 0.6);
		col += vec3(1.0, 0.48, 0.14) * dead_rim * 0.50 * mix(1.0, emissive_gain, 0.45);
		col += vec3(0.45, 0.96, 1.0) * cure_rim * (0.36 + 0.55 * dens + 0.55 * lights) * mix(1.0, emissive_gain, 0.35);

		// Arrival flash: brief bright lift, not a flat fill
		float flash = clamp(s1.b, 0.0, 1.0);
		if (flash > 0.01) {
			// carried by people: towns and roads light up, empty land only gets a faint warm lift
			col += vec3(0.55, 0.10, 0.06) * flash * (0.07 + 0.55 * dens + 0.30 * roads + 0.85 * lights);
		}

		// Twilight: a thin warm band along the terminator
		float twi = dayf * (1.0 - dayf) * 4.0;
		col += vec3(0.10, 0.045, 0.015) * twi * 0.22;
		col += terminator_glow(uv, 1.0);

		// --- Borders & coastlines ---
		float border = clamp(mask.g, 0.0, 1.0);
		if (vote_on) {
			// A crisp, antialiased line exactly where the vote changes hands between two countries
			float crisp_b = vote_runner > 0 ? 1.0 - smoothstep(max(fw_vm, 1e-4) * 0.7, max(fw_vm, 1e-4) * 1.9, vote_margin) : 0.0;
			border = mix(border, crisp_b * 0.95, clamp((hd_c - 0.15) / 0.35, 0.0, 1.0));
		}
		float coast = clamp(mask.r, 0.0, 1.0);
		if (dzc > 0.001) {
			// Crisp shoreline traced from the hi-res land edge
			float fw = max(fwidth(land_a), 0.0001);
			float coast_hi = 1.0 - smoothstep(fw * 0.6, fw * 2.2, abs(land_a - 0.5));
			coast = mix(coast, coast_hi * 0.85, dzc);
		}
		// 1919 draws its borders and coasts in faded brown ink, not the modern slate blue
		vec3 line_col = mix(mix(vec3(0.30, 0.37, 0.43), vec3(0.36, 0.30, 0.21), old_world), vec3(0.55, 0.16, 0.14), inf_w * (1.0 - dead_w));
		col = mix(col, line_col, border * 0.42);
		col = mix(col, mix(vec3(0.36, 0.46, 0.54), vec3(0.44, 0.37, 0.25), old_world), coast * 0.30);

		// --- What the government is doing, in one visual language ---
		if (map_mode == 0 || map_mode == 2) {
			// A band of constant on-screen width hugging the inside of the border: blurred border mask,
			// cut to a crisp-edged strip (no orange mush in far-off empty desert) and kept to this country
			float bandw = textureLod(border_mask_tex, uv, clamp(log2(max(px, 0.25)) + 1.6, 0.5, 4.0)).g;
			float bw2 = max(fwidth(bandw) * 1.2, 0.02);
			float bnd = smoothstep(0.20 - bw2, 0.20 + bw2, bandw) * (1.0 - border * 0.6);
			// A country that is (nearly) all dead has no government left to close borders or riot: without this
			// a dead world wore a glowing orange grid of tape and burning edges
			float alive_c = 1.0 - smoothstep(0.75, 0.98, s0.g);
			bnd *= alive_c;
			// Stripes pinned to the map (they slide with it when panning instead of swimming through it) at a
			// constant ~9 px on screen, antialiased
			// (from the map's on-screen size, not uv / fwidth(uv): fwidth's rounding error moved stripes by
			// pixels from one 2x2 quad to the next)
			vec2 mpx = globe_mode > 0.5 ? vec2(3072.0, 1536.0) : map_px;
			if (mpx.x < 1.0) mpx = vec2(4096.0, 2048.0) / px;
			float sp = uv.x * mpx.x + uv.y * mpx.y;
			// thin hairline stripes, packed a little closer up close (they read as heavy bars on a big screen)
			float s_close = 1.0 - smoothstep(0.35, 1.4, px);
			float s_per = mix(8.0, 6.0, s_close);
			float sdist = abs(fract(sp / s_per) - 0.5) * s_per * 0.7071; // px from the middle of a stripe
			float stripe = clamp(mix(1.15, 0.85, s_close) - sdist + 0.5, 0.0, 1.0);
			// Closed land borders / lockdown: amber hazard tape along the inside of the border.
			// Row 7.r packs steady closure (>= 0.75) + transient lockdown snap flash (0..0.45) with zero overlap.
			float closed_b = step(0.75, s7.r);
			float snap_f = clamp((s7.r - closed_b) / 0.45, 0.0, 1.0);
			float tape = max(closed_b, s7.g * 0.75);
			// Zoomed out, every closed country in the world wore a glowing amber outline: quieter there, full up close
			float tape_near = mix(0.55, 1.0, 1.0 - smoothstep(1.2, 2.4, px));
			if (tape > 0.01) {
				col = mix(col, vec3(0.95, 0.62, 0.12), bnd * stripe * tape * 0.34 * tape_near);
				col += vec3(0.32, 0.18, 0.03) * bnd * tape * 0.08 * tape_near;
			}
			// Transient border-lockdown snap pulse when a country slams shut (visible at world zoom)
			if (snap_f > 0.01) {
				float snap_edge = clamp(border + coast, 0.0, 1.0);
				float snap_pulse = 1.0 - 0.35 * (1.0 - reduce_flash) * (0.5 - 0.5 * sin(t * 14.0 + float(idx)));
				vec3 snap_col = mix(vec3(1.0, 0.56, 0.14), vec3(1.0, 0.24, 0.14), s7.b);
				col += snap_col * (bnd * 0.55 + snap_edge * 0.85) * snap_f * snap_pulse * mix(1.0, emissive_gain, 0.45);
			}
			// Strictest lockdown: the perimeter itself pulses red, slowly
			if (s7.b > 0.5) {
				col += vec3(0.85, 0.10, 0.07) * bnd * (0.5 + 0.5 * sin(t * 2.4 + float(idx))) * 0.48 * tape_near;
			}
			// Anarchy: the edge burns and flickers while living; once dead, a charred dark-crimson rim remains
			if (s4.r > 0.5) {
				float fl = vnoise(uv * vec2(900.0, 450.0) + vec2(t * 4.0, -t * 2.0));
				col += vec3(1.0, 0.42, 0.10) * bnd * smoothstep(0.55, 0.95, fl) * 0.60;
				float a_edge = clamp(border + coast, 0.0, 1.0);
				col = mix(col, vec3(0.42, 0.10, 0.08), a_edge * 0.42 * (1.0 - alive_c));
			}
			// The Cure rolling out: cyan bands sweep outward through the cured ground
			if (s7.a > 0.5 && cure_w > 0.01) {
				// three soft wavefronts ripple just behind the leading edge (not contour rings over the whole country)
				float behind = 1.0 - smoothstep(0.0, 0.15, cure_edge);
				float sweep = smoothstep(0.78, 1.0, fract(cure_edge * 22.0 - t * 0.95)) * behind;
				col += vec3(0.32, 0.88, 1.0) * sweep * cure_w * 0.34;
			}
		}
		// Summer dust haze over the Sahara and Arabia; heat haze where the shimmer is
		if (weather > 0.5) {
			float lond = uv.x * 360.0 - 180.0;
			float dust = clamp(degrees(sun_dec) / 23.4, 0.0, 1.0) * soft_box(lond, -15.0, 58.0, latd0, 14.0, 32.0, 6.0);
			col = mix(col, vec3(0.30, 0.22, 0.14) * (0.55 + 0.6 * dayf), dust * 0.12 * (0.6 + 0.4 * gnoise(uv * vec2(140.0, 70.0) + vec2(t * 0.01, 0.0))));
			col += vec3(0.05, 0.025, 0.0) * shimmer_w * 0.6;
		}

		// 1919: the land is the paper under the ink. A soft toe lifts only the darkest land (ash, old infection, the
		// night side) toward a warm paper tone, so a dead or dying continent stays a step above the umber sea;
		// brighter land is all but untouched. Hue-neutral enough that era_grade still tones it.
		if (old_world > 0.001) {
			float pl = dot(col, vec3(0.299, 0.587, 0.114));
			col += vec3(1.12, 0.96, 0.72) * 0.060 * exp(-pl / 0.10) * old_world;
		}

		// Infrastructure instruments. Keep the outbreak fronts and country
		// outline visible above the faded ground. City and road layers here
		// come from the atlas, not a decorative grid of random dots.
		if (observation >= 2) {
			float roadwork = max(roads,max(street,urban*.48));
			float shield = clamp(max(cure_rim,front_glow)+coast*.42+border*.36,.0,.85);
			vec3 baseplate = col*(.78+.22*shield);
			if (observation == 2) {
				float feed = power * (1.-smoothstep(.79,1.,s0.g));
				vec3 bronze = cb_mode == 0 ? vec3(1.,.45,.165) : vec3(.99,.786,.148);
				vec3 cable = mix(bronze,vec3(.26,.857,.937),feed);
				vec3 field = mix(vec3(.31,.129,.066),vec3(.047,.17,.225),feed);
				float streetlamp = (.11*lights_soft+.248*roadwork+.21*lights)*(.46+.54*feed);
				col = baseplate+field*(.29+.254*dens)+cable*streetlamp;
			} else {
				float held = max(step(.75,s7.r),s7.g);
				vec3 way = mix(vec3(.434,.88,.785),vec3(.996,.623,.197),held);
				col = baseplate + way*(.312*roadwork+.132*lights_soft)*(.34+.66*power);
			}
		}
		// Hover & selection: outline only, so the infection state stays readable
		float sel_hov = s1.g;
		float edge = clamp(border + coast, 0.0, 1.0);
		if (sel_hov > 0.75) {
			float pulse = 0.85 + 0.15 * sin(t * 3.2);
			col += vec3(0.03, 0.035, 0.04);
			// Selected: a crisp bone outline with a faint inner wash, not a glaring white wall
			col += vec3(0.010, 0.010, 0.009) * (1.0 - edge);
			col = mix(col, vec3(0.96, 0.92, 0.85), clamp(edge * 1.25 * pulse, 0.0, 0.85));
		} else if (sel_hov > 0.25) {
			col += vec3(0.018, 0.017, 0.016); // hovered country lifts a little
			col = mix(col, vec3(0.92, 0.86, 0.74), clamp(edge * 1.15, 0.0, 0.75));
		}

		// Smooth shoreline from the filtered land mask
		if (land_a < 0.62) {
			col = mix(ocean_color(uv, t, px), col, smoothstep(0.30, 0.62, land_a));
		}
		col = apply_clouds(col, uv, t, px);
		col += polar_air(uv, t) * (1.0 - 0.8 * max(inf_w, cure_w));
		col *= 1.0 + 0.22 * replay_lift;
		col = era_grade(col, uv) * vignette(SCREEN_UV) * map_brightness;
		col = max(col + dither8(FRAGCOORD.xy), vec3(0.0));
		COLOR = vec4(linear_out > 0.5 ? to_linear(col) : col, 1.0);
	}
}
