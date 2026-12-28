shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled;

// Additive band of air just inside the globe's limb. The shell is 5.5% bigger than the globe, so the globe's
// silhouette sits at ndv ~0.32 on it. The normal is rebuilt exactly per pixel from the shell's centre (the
// mesh's interpolated normals drew concentric steps).
// Out in space (past the silhouette) the shell draws nothing: the 3D view's background is transparent, and an
// additive pass there still wrote full alpha, so the shell covered the star layer's own halo with an opaque
// ring that faded to a black seam at its rim (the "thick ring" round the globe). The star layer (GlobeView)
// draws the glow out in space.

uniform vec3 glow_color : source_color = vec3(0.30, 0.48, 0.70);
uniform float strength = 0.9;
uniform vec3 sun_dir = vec3(0.6, 0.35, 0.72);
uniform float daylight = 1.0;

void fragment() {
	vec3 centre = (VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 n = normalize(VERTEX - centre);
	float ndv = clamp(dot(n, normalize(-VERTEX)), 0.0, 1.0);
	const float SIL = 0.318;
	if (ndv < SIL) {
		discard;
	}
	float g = 1.0 - smoothstep(SIL, 0.42, ndv);          // over the planet: a thin band of air at the edge
	float mu = dot(n, sun_dir);
	float facing = daylight * smoothstep(-0.22, 0.54, mu);
	float sunset = daylight * (1.0 - smoothstep(0.02, 0.17, abs(mu)));
	// Grazing light illuminates individual optical layers. The narrow
	// top blue band stays lit past sunset as the lower haze goes amber.
	float height = clamp((ndv-SIL)*9.804,.0,1.);
	vec3 low = glow_color*(.116+.55*facing)+vec3(.198,.064,.021)*sunset;
	vec3 top = glow_color*(.24+1.1*facing)+vec3(.104,.151,.246)*sunset;
	float thread = exp(-abs(height-.173)*26.);
	vec3 high = top*(.51+.56*thread);
	ALBEDO = mix(high,low,smoothstep(.15,.72,height))*g*strength;
}
