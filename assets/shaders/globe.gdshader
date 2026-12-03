shader_type spatial;
render_mode unshaded, cull_back;

// Wraps the live 2D map (rendered into a SubViewport) onto a sphere.
// Longitude/latitude come from the object-space position so there is no UV seam to fight.

uniform sampler2D map_tex : source_color, filter_linear, repeat_enable;
uniform vec3 sun_dir = vec3(0.6, 0.35, 0.72);
uniform float lat_max = 82.5;
uniform float lat_span = 139.0;
uniform float old_world = 0.0; // 1919: polar seas and the air at the limb in the old map's faded browns, not modern blue

varying vec3 local_pos;

// Wraps east-west (the map is continuous across the date line), never north-south (that would pull in the other pole)
vec3 map_tap(vec2 p) {
	return texture(map_tex, vec2(p.x, clamp(p.y, 0.001, 0.999))).rgb;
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

	// Past the map's latitude range, keep sampling its edge row and fade it into polar sea and ice,
	// so there is no hard cap line at 82.5N / 56.5S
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
	vec3 col = edge;
	if (v < 0.0) {
		vec3 arctic = mix(vec3(0.034, 0.060, 0.090), vec3(0.040, 0.039, 0.035), old_world)
			+ mix(vec3(0.05, 0.06, 0.07), vec3(0.07, 0.06, 0.045), old_world) * smoothstep(0.97, 1.0, p.y);
		col = mix(edge, arctic, smoothstep(0.0, 0.04, -v));
	} else if (v > 1.0) {
		vec3 south = mix(mix(vec3(0.030, 0.058, 0.090), vec3(0.038, 0.037, 0.033), old_world),
			mix(vec3(0.20, 0.21, 0.23), vec3(0.24, 0.21, 0.16), old_world), smoothstep(-0.86, -0.95, p.y));
		col = mix(edge, south, smoothstep(0.0, 0.05, v - 1.0));
	}

	// Day and night come from the map texture itself (driven by the game clock)
	// Limb darkening for roundness
	vec3 gc = (VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float ndv = clamp(dot(normalize(VERTEX - gc), normalize(-VERTEX)), 0.0, 1.0); // exact, no mesh facets
	col *= mix(0.62, 1.0, smoothstep(0.0, 0.55, ndv));
	// A faint blue haze thickening toward the limb, like looking through more air
	col = mix(col, mix(vec3(0.10, 0.18, 0.28), vec3(0.20, 0.16, 0.10), old_world), pow(1.0 - ndv, 3.0) * 0.22);
	// The last sliver before the edge is lit air, so the limb meets the halo outside without a dark seam
	col = mix(col, mix(vec3(0.22, 0.38, 0.62), vec3(0.44, 0.35, 0.21), old_world), pow(1.0 - ndv, 11.0) * 0.70);
	ALBEDO = col;
}
