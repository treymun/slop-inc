extends RefCounted

## Instruments are deterministic. The table can be altered, left and reopened.
## The filing is a snapshot of what the operator actually sent. A witness may
## take a different approach at a deadline and never receives player credit.
const File := preload("res://src/sim/CaseFile.gd")
const CUT_LENGTH := [1.35, 3.9, 3.6, 2.15]
const SOURCE := ["hook", "tray", "reply", "badge"]


static func begin(s: Dictionary, instrument: Dictionary) -> void:
	s["table"] = instrument.duplicate(true)
	if instrument.is_empty():
		return
	var d: Dictionary = s.table
	d["moves"] = 0
	d["state"] = d.get("initial", [0, 0, 0, 0]).map(func(value): return int(value))
	d["undo"] = []


static func _control(out: Dictionary, id: String, label: String, set_to: Array, selected: bool = false) -> void:
	out.controls.append({"id":id, "label":label, "value":set_to, "selected":selected})


static func _flip(out: Dictionary, j: int, label: String, id: String = "") -> void:
	var next: Array = out.state.duplicate()
	next[j] = 1 - int(next[j])
	_control(out, id if id != "" else str(j), label, next, bool(out.state[j]))


static func _cycle(out: Dictionary, j: int, labels: Array, id: String = "") -> void:
	var next: Array = out.state.duplicate()
	var now := int(next[j])
	next[j] = (now + 1) % labels.size()
	_control(out, id if id != "" else str(j), labels[now], next, now > 0)


static func _bank(out: Dictionary, labels: Array) -> void:
	for j in range(labels.size()):
		var next: Array = out.state.duplicate()
		next[0] = j
		_control(out, str(j), labels[j], next, out.state[0] == j)


static func _result(out: Dictionary, code: String, text: String) -> void:
	out["reading"] = text
	out.flags.append(code)


static func _edit(out: Dictionary) -> void:
	var state: Array = out.state
	var seconds := 0.0
	var cut := []
	var ranges := []
	var p := 0.0
	for i in 4:
		var label: String = ["Hook", "Woman", "Reply", "Badge"][i]
		if state[i]:
			seconds += CUT_LENGTH[i]
			cut.append(label.to_lower())
			ranges.append([p, p + CUT_LENGTH[i]])
			out.flags.append("kept_" + SOURCE[i])
		p += CUT_LENGTH[i]
		_flip(out, i, label)
	out["ranges"] = ranges
	if cut.is_empty():
		_result(out, "leader", "Blank leader. The witness will have only the handwritten inventory.")
	else:
		var cost := "Mara can be identified." if state[3] else "The badge stays private."
		if not state[2]:
			cost += " No corridor reply."
		_result(out, "uncut" if cut.size() == 4 else "edited", "%.2f s  /  %s. %s" % [seconds, ", ".join(cut).capitalize(), cost])


static func _sync(out: Dictionary) -> void:
	var value := int(out.state[0])
	for direction in [-1, 1]:
		var next: Array = out.state.duplicate()
		next[0] = clampi(value + direction, -4, 4)
		_control(out, "back" if direction < 0 else "forward", "−0.20 s" if direction < 0 else "+0.20 s", next)
	var delta := value * 0.2
	# On Vienna the off-camera taps precede the metal taps by 0.8 seconds.
	var left := 1.27
	var right := 0.47 + delta
	out["points"] = [left, right]
	var sign := "+" if value >= 0 else ""
	var field := "B  %s%.2f s. " % [sign, delta]
	if value == 4:
		_result(out, "aligned", field + "Vienna’s answer now sits on Berlin’s first knock. It arrived 0.80 s early.")
	elif value == 0:
		_result(out, "synchronous", field + "The clock faces agree. There is an extra pair of taps on B.")
	else:
		_result(out, "drift", field + "The taps on B still lead the key by %.2f s." % (left - right))


