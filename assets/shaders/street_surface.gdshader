shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// One palette of physical materials shared by a whole locality. The last
// lit building is on an independent service circuit, not the city average.
uniform float clock;
uniform vec3 watercolour;
uniform float estuary;
uniform float far_shore;
uniform float darkness;
uniform float grid;
uniform float wet;
uniform float snow;
uniform vec4 roof=vec4(0.);
uniform vec2 vault=vec2(.0);
uniform float eaves=0.;
uniform float wind;
uniform float service_power;
uniform float activity;
uniform float distress;
uniform float emptiness;
uniform float restricted;
uniform float cold;
uniform float heritage;
uniform float glint;
uniform float cadence;
uniform float movement;
uniform float highway;
uniform float closures;
uniform vec3 dusk;
uniform vec3 vapour;
uniform sampler2D grain_tex : repeat_enable, filter_linear_mipmap;
instance uniform float rotation_run = 0.;
instance uniform float lamps_on = 1.;
varying vec3 world;
varying vec3 upright;
varying vec2 tag;

float hash(vec2 p) {
	vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
	a+=dot(a,a.yzx+33.33);
	return fract((a.x+a.y)*a.z);
}

void vertex(){
	tag=UV2;
	if(UV2.x>35.9&&UV2.x<36.1){
		// The municipal jets stop as pressure falls or the pool freezes.
		if(grid<.131+UV2.y*.392 || snow>.668 || emptiness>.711)VERTEX=vec3(.0,-42.,.0);
	}
	if(UV2.x>23.9&&UV2.x<29.5){
		bool off=emptiness<UV2.y;
		if(UV2.x<24.5){
			off=UV2.y<.0?restricted<.5:closures<UV2.y;
		}else if(UV2.x>28.5){
			off=distress<UV2.y+.211&&restricted<.5;
		}else if(UV2.x>25.5 && UV2.x<26.5){
			float f=fract(UV2.y*78.);
			VERTEX.x+=min(.71,wind*.89)*sin(clock*.792+f*37.);
			VERTEX.y+=.017*wind*(1.+sin(clock*3.17+f*49.));
		}
		if(off)VERTEX=vec3(.0,-41.,.0);
	}
	if(UV2.x>20.9 && UV2.x<21.1){
		// Each instance has a phase, activity multiplier and tone. The
		// stance foot tracks ground speed. Only the swing foot lifts.
		float step_phase=INSTANCE_CUSTOM.x;
		float moving=INSTANCE_CUSTOM.y;
		float role=INSTANCE_CUSTOM.z;
		float seed=INSTANCE_CUSTOM.w;
		bool seated=role>1.5&&role<2.5;
		bool talking=role>.5&&role<1.5;
		bool responding=role>2.5;
		float limb=UV2.y;
		float pulse=clock*(1.1+seed*.671)+seed*41.;
		float breath=sin(pulse*.731);
		float gesture=smoothstep(-.21,.72,sin(pulse*.717));
		float look=(.157+seed*.36)*breath;
		float side=limb>.25?(limb>.35?1.:-1.):(limb>.15?1.:-1.);
		float cycle=fract(step_phase + (limb>.15&&limb<.25||limb>.35?.5:.0));
		float swing=sin(max(0.,cycle-.5)*6.2831853);
		float dz=cycle<.5?.27-1.08*cycle:-.27*cos((cycle-.5)*6.2831853)-swing*.072;
		float lift=.096*swing;
		float rise=(.0015-cos(step_phase*12.566)*.019)*moving;
		float tilt=sin(step_phase*6.28318)*moving*.031;
		float lean=.031+distress*.147+step(.7,wet)*.091;
		if(seated)lean=.084+.124*breath;
		if(responding)lean=.184;
		float hip=.874;
		if(limb>.05&&limb<.25){
			// The ankle stays locked in world space through stance. A
			// two-segment leg solves knee height from the hip and ankle.
			float y=VERTEX.y;
			float foot=.095+lift*moving;
			float shift=dz*moving+.06*side*(1.-moving);
			float h=hip+rise-foot;
			float len=min(.819,length(vec2(h,shift)));
			float bend=sqrt(max(.0,.411*.411-len*len*.25));
			vec2 a=vec2(foot,shift);
			vec2 c=vec2(hip+rise,.0);
			vec2 b=(a+c)*.5+vec2(shift,h)*bend/max(.01,len);
			if(seated){
				a=vec2(.355,.397+side*.047);
				b=vec2(.788,.399);
			}
			vec2 target=y<.485?mix(a,b,clamp((y-.095)/.39,.0,1.)):mix(b,c,clamp((y-.485)/.389,.0,1.));
			VERTEX.yz+=target-vec2(clamp(y,.095,hip),.0);
			if(seated&&y>.54)VERTEX.y+=.07;
		}else{
			if(limb>.25){
				vec3 upper=vec3(VERTEX.x,1.341,.012);
				vec3 elbow=vec3(VERTEX.x,1.091,-.022);
				float arm=-dz*1.18*moving;
				float lower=.112+.167*max(.0,arm)+.061*breath;
				float lateral=.0;
				if(responding){arm=.367-dz*1.1;lower=.498;}
				if(talking&&side>.0){arm=.061+.3*gesture;lower=.75+.768*gesture;lateral=-.111;}
				if(seated){
					arm=.414;
					lower=.792;
					if(side>.0){arm=.557+.039*breath;lower=1.98+.048*breath;lateral=-.096;}
				}
				if(VERTEX.y<elbow.y){
					float d=clamp((elbow.y-VERTEX.y)*3.1,.0,1.);
					VERTEX.x+=d*lateral;
					VERTEX.yz=elbow.yz+mat2(vec2(cos(lower),-sin(lower)),vec2(sin(lower),cos(lower)))*(VERTEX.yz-elbow.yz);
				}
				VERTEX.yz=upper.yz+mat2(vec2(cos(arm),-sin(arm)),vec2(sin(arm),cos(arm)))*(VERTEX.yz-upper.yz);
			}else if(VERTEX.y>1.454){
				float head=seated?.18+.117*breath:(talking?.37*sin(pulse*.684):look);
				float nod=seated?.051+gesture*.046:(talking?.09*gesture+.104*sin(pulse*2.6):-.017+.046*breath);
				VERTEX.xz=mat2(vec2(cos(head),sin(head)),vec2(-sin(head),cos(head)))*VERTEX.xz;
				VERTEX.yz=vec2(1.435,.0)+mat2(vec2(cos(nod),sin(nod)),vec2(-sin(nod),cos(nod)))*(VERTEX.yz-vec2(1.435,.0));
			}
			VERTEX.yz=vec2(hip,.0)+mat2(vec2(cos(lean),sin(lean)),vec2(-sin(lean),cos(lean)))*(VERTEX.yz-vec2(hip,.0));
			VERTEX.x+=tilt*max(.0,VERTEX.y-.78);
			VERTEX.y+=rise+.0051*breath;
		}
	}
	if(UV2.x>21.9 && UV2.x<22.1){
		float radius=heritage>.5?.416:(abs(UV2.y)>1.45?.381:.326);
		float a=rotation_run/radius;
		vec2 center=vec2(radius,UV2.y);
		VERTEX.yz=center+mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*(VERTEX.yz-center);
	}
	world=(MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	if(UV2.x>22.9&&UV2.x<23.1){
		VERTEX.x+=sin(clock*1.723+world.z*.61)*wind*.025*sin(UV2.y*3.14159/12.);
	}
	upright=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	if(UV2.x>6.9 && UV2.x<8.1){
		float d=sin(world.x*.6+world.z*.35+clock*.87);
		if(UV2.x<7.5){
			VERTEX.y+=(d*.058+sin(world.z*2.2+clock*1.73+world.x*.21)*.032)*wind;
		}else{
			VERTEX.x+=d*.099*wind*max(0.,1.-UV.y);
		}
	}
}

float field(vec2 p){ return texture(grain_tex,p).r; }

void fragment(){
	float mode=floor(tag.x+.5);
	vec3 ax=abs(upright);
	vec2 p=ax.y>.667?world.xz:(ax.x>ax.z?world.zy:world.xy);
	vec3 pigment=pow(max(COLOR.rgb,vec3(.018)),vec3(2.18));
	float grit=field(p*.268)*.625+field(p*.054)*.375;
	float key=tag.y;
	float power=smoothstep(.02,.08,grid-key+.058)*step(.001,grid);
	float lamp=power*darkness;
	vec3 env=vec3(0.);
	float gloss=.762;
	float metal=.0;
	// The shelter or an overhead market vault intercepts precipitation.
	// Carry only a narrow damp edge over the threshold.
	vec2 dist=min(world.xz-roof.xy,roof.zw-world.xz);
	float cover=world.y<eaves?smoothstep(.0,.453,min(dist.x,dist.y)):.0;
	if(world.y<vault.y && world.z< -12.274 && world.z> -37.81){
		cover=max(cover,smoothstep(.0,.581,vault.x-abs(world.x)));
	}
	float damp=wet*(1.-.873*cover);
	vec3 N=NORMAL;
	vec3 C=pigment;
	vec3 specular=vec3(0.);
	vec3 rainbow=vec3(.06,.247,.48);
	float snow_mask=snow*(1.-cover)*smoothstep(.032,.485,grit-.031)*smoothstep(.46,.91,upright.y);
	float high=max(0.,world.y);
	if(mode==0. || mode==11. || mode==20.){
		float band=field(vec2(p.x*.053,p.y*.004));
		float wear=.742+.381*grit+.166*(band-.5);
		if(mode==0.){
			float damp_line=smoothstep(.0,1.08,high+grit*.22);
			C*=mix(vec3(.4,.47,.48),vec3(1.),damp_line);
			vec2 brick=fract(vec2(p.x*2.+floor(p.y*7.)*.5,p.y*7.));
			float joint=(1.-smoothstep(.04,.14,min(brick.x,brick.y)))*(1.-smoothstep(.02,.31,fwidth(p.y)));
			vec2 block=floor(vec2(p.x*2.+floor(p.y*7.)*.5,p.y*7.));
			float wall=1.-smoothstep(.01,.58,ax.y);
			float soot=field(p*vec2(.051,.013)+vec2(.234,.59))*.671+field(p*.38)*.31;
			float grime=smoothstep(.46,.771,soot+emptiness*.141);
			float runoff=smoothstep(.561,.781,band)*(.56+grit*.5);
			float chips=smoothstep(.606,.741,grit+.091*band)*smoothstep(.423,.651,soot);
			float mottled=.89+.184*hash(block);
			wear*=mix(1.,mottled*(1.-.396*grime-.163*runoff),wall);
			wear*=1.-.196*joint-.223*chips;
			C=mix(C,C*vec3(.82,.604,.421),chips*.677);
			C+=pigment*vec3(.224,.172,.118)*joint*.58;
		}
		if(mode==11.){
			wear*=.65+.27*smoothstep(.09,.27,fract((p.x+p.y*.16)*2.42));
			wear+=.079*sin(p.y*12.);
		}
		if(mode==20.)gloss=.32;
		C*=wear*(1.-.26*damp);
		gloss-=damp*.26;
	}else if(mode==1. || mode==12.){
		float variation=field(p*.059);
		float seam=field(p*.021+vec2(.5));
		float shine=smoothstep(.36,.68,variation*.46+seam*.38+grit*.23);
		float spray=clamp(damp*(shine*.46+.87),0.,1.);
		bool walk=mode==12.;
		if(walk || heritage>.5){
			float scaler=walk?1.48:3.74;
			vec2 paving=p*scaler;
			paving.x+=.5*floor(paving.y);
			vec2 line=fract(paving);
			float mortar=min(line.x,line.y);
			C*=.86+.203*hash(floor(paving));
			C*=.74+.26*smoothstep(0.,.01+fwidth(paving.y),mortar);
		}
		C*=.67+grit*.63;
		float lane=abs(world.x);
		C*=1.-.164*(1.-smoothstep(.08,.26,abs(fract((lane-.127)*.573)-.41)));
		C*=1.-spray*.61;
		gloss=mix(.74,.186,spray)*(.921+.31*grit);
		metal=.07+spray*.22;
		float ahead=world.z*.173+world.x*.108+grit*.21;
		float lit=pow(1.-abs(sin(ahead)),3.);
		vec3 warm=vec3(.69,.297,.082);
		vec3 tint=mix(rainbow,warm,smoothstep(.29,.64,variation));
		float horizon=pow(1.-clamp(dot(N,VIEW),.0,1.),2.);
		// Sodium headlamps and gold window ribbons break up over wet stone.
		env+=(vapour*.125*spray*horizon+tint*.199*lit*spray*grid*darkness)*(.46+grit);
		env+=vec3(.04,.026,.013)*lamp*max(0.,1.-abs(lane-highway)*.36)*max(0.,cos(world.z*.377));
		snow_mask*=walk?.81:.27+.51*smoothstep(1.,highway,lane);
	}else if(mode==2. || mode==4. || mode==16.){
		bool service=mode==4.;
		vec2 w=UV;
		if(mode==16.)w*=vec2(3.+floor(fract(tag.y)*9.),max(1.,floor(tag.y)));
		vec2 unit=fract(w);
		vec2 border=min(unit,1.-unit);
		float room=hash(floor(world.xz*vec2(.111,.099))+floor(w)+vec2(1.,tag.y));
		if(mode!=16.)room=fract(key*11.137);
		float led=service?service_power:power;
		if(mode==16.)led=smoothstep(.05,.09,grid-room);
		float powered=led*smoothstep(.641,.723,room*.79+activity*.306+.057);
		if(service)powered=led;
		float vertical=step(.241,unit.x)*step(unit.x,.825);
		float curtain=1.-.23*step(room*.31+.37,unit.y);
		curtain*=.68+.32*vertical+.069*cos(unit.x*48.);
		vec2 vp=VIEW.xy*.111;
		vec2 room_coord=unit+vp;
		float shade=smoothstep(.36,.47,unit.y)*smoothstep(.02,.16,room-.31)*.37;
		shade+=.36*step(.57,unit.y)*step(.17,room)*step(.48,unit.x);
		float valance=smoothstep(.012,.034,abs(room_coord.x-room*.45-.09))*smoothstep(.013,.031,abs(room_coord.x+room*.37-.927));
		float head=1.-smoothstep(.05,.089,length((room_coord-vec2(mix(.25,.8,fract(room*4.)),.647))*vec2(1.14,1.)));
		float body=1.-smoothstep(.064,.146,length((room_coord-vec2(mix(.25,.8,fract(room*4.)),.844))*vec2(1.,.36)));
		float figure=max(head,body)*step(.71,room)*step(.09,activity);
		float wall_shadow=.151+.687*smoothstep(-.18,.748,room_coord.y);
		curtain*=1.-shade;
		curtain*=mix(.54,1.,valance)*(1.-figure*.763)*(1.-wall_shadow*.46);
		vec3 color=mix(vec3(1.,.567,.219),vec3(.562,.938,1.),step(.68,room)*(1.-heritage));
		if(service)color=vec3(1.,.646,.276);
		env+=color*powered*curtain*(.017+darkness*(service?1.381:1.051));
		vec2 scale=max(fwidth(w),vec2(.00025));
		float frame=smoothstep(.025,.047+scale.x,border.x)*smoothstep(.027,.057+scale.y,border.y);
		if(mode!=16.){
			float division=smoothstep(.004,.024+scale.x*.5,abs(unit.x-.5));
			frame*=.15+.85*division;
			frame*=.76+.24*smoothstep(.007,.019+scale.y*.43,abs(unit.y-.22));
			env+=color*powered*.223*(1.-smoothstep(.014,.037,abs(unit.y-.131)));
		}
		env*=frame;
		C=mix(pigment*.131,mix(pigment,dusk*.123,.19+.31*grit),frame);
		env+=vapour*.037*frame*(.3+.68*pow(1.-max(.0,dot(N,VIEW)),2.));
		float rough=hash(vec2(.011,key*367.));
		if(emptiness>.12&&rough<emptiness*.326&&mode!=16.){
			vec2 center=unit-vec2(.18+.51*fract(rough*13.678),.24+.523*fract(rough*48.731));
			float fracture=abs(sin(atan(center.y,center.x)*4.35+grit*2.172+dot(center,center)*5.));
			float web=(1.-smoothstep(.0,.114,fracture))*(1.-smoothstep(.06,.44,length(center)));
			float voided=1.-smoothstep(.015,.043,length(center)-.24*grit);
			C=mix(C,vec3(.007,.011,.016),voided);
			env=env*(1.-.89*voided)+vec3(.242,.269,.27)*web*.19;
		}
		metal=.47;
		gloss=.174;
		if(mode==16.){
			// Distant apartment blocks retain stone between the rooms.
			float apertures=smoothstep(.083,.163+scale.x*.29,border.x)*smoothstep(.086,.179+scale.y*.27,border.y);
			float plinth=1.-smoothstep(.031,.072+scale.y,border.y);
			vec3 masonry=mix(vec3(.104,.103,.098),vec3(.313,.281,.219),grit);
			C=mix(masonry*(.93+.29*plinth),C,apertures);
			env*=apertures;
			metal*=apertures;
			gloss=mix(.761,.236,apertures);
		}
	}else if(mode==7.){
		// Two crossing swell trains. The shorter ripples break the
		// reflected shore in the foreground, then fade at a distance.
		vec2 flow=world.xz*.011;
		float t=clock*(.004+.007*wind);
		float chop=field(flow*vec2(1.9,5.77)+vec2(t*.71,t*-.6));
		float wave=field(flow*vec2(4.36,13.3)+vec2(-t*.72,t)+vec2(chop*.08));
		float rush=field(flow*vec2(5.1,23.11)+vec2(t*1.12,t*.26+wave*.038));
		float ripple=field(flow*vec2(13.,61.4)+vec2(-t,t*.52+chop*.044));
		float eddy=field(flow*vec2(53.,12.27)+vec2(-t*.23,-t*.87+rush*.043));
		float lift=wave*.33+rush*.55+ripple*.31-.595;
		vec2 incline=vec2(eddy*.68+chop*.32-.5,lift)*(.44+.41*wind);
		vec3 up=normalize(vec3(incline.x,1.,incline.y));
		N=normalize(mat3(VIEW_MATRIX)*up);
		vec3 eye=mat3(INV_VIEW_MATRIX)*VIEW;
		float alignment=clamp(dot(up,eye),.0,1.);
		float depth=clamp((-world.x-5.17)*.151,.0,1.);
		float dock=1.-smoothstep(1.44,4.93,length((world.xz-vec2(-7.26,-2.93))*vec2(1.34,.79))+.64*lift);
		float bob=1.-smoothstep(1.77,4.47,length((world.xz-vec2(-7.72,-14.91))*vec2(1.211,.441))+.64*lift);
		float shadow=(.57+depth*.43)*(1.-max(dock,bob)*.713);
		float distance_to_bank=clamp((far_shore+world.x)/max(eye.x,.074),.0,176.);
		vec2 reflected=world.xz+vec2(incline.x*4.,incline.y*7.4)-eye.xz*distance_to_bank;
		float bankHeight=distance_to_bank*max(.0,eye.y+incline.y*.136);
		float bank=smoothstep(.58,.71,field(reflected*.0051)+lift*.22)*estuary;
		float gleam=pow(1.-alignment,4.);
		float strata=.71+chop*.32+ripple*.22+abs(lift)*.812;
		float crest=smoothstep(.71,.829,wave*.3+rush*.34+ripple*.45);
		float foam=smoothstep(.71,.86,ripple*.26+eddy*.38+chop*.21+bank*.161+lift*.461);
		C=watercolour*strata*shadow*(1.-bank*.39);
		env+=vapour*gleam*strata*.041*(1.-bank*.86)*shadow;
		env+=(vec3(.89,.799,.496)*crest*.723+vec3(.396,.561,.467)*foam*.27)*shadow*(1.-darkness*.938);
		// Lights from the opposite embankment can only appear along
		// a bearing across that bank. Sea and harbour instead carry
		// near reflections from the landing and moored cutter.
		float facing=estuary*smoothstep(.02,.149,eye.x);
		vec2 block=vec2(reflected.y*.431,bankHeight*.371);
		float neon=hash(floor(block)+vec2(17.44,41.))
			*smoothstep(.18,.33,fract(block.x))*(1.-smoothstep(.68,.81,fract(block.x)));
		float signal=facing*smoothstep(.49,.891,neon)*(1.-smoothstep(7.1,21.,bankHeight));
		float dock_bearing=(world.x+8.421)*eye.z-(world.z+1.777)*eye.x;
		float cutter_bearing=(world.x+7.514)*eye.z-(world.z+14.441)*eye.x;
		float reflections=(1.-smoothstep(.11,1.12,abs(dock_bearing+incline.x*7.352)))*(1.-smoothstep(3.,21.,abs(world.z+1.777)));
		reflections+=(1.-smoothstep(.17,1.73,abs(cutter_bearing+incline.x*6.741)))*(1.-smoothstep(4.,25.,abs(world.z+14.441)));
		vec3 sodium=mix(vec3(.936,.364,.082),vec3(.22,.518,.864),smoothstep(.51,.68,chop));
		float dots=smoothstep(.41,.72,wave*.32+rush*.42+eddy*.21+ripple*.13);
		env+=sodium*lamp*dots*(.39+.61*gleam)*(signal+reflections*.84)*shadow*1.21;
		metal=.043;
		gloss=.443+.19*chop;
		snow_mask=.0;
	}else if(mode==8.){
		if(key>.1){
			float radius=length((UV-.5)*2.);
			float mask=field(UV*vec2(.911,.69)+world.xz*.311);
			float gaps=.29+radius*.362;
			if(mask<gaps)discard;
			C*=.43+.63*mask+.231*grit;
		}else{
			if(fract(UV.x*6.+UV.y*.81)<smoothstep(.313,.983,UV.y)*.27)discard;
			C*=.58+.51*grit+.28*cos(UV.x*29.);
		}
	}else if(mode==10. || mode==14. || mode==22.){
		metal=.58;
		gloss=.328-wet*.134;
		C*=.741+.51*grit;
	}else if(mode==17.){
		C*=.35;
		gloss=.79;
	}else if(mode==24.){
		float slats=fract(UV.y*(heritage>.5?11.:24.));
		float join=smoothstep(.021,.217,slats)*smoothstep(.0,.094,1.-slats);
		float lock=1.-step(.029,abs(UV.x-.5));
		lock*=1.-step(.038,abs(UV.y-.617));
		C*=mix(.278,1.,join)*(.423+.89*grit)*(1.-lock*.78);
		gloss=heritage>.5?.67:.339;
		metal=heritage>.5?.08:.418;
	}else if(mode==30.){
		float seam=fract((abs(upright.y)>.77?p.x:p.y)*5.9);
		float lumber=field(p*vec2(.122,1.73));
		C*=.726+.267*grit+.236*lumber;
		C*=.68+.32*smoothstep(.03,.143,seam);
		gloss=.678-.247*wet;
	}else if(mode==31.){
		vec2 cells=fract(p*3.26);
		float edge=min(cells.x,cells.y);
		float ornament=abs(cells.x-.5)+abs(cells.y-.5);
		C=mix(pigment,vec3(.61,.595,.46),.64*(1.-smoothstep(.068,.131,abs(ornament-.297))));
		C*=.67+.29*smoothstep(.0,.068,edge);
		gloss=.35;
	}else if(mode==33.){
		float stain=field(p*vec2(.143,.047));
		float grime=smoothstep(.493,.71,grit*.482+stain*.531+.124*emptiness);
		C*=.746+.349*grit+.102*stain;
		C=mix(C,C*vec3(.614,.501,.378),grime*.741);
		C*=.432+.568*smoothstep(.16,1.279,world.y+stain*.36);
		gloss=.722-.142*wet;
	}else if(mode==34.){
		vec2 fold=world.xz*.017+vec2(.211,.853);
		float rock=field(fold)+.273*field(world.xy*.057+vec2(.521,.0));
		float treeline=field(fold*3.11+vec2(.163,.71))*1.421+rock*.561;
		float green=smoothstep(.64,1.09,treeline)*smoothstep(.0,.731,ax.y+rock*.3);
		C=mix(C,C*vec3(.304,.51,.329),green*(1.-smoothstep(.3,.66,key)));
		C*=.42+.68*field(world.xy*.113)+.26*rock;
		float seams=smoothstep(.61,.83,rock);
		C*=.671+.276*rock+.25*seams;
		float crest=smoothstep(.68,.89,key+.09*seams)*(.5+.5*abs(upright.y));
		C=mix(C,vec3(.708,.742,.814),crest);
		snow_mask=max(snow_mask,snow*crest);
	}else if(mode==36.){
		float spray=.5+.5*sin(world.y*14.1+clock*8.117+key*13.);
		C*=.581+spray*.229;
		env+=vec3(.194,.371,.528)*(.16+.421*spray)*(.57+.39*lamp);
		gloss=.153;
		snow_mask=.0;
	}else if(mode==37.){
		vec2 tile=world.xz*5.6;
		float wake=field(tile*.69+vec2(clock*.576,-clock*.458));
		float joint=smoothstep(.862,.978,max(fract(tile).x,fract(tile).y));
		vec3 tint=C*(.8+.721*wake);
		float churning=smoothstep(.22,.51,grid)*(1.-smoothstep(.48,.72,emptiness));
		C=mix(C*.53,tint,churning)+vec3(.073,.051,.03)*joint;
		env+=vapour*(.043+.32*lamp)*(.533+.451*wake)*churning;
		env+=vec3(.22,.29,.32)*smoothstep(.546,.96,wake)*churning*(1.-darkness*.771);
		gloss=.19+.33*wake;
	}else if(mode==35.){
		// The local broadcast panel follows the live service, including
		// a dark screen when that feed or its supply goes down.
		vec2 p0=UV;
		float lit=service_power*max(power,.13);
		vec3 sky=mix(vec3(.03,.12,.28),vec3(.16,.41,.72),smoothstep(.13,.73,p0.y));
		float progress=fract(p0.x+.074*clock);
		float ticker=step(.823,p0.y);
		float news=step(.873,p0.y)*step(p0.y,.943)*step(.14,fract(progress*5.))*step(.13,fract(progress*39.));
		float index=floor(p0.x*11.);
		float h=.43+.23*hash(vec2(index,2.));
		float buildings=step(h,p0.y);
		float lower=step(.704,p0.y)*step(p0.y,.817)*step(.11,p0.x)*step(p0.x,.88);
		vec3 feed=mix(sky,vec3(.007,.054,.126),buildings);
		feed=mix(feed,vec3(.03,.24,.56),lower);
		feed=mix(feed,vec3(.531,.083,.013),ticker);
		feed+=vec3(.597,.768,.881)*news;
		float live=step(.064,p0.x)*step(p0.x,.267)*step(.052,p0.y)*step(p0.y,.218);
		vec3 badge=mix(vec3(.136,.73,.59),vec3(.793,.072,.026),smoothstep(.0,.73,distress));
		feed=mix(feed,badge,live);
		C*=.091;
		env+=lit*feed*(1.29+.326*darkness);
		gloss=.263;
		metal=.349;
	}else if(mode>24.){
		C*=.41+grit*.74;
		if(mode==26.)C*=.6+.4*step(.04,fract(UV.y*19.));
		if(mode==29.)env+=C*.051;
	}else if(mode==23.){
		C*=.92+.14*grit-.12*step(.931,UV.x)-.027*mod(tag.y,2.);
		env+=vec3(.14,.127,.1)*(.68-.639*darkness);
	}else if(mode==21.){
		C*=.791+.261*grit;
	}else{
		float brightness=0.;
		if(mode==3.)brightness=lamp*4.97;
		if(mode==5.)brightness=power*(.53+3.1*darkness);
		if(mode==6.){
			brightness=lamps_on*(.981+darkness*3.21);
			C*=.284+.716*lamps_on;
		}
		if(mode==9.)brightness=smoothstep(.008,.21,grid)*(1.+2.6*mix(.427,smoothstep(.13,.81,sin(clock*5.3+tag.y*6.283)),cadence));
		if(mode==13.)brightness=.44+1.22*darkness;
		if(mode==15.)brightness=1.04+.927*darkness;
		if(mode==18.){
			float phase=mod(clock+3.714,25.);
			float val=phase<10.55?.0:(phase<22.7?2.:1.);
			float walk=phase>.99&&phase<9.9?4.:3.;
			brightness=step(.11,grid)*(abs(key-val)<.3||abs(key-walk)<.3?1.88+darkness:0.);
			if(brightness<.01)C*=.027;
		}
		if(mode==19.)brightness=service_power*(.11+1.1*darkness);
		env+=pigment*brightness;
		gloss=.284;
	}
	C=mix(C,vec3(.721,.763,.806)*(.81+.21*grit),snow_mask);
	float unclean=smoothstep(0.,1.,emptiness);
	C*=1.-unclean*(.21+.28*grit);
	// A small amount of diffuse sky is reflected into the deepest recesses.
	env+=vapour*.014*C*(.48+.52*max(upright.y,.0));
	NORMAL=N;
	ALBEDO=C;
	EMISSION=env;
	METALLIC=metal;
	ROUGHNESS=clamp(gloss,.089,.978);
	// Grazing views from the reverse quay face the sun. Limit the
	// direct solar lobe while preserving the animated sky sheen.
	SPECULAR=mode==7.?.109:.38;
}
