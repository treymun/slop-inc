shader_type canvas_item;

// The OGV is a transfer of the recording. This pass models the machine
// reproducing it. Everything advances on its playhead, including grain.
global uniform float hdr_2d;
uniform int medium = 0; // VHS, film, phone, CCTV, stream
uniform float revision = 0.0;
uniform float cue_time = 0.0;
uniform float frame_rate = 30.0;
uniform float print_seed = 0.0;
uniform float duration = 0.0;
uniform float strain_at = -12.0;
uniform float grab_at = -12.0;
uniform float unravel_at = -12.0;
uniform float loss_at = -12.0;
uniform float flare_at = -12.0;
uniform vec2 press_at = vec2(-12.0);
uniform vec2 print_joins = vec2(-12.0);
uniform vec2 extra_joins = vec2(-12.0);
uniform int handling = 0;
uniform float kick_at = -12.0;
uniform float pickup = 0.0;
uniform vec4 thread_map = vec4(0.104, 0.32, 0.107, 0.184);
uniform float wear = 1.0;
uniform float edge_flare = 0.85;
uniform float power = 1.0;
uniform float static_amt = 0.0;
uniform float crop = 0.0;
uniform float motion = 1.0;
uniform float scan = 1.0;
uniform sampler2D osd_tex : source_color, filter_nearest;
uniform float osd_on = 0.0;

vec3 to_signal(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 hi = 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055;
	return mix(hi, c * 12.92, step(c, vec3(0.0031308)));
}
vec3 to_linear(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 hi = pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4));
	return mix(hi, c / 12.92, step(c, vec3(0.04045)));
}

float roll(vec2 p) {
	p = fract(p * vec2(443.897, 441.423));
	p += dot(p, p.yx + 19.19);
	return fract((p.x + p.y) * p.x);
}
float bell(float p) {
	return exp(-p*p);
}

// Short groups of lost horizontal samples recur in one scan. Smooth the
// edges between neighbouring values without softening the next scan line.
float dropout(float x, float line) {
	float x0 = floor(x);
	return mix(roll(vec2(x0, line)), roll(vec2(x0 + 1.0, line)), fract(x));
}