static func _patch(out: Dictionary) -> void:
	var a: Array = out.state
	var targets: Array = out.get("targets", ["Ward", "Kitchen", "Hall"])
	var sources: Array = out.get("sources", ["Desk", "Bell"])
	_cycle(out, 0, targets.map(func(target): return sources[0] + " → " + target))
	_cycle(out, 1, targets.map(func(target): return sources[1] + " → " + target))
	var i := int(a[0])
	var j := int(a[1])
	out.flags.append("line_" + str(i))
	if i == j:
		_result(out, "crossed", "%s and %s share %s. Both ends will hear the call." % [sources[0], sources[1], targets[i]])
	else:
		_result(out, "private_line", "%s goes to %s. %s rings at %s." % [sources[0], targets[i], sources[1], targets[j]])


static func _harbour(out: Dictionary) -> void:
	var b := int(out.state[0])
	var current := int(out.state[1])
	_cycle(out, 0, ["090°", "120°", "150°", "180°"])
	_flip(out, 1, "Allow for tide")
	var name: String = ["slip", "stairs", "light", "inlet"][b]
	var where: String = ["the empty slip", "the terminal steps", "the offshore light", "the old inlet"][b]
	if current == 0:
		name = "drifted"
		where = "a drifting buoy, short of " + where
	_result(out, name, "One launch, %03d°. The crew will reach %s." % [90 + b * 30, where])
	out["bearing"] = 90 + b * 30


static func _junction(out: Dictionary) -> void:
	var a: Array = out.state
	_flip(out, 0, "Points A")
	_flip(out, 1, "Points B")
	_flip(out, 2, "Hold transfer")
	var stop := int(a[0]) * 2 + int(a[1])
	var terminal: String = ["depot", "market", "shutters", "express"][stop]
	var label: String = ["depot platform", "fish market", "tailors’ street", "express siding"][stop]
	var tail := "Osaka transfer clipped to the order." if a[2] else "Transfer surrendered at the barrier."
	if a[2]:
		out.flags.append("stub")
	_result(out, terminal, "Line 0 stops at the %s. %s" % [label, tail])


static func _pulse(out: Dictionary) -> void:
	var which := []
	for i in range(out.state.size()):
		if out.state[i]:
			which.append(str(i + 1))
		_flip(out, i, str(i + 1))
	var code := " ".join(which)
	match code:
		"1 2 5": _result(out, "hold_rhythm", "Two taps, two rests and one tap. The container answers.")
		"1 4 5": _result(out, "return_rhythm", "One tap, two rests and a pair. The family’s private reply.")
		"": _result(out, "hush", "No return. The recorder will take down the rain.")
		_: _result(out, "new_rhythm", ("Transmit beat " if which.size() == 1 else "Transmit beats ") + code + ". Neither station has signed for this call.")


static func _claim(out: Dictionary) -> void:
	var a: Array = out.state.map(func(value): return int(value))
	_cycle(out, 0, ["Tag  /  Bia", "Tag  /  Cida", "Tag  /  Hold"])
	_cycle(out, 1, ["Photo  /  Bia", "Photo  /  Cida", "Photo  /  Hold"])
	_cycle(out, 2, ["Phone  /  Bia", "Phone  /  Cida", "Phone  /  Hold"])
	var key := "friend" if a[1] == 1 else "self"
	if a[1] == 2:
		out.flags.append("photo_held")
	if a[0] == 2:
		out.flags.append("tag_held")
	if a[2] == 2:
		key = "unclaimed"
	elif a == [0, 1, 0]:
		key = "matched"
	var claimants := ["Bia","Cida","Hold"]
	var articles := ["Tag","Photo","Phone"]
	var lines := []
	for j in 3:
		lines.append(str(articles[j]) + " → " + str(claimants[a[j]]))
	_result(out,key,"    /    ".join(lines))


