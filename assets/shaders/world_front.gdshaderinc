// One deterministic pressure field for the moving orbit shell, the flat
// chart and WorldConditions.sky(). Its clock belongs to the campaign.
uniform float campaign_days = 0.0;
uniform int observation = 0; // 0 disease chart, 1 weather, 2 services, 3 traffic

float front_field(vec2 uv) {
	float q = uv.x * 6.28318530718;
	float v = uv.y * 3.14159265359;
	float a = q*4.-v*6.-campaign_days*.187+sin(v*3.+campaign_days*.067)*1.8;
	float b = q*9.+v*11.-campaign_days*.323+sin(a)*1.4;
	float c = q*17.-v*14.-campaign_days*.519;
	return clamp(.394+.338*sin(a)+.239*cos(b)+.158*cos(c),.0,1.);
}
float hash_cell(vec2 c) {
	return fract(sin(dot(c, vec2(12.9898, 78.233)) + dot(c, vec2(0.3183, 0.1789)) * 17.0) * 43758.5453);
}

// Gradient noise whose lattice wraps every `per` cells in x. With p.x = uv.x * per (+ any y shear or offset) it
// joins up across the date line, so the globe shows no seam. Used for the fields big enough to show one:
// weather, swell, sea ice and the 1919 paper toning.
// Gradients from hash_cell: hash21 has only 100 distinct values on whole-number cells, repeating every 10, so
// neighbouring gradients lined up and big, slow fields (the weather) showed straight cell-edge cut-offs
vec2 grad2w(vec2 i) {
	// Unit gradients at a uniform random angle. (A trig-free random vector from hash22 was tried: no measurable
	// saving, and its longer gradients folded the clouds' domain warp into combed, curtain-like streaks.)
	float a = hash_cell(i) * 6.2831853;
	return vec2(cos(a), sin(a));
}

float gnoise_w(vec2 p, float per) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float x0 = mod(i.x, per);
	float x1 = mod(i.x + 1.0, per);
	float n00 = dot(grad2w(vec2(x0, i.y)), f);
	float n10 = dot(grad2w(vec2(x1, i.y)), f - vec2(1.0, 0.0));
	float n01 = dot(grad2w(vec2(x0, i.y + 1.0)), f - vec2(0.0, 1.0));
	float n11 = dot(grad2w(vec2(x1, i.y + 1.0)), f - vec2(1.0, 1.0));
	return 0.5 + 0.7 * mix(mix(n00, n10, u.x), mix(n01, n11, u.x), u.y);
}

float soft_box(float x, float x0, float x1, float y, float y0, float y1, float f) {
	return smoothstep(x0 - f, x0 + f, x) * (1.0 - smoothstep(x1 - f, x1 + f, x))
		* smoothstep(y0 - f, y0 + f, y) * (1.0 - smoothstep(y1 - f, y1 + f, y));
}

// Climatological cloud cover (x): the tropical rain belt follows the sun, storm tracks sit at mid latitudes,
// subtropical deserts stay clear, and monsoons switch on in their season. y: how deep into its wet season a
// monsoon region is (0..1): darker, rain-laden cloud there. Once per pixel (both fields are continental in scale,
// so the cloud's shadow tap shares them); the regions are shared by the two.
vec2 cloud_climate(vec2 uv) {
	float lat = 82.5 - uv.y * 139.0;
	float lon = uv.x * 360.0 - 180.0;
	float dec = degrees(sun_dec);
	float itcz = dec * 0.55 + 3.0;
	float belt = exp(-pow((lat - itcz) / 7.5, 2.0));
	float track_n = exp(-pow((lat - (54.0 + dec * 0.25)) / 11.0, 2.0));
	float track_s = exp(-pow((lat + 52.0 - dec * 0.15) / 10.0, 2.0));
	float desert = exp(-pow((abs(lat) - 24.0) / 7.0, 2.0));
	float sum = clamp(dec / 23.4, 0.0, 1.0);
	float win = clamp(-dec / 23.4, 0.0, 1.0);
	float m_in = soft_box(lon, 68.0, 100.0, lat, 8.0, 28.0, 5.0);   // India
	float m_ea = soft_box(lon, 100.0, 125.0, lat, 5.0, 25.0, 5.0);  // East Asia
	float m_wa = soft_box(lon, -17.0, 20.0, lat, 4.0, 15.0, 4.0);   // West Africa
	float m_mx = soft_box(lon, -110.0, -95.0, lat, 15.0, 30.0, 4.0); // Mexico
	float w_am = soft_box(lon, -72.0, -40.0, lat, -22.0, 2.0, 5.0); // Amazon
	float w_au = soft_box(lon, 112.0, 150.0, lat, -20.0, -8.0, 4.0); // northern Australia
	float w_af = soft_box(lon, 18.0, 40.0, lat, -20.0, -2.0, 4.0);  // southern Africa
	float monsoon = sum * (m_in + m_ea * 0.8 + m_wa * 0.7 + m_mx * 0.5);
	float wet_s = win * (w_am + w_au * 0.8 + w_af * 0.7);
	float cov = clamp(0.42 + 0.45 * belt + 0.38 * max(track_n, track_s) - 0.40 * desert + 0.42 * monsoon + 0.36 * wet_s, 0.0, 1.2);
	float mw = clamp(sum * (m_in + m_ea * 0.8 + m_wa * 0.7) + win * (w_am * 0.7 + w_au * 0.8), 0.0, 1.0);
	float front = front_field(uv);
	return vec2(clamp(.51*cov+.92*front-.157,.0,1.03), mw*(.21+.79*front));
}

