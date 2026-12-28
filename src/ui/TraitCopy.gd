extends RefCounted
## Player-facing wording for the existing game data. A live change is
## computed separately by the campaign and may include held bonuses.
const NAMES:={"disease":"Overview","transmission":"Transmission","symptoms":"Symptoms","abilities":"Abilities","undeath":"Undeath"}


static func effects(engine:SimEngine,node:Dictionary,owned:bool) -> Array[String]:
	var eff: Dictionary = node.get("effects", {})
	var tags: Array[String] = []
	var rd_cap: float = 0.70 if engine.state.archetype_id == "prion" else 0.58
	var rd_at_cap: bool = (not owned) and float(engine.state.stats.get("research_dampen", 0.0)) >= rd_cap - 0.001
	for k in eff.keys():
		var v: float = float(eff[k])
		if absf(v) < 0.001:
			continue
		match str(k):
			"dispersal": tags.append("%s%.1f Infectivity" % ["+" if v > 0 else "−", absf(v)])
			"salience": tags.append("%s%.1f Severity" % ["+" if v > 0 else "−", absf(v)])
			"severity", "virulence": tags.append("%s%.1f Lethality" % ["+" if v > 0 else "−", absf(v)])
			"resilience": tags.append("+%d Toughness" % int(round(v)))
			"air_affinity": tags.append("No flights this era" if not bool(engine.data.era.get("flights", true)) else "+%d%% by plane" % int(v * 100))
			"sea_affinity": tags.append("+%d%% by ship" % int(v * 100))
			"land_affinity": tags.append("+%d%% over land" % int(v * 100))
			"polar_adapt": tags.append("+%d%% in cold countries" % int(v * 100))
			"arid_adapt": tags.append("+%d%% in hot countries" % int(v * 100))
			"tropical_adapt": tags.append("+%d%% in humid countries" % int(v * 100))
			"infra_pierce": tags.append("+%d%% in rich countries" % int(v * 100))
			"corridor_bypass": tags.append("+%d%% through closed borders" % int(v * 100))
			"research_dampen": tags.append(("Cure %d%% slower (at cap)" if rd_at_cap else "Cure %d%% slower") % int(round(v * 100.0)))
			"instant_research_rollback": tags.append("Cure −%d%% right away" % int(v))
			"instant_spore_targets": tags.append("Infects %d countries" % int(v))
			"plasticity": tags.append("+%d mutation chance" % int(v))
			"urban_bonus": tags.append("+%d%% in cities" % int(round(v * 100.0)))
			"rural_bonus": tags.append("+%d%% in rural areas" % int(round(v * 100.0)))
			"mp_bonus_mult": tags.append("+%d%% DNA earned" % int(round(v * 100.0)))
			"recovery_dampen": tags.append("Recovery %d%% slower" % int(round(v * 100.0)))
			"burnout_shield": tags.append("%d%% less dead-host drag" % int(round(v * 100.0)))
			"detection_mult": tags.append("+%d%% harder to detect" % int(round(v * 100.0)))
			"mutation_mp_bonus": tags.append("+%d DNA on mutation" % int(round(v)))
			"mutation_research_rollback": tags.append("Cure −%.1f%% on mutation" % v)
			"prion_creep_rate": tags.append("+%.2f Prion lethality creep" % v)
			"resonance_amp": tags.append("Amplifies Adaptive Resonance")
			"spore_prefer_islands": tags.append("Targets islands first")
			"spore_volley_power": tags.append("+%d Spore Burst targets" % int(round(v)))
			"bite": tags.append("%s%.2f Bite" % ["+" if v > 0 else "−", absf(v)])
			"rise_rate": tags.append("+%d%% of the dead rise" % int(round(v * 100.0)))
			"rot_rate": tags.append(("Risen rot %d%% slower" if v < 0 else "Risen rot %d%% faster") % int(round(absf(v) / 0.022 * 100.0)))
			"horde_rate": tags.append("+%d%% hordes" % int(round(v * 100.0)))
			"risen_armour": tags.append(("Risen %d%% harder to kill" if v > 0 else "Risen %d%% easier to kill") % int(round(absf(v) * 100.0)))
			"risen_alarm": tags.append(("Risen cause %d%% less panic" if v < 0 else "Risen cause %d%% more panic") % int(round(absf(v) * 100.0)))
			"grave_rise": tags.append("Old graves open (%.2f%% of the dead a day)" % (v * 100.0))
			"uprising_mult": tags.append("Uprising +%d%% stronger" % int(round(v * 100.0)))
			"hunt_rate": tags.append("Survivors found %d%% faster" % int(round(v * 100.0)))
			"drift_rate": tags.append("+%d%% ghost ships" % int(round(v * 100.0)))
			"bite_infect": tags.append("%d%% of the bitten escape infected" % int(round(v * 100.0)))
	return tags


static func line(engine:SimEngine) -> String:
	var st:SimState=engine.state
	match st.archetype_id:
		"bacteria":
			var n:=int(st.resonance_tiers)
			return "%d balanced %s"%[n,"set" if n==1 else "sets"]
		"virus":
			return "%d mutations   /   Meter at %d%%"%[st.mutation_count,int(st.drift_meter)]
		"parasite":
			return "Puppet Hosts active" if st.puppet_ticks>0 else "Host control"
		"prion":
			return "Dormant" if st.dormancy_ticks>0 else "Slow fold   /   +%.1f so far"%st.prion_creep
		"revenant":
			return "Uprising in progress" if st.uprising_ticks>0 else ("%s walking dead"%FormatUtil.format_pop(st.global_risen) if st.global_risen>=1. else "No walking dead yet")
		_:return "Spore Burst   /   %d targets"%int(st.stats.get("spore_volley_power",4))


static func tone(category:String,paper:=false) -> Color:
	if paper:
		return Color({"transmission":"7e4f0c","symptoms":"862924","abilities":"214d65","undeath":"415118"}.get(category,"461f15"))
	return Color({"transmission":"eab968","symptoms":"ff795e","abilities":"83c9eb","undeath":"b1d367"}.get(category,"f4efe2"))


static func caption(entry:Dictionary,era:String) -> String:
	var line:=EraStyle.era_desc(str(entry.desc))
	if line.begins_with("[") and line.contains("] "):line=line.get_slice("] ",1)
	if era=="e1919" and entry.get("effects",{}).get("air_affinity",0.)>0.:
		match entry.id:
			"tr_air_1","tr_air_2":line="The 1919 chart has no air routes. The other bonuses still apply."
			_:line=line.replace("by plane and ship","by ship")
	return line
