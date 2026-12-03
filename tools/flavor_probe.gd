extends SceneTree

## Headless check of the news flavour (SimFlavor): plays bot campaigns and prints the flavour headlines
## (patient zero, first cluster, the press nickname, the health official, jokes, crowd events), the last
## human and the titles earned.
##   godot --headless --path . -s tools/flavor_probe.gd -- <era|all> <runs> [nocrowd] [brief]
##   godot --headless --path . -s tools/flavor_probe.gd -- neutral
## "nocrowd" turns the era crowd events off. "neutral" replays tests/tune_quick.gd's modern-day Normal sweep
## (4 runs per strategy) with crowd events off: its lines must match a tune_quick run from before flavour
## existed, which shows the rest of the flavour never touches the simulation RNG.

const STRATS := [["bacteria", "bacteria_stealth"], ["bacteria", "bacteria_resonance"], ["virus", "virus_chaos"], ["virus", "virus_controlled"],
	["fungus", "fungus_dormant"], ["fungus", "fungus_fortress"], ["parasite", "parasite_puppet"], ["prion", "prion_slowburn"]]
const FLAVOUR_TITLES := ["PATIENT ZERO", "FIRST CLUSTER", "NAMED BY THE PRESS"]


func _init() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var sdata := SimData.get_shared()
	if args.size() > 0 and args[0] == "neutral":
		_neutral(sdata)
		quit(0)
		return
	if args.size() > 0 and args[0] == "migrate":
		_migrate(sdata)
		quit(0)
		return
	var eras: Array = ["e1919", "e2019", "modern"]
	if args.size() > 0 and args[0] != "all":
		eras = [args[0]]
	var runs: int = int(args[1]) if args.size() > 1 else 3
	var brief: bool = args.has("brief")
	if args.has("nocrowd"):
		sdata.flavor["crowd_events"] = {}
	var origins: Dictionary = {"e1919": ["fra", "esp", "gbr", "usa", "ind", "egy", "chn", "bra", "grl", "nzl"],
		"e2019": ["prt", "usa", "chn", "gul", "bra", "fra", "ind", "mdg", "aus", "egy"],
		"modern": ["prt", "egy", "chn", "usa", "bra", "fra", "ind", "grl", "mdg", "nzl"]}
	var tally: Dictionary = {}
	for era in eras:
		for i in range(runs):
			var sp: Array = STRATS[i % STRATS.size()]
			var origin: String = origins[era][i % origins[era].size()]
			var e := SimEngine.new(sdata)
			e.start_new_campaign({"strain_name": "Probe-%d" % i, "archetype_id": sp[0], "difficulty_id": "standard", "starting_region_id": origin,
				"seed": 9100 + i * 7919, "era": era})
			var r := RandomNumberGenerator.new()
			r.seed = 31 + i
			var saved_once: bool = false
			# the news log keeps only the last 140 stories: collect headlines as they are published
			var news: Array = []
			for ev0 in e.state.event_log:
				news.append(ev0)
			while e.state.status == "ongoing" and e.state.get_day() < 2200:
				e.step_tick()
				for le in e.last_events:
					if str(le.get("type", "")) == "news":
						news.append(le["entry"])
				if e.state.tick % 6 == 0:
					BalanceBot.click_bubbles(e, r)
				if e.state.tick % 12 == 0:
					BalanceBot.act(e, sp[1])
				# one save/load round trip mid-game: flavour state must survive it
				if not saved_once and e.state.research_discovered and e.state.flavor.has("nick_due"):
					saved_once = true
					var js: String = JSON.stringify(e.state.to_dict())
					e.load_state(SimState.from_dict(JSON.parse_string(js)))
			var st: SimState = e.state
			print("\n=== %s #%d  %s from %s (%s)  ->  %s on day %d, %d countries, Cure %d%%, press name: %s" % [era, i, sp[0], origin, sp[1],
				st.status, st.get_day(), st.regions_reached, int(st.research_progress), st.press_name if st.press_name != "" else "(none)"])
			var n_flav: int = 0
			for ev in news:
				var tag: String = str(ev.get("tag", ""))
				var title: String = str(ev.get("title", ""))
				var is_flav: bool = tag != "" or title in FLAVOUR_TITLES or str(ev.get("kind", "")) == "world_event"
				var show: bool = is_flav or (not brief and str(ev.get("kind", "")) != "ambient")
				if is_flav:
					n_flav += 1
					tally[tag if tag != "" else title] = int(tally.get(tag if tag != "" else title, 0)) + 1
				if show:
					var txt: String = str(ev.get("text", ""))
					print("  D%-4d %s%-20s %s" % [int(ev["day"]), "*" if is_flav else " ", EraStyle.title(title), EraStyle.voice(txt) if era == "e1919" else txt])
			print("  jokes fired: ", (st.flavor.get("jokes", {}) as Dictionary).keys(), "  crowd events: ", st.flavor.get("crowds", []), "  official stage: ", (st.flavor.get("official", {}) as Dictionary).get("stage", 0))
			print("  trackers: discovered day %d, reached %s at discovery, all reached day %s, ports shut day %s (%s%% dead), airports shut day %s (%s%% dead), reopenings %s, last alive %s" % [
				int(st.milestones_triggered.get("discovered_tick", -6)) / 6, str(st.flavor.get("disc_reached", "-")), str(st.flavor.get("reach_all_day", "-")),
				str(st.flavor.get("ports_shut_day", "-")), str(st.flavor.get("ports_shut_dead", "-")), str(st.flavor.get("air_shut_day", "-")),
				str(st.flavor.get("air_shut_dead", "-")), str(st.flavor.get("reopen_n", 0)), str(st.flavor.get("last_alive", "-"))])
			if st.status == "victory":
				print("  LAST HUMAN: ", SimFlavor.last_human(st, sdata).get("line", ""))
			for ft in SimFlavor.feats(st, sdata):
				print("  TITLE: %s  -  %s" % [ft["title"], ft["desc"]])
	print("\nflavour lines by tag/title: ", tally)
	sdata.apply_era("modern")
	quit(0)