static func _calendar(out: Dictionary) -> void:
	var a: Array = out.state
	_cycle(out, 0, ["Flight  /  10", "Flight  /  17", "Flight  /  24"])
	_cycle(out, 1, ["Call  /  10", "Call  /  17", "Call  /  24"])
	var gap := int(a[1]) - int(a[0])
	if absi(gap) == 2:
		out.flags.append("fortnight")
	var agreement := "Call and arrival on the same Sunday. Gran will have company."
	var code := "same_day"
	if gap < 0:
		code = "before"
		agreement = "She’ll save a chair %d days before Eli arrives." % (abs(gap) * 7)
	if gap > 0:
		code = "after"
		agreement = "The phone will ring %d days after the visit." % (gap * 7)
	_result(out, code, agreement)


static func _sort_mail(out: Dictionary) -> void:
	var a: Array = out.state
	for i in 3:
		var name: String = ["Recipe", "Invitation", "Ring"][i]
		_cycle(out, i, [name + " → Home", name + " → Ship", name + " → Dover"])
	var holder: String = ["Mother", "The sailor", "The postmistress"][int(a[2])]
	if a[0] == a[1] and a[1] == a[2]:
		out.flags.append("whole_sack")
	var aboard := a.count(1)
	var pieces := ["Nothing", "One item", "Two items", "Three items"]
	_result(out, ["mother_ring", "sailor_ring", "dover_ring"][int(a[2])], "%s will have the ring. %s aboard the boat." % [holder, pieces[aboard]])


static func _map(out: Dictionary) -> void:
	var a: Array = out.state
	_flip(out, 0, "West flap")
	_flip(out, 1, "East flap")
	_flip(out, 2, "Turn sheet")
	var folds := int(a[0]) + int(a[1])
	var code := "thin_street" if folds == 1 else ("flat" if folds == 0 else "coast")
	if a[2]:
		code = "watermark" if a[1] and not a[0] else "verso"
	var lines := {
		"thin_street":"The crease admits a street. No. 1 has a line. The bakery loses its number.",
		"flat":"The bakery is on the main exchange. No. 1 has no connection.",
		"coast":"The flaps meet. A coastguard’s number replaces both subscribers.",
		"watermark":"A hand is folding the street on the back. The paper mill is in the exchange.",
		"verso":"The exchange directory shows through the back. The last number reads backwards."
	}
	_result(out, code, lines[code])


static func _proof(out: Dictionary) -> void:
	var entries: Array = out.lines
	var keep := []
	var bitmask := 0
	for i in entries.size():
		_flip(out, i, str(entries[i].label))
		if out.state[i]:
			keep.append(str(entries[i].text))
			bitmask |= 1 << i
			out.flags.append(str(entries[i].id))
	var line := "Blank space reserved." if keep.is_empty() else "   /   ".join(keep)
	_result(out, "proof" + str(bitmask), line)


static func _timeline(out: Dictionary) -> void:
	var n: int = out.state.size()
	var order := []
	var correct := true
	for i in n:
		var key := int(out.state[i])
		correct = correct and key == i
		order.append(str(out.lines[key].label))
		if i == 0:
			out.flags.append("first_" + str(out.lines[key].id))
		elif i == n - 1:
			out.flags.append("last_" + str(out.lines[key].id))
		if i + 1 < n:
			var seq: Array = out.state.duplicate()
			seq[i] = seq[i+1]
			seq[i+1] = key
			_control(out,str(i),"Swap %d / %d" % [i+1,i+2],seq)
	_result(out,"chronology" if correct else "received","Reading order    /    " + " → ".join(order))


static func _permissions(out: Dictionary) -> void:
	var counts := [0,0,0]
	var permitted := true
	for j in out.lines.size():
		var entry: Dictionary = out.lines[j]
		var author := str(entry.label)
		var level := int(out.state[j])
		var highest := int(entry.permit)
		counts[level] += 1
		out.flags.append(str(entry.id) + ["_seal","_room","_air"][level])
		if level > highest:
			permitted = false
		_cycle(out,j,[author+" · Seal",author+" · Room",author+" · Air"])
	var summary := "%d sealed, %d in the room, %d for release. " % counts
	if not permitted:
		_result(out,"overruled",summary + "This exceeds the signed permission.")
	elif counts[0] == out.lines.size():
		_result(out,"withheld",summary + "No audience copy.")
	else:
		_result(out,"consent",summary + "Within the signed limits.")


