shader_type canvas_item;
render_mode unshaded;

// A view across the water. The buildings are stable from one visit to the next.
// Only the sky, traffic, windows and air quality follow the campaign clock.
global uniform float hdr_2d;
uniform float city_seed = 7.0;
uniform int landmark = 0;
uniform int crossing = 0;  // 0 masonry, 1 suspension, 2 harbour, 3 elevated rail
uniform float old_world = 0.0;
uniform float urban = 0.75;
uniform float mountains = 0.2;
uniform float arid = 0.0;
uniform float polar = 0.0;
uniform float sunlight = 0.05;
uniform float rain = 0.0;
uniform float motion = 1.0;
uniform float outage = 0.0;
uniform float emergency = 0.0;
uniform float smoke = 0.0;
uniform float recovery = 0.0;
uniform float risen = 0.0;
uniform float high_contrast = 0.0;
instance uniform float caption = 1.0;

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f*f*(3.0-2.0*f);
	return mix(mix(hash(i), hash(i + vec2(1,0)), f.x),
		mix(hash(i + vec2(0,1)), hash(i+1.0), f.x), f.y);
}

float billows(vec2 p) {
	return noise2(p)*0.52 + noise2(p*2.1+9.0)*0.26 +
		noise2(p*4.3)*0.15 + noise2(p*8.7+8.0)*0.07;
}

float stroke(float x, float r, float px) {
	return 1.0 - smoothstep(r-px*0.6, r+px*0.6, abs(x));
}

float glow(vec2 p, float r) {
	return r*r / (dot(p,p) + r*r);
}

vec3 sky_at(vec2 p, vec3 horizon, float day, float dusk, float t, float px) {
	vec3 zenith = mix(vec3(0.024,0.055,0.125), vec3(0.10,0.33,0.53), day);
	zenith += vec3(0.08,0.035,0.01) * (arid*day+dusk);
	zenith = mix(zenith,vec3(0.18,0.175,0.19),smoke*0.77);
	vec3 sky = mix(horizon, zenith, smoothstep(0.025,0.78,p.y));
	vec2 pin = p * 71.0;
	sky += step(0.946,hash(floor(pin))) * stroke(length(fract(pin)-0.5),0.052,px*70.0)
		* (1.0-day) * smoothstep(0.25,0.7,p.y) * 0.77;
	float sun_x = 0.21 + hash(vec2(city_seed,5.0))*0.47;
	vec2 orb = p - vec2(sun_x, 0.27 + 0.29*abs(sunlight));
	vec3 source = mix(vec3(0.74,0.92,1.0),vec3(1.25,0.90,0.60),smoothstep(-0.28,-0.10,sunlight));
	sky += (glow(orb,0.14)*0.33+glow(orb,0.045)*0.64) * source;
	sky = mix(sky, source*1.38,stroke(length(orb),0.031+0.008*day,px));
	// An illuminated edge on the underside of the cloud deck.
	vec2 sheet = p * vec2(2.9,9.8) + vec2(city_seed*0.317-t*0.026,0.6);
	float veil = billows(sheet+0.27*noise2(sheet.yx*0.55)) + 0.25*rain;
	vec3 cloud = mix(zenith*0.84, horizon*0.93, smoothstep(0.22,0.74,0.92-p.y));
	cloud += source * glow(orb,0.34) * (1.0-smoothstep(0.49,0.62,veil)) * (day+dusk)*0.33;
	sky = mix(sky,cloud*mix(1.0,0.42,veil), smoothstep(0.38,0.71,veil)*0.92);
	// Several ranges recede into aerial haze beyond the built-up area.
	for (int i=0; i<2; i++) {
		float k = float(i);
		float range = billows(vec2(3.1*p.x+city_seed*0.091,k*13.0));
		range += 0.039*noise2(vec2(p.x*123.0,k));
		range += 0.067*(noise2(vec2(p.x*47.0,k+city_seed))-0.5);
		float altitude = (0.13 + mountains*0.53) * (range + 0.09 - k*0.16);
		vec3 ridge = mix(zenith,horizon,0.56-k*0.21);
		float face = billows(vec2((p.x+0.79*p.y)*21.0,p.y*6.0));
		ridge *= 0.78+0.40*face;
		ridge += horizon*(0.06+0.13*dusk)*smoothstep(0.47,0.76,face)*smoothstep(altitude-0.18,altitude,p.y);
		ridge = mix(ridge, horizon, (0.25+rain*0.31)*(1.0-smoothstep(0.08,0.32,p.y)));
		ridge += polar * day * vec3(0.24,0.25,0.29) *
			smoothstep(0.23,0.5,p.y+noise2(p*45.0)*0.08);
		sky = mix(sky,ridge,smoothstep(p.y-px,p.y+px,altitude));
	}
	return sky;
}

