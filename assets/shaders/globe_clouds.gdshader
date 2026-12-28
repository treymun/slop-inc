shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;

uniform vec3 sun_dir = vec3(0.6, 0.35, 0.72);
uniform float sun_dec = 0.;
uniform float daylight = 1.;
uniform float weather = 1.;
uniform vec4 storms[4];
uniform float opacity = 1.;
uniform float contrast = 0.;
uniform float old_world = 0.;
uniform float time_sec = 0.;
uniform bool detailed = true;
uniform bool lightning = true;

#include "res://assets/shaders/world_front.gdshaderinc"

varying vec3 shell;

void vertex() {
	shell = VERTEX;
}

void fragment() {
	vec3 pos = normalize(shell);
	vec3 centre = (VIEW_MATRIX * MODEL_MATRIX * vec4(.0,.0,.0,1.)).xyz;
	vec3 normal = normalize(VERTEX - centre);
	float facing = clamp(dot(normal,normalize(-VERTEX)),.0,1.);
	float lat = asin(clamp(pos.y,-1.,1.));
	float lon = atan(pos.x,pos.z);
	vec2 uv = vec2(lon/6.28318530718+.5,(82.5-degrees(lat))/139.);
	float close_view = 1. - smoothstep(1.40, 2.55, length(centre));
	float polar_fade = 1.-smoothstep(1.34,1.57,abs(lat));
	float altitude = dot(normal,sun_dir);
	float incidence = smoothstep(-.193,.364,altitude)*daylight;
	float burning = (1.-smoothstep(.012,.214,abs(altitude+.042)))*daylight;
	vec2 bands = cloud_climate(uv);
	vec2 warp = cloud_warp(uv);
	float cover = cloud_density(uv,time_sec,warp,bands.x,1.);
	if (cover < .012 || opacity < .001) discard;

	// Sample toward the upper sun-facing edge for a narrow rim and into
	// its shadow for cooler bottoms. The elevated deck has real parallax.
	vec3 local_sun = transpose(mat3(VIEW_MATRIX*MODEL_MATRIX))*sun_dir;
	vec3 east = vec3(cos(lon),.0,-sin(lon));
	vec3 south = cross(east,pos);
	vec2 shade_dir = vec2(dot(east,local_sun),dot(south,local_sun));
	vec2 heading = shade_dir*vec2(.0024/max(cos(lat),.31),.0061);
	float over = cloud_density(uv+heading,time_sec,warp,bands.x,.0);
	float crest = clamp((cover-over)*1.25,-1.,1.);
	float rim = smoothstep(.04,.71,cover)*(1.-smoothstep(.12,.85,over));
	float fibre = .0;
	if (detailed) {
		vec2 w = uv*vec2(936.,539.)+warp*37.;
		fibre = gnoise_w(w+vec2(w.y*.21-time_sec*.131,time_sec*.023),936.)-.5;
		if (close_view > .003) {
			// Cumulus tufts cut the leading edge. Finer lanes shear off
			// downwind. Both close over a full turn at the date line.
			vec2 p = uv*vec2(1872.,1021.) + warp*73.;
			p += vec2(.93*fibre-time_sec*.189, -.79*fibre+time_sec*.051);
			float drift = gnoise_w(p + vec2(p.y*.26,.0),1872.) - .5;
			float wisps = gnoise_w(2.*p + vec2(-.54*p.y,drift*1.63),3744.) - .5;
			float grain = fibre*.83 + drift*.61 + wisps*.32;
			float broken = clamp(cover + grain*min(.87,cover*2.82),.0,1.);
			cover = mix(cover,broken,close_view);
			fibre = mix(fibre,grain,close_view);
			crest = clamp(crest+close_view*(.34*drift+.59*grain),-1.,1.);
		}
	}
	float clarity = (.944+.41*crest+.54*fibre-.42*bands.y);
	vec3 silver = vec3(.68,.813,1.)*max(clarity,.049);
	silver += vec3(1.,.95,.81)*rim*.56;
	vec3 night = vec3(.005,.012,.024)*(.83+.43*crest+.61*fibre);
	vec3 lit = mix(night,silver,incidence);
	vec3 twilight = mix(vec3(.085,.028,.033),vec3(1.,.391,.089),smoothstep(-.68,.33,crest));
	lit = mix(lit,twilight*max(.13,.62+.46*fibre+.17*crest),burning*.83);
	lit *= mix(vec3(1.),vec3(.94,.66,.354),old_world*.88);

	// Short muted glows diffuse through a single distant storm. No
	// full-screen flashes. Suppressed by either accessibility setting.
	if (lightning && cover > .52 && incidence < .6) {
		vec2 cell = uv * vec2(58.,29.);
		float cycle = fract(time_sec*.084+hash_cell(floor(cell)));
		float pulse = 1.-smoothstep(.0,.052,abs(cycle-.5));
		vec2 r = fract(cell)-.5;
		lit += vec3(.089,.16,.283)*pulse*exp(-dot(r,r)*24.)*smoothstep(.50,.98,cover);
	}
	float path = .32+.233*pow(1.-facing,2.);
	float alpha = (1.-exp(-cover*path))*opacity*polar_fade;
	alpha *= (1.-.39*contrast)*(observation == 0 ? 1. : (observation == 1 ? .72 : .14));
	ALBEDO = lit;
	ALPHA = clamp(alpha,.0,.8);
}

