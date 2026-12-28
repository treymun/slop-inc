shader_type spatial;
render_mode unshaded, cull_back;

// Wraps the live 2D map (rendered into a SubViewport) onto a sphere.
// Longitude/latitude come from the object-space position so there is no UV seam to fight.

uniform sampler2D map_tex : source_color, filter_linear, repeat_enable;
uniform sampler2D relief_tex : filter_linear_mipmap, repeat_enable;
uniform bool aurora = true;
uniform vec4 atlas_window = vec4(0.,0.,1.,1.);
uniform vec3 sun_dir = vec3(0.6, 0.35, 0.72);
uniform float daylight = 1.0;
uniform float lat_max = 82.5;
uniform float lat_span = 139.0;
uniform float old_world = 0.0; // 1919: polar seas and the air at the limb in the old map's faded browns, not modern blue
uniform bool folding = false;
uniform float fold = 1.0;
uniform vec2 map_center = vec2(.5,.44);
uniform vec2 map_span = vec2(3.,1.5);
uniform float season = .0;
uniform float clock = .0;

varying vec3 local_pos;

// Wraps east-west (the map is continuous across the date line), never north-south (that would pull in the other pole)
vec3 map_tap(vec2 p) {
	vec2 at = vec2(fract(p.x - atlas_window.x), p.y - atlas_window.y) / atlas_window.zw;
	return texture(map_tex, vec2(at.x, clamp(at.y, .001, .999))).rgb;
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
	float cap = p.y>0.0 ? smoothstep(0.968,1.001,p.y+0.031*(rim-0.58)-season*.037) :
		smoothstep(0.90,0.95,-p.y+0.10*(rim-0.72)+season*.028);
	float floe = smoothstep(0.31,0.53,fracture*0.41+cap);
	float shelf=smoothstep(.253,.617,fracture+.037*pack(xy*647.));
	float lead=1.-smoothstep(.003,.016+length(fwidth(xy))*.78,abs(fracture-.394));
	floe*=1.-lead*.44;
	vec3 water = mix(vec3(0.003,0.010,0.021),vec3(0.012,0.010,0.008),old_world);
	vec3 ice = mix(vec3(0.317,0.444,0.55),vec3(0.28,0.225,0.141),old_world);
	return mix(water*(.621+.88*shelf),ice*(.231+fracture+.31*shelf),floe)*(.114+.886*noon);
}

