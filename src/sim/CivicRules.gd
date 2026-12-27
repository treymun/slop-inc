extends RefCounted

## Two independent institutions can vouch for one another. A guarantee is a
## specific written undertaking. Spending it on one service removes that option
## from the next hearing. A withdrawn witness cannot be counted as a signature.
const Network := preload("res://src/sim/CivicNetwork.gd")
const LOANS := ["reserve", "joint", "lighter", "bond"]
const PARTNER := {"hall": "coast", "coast": "hall"}
const SIGNATORY := {"hall": "cze", "coast": "isl"}


static func initial() -> Dictionary:
	return {"cursor": 0, "last_event": 0, "guarantee": false, "sponsored_by": "",
		"workers": "available", "council": "available", "agreement": "unsettled",
		"custody": "", "account": "unverified", "proof": [], "missed": 0, "finished": false}


static func blocked(st: SimState, chain: String, option: Dictionary) -> String:
	var current: Dictionary = st.civic.cases[chain]
	var id: String = option.id
	if id in LOANS:
		var other: String = PARTNER[chain]
		var sponsor: Dictionary = st.civic.cases[other]
		if not sponsor.guarantee:
			return "No unspent guarantee from the other service."
		if sponsor.workers == "withdrawn" or st.civic.sites.get(SIGNATORY[other], {}).get("lost", true):
			return "The signing office can no longer honour its guarantee."
	if id in ["name", "correct"]:
		if current.workers != "recognised":
			return "An independent workers’ signature is missing."
		if current.proof.size() < 2:
			return "A second independently delivered document is missing."
		if st.era_id == "modern" and not current.get("consent", false):
			return "The witness has not approved a public account."
	if id in ["trust", "union"]:
		if current.workers != "recognised":
			return "The workers will not accept custody."
		if current.account != "corrected":
			return "First establish a witnessed public correction."
	if option.has("route"):
		var route: Dictionary = st.civic.lines[option.route]
		var reason := Network.reason(st, route)
		if reason != "":
			return reason
		if route.depart_tick >= 0 and route.arrival_tick > st.tick:
			return "The last service is still in transit."
	return ""


static func begin(st: SimState, job: Dictionary) -> void:
	var c: Dictionary = st.civic.cases[job.chain]
	var id: int = job.event_id
	if job.choice in LOANS:
		var other: String = PARTNER[job.chain]
		st.civic.cases[other].guarantee = false
		c.sponsored_by = other
		c.agreement = "guaranteed"
	if job.route != "":
		Network.line(st, job.route, {"depart_tick": st.tick, "arrival_tick": job.arrival_tick,
			"cargo": job.cargo, "trip": "in_transit"}, id)
		# A 2019 handover needs the bureau's physical outside-broadcast truck.
		if st.era_id == "e2019":
			Network.site(st, job.rid, {"truck": "away"}, id)
	match job.choice:
		"relay":
			Network.site(st, "deu", {"power": false, "open": false, "on_air": true,
				"guests": 0, "crew": "exchange"}, id)
			c.council = "owed"
		"hall":
			Network.site(st, "deu", {"power": true, "open": true, "on_air": false, "guests": 12}, id)
			Network.site(st, "aut", {"on_air": false}, id)
			c.workers = "owed"
		"reserve":
			Network.site(st, "deu", {"open": true, "on_air": true, "guests": 12, "crew": "borrowed"}, id)
		"return", "joint":
			Network.site(st, "aut", {"crew": "travelling", "on_air": job.choice == "joint"}, id)
		"lease":
			Network.site(st, "aut", {"on_air": true, "access": "council", "crew": "council"}, id)
			Network.line(st, "rail", {"charter": "private"}, id)
		"bunks":
			Network.site(st, "grl", {"guests": 0, "power": false, "on_air": false}, id)
			c.council = "owed"
		"cargo":
			Network.site(st, "grl", {"guests": 6, "power": true, "on_air": true}, id)
			c.workers = "owed"
		"lighter":
			Network.site(st, "grl", {"guests": 0, "power": true, "on_air": true}, id)
		"pay", "bond":
			Network.site(st, "isl", {"open": job.choice == "bond", "crew": "travelling"}, id)
		"credit":
			Network.line(st, "tow", {"charter": "private"}, id)
			Network.site(st, "nor", {"access": "company", "open": true, "on_air": true}, id)
		"seal", "keep":
			c.account = "sealed"
		"omit", "merge":
			c.account = "disputed"
		"cabinet":
			Network.site(st, "deu", {"open": false, "access": "closed"}, id)
		"city":
			Network.site(st, "deu", {"open": true, "power": true, "access": "council",
				"holder": "Municipal clerk", "institution": "Municipal exchange"}, id)
		"quay":
			Network.site(st, "isl", {"open": false, "access": "closed"}, id)
			Network.line(st, "packet", {"charter": "closed"}, id)
		"company":
			Network.site(st, "isl", {"open": true, "access": "company", "on_air": true,
				"holder": "Liv Nilsen", "institution": "West Quay Company"}, id)
			Network.line(st, "packet", {"charter": "private"}, id)