// Domain warp: bends the noise so clouds stream and swirl instead of sitting on a grid. Computed once per pixel
// and shared by the cloud and its shadow tap (0.015 warp cells apart: the same warp to the eye).
vec2 cloud_warp(vec2 uv) {
	vec2 q = vec2(uv.x * 12.0, uv.y * 7.0);
	// +-0.5 cells: at +-0.8 the warp's stretch passed 1 where the noise was steep, so it folded over and the fine
	// octaves came out as combed, fingerprint-like streaks (worst over the tropical Atlantic)
	return vec2(gnoise_w(q * 0.5 + vec2(0.0, 1.7), 6.0), gnoise_w(q * 0.5 + vec2(3.0, 8.3), 6.0)) * 1.0 - 0.5;
}

// cov: cloud_climate().x. fine 0: only the two broad octaves (the shadow tap, which only needs the cloud's body)
float cloud_density(vec2 uv, float t, vec2 warp, float cov, float fine) {
	// Every octave's lattice period across the map is a whole number (12, 24, 60, 132 cells; the y shear keeps
	// it), so the weather joins up at the date line on the globe. Cells are a little wider than tall: weather
	// streams along the latitudes.
	vec2 q = vec2(uv.x * 12.0, uv.y * 7.0) + warp;
	vec2 drift = vec2(t * 0.010, t * 0.002);
	vec2 q2 = vec2(q.x * 2.0 + q.y * 0.55, q.y * 2.1);
	vec2 q3 = vec2(q.x * 5.0 - q.y * 1.3, q.y * 4.9);
	vec2 q4 = vec2(q.x * 11.0 + q.y * 2.3, q.y * 10.6);
	float n = gnoise_w(q + drift, 12.0) * 0.55 + gnoise_w(q2 + drift * 1.6 + vec2(0.0, 4.1), 24.0) * 0.30;
	n += (fine > 0.5 ? gnoise_w(q3 - drift * 0.7 + vec2(0.0, 9.3), 60.0) : 0.5) * 0.15;
	// Fine detail eats into the edges: billows and ragged margins instead of soft-edged smudges
	float det = fine > 0.5 ? gnoise_w(q4 + drift * 2.4 + vec2(0.0, 2.9), 132.0) : 0.5;
	n += (det - 0.5) * .181;
	if (fine > .5 && cov > .18 && n > .26) {
		float tuft = gnoise_w(vec2(q.x*42.0-q.y*11.0,q.y*53.)-drift*3.7,504.);
		n += (tuft-.5)*.14;
		det += .66*(tuft-.5);
	}
	float d;
	if (weather > 0.5) {
		// Capped, and textured inside by the detail octave: the wettest regions (a monsoon, the Congo in its wet
		// season) went to one flat overcast sheet that read as a pale smudge over the land
		float lo = 0.722 - min(cov, .986) * .372;
		d = smoothstep(lo, lo + 0.12, n) * (0.78 + 0.22 * smoothstep(0.30, 0.70, det));
		// Cyclones: banded spirals around a clear eye, turning the right way for their hemisphere
		for (int i = 0; i < 4; i++) {
			vec4 sm = storms[i];
			if (sm.w <= 0.001) continue;
			vec2 dv = vec2(fract(uv.x - sm.x + 0.5) - 0.5, uv.y - sm.y) * vec2(2.0, 1.0); // wraps at the date line
			float r = length(dv) / max(sm.z, 0.001);
			if (r > 2.2) continue;
			float hemi = sm.y < 0.5935 ? 1.0 : -1.0; // equator at uv.y = 82.5 / 139
			float ang = atan(dv.y, dv.x) * hemi;
			// The cloud's own noise bends and breaks the arms: a pure sine spiral read as evenly combed stripes
			float arms = 0.5 + 0.5 * sin(ang * 2.0 + log(r + 0.04) * 6.0 + (n - 0.5) * 4.5 + t * 0.6 * hemi);
			arms = smoothstep(0.10, 0.90, arms) * (0.55 + 0.45 * smoothstep(0.25, 0.75, det));
			float body = exp(-r * r * 1.7) * (0.50 + 0.50 * arms) * (0.62 + 0.38 * n);
			float eye = smoothstep(0.06, 0.16, r);
			d = max(d, clamp(body * 1.5 * sm.w, 0.0, 1.0) * eye);
		}
	} else {
		float lat = abs(uv.y - 0.42) * 2.0;
		float band = 0.80 + 0.20 * smoothstep(0.15, 0.55, lat);
		d = smoothstep(0.52, 0.74, n * band);
	}
	return d;
}