## A save from before flavour (no press_name / flavor keys) loads with a nickname if the disease is known, keeps
## playing without replaying old headlines, and a new save round-trips its flavour state exactly.
func _migrate(sdata: SimData) -> void:
	for era in ["modern", "e1919"]:
		var e := SimEngine.new(sdata)
		e.start_new_campaign({"strain_name": "Old Save", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "fra", "seed": 4321, "era": era})
		e.state.mp = 60
		e.evolve("sy_coughing")
		while not e.state.research_discovered and e.state.get_day() < 900:
			e.step_tick()
		for _t in range(60):
			e.step_tick()
		var d: Dictionary = JSON.parse_string(JSON.stringify(e.state.to_dict()))
		var round_trip: bool = JSON.stringify(JSON.parse_string(JSON.stringify(SimState.from_dict(d).to_dict()))) == JSON.stringify(d)
		d.erase("press_name")
		d.erase("flavor")
		var e2 := SimEngine.new(sdata)
		e2.load_state(SimState.from_dict(d))
		var n_before: int = e2.state.event_log.size()
		var replayed: int = 0
		for _t in range(600):
			e2.step_tick()
			for le in e2.last_events:
				if str(le.get("type", "")) == "news" and str(le["entry"].get("title", "")) in ["PATIENT ZERO", "FIRST CLUSTER", "NAMED BY THE PRESS", "NO CAUSE FOR ALARM", "KEEP CALM"]:
					replayed += 1
		print("%s: new save round-trips: %s | old save loaded on day %d, discovered %s, press name '%s', official stage %s, early headlines replayed after load: %d, log %d -> %d" % [
			era, str(round_trip), e2.state.get_day() - 100, str(e2.state.research_discovered), e2.state.press_name,
			str((e2.state.flavor.get("official", {}) as Dictionary).get("stage", "?")), replayed, n_before, e2.state.event_log.size()])
	sdata.apply_era("modern")


## tests/tune_quick.gd's loop for modern day, Normal, 4 runs per strategy, crowd events off.
func _neutral(sdata: SimData) -> void:
	sdata.flavor["crowd_events"] = {}
	var origins := ["egy", "chn", "usa", "bra", "fra", "ind", "grl", "mdg"]
	var tot_n: int = 0
	var runs: int = 4
	for sp in STRATS:
		var w: int = 0
		var rx_l: int = 0
		var burn: int = 0
		var days: float = 0.0
		var dna: float = 0.0
		var rx: float = 0.0
		var disc: float = 0.0
		var reach: float = 0.0
		var alive_end: float = 0.0
		for i in range(runs):
			var e := SimEngine.new(sdata)
			e.start_new_campaign({"strain_name": "T", "archetype_id": sp[0], "difficulty_id": "standard", "starting_region_id": origins[i % origins.size()], "seed": 5000 + i * 7919 + tot_n * 31, "modifier_ids": ["cat_metabolic"] if i % 3 == 0 else [], "era": "modern"})
			var r := RandomNumberGenerator.new()
			r.seed = 77 + i
			var disc_day: int = -1
			while e.state.status == "ongoing" and e.state.get_day() < 2200:
				e.step_tick()
				if disc_day < 0 and e.state.research_discovered:
					disc_day = e.state.get_day()
				if e.state.tick % 6 == 0:
					BalanceBot.click_bubbles(e, r)
				if e.state.tick % 12 == 0:
					BalanceBot.act(e, sp[1])
			tot_n += 1
			days += e.state.get_day()
			dna += e.state.total_mp_earned
			rx += e.state.research_progress
			reach += e.state.regions_reached
			disc += float(disc_day)
			alive_end += e.state.global_unexposed + e.state.global_recovered
			match e.state.status:
				"victory": w += 1
				"defeat_countermeasure": rx_l += 1
				_: burn += 1
		var n: float = float(runs)
		print("%-18s W %d/%d  Rx-loss %d  Burn %d | day %4.0f  disc %4.0f  rx %4.1f%%  reach %5.1f  DNA %4.0f  survivors %s" % [sp[1], w, runs, rx_l, burn, days / n, disc / n, rx / n, reach / n, dna / n, str(int(alive_end / n))])
