shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never;
// One instanced volume. Rain, snow and the occasional low dust veil
// intersect moving vehicles and collect in exactly the same street.
uniform sampler2D grain_tex : repeat_enable, filter_linear_mipmap;
uniform float clock;
uniform float strength;
uniform float darkness;
uniform float wind;
uniform float sweep;
uniform int kind;
uniform float extent;
uniform bool shore=false;
uniform vec4 roof=vec4(0.);
uniform vec2 vault=vec2(.0);
uniform float eaves=0.;
varying float fade;
varying float haze;
varying vec2 flow;

void vertex(){
	vec4 seed=INSTANCE_CUSTOM;
	bool snow=kind==1;
	bool dust=kind==2;
	bool plume=kind>=3;
	float t=clock;
	float drop=fract(seed.x+t*(snow?.089:(dust?.136:.774))*(.74+.39*seed.y));
	float height=(1.-drop)*15.;
	float width=snow?.038:.011;
	float deep=snow?.046:.39;
	float gust=wind*(.59+.31*seed.y+.21*sin(t*.616));
	float drift=gust*(snow?8.7:2.36);
	vec3 center=vec3((seed.z-.5)*extent,height,seed.w*52.-28.);
	// Wrap a stationary rain volume around the part of the street
	// between the lens and the crossing, including the far half of a pier.
	float port=clamp(CAMERA_POSITION_WORLD.x*.51,-13.1,9.5);
	center.x+=port+drop*drift;
	float surface=shore && center.x< -5.18 ? -1.342:.0;
	if(snow){
		center.x+=.73*sin(t*1.21+seed.z*63.);
		center.z+=.41*sin(t+seed.w*18.);
	}
	flow=UV;
	haze=0.;
	if(dust){
		center=vec3(-13.+drop*27.,seed.z*2.,seed.w*43.-25.);
		width=6.848;
		deep=1.84;
		haze=smoothstep(.0,.21,drop)*(1.-smoothstep(.73,.94,drop));
	}else if(plume){
		drop=fract(seed.x+t*.098);
		center=MODEL_MATRIX[3].xyz;
		center.x+=drop*12.*gust+(seed.z-.5)*(1.+6.*drop);
		center.y+=drop*14.;
		center.z+=(seed.w-.56)*drop*9.;
		if(kind==4)center.z-=14.*drop;
		width=1.75+drop*8.;
		deep=1.7+drop*9.;
		haze=smoothstep(.0,.13,drop)*(1.-smoothstep(.26,.97,drop));
	}else if(kind==0&&height<.51){
		width=.116;
		deep=.050;
		center.y=.046;
	}
	if(!plume && !dust) center.y+=surface;
	float dist=distance(CAMERA_POSITION_WORLD,center);
	float active=1.-smoothstep(strength-.041,strength+.067,seed.y);
	if(dust||plume)active=strength;
	fade=active*smoothstep(1.61,5.67,dist)*(1.-smoothstep(19.,43.,dist));
	if(plume)fade=active;
	else if(!dust){
		bool inside=center.y<eaves && center.x>roof.x && center.x<roof.z && center.z>roof.y && center.z<roof.w;
		bool market=center.y<vault.y && abs(center.x)<vault.x && center.z< -12.274 && center.z> -37.81;
		if(inside||market)fade=.0;
	}
	flow+=vec2(seed.z*4.,seed.x*3.);
	vec4 view=VIEW_MATRIX*vec4(center,1.);
	float scale=(.82+.39*seed.w)*mix(1.,1.48,smoothstep(10.,28.,dist));
	vec2 offset=VERTEX.xy*vec2(width,deep);
	if(kind==0&&height>.51)offset.x-=offset.y*.148*gust;
	view.xy+=offset*scale*step(.017,fade);
	POSITION=PROJECTION_MATRIX*view;
}


void fragment(){
	vec2 q=2.*UV-1.;
	if(kind>=2){
		vec2 p=flow*vec2(.51,.516)+vec2(.0,clock*.076);
		float n=texture(grain_tex,p).x;
		n+=.36*texture(grain_tex,p*3.71+vec2(.29,clock*.09)).x;
		float shape=(1.-smoothstep(.0,.97,dot(q,q)))*smoothstep(.37,.96,n);
		ALPHA=.241*fade*shape*haze;
		ALBEDO=(kind==2?vec3(.539,.341,.167):(kind==4?vec3(.134,.117,.104):vec3(.274,.286,.329)))*(1.-.527*darkness);
	}else{
		bool snow=kind==1;
		float mask=1.-smoothstep(.17,.992,dot(q,q));
		ALBEDO=(snow?vec3(.81,.917,1.):vec3(.537,.739,.991))*(1.-.441*darkness);
		ALPHA=fade*mask*(snow?.641:.296);
	}
}
