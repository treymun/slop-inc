shader_type spatial;
render_mode cull_disabled;
uniform vec3 cloth : source_color;
uniform vec3 accent : source_color;
uniform int cut;
varying vec3 p;

void vertex(){
	p = VERTEX;
}

void fragment(){
	float h = -p.y;
	float x = abs(p.x);
	vec3 dye = cloth;
	vec2 thread = vec2(p.x + p.z*.675, p.y + p.z*.274);
	float textile = .974 + .012*sin(890.*thread.x+23.*thread.y) + .018*sin(904.3*thread.y);
	// Soft drag from the side seams to the buttons, with a darker warp
	// where the cloth turns towards the underarm.
	float body = 1.-smoothstep(.123,.163,x);
	float seam = x - .01;
	float tension = sin(160.*h - 39.*x + 4.2*sin(40.*x-17.*p.z));
	float tuck = smoothstep(.176,.259,h) * (1.-smoothstep(.009,.141,x));
	float cuff = smoothstep(.188,.226,p.z);
	float trim = 1.-smoothstep(.0,.002,abs(seam));
	if (cut==1) {
		float lapel = max(h-.296,abs(x-(h*-.39+.128))-.017);
		dye = mix(cloth,accent,1.-smoothstep(-.001,.001,lapel));
		dye = mix(dye,cloth*.572,trim);
		dye *= .89 + .117*smoothstep(.08,.12,x);
	} else if (cut==2) {
		float check = .83+.133*smoothstep(.48,.52,fract(29.*thread.x))+.078*smoothstep(.61,.64,fract(31.*thread.y));
		dye *= check;
		dye = mix(dye,accent,.15*cuff+.56*trim);
	} else {
		dye *= 1.-.47*smoothstep(.161,.179,x);
		dye = mix(dye,accent,trim);
		dye = mix(dye,cloth*.56,cuff);
	}
	// A narrow placket and brass fasteners catch the fill.
	float post = length(vec2(p.x-.006,mod(h+.024,.047)-.0235));
	float buttons = (1.-smoothstep(.003,.0042,post)) * step(cut==1 ? .297 : .264,h) * step(.0,p.z);
	dye = mix(dye, vec3(.27,.17,.08),buttons);
	float fold = sin(188.*h+4.*sin(x*39.+p.z*34.));
	float gathering = smoothstep(.253,.407,h) * smoothstep(.041,.122,x);
	dye *= 1. + gathering * .095 * fold + tuck*.077*tension;
	dye *= .79+.21*body+.14*smoothstep(.156,.205,x);
	float seam_edge = 1.-smoothstep(.0006,.0016,abs(abs(seam)-.0023));
	dye *= 1. - .201*seam_edge*smoothstep(.245,.271,h);
	float top_stitch = smoothstep(.38,.62,sin(1540.*h));
	dye += accent * seam_edge * top_stitch * .08 * smoothstep(.245,.271,h);
	ALBEDO = dye*textile*COLOR.rgb;
	SPECULAR = .192;
	ROUGHNESS = .73;
	RIM = .13;
	RIM_TINT = .7;
}