// Pitched roofs, setbacks and antennae break up the skyline. The front
// and side elevations have different lighting and window spacing.
vec3 blocks(vec3 bg, vec2 p, float layer, vec3 haze, vec3 light, float night, float px) {
	float cells = 26.0 - 5.2*layer + city_seed*0.002;
	float shift = city_seed*0.029 + layer*7.9;
	float block = floor(p.x*cells+shift);
	float side = fract(p.x*cells+shift)-0.5;
	vec2 id = vec2(block+city_seed,layer*3.1);
	float a = hash(id+0.2);
	float b = hash(id+1.8);
	float c = hash(id+5.1);
	float w = 0.31 + b*0.17;
	float x = abs(side)/w;
	float max_h = (0.075+0.274*urban*(1.0-old_world*0.59)) * (1.09-0.21*layer);
	float h = 0.036 + (a*a*0.82+0.23)*max_h;
	float center = (block+0.5-shift)/cells;
	if (landmark > 0) h *= mix(0.61,1.0,smoothstep(0.08,0.51,abs(center+0.175)));
	float roof = h;
	if (old_world>0.5 || urban < 0.34 || (landmark == 1 && layer>0.5)) {
		roof += max(0.0,1.0-x) * (0.015+0.022*c);
		roof += step(abs(side+0.17),0.042)*0.025;
		if (b>0.7 && x<0.64 && layer<2.5) roof=max(roof,h+sqrt(0.41-x*x)*0.072);
	} else {
		roof += (step(x,0.68)*0.016 + step(x,0.44)*0.011)*step(0.63,c);
		roof += (0.008+0.017*b)*step(abs(side-0.15),0.077)*step(c,0.63);
		roof += step(abs(side+0.23),0.012)*step(0.78,b)*0.046;
	}
	float mask = smoothstep(-px*0.52,px*0.52,min((w-abs(side))/cells,roof-p.y));
	float lit = smoothstep(0.008,0.035,side-(c-0.5)*0.43);
	vec3 wall = vec3(0.045,0.058,0.077) + haze*(0.05+lit*(0.09+0.31*(1.0-night)))*mix(0.45,1.1,b);
	float floor_id = (h-p.y)*(158.0-layer*29.0);
	vec2 grid = vec2((side+0.49)*mix(6.0,10.0,b)*(1.0+0.4*lit),floor_id);
	vec2 g = fract(grid)-0.5;
	float frame = stroke(g.x,0.287,0.23)*stroke(g.y,0.27,0.22)*step(0.0,floor_id);
	float pane = hash(floor(grid)+id*3.2);
	float power = smoothstep(outage-0.02,outage+0.03,0.03 + 0.94*hash(vec2(floor(center*7.0+layer),city_seed+layer)));
	float occupied = step(0.51+0.16*hash(vec2(floor(floor_id),block)),pane);
	wall += haze*(0.028+0.085*lit)*frame*(0.23+pane);
	vec3 lamp = mix(light, vec3(0.51,0.80,1.04), step(0.66,b)*(1.0-old_world)*0.84);
	vec3 alert = mix(vec3(1.40,0.19,0.07),vec3(0.62,1.1,0.29),risen);
	lamp = mix(lamp,alert,emergency*step(c,0.57)*0.92);
	lamp = mix(lamp,vec3(0.37,0.95,1.13),recovery);
	wall += lamp*occupied*frame*(0.12+1.10*night)*power*mix(0.43,1.0,c);
	wall += lamp*(0.057*power*night)*step(0.39,a);
	wall += lamp*stroke(x-0.962,0.017,px*cells)*lit*(1.0-night)*0.14;
	if (old_world < 0.5) {
		float trim = stroke(h-p.y-0.006,0.0011,px)*step(0.88,c);
		wall += lamp*trim*power*0.7*night;
	}
	wall = mix(wall,haze, (0.40-layer*0.127)*(1.0-0.63*night) + 0.16*rain);
	return mix(bg,wall,mask);
}

