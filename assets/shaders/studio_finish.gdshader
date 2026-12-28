shader_type spatial;
render_mode cull_disabled;

uniform float time = 0.0;
uniform float light = 1.0;
uniform float calm = 0.0;
uniform float signal = 1.0;
uniform float night = 0.0;
uniform vec3 accent : source_color;
varying vec3 coord;
varying vec3 shade;
varying flat int medium;

void vertex() {
	coord = VERTEX;
	shade = pow(max(COLOR.rgb,vec3(.0003)),vec3(2.2));
	medium = int(UV2.x+.5);
}

float salt(vec2 uv) {
	vec3 p = fract(vec3(uv.xyx)*vec3(.131,.213,.091));
	p += dot(p,p.yzx+19.19);
	return fract((p.x+p.y)*p.z);
}

void fragment(){
	vec3 color = shade;
	vec3 output_light = vec3(0.0);
	float rough = .69;
	float metal = .0;
	vec2 pos = vec2(coord.x+coord.z*.507,coord.y - coord.z*.761);
	float age = salt(floor(pos * 526.0));
	float grain = (age-.5)*.10;
	if (medium == 1) {
		// Waxed wood.
		float knots = sin(13.*pos.x + 2.*sin(pos.y*35.));
		float flow = sin(318.*pos.y + 1.97*knots+ .5*sin(203.*pos.x));
		color *= .98 + .183*flow + .24*grain;
		rough = .37 + .2*age;
	} else if (medium == 2) {
		// Smoked glass. Emissive soft boxes reflect in the rim.
		rough = coord.y < -.29 ? .426 : .313;
		metal = .33;
		float fresnel = pow(1.-clamp(dot(NORMAL,VIEW),.0,1.),4.);
		output_light = (color+.02) * (.29 + .51*fresnel) * (.33+.67*light);
	} else if (medium == 3 || medium == 6) {
		float power = light * (medium==6 ? .29 : 1.);
		output_light = color * (1.46+UV2.y)*power;
		color *= .35;
		rough = .48;
	} else if (medium == 4) {
		output_light = mix(vec3(.021,.009,.007),accent,light) * (1.4 + .2*UV.y);
		color *= .12;
	} else if (medium == 5) {
		// Rows of return monitors. The number still lit follows the desk.
		float row = floor(UV.y*17.);
		float editor = salt(vec2(row,UV2.y));
		float crawl = fract(time*.046*calm + UV.x*.213 + UV2.y);
		float shift = step(UV.x,editor*.81+.17);
		vec3 base = color * (.28+.55*UV.y);
		vec3 ticker = mix(color*.63,accent*1.53,step(.76,editor));
		float r = step(fract(UV.y*17.),.37) * step(.15,editor) * shift;
		float alive = step(fract(UV2.y), signal);
		output_light = mix(base, ticker, r) * (.62+.3*step(crawl,.04)) * light * alive;
		color *= .036;
	} else if (medium == 10) {
		metal = .59;
		rough = .277 + grain;
		output_light = color * (.14+ .06*age) * (.28+.72*light);
	} else if (medium == 16) {
		// Windows on a city several blocks below.
		vec2 count = vec2(8.,26.);
		vec2 tile = floor(UV * count);
		vec2 grid = fract(UV * count);
		float lamp = salt(tile + vec2(UV2.y*71.,0.));
		float energy = (.4 + .41*lamp)*night;
		output_light = mix(vec3(.96,.53,.23),vec3(.46,.83,.93),step(.65,lamp))
			* energy * step(lamp,.34*signal + .084) * step(grid.x,.71)*step(grid.y,.537);
		color *= .27;
	} else if (medium == 20) {
		// Printers' galleys and sheets laid out in columns.
		float line = floor(UV.y*37.);
		vec2 cell = fract(UV*vec2(3.,37.));
		float indent = .61+.345*salt(vec2(line,floor(UV.x*3.)));
		// Soften thin horizontal rules in a raking lens instead of moiré.
		float fade = 1.-smoothstep(.18,.78,fwidth(UV.y)*37.);
		float mask = step(.08,cell.x)*step(cell.x,indent)*step(cell.y,.53);
		mask *= step(.04,UV.y)*step(UV.y,.9);
		float column = step(.052,cell.x)*step(cell.x,.916)*step(.067,UV.y)*step(UV.y,.882);
		float banner = step(.878,UV.y)*step(UV.y,.922)*step(.026,UV.x)*step(UV.x,.92);
		color *= 1.-mix(.42*column,mask,fade)*.61;
		color *= 1.-banner*.48;
	}
	ALBEDO = color*(.98+grain);
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = medium == 2 ? .107 : .437;
	EMISSION = output_light;
}
