shader_type sky;
uniform vec3 horizon;
uniform vec3 zenith;
uniform float daylight;
uniform float cover;
uniform float hour;
uniform float mist;
uniform float current;
uniform vec2 direction;
uniform sampler2D grain_tex : repeat_enable, filter_linear_mipmap;

void sky(){
	vec3 view=EYEDIR;
	float h=max(.0,view.y);
	float e=smoothstep(.0,.81,h);
	COLOR=mix(horizon,zenith,pow(e,.285));
	if (view.y<.001){
		COLOR=mix(horizon,horizon*.089,smoothstep(.0,.97,-view.y));
	} else {
		vec2 uv=view.xz/(h+.116)*vec2(.072,.116)+direction;
		vec2 s=uv+vec2(current*.00049,.23);
		vec2 upper=uv+vec2(current*.00072,.21);
		float low=texture(grain_tex,s*.816).r;
		float sheet=texture(grain_tex,s*vec2(1.68,1.337)+low*.129).r;
		float curl=texture(grain_tex,upper*vec2(3.9,4.2)+vec2(.61,.04)+sheet*.078).r;
		float fray=texture(grain_tex,upper*vec2(7.8,8.4)+curl*.066).r;
		float layer=texture(grain_tex,upper*vec2(2.27,6.41)+vec2(.163,.347)).r;
		float n=low*.413+sheet*.308+curl*.168+fray*.093+layer*.052;
		float cloud=smoothstep(.531,.711,n+cover*.242);
		float sun_x=.376*cos((hour+1.)*.26);
		float disk=distance(normalize(vec3(sun_x,.072,-1.)),view);
		vec3 warm=vec3(1.,.514,.223);
		float scatter=pow(max(.0,1.-disk),3.4);
		vec3 bright=horizon*(1.26+sheet*.611)+warm*mist*(.25+scatter*.55);
		vec3 grey=mix(horizon*.563,zenith*.711,.431);
		float lighting=smoothstep(.532,.787,n+.061*layer-.267*curl+.106*fray+.147*cover);
		vec3 lit=mix(bright,grey,lighting);
		float glare=smoothstep(.61,.98,sheet*.356+curl*.444+layer*.28)*daylight;
		lit+=vec3(.28,.212,.167)*glare;
		COLOR=mix(COLOR,lit,cloud*smoothstep(.008,.112,h));
		COLOR+=warm*mist*scatter*.686*(1.-cloud*.636);
		COLOR+=warm*mist*(1.-smoothstep(.016,.021,disk))*3.478*(1.-cloud);
		float glint=texture(grain_tex,(view.xz/(1.+view.y))*14.842).r;
		COLOR+=vec3(.427,.49,.531)*smoothstep(.879,.959,glint)*smoothstep(.069,.516,h)*(1.-daylight)*(1.-cover)*(1.-cloud);
	}
}