// Cut profiles in local coordinates. Heights are fractions of the sky.
// The same structure is sampled again along the rippled reflection ray.
vec3 monument(vec3 bg, vec2 p, vec3 haze, vec3 lamp, float night, float px) {
	float x = abs(p.x);
	float y = p.y;
	float width = -1.0;
	float trim = 0.0;
	float accent = 0.0;
	float line = 0.0017;
	if (landmark == 1 || landmark == 2) {
		// Lattice towers with an open arch and two observation galleries.
		float arch = 0.012 + 0.53*pow(max(0.0,0.49-y),2.05);
		float rib = (1.0-smoothstep(0.13,0.28,y))*0.018+0.006;
		if (y < 0.50 && x > arch-rib) width = arch;
		float lattice=abs(abs(fract(y*28.0)-0.5)-x/arch*0.5);
		if (y>0.111 && y<0.494 && x<arch && (y>0.26 || lattice<0.068)) width = arch;
		if (y<0.582 && y>0.477) width = 0.003;
		if (abs(y-0.126)<0.007) width=0.092;
		if (abs(y-0.208)<0.007) width=0.066;
		if (abs(y-0.482)<0.012) width=0.019;
		trim = 0.19 + 0.49*stroke(x-arch+rib*0.5,line,px) + 0.29*step(0.71,fract(61.0*y));
		trim += 0.36*stroke(lattice,0.049,px*22.0)*step(0.11,y)*step(y,0.478);
		trim += 0.51*(stroke(y-0.126,0.004,px)+stroke(y-0.208,0.004,px));
		if (landmark==2) lamp = mix(vec3(1.48,0.27,0.06),vec3(1.1),step(0.5,fract(y*10.0)));
	} else if (landmark == 3 || landmark == 9 || landmark == 10) {
		// Broadcaster's spire, with either decks or spherical cabins.
		if (y<0.57) width = y<0.392 ? 0.009+0.040*(0.392-y) : 0.0035;
		if (landmark==3) {
			if (abs(y-0.38)<0.027) width=0.047-abs(y-0.38)*0.68;
			if (abs(y-0.46)<0.009) width=0.013;
			trim = stroke(y-0.377,0.004,px);
		} else {
			if (length(vec2(x,y-0.393)) < 0.044) width = 0.044;
			trim = stroke(y-0.39,0.004,px) + 0.22*step(0.38,y);
			trim += glow(vec2(p.x-0.019,y-0.409),0.014)*0.43;
			if (landmark==9) {
				if (length(vec2(x,y-0.17))<0.071) width=0.071;
				if (abs(x-0.022)<0.005 && y<0.36) width=x+px;
				trim += stroke(y-0.17,0.033,px)*0.68;
				lamp = vec3(1.22,0.28,0.53);
			}
		}
	} else if (landmark == 4 || landmark == 13) {
		// Clock face, copper roof and pinnacles.
		if (y<0.373) width=0.042;
		if (y>0.373 && y<0.53) width=max(0.002,0.052-(y-0.373)*0.39);
		if (abs(x-0.040)<0.0033 && y<0.417) width=0.044;
		trim = stroke(y-0.371,0.003,px) + stroke(y-0.288,0.004,px);
		if (landmark==4) {
			trim += stroke(length(vec2(x,y-0.33)),0.029,px)*1.42;
			float dial = length(vec2(x,y-0.33));
			trim *= 1.0-step(x,0.0027)*step(0.329,y)*step(y,0.35);
			trim *= 1.0-stroke(y-0.33-p.x*0.43,0.0016,px)*stroke(p.x+0.008,0.009,px);
			trim *= 1.0-stroke(dial-0.023,0.002,px)*0.44;
		} else trim += stroke(x-0.011,0.004,px)*stroke(y-0.322,0.027,px);
		trim += 0.25*stroke(fract(x*96.0)-0.5,0.15,px*50.0)*step(y,0.277)*step(0.075,y);
	} else if (landmark == 7 || landmark == 8) {
		// Low cascade of cupolas with flanking minarets or onion domes.
		float cup = length(vec2(x,y-0.165));
		if (cup<0.113 || (x<0.127 && y<0.153)) width=0.127;
		if (y<0.329 && x<0.003) width=0.003;
		float tower = abs(x-0.149);
		if (tower < 0.009 && y<0.349) width=x+px;
		if (tower < 0.020 && abs(y-0.303)<0.008) width=x+px;
		if (tower < 0.017 && y<0.428 && y>0.328 && tower<(0.43-y)*0.16) width=x+px;
		if (landmark==8 && length(vec2(tower,y-0.339))<0.038) width=x+px;
		trim = stroke(y-0.153,0.004,px)+stroke(y-0.303,0.004,px);
		trim += stroke(cup-0.110,line,px)*step(0.16,y)*step(x,0.115);
	} else if (landmark == 11) {
		// Curved eaves on a stepped pagoda.
		float k = floor(y*13.0);
		float eave = fract(y*13.0);
		float roof = 0.145-k*0.017;
		if (y<0.38) width = roof * (0.47 + max(0.0,0.54-abs(eave-0.58)*1.7));
		if (y>=0.38 && y<0.48) width=0.003;
		trim = stroke(eave-0.53,0.036,px*13.0)*step(y,0.38);
	} else if (landmark==14) {
		// Rio, above the forested ridge.
		float peak=0.31 - x*0.71 + 0.043*noise2(vec2(p.x*31.0,city_seed));
		if (y<peak) width=x+px;
		if (y<0.46 && x<0.016+(0.46-y)*0.066) width=x+px;
		if (abs(y-0.447)<0.013 && x<0.098) width=x+px;
		if (length(vec2(x,y-0.475))<0.015) width=0.015;
		trim=0.62*step(0.35,y);
	} else if (landmark==15) {
		// Harbour shells.
		if (y<0.085) width=0.21;
		for(int k=0; k<3; k++) {
			vec2 q = p-vec2((float(k)-1.0)*0.097,0.067);
			q.x+=q.y*0.40;
			float shell = length(q+vec2(0.11,0.018));
			if (q.x>-0.056 && q.y>=0.0 && shell<0.222-0.02*float(k)) {
				width=x+px;
				trim=0.96-smoothstep(0.108,0.21,shell)*0.6;
			}
		}
	} else {
		// Stepped spires, the Midtown crown and paired towers.
		if (landmark==12) {
			if (abs(y-0.227)<0.008) width=0.074;
			else x=abs(x-0.069);
		}
		if (y<0.57) width=0.003;
		if (landmark==5 && y<0.52) width=0.009+0.006*floor((0.52-y)*22.0);
		if (landmark!=5 && y<0.44) width=y<0.308?0.057:(y<0.379?0.039:0.026);
		if (landmark!=5 && y>0.42 && y<0.491) width=0.013;
		float windows=hash(floor(vec2(p.x*173.0,y*94.0)));
		trim = step(0.45,fract(y*94.0))*step(0.07,y)*step(y,0.43)*0.42*windows;
		trim += step(0.80,fract(x*105.0))*step(y,0.375)*0.14;
		trim += stroke(width-x-0.003,line,px)*step(0.34,y);
		accent = step(0.31,y)*step(y,0.43)*0.29;
	}
	float light = (trim + accent) * (1.0-outage) * (0.25+night);
	vec3 facade = vec3(0.059,0.069,0.098)+haze*(0.12+0.21*step(0.004,p.x));
	facade += lamp * light;
	return mix(bg,facade,smoothstep(-px*0.52,px*0.52,width-x));
}

