extends VBoxContainer

## Rebuild just this region from the two saved snapshots. Access, lights and
## station conditions come from the historical civic record. Local economic or
## political data missing from a legacy snapshot must not come from the future.
const Street := preload("res://src/ui/CityWindow.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const P := preload("res://src/ui/Print.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")


static func projection(st: SimState, rid: String, frame: int) -> Dictionary:
	if frame<0 or frame>=st.snapshots.size() or not st.regions.has(rid): return {}
	var atlas := SimData.get_shared()
	var region: Dictionary = atlas.region_by_id.get(rid,{})
	var snap: Dictionary = st.snapshots[frame]
	var index := atlas.regions.find(region)
	if index<0 or index>=snap.get("regions",[]).size(): return {}
	var row: Array=snap.regions[index]
	if row.size()<4: return {}
	var local := SimState.new()
	local.era_id=st.era_id
	local.tick=Memory._tick(snap)
	local.start_year=st.start_year
	local.record=st.record
	var site := Civic.place(st,rid,local.tick)
	var pop := maxf(1,float(st.regions[rid].get("pop",1)))
	var risen := float(row.back()) if row.size()>=12 else 0.
	local.regions[rid]={"pop":pop,"active":float(row[0])*pop,"collapsed":float(row[1])*pop,
		"recovered":float(row[2])*pop,"risen":risen*pop,"response_level":row[3]}
	if local.tick==st.tick:
		local.regions[rid]=st.regions[rid].duplicate()
		local.research_deployed=st.research_deployed
	return {"state":local, "site":site, "day":int(snap.day), "loss":clampf(float(row[1])+risen,0.,1.),
		"active":float(row[0]),"recovered":float(row[2]),"risen":risen}


func show_pair(st: SimState, rid: String, tick: int, then_tick := 0) -> bool:
	P.clear(self)
	var now := Memory.snapshot(st,tick)
	var then := Memory.snapshot(st,then_tick)
	if now<=then or then<0: return false
	var a := projection(st,rid,then)
	var b := projection(st,rid,now)
	if a.is_empty() or b.is_empty(): return false
	add_theme_constant_override("separation",6)
	for frame in [a,b]:
		var poster := Street.new()
		add_child(poster)
		poster.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
		poster.custom_minimum_size.y=96
		poster.size_flags_vertical=Control.SIZE_EXPAND_FILL
		poster.add_child(poster.thumbnail)
		poster.thumbnail.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		poster.update_view(SimData.get_shared(),frame.state,rid,frame.loss,frame.active,frame.recovered,frame.risen)
		poster.set_still(frame.site)
		var site: Dictionary=frame.site
		var line := "DAY %d    /    %s" % [frame.day,site.get("city",poster.city)]
		if site.has("service"):
			line+="    /    %s    ·    %s" % [site.service,str(site.access).capitalize()]
		else:
			line+="    /    %.1f%% lost" % (100.*float(frame.loss))
		P.text(self,line,"number",14,P.color("type"),st.era_id,true)
	return true