void fragment() {
	bool vhs = medium == 0;
	bool film = medium == 1;
	vec2 pc = UV - 0.5;
	float gate = motion * step(8.0, revision);
	float t = cue_time * motion;
	float f = floor(t * frame_rate + 0.02);
	float s = f + print_seed;
	vec2 pix = floor(UV * vec2(960.0, 720.0));
	vec2 uv = 0.5 + pc * (1.0 - crop);
	float tail = 0.0;
	float seat = 0.0;
	float opening = 0.0;
	float unwind = 0.0;
	float contact = 0.0;
	float grab = 0.0;
	float seam = 0.0;
	float loss = 0.0;
	float edge = 1.0;
	float noise = roll(pix + s);
	float lines = 1.0 - smoothstep(0.30, 0.52, fwidth(UV.y) * 180.0);
	if (film) {
		// Registration pin play. Random offsets are shared across an entire
		// exposure at 18 Hz. No scrolling or free-running lamp when paused.
		tail = bell((t - duration + 0.16) / 0.19);
		// The pressure pad rides over a real join and seats the next frame.
		vec2 cue = f - print_joins;
		seat = bell(cue.x / 0.75) + bell(cue.y / 0.75);
		seat -= 0.30 * (bell((cue.x - 1.0) / 0.90) + bell((cue.y - 1.0) / 0.90));
		cue = f - extra_joins;
		seat += bell(cue.x / 0.75) + bell(cue.y / 0.75);
		seat -= 0.30 * (bell((cue.x - 1.0) / 0.90) + bell((cue.y - 1.0) / 0.90));
		seat += 0.70 * bell((t - kick_at) / 0.087) + 1.52 * bell((t - grab_at) / 0.11);
		vec2 weave = vec2(1.31 * sin(f * 0.39 + print_seed), 1.47 * sin(0.26 * f));
		weave += (vec2(roll(vec2(s, 4.5)), roll(vec2(3.7, s))) - 0.5) * vec2(2.0, 2.28);
		weave += vec2(1.67, 4.84) * seat;
		uv -= (weave * wear + vec2(0.0, tail * 2.25)) * gate / vec2(960.0, 720.0);
	} else if (vhs) {
		// A tracking band moves through the field at the head switch. Keep
		// the larger loss of vertical sync for a specifically authored tail.
		uv += pc * dot(pc, pc) * 0.034;
		opening = bell((t - 0.086) / thread_map.w) * pickup * gate;
		float strain = bell((t - strain_at) / 0.10) * gate;
		float nudge = bell((t - kick_at) / 0.093) * gate;
		if (grab_at >= 0.0) grab = clamp((t - grab_at) / 0.31, 0.0, 1.0) * gate;
		if (unravel_at >= 0.0) unwind = clamp((t - unravel_at) / 0.47, 0.0, 1.0) * gate;
		if (loss_at >= 0.0) loss = clamp((t - loss_at + 0.03333) / 0.16, 0.0, 1.0) * gate;
		// Different mechanisms lose sync in different parts of the field.
		// Protect the camera burn at the foot of the playback window.
		float pickup_band = bell((UV.y - thread_map.x - thread_map.y * t) / thread_map.z) * opening;
		float guard = thread_map.x < 0.5 ? (0.344 - UV.y) / 0.071 : (0.831 - UV.y) / 0.052;
		contact = 1.37 * pickup_band * clamp(guard, 0.0, 1.0);
		contact += 0.57 * strain * bell((UV.y - 0.66 + 0.56 * (t - strain_at)) / 0.052);
		contact += 0.41 * nudge * bell((UV.y - 0.34 - 0.63 * (t - kick_at)) / 0.069);
		contact += 0.43 * unwind * bell((UV.y - 1.0 + 0.218 * unwind) / 0.043) * (1.0 - grab);
		contact += (0.95 * grab - 0.48 * loss) * bell((UV.y - 0.795 + 0.51 * grab) / 0.085);
		float jitter = (roll(vec2(s, pix.y)) - 0.5) * 1.49 + 0.84 * sin(UV.y * 11.0 + t * 1.7);
		jitter += contact * (9.3 + (roll(vec2(pix.y, s + 3.12)) - 0.5) * 25.1);
		jitter += 10.0 * clamp((UV.y - 0.978) / 0.022, 0.0, 1.0) * sin(f * 0.4 + UV.y * 112.0);
		jitter += grab * 12.5 * sin(UV.y * 5.0 + f);
		jitter += nudge * (5.2 + 3.4 * sin(UV.y * 5.0 + f * 0.31));
		uv.x += jitter * (gate * wear / 960.0);
		uv.y += 0.257 * grab * grab + 0.041 * loss;
		if (grab > 0.0) {
			seam = 1.0 - smoothstep(0.0045, 0.006, abs(uv.y - 1.0));
			uv.y = fract(uv.y);
		}
		uv = vec2(0.5) + (uv - vec2(0.5)) / vec2(mix(0.35, 1.0, smoothstep(0.0, 0.25, power)), max(power, 0.006));
		edge = 1.0 - smoothstep(0.49, 0.50, max(abs(pc.x), abs(pc.y)));
		edge *= step(0.0, uv.y) * step(uv.y, 1.0);
	} else if (medium == 2) {
		// Rolling readout, with no tube lines over a digital recording.
		uv.x -= 0.00375 * gate * pc.y * bell((t - flare_at) / 0.17);
	}
	// Optical imperfections from the original stock. They disappear
	// completely with either reduced-motion or light-sensitivity mode.
	if (handling == 1) {
		uv.x += gate * (1.08 * sin(uv.y * 61.0 + t * 6.1) + 0.57 * sin(uv.y * 119.0 - t * 3.7)) / 960.0;
	} else if (handling == 2) {
		uv.x += gate * 3.75 * sin(uv.y * 8.4 + t * 2.7) * (0.57 + 0.33 * sin(1.71 * t)) / 960.0;
	} else if (handling == 3) {
		uv -= (uv - 0.5) * (0.031 * gate * pow(abs(sin(t * 5.4)), 8.0));
	}
	uv = clamp(uv, vec2(0.001), vec2(0.999));
	vec3 col = texture(TEXTURE, uv).rgb;
	if (handling == 4) {
		col *= 1.0 + 0.06 * gate * bell((t - 0.47 * duration) / 0.20);
	}
	if (osd_on > 0.5) {
		// A campaign clock is a signal recorded before the deck plays it.
		// Its glyphs follow the same misregistration as the image.
		vec2 tap = vec2(1.0/960.0, 0.0);
		vec4 o = texture(osd_tex, uv) * 0.76 + (texture(osd_tex, uv + tap) + texture(osd_tex, uv - tap)) * 0.12;
		col = col * (1.0 - o.a * 0.94) + o.rgb * 0.94;
	}
	if (film && revision >= 8.0) {
		col = to_signal(col);
		float press = bell((t - press_at.x) / 0.064) + bell((t - press_at.y) / 0.064);
		float lamp = 0.013 * sin(f * 0.79) + (roll(vec2(s, 1.82)) - 0.5) * 0.04 + 0.055 * press;
		float fine = (noise - 0.5) * 0.100;
		float coarse = (roll(floor(pix * 0.5) + s) - 0.5) * 0.055;
		float clumps = (roll(floor(pix * 0.2) + s) - 0.5) * 0.031;
		float stock = clamp(dot(col, vec3(0.299, 0.587, 0.114)) * 6.71, 0.0, 1.0);
		vec2 lamp_spot = (pc - vec2(0.49, 0.22)) * vec2(10.0, 3.25);
		float leak = exp(-dot(lamp_spot, lamp_spot)) * (edge_flare * bell(t / 0.14) + tail + 0.23 * press);
		float veil = (bell(t / 0.14) * 0.045 + max(0.0, seat) * 0.0147) * gate;
		float radius_sq = dot(pc, pc);
		float corners = max(0.60, 1.0 - 2.23 * radius_sq * radius_sq);
		col = (col * (1.0 + lamp * gate) + veil) * corners;
		col += (fine + coarse + clumps) * stock * (0.68 + 0.32 * wear) * mix(0.45, 1.0, gate);
		col += vec3(0.302, 0.153, 0.039) * leak * gate;
		col = to_linear(clamp(col, vec3(0.0), vec3(1.0)));
	} else if (vhs) {
		col = to_signal(col);
		float luma = dot(col, vec3(0.299, 0.587, 0.114));
		float field = 0.030 * sin((UV.y * 720.0 - 0.5) * 1.570796) * lines;
		float hum = 0.052 * bell((fract(UV.y - t * 0.115) - 0.51) / 0.092) * motion;
		col = mix(col, vec3(luma), 0.65 * unwind);
		col *= (1.0 + (field - 0.021) * scan) * (1.0 - hum * scan) * (1.0 - 0.156 * grab);
		// Residual low-frequency colour-under crosstalk is most apparent
		// in a dark wall. Keep the timer and faces out of the colour bands.
		float drift = sin(31.4 * UV.y + t * 0.77) + 0.45 * sin(57.6 * UV.y - t * 1.44);
		float shadow = 1.0 - smoothstep(0.14, 0.55, luma);
		col += drift * shadow * gate * wear * vec3(0.0131, -0.00686, 0.022);
		col *= 1.0 - 0.98 * loss;
		float snow = (noise - 0.5) * (0.0557 * gate + 0.448 * grab) + 0.047 * grab;
		if (contact > 0.001) {
			// Keep the argument small enough to retain fractional precision
			// on the last scans of a long recording.
			float specks = 0.72 * dropout(UV.x * 30.0 - 0.5, pix.y + mod(17.0 * s, 263.0));
			specks += 0.28 * dropout(UV.x * 87.0 - 0.5, pix.y - mod(7.0 * s, 347.0));
			float threshold = 0.655 - 0.09 * opening - 0.07 * grab;
			snow += contact * (0.812 * clamp((specks - threshold) * 5.0, 0.0, 1.0) - 0.055);
		}
		snow -= grab * seam * 0.60;
		col += snow * wear * (1.0 - 0.58 * loss * loss);
		col = mix(col, vec3(noise * 0.9, noise * 0.95, noise), static_amt * motion);
		col = to_linear(clamp(col, vec3(0.0), vec3(1.0))) * edge;
	}
	COLOR = vec4(col, COLOR.a);
}
