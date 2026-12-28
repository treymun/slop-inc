shader_type canvas_item;
render_mode unshaded;

// The camera in a live edition. This material is never applied to source
// recordings or UI. Text and the transport keep their full resolution.
uniform float elapsed;
uniform int generation;
uniform float loss;
uniform float speckle;
uniform float action;
uniform float noise_time;
uniform float frame_id;
uniform float hdr;
uniform float mute;

float dice(vec2 p){
	vec3 q = fract(vec3(p.xyx) * vec3(.1031,.11369,.0973));
	q += dot(q,q.yzx + 33.33);
	return fract((q.x+q.y)*q.z);
}
float bar(vec2 p, vec2 lo, vec2 hi){
	return smoothstep(lo.x,hi.x,p.x) * smoothstep(lo.y,hi.y,p.y);
}

void fragment(){
	float raw_t = noise_time+31.53*frame_id;
	float field = floor(raw_t * (generation==0 ? 17. : 29.97));
	float spin = dice(vec2(field,172.));
	float grain = dice(floor(UV/TEXTURE_PIXEL_SIZE)+vec2(field*.15,47.*spin))-.5;
	vec2 p = UV;
	vec2 q = p-.5;
	float contrast = 1.;
	float power = 1.;
	float tear = 0.;
	float decay = 0.;
	float warm = 0.;
	float hand = 0.;
	float dirt = .0;
	float rim = dot(q,q);
	float bump = action * (1.-mute);
	if (generation==0){
		vec2 weave = vec2(spin-.5,sin(.537*field)*.63 + .19*grain);
		p += weave*bump*(.0031+.005*loss);
		p += q*rim*.034;
		float rt = floor(raw_t*2.);
		float stain = .13+.741*dice(vec2(rt,53.));
		float gate = pow(max(.0,1.-abs(UV.x-stain)*428.),2.)
			*smoothstep(.69,.981,dice(vec2(rt+3.,437.)));
		float thread = .078+.321*dice(vec2(floor(raw_t*.763),91.));
		float x = p.x + .0031*sin(field*.183+.543*p.y)+.003*dice(vec2(field,51.));
		gate += max(1.-548.*abs(x-thread),.0)*.47;
		vec2 tick = vec2(p*vec2(72.,43.)) + vec2(7.31*field,.5*field);
		float grit = step(.9988,dice(floor(tick))) * (1.-smoothstep(.013,.237,length(fract(tick)-.5)));
		dirt = ((.097+loss*.123)*gate + .28*grit) * speckle;
		warm = pow(smoothstep(.31,.548,abs(q.x-.021)),2.)*(.52+.35*sin(raw_t*.67))*speckle;
		power = .968 + (spin-.5)*.038*bump;
		contrast = 1.093;
	}else if(generation==1){
		float line = smoothstep(.45,.99,sin(p.y*1932.+field*.03))*.017;
		float slice = dice(vec2(floor(p.y*211.),floor(raw_t*5.)));
		float cut = step(.91,slice) * loss;
		tear = cut*.017*bump;
		p.x += tear*(slice-.923)*14.;
		power = 1.023 - line*speckle;
		contrast = 1.035;
	}else{
		float tick = floor(raw_t*4.);
		vec2 grid = vec2(64.,36.);
		vec2 tile = floor(p*grid);
		float miss = step(1.-loss*.073,dice(tile+tick));
		float slip = dice(vec2(tile.y+19.,tick))-.5;
		decay = loss * (.14+miss*.72);
		hand = (.0016 + .003*loss)*bump;
		p += vec2(sin(1.11*elapsed),cos(1.74*elapsed))*hand;
		p = mix(p,(floor(p*grid*2.)+.5)/grid/2.,decay*bump);
		p.x += .018*miss*slip*bump;
		p += q*rim*.028;
		contrast = 1.046;
	}
	vec3 c = texture(TEXTURE,clamp(p,vec2(.0001),vec2(.9999))).rgb;
	c = mix(c,pow(max(c,vec3(.0)),vec3(.45455)),hdr);
	float dark = 1.-.648*rim;
	float l = dot(c,vec3(.266,.647,.087));
	if(generation==0){
		vec3 duo = mix(vec3(.074,.064,.055),vec3(1.11,.968,.778),l);
		c = mix(duo,c,.107);
		c += vec3(.45,.153,.075)*warm + dirt;
		c += grain*speckle*(.075+.026*loss);
		dark = 1.-.767*smoothstep(.139,.668,rim);
		dark *= .26+.74*bar(.5-abs(q),vec2(.0),vec2(.008,.012));
	}else if(generation==1){
		c = mix(c,vec3(l),loss*.36);
		c += vec3(tear*1.4,.0,tear*.71);
		c += grain*speckle*(.022+.093*loss);
		dark = 1.-.43*rim;
	}else{
		c += vec3(-.01,.009,.004);
		c = mix(c,vec3(l),decay*.78);
		c += grain*speckle*(.053-.018*l+.071*loss);
	}
	c = ((c-.5)*contrast+.5)*power*dark;
	c = mix(c,vec3(dot(c,vec3(.293,.57,.137))),mute*.71);
	c = clamp(c,.0,1.);
	COLOR = vec4(mix(c,pow(c,vec3(2.2)),hdr),1.);
}
