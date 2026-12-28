extends PanelContainer

## The bottom register has a fixed place for each figure. All counts refer
## to the currently selected scope. Dead includes the risen, exactly once.
signal command(action:String,value:Variant)
const P:=preload("res://src/ui/Print.gd")
const Switch:=preload("res://src/ui/MapKey.gd")
const Dials:=preload("res://src/ui/MapDashboard.gd")
const HEIGHT:=100
var evolve: Switch
var ability: Switch
var collect: Switch
var world: Switch
var release: Switch
var response: Dials.CureBar
var numbers: Array[Dials.Odometer]
var fields: Array[Label]
var percent: Array[Label]
var _scope: Label
var _status: Label
var _pop: Dials.HudPopBar
var _timer: Dials.AbilityTimerBar
var _left: VBoxContainer
var _quick: VBoxContainer
var _right: VBoxContainer
var _stripe: ColorRect
var _era: String
var _observer:=false
var _available:=0
var _stamp: Array
var _cycle: Array
var _last:=""
var _compact:=false
var _small_status:=""
var _contrast:=""


func _ready() -> void:
	_era=P.T._skin()
	set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	offset_top=-HEIGHT
	var edge:=P.style(P.color("ground"),13,10,P.color("line"))
	edge.border_width_top=2 if _era=="e1919" else 1
	edge.shadow_color=Color(0.,0.,0.,.54)
	edge.shadow_size=9
	add_theme_stylebox_override("panel",edge)
	var row:=P.row(self,12,true)
	_left=P.col(row,0)
	evolve=Switch.add(_left,"Evolution","evolve",198,78,command.emit.bind("evolution",null),"Evolution","0 DNA",GameState.map_key("Q"),"main")
	evolve.size_flags_vertical=SIZE_EXPAND_FILL
	_quick=P.col(row,4)
	ability=Switch.add(_quick,"Ability","",201,37,command.emit.bind("ability",null),"Ability","","","tool")
	_timer=Dials.AbilityTimerBar.new()
	ability.add_child(_timer)
	_timer.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_timer.mouse_filter=MOUSE_FILTER_IGNORE
	collect=Switch.add(_quick,"Collect","",201,37,command.emit.bind("collect",null),"No signals","","","tool")
	_stripe=P.rule(row,P.color("line"),1,true)
	var reading:=P.col(row,1,true)
	reading.alignment=BoxContainer.ALIGNMENT_CENTER
	var top:=P.row(reading,9)
	_scope=P.text(top,"World","strong",16,P.color("type"),_era)
	_scope.custom_minimum_size.x=80.
	_scope.clip_text=true
	_scope.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	_scope.mouse_filter=MOUSE_FILTER_PASS
	_status=P.text(top,"","mono",13,P.color("muted"),_era)
	_status.size_flags_horizontal=SIZE_EXPAND_FILL
	_status.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	_status.clip_text=true
	_status.mouse_filter=MOUSE_FILTER_PASS
	_status.resized.connect(_fit_status)
	release=Switch.add(top,"Global","close",30,22,command.emit.bind("deselect",null),"","","","only")
	release.tooltip_text="Return to world totals    [Esc]"
	release.accessibility_name="Close the region"
	var cols:=P.row(reading,12,true)
	for i in 3:
		if i>0:P.rule(cols,Color(P.color("line"),.68),1,true)
		var pair:=P.col(cols,0,true)
		var titles:=P.row(pair,6)
		var field:=P.text(titles,["ACTIVE","DEAD","HEALTHY"][i],"label",12,P.color("muted"),_era)
		fields.append(field)
		P.gap(titles)
		var share:=P.text(titles,"","mono",12,P.color("muted"),_era)
		percent.append(share)
		var frame:=Control.new()
		frame.custom_minimum_size.y=31
		frame.size_flags_horizontal=SIZE_EXPAND_FILL
		pair.add_child(frame)
		var number:=Dials.Odometer.new()
		number.mouse_filter=MOUSE_FILTER_IGNORE
		number.font=P.font("number",_era)
		number.font_size=23
		number.color=P.color("type")
		frame.add_child(number)
		numbers.append(number)
	_pop=Dials.HudPopBar.new()
	_pop.custom_minimum_size.y=5
	_pop.mouse_filter=MOUSE_FILTER_IGNORE
	reading.add_child(_pop)
	P.rule(row,P.color("line"),1,true)
	_right=P.col(row,4)
	world=Switch.add(_right,"World","chart",243,66,command.emit.bind("stats",0),"World","Research","Tab","ivory")
	world.tooltip_text="World timeline, countries, service changes and research    [Tab]"
	response=Dials.CureBar.new()
	response.mouse_filter=MOUSE_FILTER_IGNORE
	response.custom_minimum_size.y=8
	_right.add_child(response)
	resized.connect(_fit)
	_fit()