static func arrived(st: SimState, job: Dictionary, success: bool) -> void:
	var c: Dictionary = st.civic.cases[job.chain]
	var id: int = job.reply_event
	if job.route != "":
		Network.line(st, job.route, {"trip": "delivered" if success else "stranded"}, id)
		if st.era_id == "e2019":
			Network.site(st, job.rid, {"truck": "home" if success else "stranded"}, id)
	if not success:
		c.missed += 1
		return
	c.proof.append(id)
	match job.choice:
		"relay":
			Network.site(st, "cze", {"guests": 12}, id)
		"return", "joint":
			Network.site(st, "cze", {"crew": "returned"}, id)
			Network.site(st, "aut", {"crew": "relief", "on_air": true}, id)
		"bunks", "lighter":
			Network.site(st, "isl", {"guests": 6}, id)
		"pay", "bond":
			Network.site(st, "isl", {"open": true, "crew": "returned"}, id)
		"name", "correct":
			c.account = "corrected"
		"trust":
			Network.site(st, "deu", {"open": true, "power": true, "access": "public",
				"institution": "Joint railway trust"}, id)
			Network.line(st, "rail", {"charter": "public"}, id)
		"union":
			Network.site(st, "isl", {"open": true, "access": "public", "on_air": true,
				"institution": "Deckhands’ lodge"}, id)
			Network.line(st, "packet", {"charter": "public"}, id)


static func settle(st: SimState, job: Dictionary) -> void:
	var c: Dictionary = st.civic.cases[job.chain]
	var id: int = job.settled_event
	if job.status == "failed":
		c.workers = "withdrawn"
		c.guarantee = false
		c.agreement = "broken"
		if job.route != "":
			Network.line(st, job.route, {"charter": "withdrawn"}, id)
		return
	match job.choice:
		"hall", "bunks", "return":
			c.guarantee = true
		"credit", "lease", "omit", "merge":
			c.guarantee = false
			c.workers = "withdrawn"
			c.council = "exclusive"
			c.agreement = "private"
	if job.choice in ["return", "pay", "joint", "bond"]:
		c.workers = "recognised"
		c.consent = true
		c.council = "shared"
		c.agreement = "reciprocal"
	match job.choice:
		"lease":
			Network.site(st, "cze", {"crew": "withdrawn", "access": "members"}, id)
		"credit":
			Network.line(st, "return", {"charter": "withdrawn"}, id)
			Network.site(st, "grl", {"crew": "withdrawn", "access": "members"}, id)
		"omit":
			Network.site(st, "deu", {"holder": "Council clerk", "on_air": false}, id)
		"merge":
			Network.site(st, "grl", {"on_air": false, "access": "members"}, id)
			Network.line(st, "return", {"charter": "withdrawn"}, id)
		"city":
			Network.line(st, "rail", {"charter": "withdrawn"}, id)
		"company":
			Network.line(st, "tow", {"charter": "private"}, id)
	if job.choice in ["trust", "union", "city", "company", "cabinet", "quay"]:
		c.custody = {"trust": "Railway trust", "union": "Deckhands’ lodge", "city": "Municipal exchange",
			"company": "West Quay Company", "cabinet": "Hall committee", "quay": "Relief committee"}[job.choice]
		c.agreement = "public" if job.choice in ["trust", "union"] else ("private" if job.choice in ["city", "company"] else "sealed")