// Steel spans, a harbour ferry, rail service or two lanes on a viaduct.
vec3 waterfront(vec3 bg, vec2 p, float t, float night, float px) {
	if (p.y > 0.305) return bg;
	float bay = fract(p.x*4.0+city_seed*0.27)-0.5;
	float arch = 0.051-0.107*bay*bay;
	vec3 steel = vec3(0.027,0.041,0.063);
	if (crossing == 2) {
		vec2 q = vec2(p.x + fract(city_seed*0.124+t*0.032)*2.7-1.35,p.y);
		if (outage<0.73) {
			// A late ferry. The shallow reflected light follows the lamp on its bow.
			if (q.y<0.028 && abs(q.x)<0.13+q.y*0.4) bg=steel;
			if (abs(q.x)<0.09 && q.y<0.047) {
				bg=steel+vec3(0.13,0.14,0.16);
				float cabin = stroke(q.y-0.036,0.005,px)*step(0.24,fract(q.x*45.0));
				bg+=vec3(1.15,0.73,0.32)*cabin*night;
			}
			if (q.y<0.079 && q.y>0.043 && abs(q.x+0.052)<0.0025) bg=steel;
			bg+=vec3(1.41,0.20,0.067)*glow(q-vec2(-0.052,0.080),0.005);
		}
		bg*=0.74+0.26*smoothstep(0.0,0.08,p.y);
		return bg;
	}
	if (crossing == 1) {
		vec2 q = vec2(abs(p.x-0.045),p.y);
		float cable = q.x < 0.613 ? 0.126+q.x*q.x*0.36 : 0.265-(q.x-0.613)*0.43;
		if (q.y<0.296 && abs(q.x-0.613)<0.019) bg=steel;
		if (q.y<0.074 && q.y>0.054) bg=steel;
		if (q.y>0.071 && q.y<cable) {
			bg=mix(bg,steel,stroke(fract(q.x*25.0)-0.5,0.024,px*25.0)*0.74);
		}
		bg=mix(bg,steel,stroke(q.y-cable,0.0036,px));
		float bulb = glow(vec2((fract(q.x*25.0)-0.5)/25.0,q.y-cable),0.0023);
		bg += vec3(0.87,0.91,1.13)*bulb*night*(1.0-outage);
		bg += vec3(1.36,0.21,0.04)*glow(q-vec2(0.613,0.296),0.0053)*(1.0-outage);
	} else if (p.y<0.074 && (p.y>arch || abs(bay)>0.463)) bg=steel;
	if (crossing==3 && outage<0.68) {
		float train = fract((p.x+t*0.29)*0.30+city_seed*0.23);
		if (train<0.30 && fract(train*20.0)>0.04 && p.y>0.073 && p.y<0.117) {
			bg=steel + vec3(0.08,0.065,0.059);
			bg+=vec3(1.21,0.77,0.43)*step(0.25,fract(train*121.0))*stroke(p.y-0.098,0.008,px)*(0.28+night);
		}
		bg+=vec3(1.42,0.79,0.43)*glow(vec2(train,p.y-0.09),0.006);
		return bg;
	}
	float pole = abs(bay*0.25);
	if (p.y>0.069 && p.y<0.135) bg=mix(bg,steel,stroke(pole,0.0018,px));
	float lamp = glow(vec2(pole,p.y-0.133),0.0063);
	bg += vec3(1.3,0.74,0.37)*lamp*night*(1.0-outage)*1.75;
	for (int i=0;i<2;i++) {
		float lane = float(i);
		float cars = (p.x+(lane-0.5)*t*0.25*(1.0-old_world*0.56))*5.0;
		float n = hash(vec2(floor(cars),lane+city_seed));
		vec2 q = vec2((fract(cars)-0.24-n*0.50)*0.2,p.y-0.080-lane*0.011);
		if (n>outage+0.22*old_world) {
			bg=mix(bg,steel,stroke(q.y,0.005,px)*stroke(q.x,0.016,px));
			bg=mix(bg,steel,stroke(q.y-0.005,0.005,px)*stroke(q.x,0.008,px));
			bg+=mix(vec3(1.54,0.15,0.06),vec3(1.13,0.96,0.74),lane) *
				glow(vec2(q.x+0.014,q.y),0.0042)*(0.36+night);
		}
	}
	return bg;
}