func _fit_status() -> void:
	var full:=_status.tooltip_text
	if full=="" or _status.size.x<=0.:return
	var narrow:=full.replace("    /    ","  ·  ").replace("Economy ","GDP ")
	var font:=_status.get_theme_font("font")
	var fs:=_status.get_theme_font_size("font_size")
	for caption: String in [full,narrow,_small_status]:
		if font.get_string_size(caption,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x<=_status.size.x-2:
			_status.text=caption
			return
	_status.text=_small_status


func _fit() -> void:
	if not world:return
	_compact=size.x<1450.
	var tight:=size.x<1160.
	world.custom_minimum_size.x=210. if tight else (233. if _compact else 265.)
	evolve.custom_minimum_size.x=180. if _compact else 219.
	_quick.visible=not _observer or size.x>1320.
	for key in [ability,collect]:key.custom_minimum_size.x=153. if tight else (189. if _compact else 210.)
	for i in 3:
		percent[i].visible=size.x>=1265.
		numbers[i].font_size=20 if tight else 24
		numbers[i].fit()
	_contrast=""
	_cycle.clear()


func _paint() -> void:
	_contrast=str(GameState.settings.get("cb_mode","off"))
	numbers[0].color=ThemeFactory.COL_CRIMSON_HOT.lightened(.21)
	numbers[1].color=P.color("type")
	numbers[2].color=P.color("soft")
	for n in numbers:n.queue_redraw()


func refresh(engine:SimEngine,rid:String,observer:bool) -> void:
	var st:=engine.state
	if _observer!=observer:
		_observer=observer
		_fit()
	if _contrast!=str(GameState.settings.get("cb_mode","off")):_paint()
	var data:=engine.data
	var local:=st.regions.has(rid)
	var r:Dictionary=st.regions.get(rid,{})
	var pop:=maxf(1.,float(r.pop) if local else st.total_pop)
	var active:=float(r.active) if local else st.global_active
	var risen:=float(r.get("risen",0.)) if local else st.global_risen
	var lost:=(float(r.collapsed) if local else st.global_collapsed)+risen
	var other:=float(r.unexposed) if local else st.global_unexposed
	var healed:=float(r.recovered) if local else st.global_recovered
	var title:=str(data.region_by_id[rid].name) if local else "World"
	release.visible=local
	var trend:=FormatUtil.stage_label(st.global_stage)
	var compact:="%d/%d · %s"%[st.regions_reached,data.regions.size(),trend]
	var subtitle:="%d of %d countries    /    %s"%[st.regions_reached,data.regions.size(),trend]
	if local:
		var site:Dictionary=data.region_by_id[rid]
		var locked:=[]
		if site.has_air_hub and not r.air_open and data.era.get("flights",true):locked.append("airports")
		if site.has_sea_hub and not r.sea_open:locked.append("ports")
		if not site.land_links.is_empty() and not r.land_open:locked.append("borders")
		subtitle=FormatUtil.climate_label(str(site.climate))+"    /    "+("open to travel" if locked.is_empty() else ", ".join(locked)+" closed")
		compact="Open to travel" if locked.is_empty() else (", ".join(locked)+" closed").capitalize()
	elif st.global_gdp_base>0 and st.global_gdp/st.global_gdp_base<.995:
		subtitle+="    /    Economy "+FormatUtil.format_change(st.global_gdp/st.global_gdp_base)
		compact+=" · GDP "+FormatUtil.format_change(st.global_gdp/st.global_gdp_base)
	if risen>=1.:
		subtitle=FormatUtil.format_exact_short(risen)+" of the dead walking    /    "+subtitle
		compact=FormatUtil.format_exact_short(risen)+" walking · "+compact
	_scope.text=title
	_scope.tooltip_text=title
	_scope.custom_minimum_size.x=minf(160. if _compact else 230.,ceilf(_scope.get_theme_font("font").get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,16).x)+4.)
	if subtitle!=_status.tooltip_text or _small_status!=compact:
		_status.tooltip_text=subtitle
		_small_status=compact
		_fit_status()
	var cured:=st.research_deployed and healed>=1.
	fields[2].text="CURED" if cured else "HEALTHY"
	var values:=[active,lost,healed if cured else other+healed]
	var out:=[rid,cured,st.get_day()]
	for value in values:out.append(FormatUtil.format_exact_short(roundf(value)))
	if out!=_cycle:
		_cycle=out
		for i in 3:
			var value:float=values[i]
			if _last!=rid:numbers[i]._new=""
			numbers[i].roll_to(out[3+i])
			percent[i].text=FormatUtil.format_pct(value/pop)
			var parent:=numbers[i].get_parent() as Control
			parent.tooltip_text=fields[i].text.capitalize()+"    "+FormatUtil.format_commas(value)+"    /    "+percent[i].text
			parent.accessibility_name=parent.tooltip_text
			if i==2 and cured:parent.tooltip_text+="\nNever exposed   "+FormatUtil.format_commas(other)
		_last=rid
		_pop.set_ratios(active/pop,lost/pop,healed/pop if cured else 0.)
	_research(st,data)
	_resources(engine)


