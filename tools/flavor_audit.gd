extends SceneTree

## Headless read-through of a campaign's whole news feed, as a player would see it: every headline (ambient
## filler included) in the era's voice, then the lines that repeated within the game and a count by kind.
##   godot --headless --path . -s tools/flavor_audit.gd -- <era|all> <runs> [first_run]
## Uses the same bot loop as tools/flavor_probe.gd, so it never changes the simulation.

const STRATS := [["bacteria", "bacteria_stealth"], ["bacteria", "bacteria_resonance"], ["virus", "virus_chaos"], ["virus", "virus_controlled"],
	["fungus", "fungus_dormant"], ["fungus", "fungus_fortress"], ["parasite", "parasite_puppet"], ["prion", "prion_slowburn"]]


func _init() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var sdata := SimData.get_shared()
	var eras: Array = ["e1919", "e2019", "modern"]
	if args.size() > 0 and args[0] != "all":
		eras = [args[0]]
	var runs: int = int(args[1]) if args.size() > 1 else 2
	var first: int = int(args[2]) if args.size() > 2 else 0
	var origins: Dictionary = {"e1919": ["fra", "esp", "gbr", "usa", "ind", "egy", "chn", "bra", "grl", "nzl", "jpn", "tur"],
		"e2019": ["prt", "usa", "chn", "gul", "bra", "fra", "ind", "mdg", "aus", "egy", "jpn", "deu"],
		"modern": ["prt", "egy", "chn", "usa", "bra", "fra", "ind", "grl", "mdg", "nzl", "kor", "mex"]}
	for era in eras:
		var by_kind_all: Dictionary = {}
		for i in range(first, first + runs):
			var sp: Array = STRATS[i % STRATS.size()]
			var origin: String = origins[era][i % origins[era].size()]
			var e := SimEngine.new(sdata)
			e.start_new_campaign({"strain_name": "Probe-%d" % i, "archetype_id": sp[0], "difficulty_id": "standard", "starting_region_id": origin,
				"seed": 9100 + i * 7919, "era": era})
			var r := RandomNumberGenerator.new()
			r.seed = 31 + i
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
			var st: SimState = e.state
			print("\n=== %s #%d  %s from %s (%s)  ->  %s on day %d, %d countries, Cure %d%%, dead %d%%, press name: %s" % [era, i, sp[0], origin, sp[1],
				st.status, st.get_day(), st.regions_reached, int(st.research_progress), int(st.global_collapsed / maxf(1.0, st.total_pop) * 100.0),
				st.press_name if st.press_name != "" else "(none)"])
			var seen: Dictionary = {}
			var by_kind: Dictionary = {}
			for ev in news:
				var txt: String = str(ev.get("text", ""))
				var kind: String = str(ev.get("kind", ""))
				var tag: String = str(ev.get("tag", ""))
				var key: String = kind + ("/" + tag if tag != "" else "")
				by_kind[key] = int(by_kind.get(key, 0)) + 1
				by_kind_all[key] = int(by_kind_all.get(key, 0)) + 1
				seen[txt] = int(seen.get(txt, 0)) + 1
				print("  D%-4d %-14s %-22s %s" % [int(ev["day"]), key, EraStyle.title(str(ev.get("title", ""))), EraStyle.voice(txt) if era == "e1919" else txt])
			var reps: Array = []
			for k in seen.keys():
				if int(seen[k]) > 1:
					reps.append("%dx %s" % [int(seen[k]), k])
			print("  REPEATS: ", reps.size())
			for rr in reps:
				print("    ", rr)
			print("  BY KIND: ", by_kind)
			if st.status == "victory":
				print("  LAST HUMAN: ", SimFlavor.last_human(st, sdata).get("line", ""))
			print("  END REASON: ", st.end_reason)
			var ep: Dictionary = SimFlavor.epilogue(st, sdata)
			print("  EPILOGUE: ", ep.get("text", ""))
			print("            ", ep.get("cite", ""))
		print("\n%s totals by kind: %s" % [era, by_kind_all])
	sdata.apply_era("modern")
	quit(0)