void fragment() {
	float t = TIME*motion;
	vec2 p = vec2((UV.x-0.5)*2.13,0.685-UV.y);
	float px = max(fwidth(p.y),0.0005);
	float day = smoothstep(-0.19,0.37,sunlight);
	float dusk = 1.0-smoothstep(0.02,0.38,abs(sunlight));
	float night = 1.0-smoothstep(0.05,0.53,sunlight);
	vec3 haze = mix(vec3(0.28,0.46,0.64),vec3(0.92,0.90,0.81),day);
	haze += arid*vec3(0.14,0.031,-0.14) + polar*vec3(-0.069,0.08,0.12);
	haze = mix(haze,vec3(1.12,0.57,0.31),dusk*0.84);
	haze = mix(haze,vec3(0.54,0.18,0.10),smoke*0.83);
	haze *= 1.0-0.27*rain;
	vec3 lamps = mix(vec3(1.24,0.84,0.44),vec3(1.26,0.64,0.26),old_world);
	// Trace through a perturbed water plane below the quay. The entire
	// scene, including moving cars and district outages, reflects in it.
	float depth = max(0.0,-p.y);
	float ripple = 0.0;
	if (p.y < 0.0) {
		vec2 wave = p*vec2(18.0,178.0);
		ripple = noise2(wave + vec2(-0.27*t,1.3*t))*0.62+noise2(wave*2.8+0.84*t)*0.38-0.5;
		p.x+=ripple*(0.032+depth*0.21);
		p.y=abs(p.y)*1.43+ripple*(0.078+depth*0.47);
	}
	vec3 c = sky_at(p,haze,day,dusk,t,px);
	for(int i=0; i<4; i++) {
		if (i==2 && landmark>0)
			c = monument(c,p+vec2(0.175,0.0),haze,lamps,night,px);
		c = blocks(c,p,float(i),haze,lamps,night,px);
	}
	if (smoke > 0.001) {
		vec2 drift = vec2(p.x*6.0+p.y*3.1,p.y*4.0-t*0.12);
		float soot = billows(drift+city_seed*0.13+noise2(drift.yx*1.6-t*0.07));
		float plume = smoothstep(0.39,0.76,soot)*(1.0-smoothstep(0.14,0.72,p.y))*smoke;
		c = mix(c,vec3(0.105,0.092,0.103),plume);
		c += vec3(1.57,0.43,0.092)*plume*exp(-abs(p.y-0.116)*23.0);
	}
	c = waterfront(c,p,t,night,px);
	if (depth>0.0) {
		c *= vec3(0.53,0.61,0.69)*(0.90-depth*1.5)+ripple*0.36;
		c += haze*(0.077+ripple*0.11);
	}
	if (rain>0.01) {
		vec2 drops = vec2(UV.x+UV.y*0.11,UV.y-t*(1.8-1.61*polar))*vec2(176.0,32.0+37.0*polar);
		float speck = hash(floor(drops));
		c += rain*step(0.928,speck)*stroke(fract(drops.x)-0.48,0.097+0.10*polar,0.19)*
			stroke(fract(drops.y)-0.5,0.34-0.22*polar,0.18)*(0.16+0.38*polar);
	}
	float vignette = smoothstep(0.31,0.79,length(UV-0.5));
	if (old_world>0.01) {
		c = mix(c,vec3(1.17,0.96,0.69)*dot(c,vec3(0.299,0.587,0.114)),0.73);
	}
	c *= 1.0 - vignette*(0.34+old_world*0.25);
	c += (hash(FRAGCOORD.xy)-0.5)*(0.025+0.052*old_world);
	c *= 1.0-caption*smoothstep(0.48-high_contrast*0.12,0.92,UV.y)*0.88;
	c = max(c,vec3(0.0));
	if (hdr_2d>0.5) c = mix(c/12.92,pow((c+0.055)/1.055,vec3(2.4)),step(0.04045,c));
	COLOR = vec4(c,1.0);
}