func _research(st:SimState,data:SimData) -> void:
	var q:=100 if st.research_deployed else floori(st.research_progress)
	var word:="Serum" if _era=="e1919" else "Cure"
	var title:=word+"  %d%%"%q
	var label:="World   /   Unnoticed"
	if st.research_deployed:
		label="World   /   Released"
	elif st.research_mobilized:
		label="World   /   ~%d days"%ceili(st.cure_eta_days) if st.cure_eta_days>0 and st.cure_eta_days<2000. else "World   /   Stalled"
	elif st.research_discovered:
		label="World   /   Identified"
	else:
		var diff:=data.get_difficulty(st.difficulty_id)
		var threshold:=float(diff.get("detection_salience_threshold",10.))*10.*float(st.stats.get("detection_mult",1.))*float(data.era.get("detection_mult",1.))
		var suspicion:=clampi(floori(st.awareness/maxf(1.,threshold)*100.),0,100)
		if suspicion>0:label="Suspicion  %d%%"%suspicion
	if _compact:label=label.replace("World   /   ","World · ")
	world.copy(title,label,"Tab")
	response.value=st.research_progress


func _resources(engine:SimEngine) -> void:
	var st:=engine.state
	if _observer:
		evolve.symbol="globe"
		evolve.style="tool"
		evolve.copy("Observer","Local decisions")
		evolve.tooltip_text="Local authorities choose. No career rewards. Open the world summary."
		ability.disabled=true
		collect.disabled=true
		ability.copy("Automatic decisions")
		collect.copy("No career rewards")
		return
	var key:=[GameState.map_key("Q"),st.archetype_id,st.status,st.mp,st.owned_upgrades.keys().hash(),st.stats.get("cost_escalation",.2)]
	if key!=_stamp:
		_stamp=key
		_available=0
		for node in engine.data.upgrade_nodes:
			if engine.can_evolve(node.id).ok:_available+=1
		evolve.tooltip_text=GameState.map_hints("Evolution    [{Q}]    /    %d DNA\n%d traits available")%[st.mp,_available]
	var count:="%d DNA"%st.mp
	if _available>0 and not _compact:count+=" / %d ready"%_available
	evolve.copy("Evolve",count,GameState.map_key("Q"))
	var state:=engine.can_use_active_ability()
	var arch: Dictionary=engine.data.archetype_by_id[st.archetype_id]
	var ticks:=maxi(maxi(st.puppet_ticks,st.dormancy_ticks),maxi(st.resonance_surge_ticks,st.uprising_ticks))
	var remain:=float(ticks)
	if st.uprising_ticks>0:remain/=126.*(1.+.5*float(st.stats.get("uprising_mult",0.)))
	elif st.resonance_surge_ticks>0:remain/=150.
	elif st.dormancy_ticks>0:remain/=180.
	else:remain/=120.
	var cost:=int(state.get("cost",arch.get("active_ability_cost",0)))
	var label:="%s · %d DNA"%[arch.active_ability_name,cost]
	if ticks>0:label="%s / %d d"%[arch.active_ability_name,ceili(ticks/6.)]
	elif st.ability_cooldown_ticks>0:
		var days:=ceili(st.ability_cooldown_ticks/6.)
		label="Ready in 1 day" if days==1 else "Ready in %d days"%days
	var face:=P.font("strong",_era)
	if face.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>ability.custom_minimum_size.x-25.:
		for pair in [["Resonance Surge","Surge"],["Drift Harvest","Harvest"],["Puppet Hosts","Puppet"],["Spore Burst","Burst"]]:
			label=label.replace(pair[0],pair[1])
	ability.copy(label)
	ability.tooltip_text="%s   /   %d DNA\n%s"%[arch.active_ability_name,cost,arch.active_ability_desc]
	ability.disabled=not state.ok
	if not state.ok:ability.tooltip_text+="\n"+str(state.reason)
	ability.select(state.ok)
	_timer.set_buff(clampf(remain,0.,1.),ThemeFactory.COL_VIOLET)
	var auto:=bool(GameState.settings.get("auto_collect",false))
	var total:=st.collectibles.size()
	collect.copy("Collecting for you" if auto else ("Collect %d   ·   ½ DNA"%total if total>0 else "No tokens"))
	collect.tooltip_text="Automatic collection is on. Change it under Gameplay." if auto else GameState.map_hints("Collect all for half credit    [{X}]\nMove over a single token for full credit.")
	collect.disabled=auto or total==0

