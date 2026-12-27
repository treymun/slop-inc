shader_type spatial;
render_mode unshaded, cull_back;

// Wraps the live 2D map (rendered into a SubViewport) onto a sphere.
// Longitude/latitude come from the object-space position so there is no UV seam to fight.

uniform sampler2D map_tex : source_color, filter_linear, repeat_enable;
uniform vec3 sun_dir = vec3(0.6, 0.35, 0.72);
uniform float daylight = 1.0;
uniform float lat_max = 82.5;
uniform float lat_span = 139.0;
uniform float old_world = 0.0; // 1919: polar seas and the air at the limb in the old map's faded browns, not modern blue

varying vec3 local_pos;

// Wraps east-west (the map is continuous across the date line), never north-south (that would pull in the other pole)
vec3 map_tap(vec2 p) {
	return texture(map_tex, vec2(p.x, clamp(p.y, 0.001, 0.999))).rgb;
}

float flake(vec2 p) {
	p = fract(p*vec2(127.13,318.89));
	p += dot(p,p+31.9);
	return fract(p.x*p.y);
}

float pack(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f*f*(3.0-2.0*f);
	return mix(mix(flake(i),flake(i+vec2(1,0)),f.x),mix(flake(i+vec2(0,1)),flake(i+1.0),f.x),f.y);
}

// Project on the pole's tangent plane. Repeating a clamped row here made
// coastlines and towns smear towards a single point as the globe spun.
vec3 polar_sea(vec3 p, float noon) {
	vec2 xy = p.xz;
	float fracture = pack(xy*41.0)*0.48 + pack(xy*113.0)*0.28 + pack(xy*291.0)*0.17 + pack(xy*567.0)*0.07;
	float rim = pack(xy*8.0)+0.54*fracture;
	float cap = p.y>0.0 ? smoothstep(0.968,1.001,p.y+0.031*(rim-0.58)) :
		smoothstep(0.90,0.95,-p.y+0.10*(rim-0.72));
	float floe = smoothstep(0.31,0.53,fracture*0.41+cap);
	vec3 water = mix(vec3(0.003,0.010,0.021),vec3(0.012,0.010,0.008),old_world);
	vec3 ice = mix(vec3(0.14,0.23,0.34),vec3(0.28,0.225,0.141),old_world);
	return mix(water,ice*(0.35+fracture),floe)*(0.32+0.68*noon);
}

void vertex() {
	local_pos = VERTEX;
}

void fragment() {
	vec3 p = normalize(local_pos);
	float lat = asin(clamp(p.y, -1.0, 1.0));
	float lon = atan(p.x, p.z);
	float u = lon / 6.28318530718 + 0.5;
	float v = (lat_max - degrees(lat)) / lat_span;

	// Seam-safe gradients: pick whichever of u / fract(u + 0.5) is continuous here
	float u2 = fract(u + 0.5);
	vec2 du_a = vec2(dFdx(u), dFdy(u));
	vec2 du_b = vec2(dFdx(u2), dFdy(u2));
	vec2 du = (length(du_a) <= length(du_b)) ? du_a : du_b;
	vec2 dv = vec2(dFdx(v), dFdy(v));

	// The map texture has no mipmaps (it is redrawn every frame), so where the sphere squeezes several map
	// texels into one pixel (everywhere but the middle of the disc, and the whole limb) a single tap aliased:
	// coastlines crawled and city lights sparkled as the globe turned. Four rotated-grid taps spread over the
	// pixel's footprint there (one tap when the map is magnified, where it is not needed).
	vec2 uvc = vec2(u, clamp(v, 0.001, 0.999));
	vec2 gx = vec2(du.x, dv.x);
	vec2 gy = vec2(du.y, dv.y);
	vec2 tsz = vec2(textureSize(map_tex, 0));
	float foot = max(length(gx * tsz), length(gy * tsz)); // map texels per screen pixel
	vec3 edge;
	if (foot > 1.15) {
		edge = (map_tap(uvc + gx * 0.125 + gy * 0.375) + map_tap(uvc - gx * 0.125 - gy * 0.375)
			+ map_tap(uvc + gx * 0.375 - gy * 0.125) + map_tap(uvc - gx * 0.375 + gy * 0.125)) * 0.25;
	} else {
		edge = map_tap(uvc);
	}
	// Day and night come from the map texture itself (driven by the game clock)
	vec3 gc = (VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float ndv = clamp(dot(normalize(VERTEX - gc), normalize(-VERTEX)), 0.0, 1.0); // exact, no mesh facets
	float mu = dot(normalize(VERTEX - gc), sun_dir);
	float noon = smoothstep(-0.22, 0.54, mu) * daylight;
	vec3 col = edge;
	if (v < 0.015 || v > 0.998) {
		float cap = max(1.0-smoothstep(-0.002,0.015,v), smoothstep(0.998,1.009,v));
		col = mix(edge, polar_sea(p, noon), cap);
	}
	col *= mix(0.62, 1.0, smoothstep(0.0, 0.55, ndv));
	float dusk = (1.0 - smoothstep(0.015, 0.20, abs(mu))) * daylight;
	vec3 haze = mix(vec3(0.105, 0.26, 0.58), vec3(0.34, 0.26, 0.16), old_world);
	vec3 scatter = haze * (0.08 + 0.95 * noon) + vec3(0.70, 0.21, 0.06) * dusk;
	float depth = 1.0 - ndv;
	col += scatter * (0.22 * depth * depth * depth + 0.78 * pow(depth, 10.0));
	col += mix(vec3(0.48, 0.77, 1.0), vec3(0.80, 0.65, 0.45), old_world) * pow(depth, 24.0) * noon * 0.64;
	ALBEDO = col;
}