static func _spelling(out: Dictionary) -> void:
	var a: Array = out.state
	_cycle(out,0,["Wool → Koval","Wool → Kowal","Wool → Hold"])
	_cycle(out,1,["Tin → Koval","Tin → Kowal","Tin → Hold"])
	_flip(out,2,"Share permit")
	var same: bool = a[0] == a[1] and int(a[0]) != 2
	var held: bool = a[0] == 2 or a[1] == 2
	var names := ["Koval","Kowal","the office"]
	if a[2]:
		out.flags.append("joint")
	if int(a[0]) == 2 and int(a[1]) == 2:
		out.flags.append("both_held")
	var summary := "Wool to %s. Tin to %s. " % [names[int(a[0])],names[int(a[1])]]
	if held:
		_result(out,"in_store",summary + "The office will ask for proof.")
	elif same:
		_result(out,"single",summary + "One person can collect both.")
	else:
		_result(out,"matched" if a[0] == 1 else "split",summary + ("Both may board." if a[2] else "The tin stays behind."))


static func _crop(out: Dictionary) -> void:
	var a: Array = out.state
	_cycle(out,0,["Wide","Left half","Right half","Centre"])
	_flip(out,1,"Lift edge")
	_flip(out,2,"Mask faces")
	var seats := [7,3,3,3][int(a[0])] as int
	if a[0] in [0,1]:
		out.flags.append("booth")
	if a[0] in [0,2]:
		out.flags.append("wheel")
	if a[1]:
		_result(out,"empty_bench","Only the fairground skyline. No faces or names in the crop.")
	elif a[2]:
		_result(out,"masked","Bands over %d faces. Handwritten name cards stay in view." % seats)
	else:
		_result(out,"exposed","%d visitors are recognisable on the front bench." % seats)


static func read(st: SimState) -> Dictionary:
	if not File.active(st):
		return {}
	var d: Dictionary = st.flavor.story.get("table", {})
	if d.is_empty() or st.flavor.story.pending.is_empty():
		return {}
	var out := {"controls":[], "flags":[], "state":d.state.duplicate(), "mode":d.mode,
		"name":d.name, "hint":d.hint, "moves":d.moves, "reading":""}
	for key in ["lines", "sources", "targets"]:
		if d.has(key):
			out[key] = d[key].duplicate(true)
	match d.mode:
		"cut": _edit(out)
		"sync": _sync(out)
		"switch": _patch(out)
		"harbour": _harbour(out)
		"junction": _junction(out)
		"pulse": _pulse(out)
		"claim": _claim(out)
		"calendar": _calendar(out)
		"sort": _sort_mail(out)
		"map": _map(out)
		"proof": _proof(out)
		"timeline": _timeline(out)
		"permission": _permissions(out)
		"spelling": _spelling(out)
		"crop": _crop(out)
		_: return {}
	if int(d.moves) > 0:
		out.flags.append("worked_" + str(d.mode))
	return out


static func operate(st: SimState, command: String) -> bool:
	if not File.writable(st):
		return false
	var view := read(st)
	if view.is_empty():
		return false
	var d: Dictionary = st.flavor.story.table
	if command == "undo":
		if d.undo.is_empty():
			return false
		d.state = d.undo.pop_back()
		d.moves = maxi(0, d.moves - 1)
		return true
	for row in view.controls:
		if row.id == command and row.value != d.state:
			d.undo.append(d.state)
			if d.undo.size() > 48:
				d.undo.pop_front()
			d.state = row.value.duplicate()
			d.moves += 1
			return true
	return false

