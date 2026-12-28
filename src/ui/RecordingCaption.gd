extends Label
## Optional sound descriptions for campaign monitors. A paired archive
## has one independent listening strip, so its decks decline this overlay.
const PrintFace := preload("res://src/ui/Print.gd")

var _picture := Rect2()
var _safe := .82
var still := false:
	set(on):
		if still == on:
			return
		still = on
		if visible:
			_typeset()
var _entry: Dictionary = {}
var _current := ""
var _face: Font
var _px := 0


## A case recording travels with its host story. Only an open reader,
## a playing monitor or an unlocked archive entry may ask for the text.
static func case_track(volume: String, tid: String) -> Array:
	if volume.is_empty():
		return []
	var pages: Dictionary = preload("res://src/sim/CaseFile.gd").source(volume).get("documents", {})
	for page in pages.values():
		if page.get("tape", "") == tid and page.has("captions"):
			return page.captions.duplicate(true)
	return []


static func line_at(row: Dictionary, at: float) -> String:
	var lines = row.get("captions",[])
	if not lines is Array:
		return ""
	var time := at + float(row.get("offset",0.))
	for n in lines.size():
		var entry: Dictionary = lines[n]
		var next := float(lines[n+1].at) if n+1<lines.size() else float(row.seconds)
		if time+.0001>=float(entry.at) and time<float(entry.get("until",next))-.0001:
			return str(entry.get("text",""))
	return ""


func _ready() -> void:
	hide()
	mouse_filter = MOUSE_FILTER_IGNORE
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	# The previous width can be zero on first play. Never allow its
	# provisional line count to force the label above the picture.
	clip_text = true
	add_theme_color_override("font_color", Color("fffdf2"))
	add_theme_constant_override("line_spacing",0)
	var plate:=StyleBoxFlat.new()
	plate.bg_color = Color(.018,.019,.021,.865)
	plate.set_corner_radius_all(3)
	plate.content_margin_left = 6.
	plate.content_margin_right = 6.
	plate.content_margin_top = 2.
	plate.content_margin_bottom = 3.
	add_theme_stylebox_override("normal",plate)


func load_track(entry: Dictionary, medium: String) -> void:
	_entry = entry
	_safe = .818 if medium=="vhs" else .914
	_current = ""
	text = ""
	hide()


func fit(picture: Rect2) -> void:
	_picture = picture
	if visible:
		_typeset()


func cue(at: float, enabled: bool) -> void:
	var next := line_at(_entry,at) if enabled and at>=0. and _entry.has("captions") else ""
	if _current == next:
		return
	_current = next
	if next.is_empty():
		text = ""
		hide()
	else:
		_typeset()
		show()


func _typeset() -> void:
	if not _face:
		_face = PrintFace.face("Inter-Variable",640)
		add_theme_font_override("font", _face)
	var width:=maxf(56.,floorf(_picture.size.x*.956))
	var px:=clampi(roundi(10.+width*.015),13,28)
	# Allow one line on larger monitors, two on the small sets. Give
	# an extra line to the very narrow bay instead of losing words.
	text = _current
	var block:Vector2
	while true:
		block = _face.get_multiline_string_size(text,HORIZONTAL_ALIGNMENT_CENTER,width-14.,px)
		if block.y<=_face.get_height(px)*2.3 or px<=13: break
		px-=1
	if _px!=px:
		_px=px
		add_theme_font_size_override("font_size",px)
	var w:=minf(width,ceilf(block.x)+16.)
	if block.y>_face.get_height(px)*1.4:
		w=width
		var split_at:=_current.find(". ")
		if split_at>=0:
			var pair:=_current.left(split_at+1)+"\n"+_current.substr(split_at+2)
			var divided:=_face.get_multiline_string_size(pair,HORIZONTAL_ALIGNMENT_CENTER,-1.,px)
			if divided.x+16.<=width:
				text=pair
				block=divided
				w=ceilf(block.x)+16.
	size = Vector2(w,ceilf(block.y)+6.)
	position = (_picture.position+Vector2((_picture.size.x-size.x)*.5,_picture.size.y*(.983 if still else _safe)-size.y)).round()