void vertex() {
	local_pos = VERTEX;
	if (folding) {
		// Roll the whole UV grid around the observer. Longitude wraps
		// opposite the flat camera so the Pacific does not tear on zoom.
		float lon=(UV.x+map_center.x-1.)*6.28318530718;
		float lat=radians(mix(lat_max-UV.y*lat_span,90.-UV.y*180.,fold));
		vec2 planar=(UV-vec2(.5,map_center.y))*map_span*vec2(1.,-1.);
		vec3 p=vec3(cos(lat)*sin(lon),sin(lat),cos(lat)*cos(lon));
		vec3 plane=transpose(mat3(MODEL_MATRIX))*vec3(planar,.0);
		vec3 curl=transpose(mat3(MODEL_MATRIX))*vec3(.0,.0,-.229*pow(abs(2.*UV.x-1.),2.)*sin(3.14159*fold));
		VERTEX=mix(plane,p,fold)+curl;
		local_pos=p;
	}
	// A modest vertical exaggeration below the cloud deck. Reconstruct
	// longitude from the sphere so neither mesh needs special UVs.
	vec3 radial=normalize(local_pos);
	vec2 grid=vec2(atan(radial.x,radial.z)/6.28318530718+.5,
		(lat_max-degrees(asin(clamp(radial.y,-1.,1.))))/lat_span);
	float h=textureLod(relief_tex,clamp(grid,vec2(.0),vec2(1.)),2.12).g;
	float coast=smoothstep(.0,.01,grid.y)*(1.-smoothstep(.99,1.,grid.y));
	VERTEX+=radial*(.0071*pow(max(h-.063,.0),1.47)*fold*coast);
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
	vec2 tsz = vec2(textureSize(map_tex, 0)) / atlas_window.zw;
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
	if (folding) {
		// Until the two edges meet, points beyond the future horizon
		// still face us. Use the tangent of the folding sheet so these
		// areas do not inherit the limb's brightness or a flat blue wedge.
		vec3 local_n = normalize(cross(dFdx(VERTEX),dFdy(VERTEX)));
		float sheet = abs(dot(local_n,normalize(-VERTEX)));
		ndv = mix(sheet,ndv,smoothstep(.87,1.,fold));
	}
	float mu = dot(normalize(VERTEX - gc), sun_dir);
	float noon = smoothstep(-0.22, 0.54, mu) * daylight;
	vec3 col = edge;
	if (v < 0.015 || v > 0.998) {
		float cap = max(1.0-smoothstep(-0.002,0.015,v), smoothstep(0.998,1.009,v));
		col = mix(edge, polar_sea(p, noon), cap*smoothstep(.0,.16,fold));
	}
	float roundness=smoothstep(.39,.966,fold);
	col *= mix(1.,mix(0.72, 1.0, smoothstep(0.0, 0.55, ndv)),roundness);
	float dusk = (1.0 - smoothstep(0.015, 0.20, abs(mu))) * daylight;
	vec3 haze = mix(vec3(0.099,0.293,0.694), vec3(0.34,0.26,0.16), old_world);
	// Optical path through two thin shells. Short blue wavelengths
	// extinguish first. The warm terminator belongs to the sun, not the eye.
	float path=sqrt(ndv*ndv+.033)-ndv;
	vec3 beta=mix(vec3(.239,.584,1.223),vec3(.73,.59,.39),old_world);
	vec3 view_transmission=exp(-path*beta*1.423);
	vec3 solar_transmission=exp(-beta*max(.0,.17-mu)*5.173);
	float phase=dot(normalize(-VERTEX),sun_dir);
	float ray=.75*(1.+phase*phase);
	float g=.701;
	float mie=(1.-g*g)/pow(max(.001,1.+g*g+2.*phase*g),1.5);
	vec3 inscatter=(1.-view_transmission)*(ray*solar_transmission+.101*mie);
	col*=mix(vec3(1.),view_transmission,roundness);
	col+=inscatter*roundness*(.023+.748*noon);
	vec3 scatter=haze*(.072+.788*noon)+mix(vec3(1.,.277,.059),vec3(.82,.347,.141),old_world)*dusk;
	float depth = 1.0 - ndv;
	col+=roundness*scatter*(.317*pow(depth,3.81)+.883*pow(depth,13.));
	col+=roundness*mix(vec3(.557,.828,1.),vec3(.8,.65,.45),old_world)*pow(depth,27.)*noon*.67;
	col+=roundness*vec3(.89,.294,.061)*dusk*pow(depth,6.)*.463;
	// In polar night, magnetic curtains are visible above the southern
	// ice shelf. Tangent coordinates keep them continuous at the seam.
	if (aurora && old_world < .5 && p.y < -.806 && mu < -.091) {
		float bend=cos(lon*2.-.31)*.096+.014*sin(lon*11.-clock*.19);
		float v0=length(p.xz)+bend;
		float wave=sin(lon*7.+sin(lon*3.)+.13*clock)*.036;
		float y=(v0-.36+wave)*56.;
		float curtain=exp(-abs(y)*1.03)+.57*exp(-abs(y-1.9)*1.27);
		float threads=.73+.4*pack(p.xz*132.+vec2(clock*.118,.0));
		float horizon=(1.-smoothstep(-.54,-.09,mu))*roundness;
		col+=mix(vec3(.006,.143,.084),vec3(.079,.021,.09),smoothstep(.0,1.51,y))*curtain*threads*horizon;
	}
	ALBEDO = col;
}
