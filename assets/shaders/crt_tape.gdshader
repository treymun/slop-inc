shader_type canvas_item;
// 1 when the 2D canvas is HDR (desktop); 0 on the web build, where colours stay sRGB (GameState sets it)
global uniform float hdr_2d;

// The found-footage symptom tapes play on a small CRT: barrel curve, scanlines, phosphor glow, a
// soft vignette, channel-change static and the classic power-on / power-off line.

uniform float static_amt = 0.0;  // 0..1 noise burst while a tape is being swapped
uniform float power = 1.0;       // 0 = off (a thin bright line), 1 = full picture
uniform float curve = 0.10;
uniform float crop = 0.0;        // 1919: zoom into the picture so the camcorder date stamp is cut off
uniform float motion = 1.0;      // 0 with Reduced Motion (no rolling hum bar)
uniform float scan = 1.0;        // scanline + hum strength (0 for the 1919 films: projected film, not a TV)
// Off: in the HDR 2D canvas Godot already hands video frames to the shader in linear space, so
// converting again would darken the tape (measured: 33 vs 86 mean brightness). Kept as a switch.
uniform float linear_out = 0.0;
// The camcorder clock for the event tapes (TapeMonitor draws the campaign date into a 480x360 overlay): sampled
// through the same curve and phosphor bleed as the picture, so it sits on the tape like the burned-in stamps.
uniform sampler2D osd_tex : source_color, filter_nearest;
uniform float osd_on = 0.0;

vec3 to_linear(vec3 c) {
	if (hdr_2d < 0.5) return c;
	vec3 lo = c / 12.92;
	vec3 hi = pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4));
	return mix(hi, lo, step(c, vec3(0.04045)));
}

float hash(vec2 p) {
	p = fract(p * vec2(443.897, 441.423));
	p += dot(p, p.yx + 19.19);
	return fract((p.x + p.y) * p.x);
}

void fragment() {
	vec2 c = UV - 0.5;
	float r2 = dot(c, c);
	vec2 uv = 0.5 + c * (1.0 + curve * r2) * (1.0 - crop);
	// power line: squash the picture to a bright horizontal line
	float sy = max(power, 0.006);
	vec2 puv = vec2(0.5 + (uv.x - 0.5) / mix(0.35, 1.0, smoothstep(0.0, 0.25, power)), 0.5 + (uv.y - 0.5) / sy);
	float inside = step(0.0, puv.x) * step(puv.x, 1.0) * step(0.0, puv.y) * step(puv.y, 1.0);
	vec3 col = texture(TEXTURE, clamp(puv, 0.0, 1.0)).rgb;
	// phosphor bleed: a little of the neighbours horizontally
	vec2 px = TEXTURE_PIXEL_SIZE;
	col = col * 0.7 + 0.15 * texture(TEXTURE, clamp(puv + vec2(px.x, 0.0), 0.0, 1.0)).rgb
		+ 0.15 * texture(TEXTURE, clamp(puv - vec2(px.x * 1.5, 0.0), 0.0, 1.0)).rgb;
	if (osd_on > 0.5) {
		// transparent texels are (0, 0, 0, 0), so the blur of rgb stays premultiplied
		vec4 o = texture(osd_tex, clamp(puv, 0.0, 1.0)) * 0.7
			+ 0.15 * texture(osd_tex, clamp(puv + vec2(px.x, 0.0), 0.0, 1.0))
			+ 0.15 * texture(osd_tex, clamp(puv - vec2(px.x * 1.5, 0.0), 0.0, 1.0));
		col = col * (1.0 - o.a * 0.94) + o.rgb * 0.94;
	}
	// scanlines + slow rolling hum bar
	float lines = mix(1.0, 0.84 + 0.16 * sin(puv.y * 3.14159 * 360.0), scan);
	float hum = 1.0 - 0.06 * motion * scan * smoothstep(0.0, 0.08, abs(fract(puv.y - TIME * 0.11) - 0.5) - 0.42);
	col *= lines * hum;
	// channel-change static
	float n = hash(floor(UV * vec2(240.0, 180.0)) + floor(TIME * 60.0));
	col = mix(col, vec3(n) * vec3(0.9, 0.95, 1.0), static_amt * (0.75 + 0.25 * n));
	// warm-up glow while powering on
	col += vec3(0.9, 0.95, 1.0) * (1.0 - smoothstep(0.0, 0.6, power)) * 0.24;
	// vignette + glass edge
	col *= (1.0 - smoothstep(0.16, 0.5, r2) * 0.21) * 1.08;
	float edge = smoothstep(0.485, 0.5, max(abs(c.x), abs(c.y)));
	col *= inside * (1.0 - edge);
	float a = COLOR.a;
	COLOR = vec4(linear_out > 0.5 ? to_linear(col) : col, a);
}
