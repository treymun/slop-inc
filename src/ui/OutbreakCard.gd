class_name OutbreakCard
extends Control

## A shareable outbreak card: one designed 1600x900 picture of a finished campaign (map snapshot, strain,
## era, outcome, days, dead, countries, titles earned, the last human), drawn in the era's skin through
## ThemeFactory. Rendered offscreen in a SubViewport and saved as a PNG under user://cards/.
##   var path: String = await OutbreakCard.save(host_node, state, map_image, map_is_linear)

const W: int = 1600
const H: int = 900
const MAP_RECT := Rect2(48, 128, 960, 540)

var st: SimState
var sd: SimData
var map_tex: Texture2D = null
var map_linear: bool = false
var feats: Array = []
var _last: String = ""


## Render the card for `state` and save it. `map_img` is the final map frame (any format); `map_linear` says
## it was read back from the HDR main viewport (linear light) and needs converting to sRGB. Returns the
## user:// path, or "" if it could not be written.
static func save(host: Node, state: SimState, map_img: Image, map_linear: bool) -> String:
	var img: Image = await render(host, state, map_img, map_linear)
	if img == null:
		return ""
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://cards"))
	var safe: String = ""
	for ch in state.strain_name.left(48):
		safe += ch if (ch.is_valid_identifier() or ch.is_valid_int()) else "-"
	if safe.strip_edges() == "" or safe.replace("-", "") == "":
		safe = "strain"
	var stamp: Dictionary = Time.get_datetime_dict_from_system()
	var path: String = "user://cards/slop_%s_%s_day%d_%04d%02d%02d-%02d%02d%02d.png" % [safe, state.era_id, state.get_day(),
		int(stamp["year"]), int(stamp["month"]), int(stamp["day"]), int(stamp["hour"]), int(stamp["minute"]), int(stamp["second"])]
	return path if img.save_png(path) == OK else ""


static func render(host: Node, state: SimState, map_img: Image, map_linear: bool) -> Image:
	var sv := SubViewport.new()
	sv.size = Vector2i(W, H)
	sv.transparent_bg = false
	sv.disable_3d = true
	sv.own_world_3d = true          # keep the bloom environment out of the card
	sv.use_hdr_2d = false           # plain sRGB, so the PNG matches what is drawn
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var card := OutbreakCard.new()
	card.st = state
	card.map_linear = map_linear
	if map_img != null and not map_img.is_empty():
		card.map_tex = ImageTexture.create_from_image(map_img)
	card.size = Vector2(W, H)
	sv.add_child(card)
	host.add_child(sv)
	for _i in range(3):
		await RenderingServer.frame_post_draw
	var img: Image = sv.get_texture().get_image()
	sv.queue_free()
	if img != null:
		img.convert(Image.FORMAT_RGB8)
	return img


func _ready() -> void:
	sd = SimData.get_shared()
	feats = SimFlavor.feats(st, sd)
	if st.status == "victory":
		_last = str(SimFlavor.last_human(st, sd).get("line", ""))
	# The map: a TextureRect so a shader can turn the HDR viewport's linear readback into sRGB
	var tr := TextureRect.new()
	tr.position = MAP_RECT.position
	tr.size = MAP_RECT.size
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	tr.texture = map_tex
	if map_linear:
		var sh := Shader.new()
		sh.code = "shader_type canvas_item;\nvoid fragment() {\n\tvec3 c = max(texture(TEXTURE, UV).rgb, vec3(0.0));\n\tvec3 lo = c * 12.92;\n\tvec3 hi = 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055;\n\tCOLOR = vec4(mix(lo, hi, step(vec3(0.0031308), c)), 1.0);\n}\n"
		var mat := ShaderMaterial.new()
		mat.shader = sh
		tr.material = mat
	tr.clip_contents = true
	add_child(tr)
	# Frame and stamps over the map
	var over := Control.new()
	over.size = Vector2(W, H)
	over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.draw.connect(_draw_over.bind(over))
	add_child(over)


# ---------------------------------------------------------------------------------------------- helpers

func _skin() -> String:
	return ThemeFactory.skin if ThemeFactory.skin != "" else "modern"


func _outcome() -> Array:
	match st.status:
		"victory":
			return ["TOTAL EXTINCTION", ThemeFactory.COL_CRIMSON_HOT]
		"defeat_countermeasure":
			return ["THE CURE WON", ThemeFactory.COL_CYAN]
		_:
			return ["BURNED OUT", ThemeFactory.COL_AMBER]


func _fit(text: String, font: Font, max_w: float, size_max: int, size_min: int) -> int:
	var s: int = size_max
	while s > size_min and font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x > max_w:
		s -= 2
	return s


func _date_for_day(day: int) -> String:
	var b: Dictionary = sd.balance
	var y: int = st.start_year if st.start_year > 0 else int(b.get("start_year", 2028))
	var m: int = int(b.get("start_month", 3)) - 1
	var d: int = int(b.get("start_day", 14)) + day
	var ml: Array[int] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
	var months: Array[String] = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
	while true:
		var l: int = ml[m] + (1 if (m == 1 and ((y % 4 == 0 and y % 100 != 0) or y % 400 == 0)) else 0)
		if d <= l:
			break
		d -= l
		m += 1
		if m >= 12:
			m = 0
			y += 1
	return "%d %s %d" % [d, months[m], y]


func _short(v: float) -> String:
	return FormatUtil.format_exact_short(v)


# ---------------------------------------------------------------------------------------------- drawing

func _draw() -> void:
	var skin: String = _skin()
	var accent: Color = EraStyle.accent()
	var ink: Color = ThemeFactory.COL_BG_DEEP
	var text_c: Color = ThemeFactory.COL_TEXT
	var muted: Color = ThemeFactory.COL_TEXT_MUTED
	var f_big: Font = ThemeFactory.font_display_bold()
	var f_caps: Font = ThemeFactory.font_caps()
	var f_body: Font = ThemeFactory.font_body()
	var f_mono: Font = ThemeFactory.font_mono()
	var oc: Array = _outcome()
	var out_col: Color = oc[1]

	# Background: the skin's ink with a soft lift toward the top left
	draw_rect(Rect2(0, 0, W, H), ink)
	var lift := Color(ThemeFactory.COL_PANEL_ALT, 0.0)
	draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(W, 0), Vector2(W, H), Vector2(0, H)]),
		PackedColorArray([Color(ThemeFactory.COL_PANEL_ALT, 0.55), Color(ThemeFactory.COL_PANEL, 0.35), lift, Color(ThemeFactory.COL_PANEL, 0.25)]))
	if skin == "e1919":
		# ledger paper: faint ruled lines and a brass double frame with corner brackets
		var rule := Color(ThemeFactory.COL_BORDER, 0.10)
		var yy: float = 34.0
		while yy < H - 20:
			draw_line(Vector2(24, yy), Vector2(W - 24, yy), rule, 1.0)
			yy += 26.0
		var brass: Color = ThemeFactory.COL_BORDER_BRIGHT
		draw_rect(Rect2(14, 14, W - 28, H - 28), brass, false, 2.0)
		draw_rect(Rect2(21, 21, W - 42, H - 42), Color(brass, 0.55), false, 1.0)
		for c in [Vector2(14, 14), Vector2(W - 14, 14), Vector2(14, H - 14), Vector2(W - 14, H - 14)]:
			var sx: float = 1.0 if c.x < W * 0.5 else -1.0
			var sy: float = 1.0 if c.y < H * 0.5 else -1.0
			draw_line(c + Vector2(sx * 10, sy * 10), c + Vector2(sx * 46, sy * 10), brass, 3.0)
			draw_line(c + Vector2(sx * 10, sy * 10), c + Vector2(sx * 10, sy * 46), brass, 3.0)
	elif skin == "e2019":
		# broadcast: scan lines and a red bar along the top
		var yy2: float = 0.0
		while yy2 < H:
			draw_line(Vector2(0, yy2), Vector2(W, yy2), Color(1, 1, 1, 0.018), 1.0)
			yy2 += 4.0
		draw_rect(Rect2(0, 0, W, 6), ThemeFactory.COL_CRIMSON)
	else:
		# the feed: a rounded glass card behind the facts
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(ThemeFactory.COL_PANEL_ALT, 0.55)
		sb.set_corner_radius_all(20)
		sb.border_color = Color(1, 1, 1, 0.07)
		sb.set_border_width_all(1)
		draw_style_box(sb, Rect2(1036, 116, 520, 664))

	# --- Masthead
	var mast: String
	var mast_sub: String
	match skin:
		"e1919":
			mast = "THE SLOP GAZETTE"
			mast_sub = "OUTBREAK RECORD"
		"e2019":
			mast = "SNN"
			mast_sub = "OUTBREAK REPORT"
		_:
			mast = "SLOP INC"
			mast_sub = "OUTBREAK CARD"
	if skin == "e2019":
		var mw: float = f_big.get_string_size(mast, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		var pts := PackedVector2Array([Vector2(48, 40), Vector2(48 + mw + 34, 40), Vector2(48 + mw + 22, 84), Vector2(48, 84)])
		draw_colored_polygon(pts, ThemeFactory.COL_CRIMSON)
		draw_string(f_big, Vector2(60, 74), mast, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color.WHITE)
		draw_string(f_caps, Vector2(48 + mw + 46, 70), mast_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, text_c)
	else:
		draw_string(f_big, Vector2(48, 78), mast, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, text_c)
		var mw2: float = f_big.get_string_size(mast, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
		draw_string(f_caps, Vector2(48 + mw2 + 18, 74), mast_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, muted)
	var era_lbl: String = EraStyle.get_s("label", "MODERN DAY")
	draw_string(f_caps, Vector2(W - 48 - 600, 74), era_lbl, HORIZONTAL_ALIGNMENT_RIGHT, 600, 16, accent)
	draw_line(Vector2(48, 100), Vector2(W - 48, 100), Color(ThemeFactory.COL_BORDER_BRIGHT, 0.7), 1.0)
	if skin == "e1919":
		draw_line(Vector2(48, 104), Vector2(W - 48, 104), Color(ThemeFactory.COL_BORDER_BRIGHT, 0.45), 1.0)

	# --- Right column: verdict, strain, nickname, figures, titles
	var x0: float = 1060.0
	var cw: float = 472.0
	var y: float = 150.0
	var oc_s: String = str(oc[0])
	if skin == "e2019":
		var ow: float = f_caps.get_string_size(oc_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		draw_colored_polygon(PackedVector2Array([Vector2(x0, y), Vector2(x0 + ow + 30, y), Vector2(x0 + ow + 22, y + 30), Vector2(x0, y + 30)]), out_col)
		draw_string(f_caps, Vector2(x0 + 10, y + 22), oc_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color.WHITE if st.status == "victory" else ink)
	elif skin == "modern":
		var ow2: float = f_caps.get_string_size(oc_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		var pill := StyleBoxFlat.new()
		pill.bg_color = Color(out_col, 0.16)
		pill.border_color = Color(out_col, 0.7)
		pill.set_border_width_all(1)
		pill.set_corner_radius_all(15)
		draw_style_box(pill, Rect2(x0, y, ow2 + 32, 30))
		draw_circle(Vector2(x0 + 14, y + 15), 4.0, out_col)
		draw_string(f_caps, Vector2(x0 + 24, y + 21), oc_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, out_col)
	else:
		# 1919: a stamped verdict between rules
		draw_line(Vector2(x0, y), Vector2(x0 + cw, y), Color(out_col, 0.7), 1.0)
		draw_string(f_caps, Vector2(x0, y + 23), oc_s, HORIZONTAL_ALIGNMENT_CENTER, cw, 18, out_col)
		draw_line(Vector2(x0, y + 32), Vector2(x0 + cw, y + 32), Color(out_col, 0.7), 1.0)
	y += 46.0
	var name_s: String = st.strain_name.to_upper()
	var ns: int = _fit(name_s, f_big, cw, 72, 20)
	if f_big.get_string_size(name_s, HORIZONTAL_ALIGNMENT_LEFT, -1, ns).x > cw:
		while name_s.length() > 1 and f_big.get_string_size(name_s + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, ns).x > cw:
			name_s = name_s.left(-1)
		name_s += "…"
	draw_string(f_big, Vector2(x0, y + ns * 0.86), name_s, HORIZONTAL_ALIGNMENT_LEFT, cw, ns, text_c)
	y += ns * 1.02 + 6.0
	if st.press_name != "":
		var known: String = ("Known to the papers as %s" if skin == "e1919" else "Known as %s") % st.press_name
		draw_string(f_body, Vector2(x0, y + 18), known, HORIZONTAL_ALIGNMENT_LEFT, cw, 19, accent)
		y += 30.0
	var arch_name: String = str(sd.archetype_by_id.get(st.archetype_id, {}).get("name", st.archetype_id)).to_upper()
	var diff_name: String = str(sd.get_difficulty(st.difficulty_id).get("name", st.difficulty_id)).to_upper()
	var origin_name: String = sd.news_name(st.starting_region_id).to_upper()
	draw_string(f_caps, Vector2(x0, y + 18), "%s  ·  %s  ·  FROM %s" % [arch_name, diff_name, origin_name], HORIZONTAL_ALIGNMENT_LEFT, cw, 14, muted)
	y += 40.0

	# Figures: 2 x 2
	var tot: float = maxf(1.0, st.total_pop)
	var figs: Array = [
		["DAYS", "%d" % st.get_day(), text_c],
		["DEAD", "%s" % _short(st.global_collapsed), ThemeFactory.COL_CRIMSON_HOT],
		["COUNTRIES", "%d / %d" % [st.regions_reached, sd.regions.size()], text_c],
		["CURE", "%d%%" % int(floor(st.research_progress)), ThemeFactory.COL_CYAN],
	]
	var gx: float = cw * 0.5
	for i in range(figs.size()):
		var fx: float = x0 + gx * float(i % 2)
		var fy: float = y + 92.0 * float(i / 2)
		draw_line(Vector2(fx, fy), Vector2(fx + gx - 18, fy), Color(ThemeFactory.COL_BORDER_BRIGHT, 0.5), 1.0)
		draw_string(f_caps, Vector2(fx, fy + 22), str(figs[i][0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, muted)
		draw_string(f_big, Vector2(fx, fy + 70), str(figs[i][1]), HORIZONTAL_ALIGNMENT_LEFT, gx - 18, 40, figs[i][2])
	var pct_dead: String = "%d%%" % (100 if st.status == "victory" else int(round(st.global_collapsed / tot * 100.0)))
	var dl_w: float = f_caps.get_string_size("DEAD", HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
	draw_string(f_caps, Vector2(x0 + gx + dl_w + 12, y + 22), "·  " + pct_dead + " OF HUMANITY", HORIZONTAL_ALIGNMENT_LEFT, gx - dl_w - 30, 12, Color(ThemeFactory.COL_CRIMSON_HOT, 0.85))
	y += 196.0

	# A short story campaign may have choices before it has any earned titles.
	var rows := feats
	if rows.is_empty():
		rows = []
		for entry in st.flavor.get("story", {}).get("history", []):
			if entry.get("choice", "") != "":
				rows.append({"title": "Day %d   /   %s" % [int(entry.get("day", 0)), entry.get("title", "")], "desc": entry.choice})
	var head := "DECISIONS" if feats.is_empty() and not rows.is_empty() else "TITLES EARNED"
	if skin == "e1919":
		head = "§  " + head
	draw_string(f_caps, Vector2(x0, y + 14), head, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, accent)
	draw_line(Vector2(x0, y + 22), Vector2(x0 + cw, y + 22), Color(accent, 0.35), 1.0)
	y += 34.0
	if rows.is_empty():
		draw_string(f_body, Vector2(x0, y + 18), "None this time.", HORIZONTAL_ALIGNMENT_LEFT, cw, 17, muted)
	var shown: int = 0
	for ft in rows:
		if shown >= 4 or y > 745.0:
			break
		var t_s: String = str(ft.get("title", "")).to_upper()
		var d_s: String = str(ft.get("desc", ""))
		var dfs: int = _fit(d_s, f_body, cw * 1.9, 16, 12)
		var wrapped: bool = f_body.get_string_size(d_s, HORIZONTAL_ALIGNMENT_LEFT, -1, dfs).x > cw
		draw_string(f_big, Vector2(x0, y + 20), t_s, HORIZONTAL_ALIGNMENT_LEFT, cw, 20, ThemeFactory.COL_AMBER)
		if wrapped:
			draw_multiline_string(f_body, Vector2(x0, y + 38), d_s, HORIZONTAL_ALIGNMENT_LEFT, cw, dfs, 2, muted)
			y += 60.0
		else:
			draw_string(f_body, Vector2(x0, y + 42), d_s, HORIZONTAL_ALIGNMENT_LEFT, cw, dfs, muted)
			y += 50.0
		shown += 1
	if rows.size() > shown:
		draw_string(f_caps, Vector2(x0, y + 14), "+%d MORE" % (rows.size() - shown), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, muted)

	# --- Under the map: the epitaph
	var ep: String = _last
	var story: Dictionary = st.flavor.get("story", {})
	var story_ending := str(story.get("ending", ""))
	if story_ending != "":
		ep = story_ending
	if ep == "":
		if st.status == "defeat_countermeasure":
			ep = "%s dead before the Cure caught up." % _short(st.global_collapsed)
		else:
			ep = "It burned out with %s people still standing." % _short(st.global_unexposed + st.global_recovered)
	var ey: float = MAP_RECT.end.y + 26.0
	if skin == "e2019":
		var tag: String = "THE LAST HUMAN" if _last != "" else "THE END"
		if story_ending != "":
			tag = str(story.get("title", "THE END")).to_upper().left(28)
		var tw: float = f_caps.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 26.0
		draw_rect(Rect2(MAP_RECT.position.x, ey, tw, 40), ThemeFactory.COL_CRIMSON)
		draw_string(f_caps, Vector2(MAP_RECT.position.x + 13, ey + 26), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color.WHITE)
		draw_rect(Rect2(MAP_RECT.position.x + tw, ey, MAP_RECT.size.x - tw, 40), Color(0.96, 0.95, 0.92))
		var es: int = _fit(ep, f_body, MAP_RECT.size.x - tw - 30, 19, 13)
		draw_string(f_body, Vector2(MAP_RECT.position.x + tw + 15, ey + 27), ep, HORIZONTAL_ALIGNMENT_LEFT, MAP_RECT.size.x - tw - 24, es, Color(0.08, 0.09, 0.12))
	else:
		var lead: String = ("THE LAST HUMAN" if _last != "" else "AFTERWARDS")
		if story_ending != "":
			lead = str(story.get("title", "AFTERWARDS")).to_upper()
		draw_string(f_caps, Vector2(MAP_RECT.position.x, ey + 14), lead, HORIZONTAL_ALIGNMENT_LEFT, MAP_RECT.size.x, 13, accent)
		var es2: int = _fit(ep, f_body, MAP_RECT.size.x, 22, 14)
		draw_string(f_body, Vector2(MAP_RECT.position.x, ey + 44), ep, HORIZONTAL_ALIGNMENT_LEFT, MAP_RECT.size.x, es2, text_c)

	# --- Footer
	var span: String = "%s  —  %s" % [_date_for_day(0), _date_for_day(st.get_day())]
	draw_line(Vector2(48, H - 74), Vector2(W - 48, H - 74), Color(ThemeFactory.COL_BORDER, 0.9), 1.0)
	draw_string(f_mono, Vector2(48, H - 44), span.to_upper(), HORIZONTAL_ALIGNMENT_LEFT, -1, 15, muted)
	var foot: String = "SEED %d   ·   SLOP INC   ·   SCORE %s" % [st.initial_seed, FormatUtil.format_commas(float(st.final_score))]
	draw_string(f_caps, Vector2(W - 48 - 700, H - 44), foot, HORIZONTAL_ALIGNMENT_RIGHT, 700, 14, muted)


func _draw_over(c: Control) -> void:
	var skin: String = _skin()
	var r: Rect2 = MAP_RECT
	if map_tex == null:
		c.draw_rect(r, Color(0.02, 0.02, 0.03))
		c.draw_string(ThemeFactory.font_caps(), r.position + Vector2(0, r.size.y * 0.5), "NO MAP", HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 18, ThemeFactory.COL_TEXT_MUTED)
	# soft inner vignette so the frame reads as a window onto the map
	var v := Color(0, 0, 0, 0.0)
	var vd := Color(0, 0, 0, 0.45)
	c.draw_polygon(PackedVector2Array([r.position, r.position + Vector2(r.size.x, 0), r.position + Vector2(r.size.x, 36), r.position + Vector2(0, 36)]), PackedColorArray([vd, vd, v, v]))
	c.draw_polygon(PackedVector2Array([r.position + Vector2(0, r.size.y - 60), r.position + Vector2(r.size.x, r.size.y - 60), r.end, r.position + Vector2(0, r.size.y)]), PackedColorArray([v, v, vd, vd]))
	if skin == "e1919":
		var brass: Color = ThemeFactory.COL_BORDER_BRIGHT
		c.draw_rect(r, brass, false, 2.0)
		c.draw_rect(r.grow(6.0), Color(brass, 0.5), false, 1.0)
	elif skin == "e2019":
		c.draw_rect(r, Color(ThemeFactory.COL_BORDER_BRIGHT, 0.8), false, 1.0)
		c.draw_rect(Rect2(r.position, Vector2(6, r.size.y)), ThemeFactory.COL_CRIMSON)
	else:
		c.draw_rect(r, Color(1, 1, 1, 0.12), false, 1.0)
	# Stamp in the map's corner: the day it ended
	var f_caps: Font = ThemeFactory.font_caps()
	var stamp := "DAY %d  ·  %d %s" % [st.get_day(), st.regions_reached, "COUNTRY" if st.regions_reached == 1 else "COUNTRIES"]
	var sw: float = f_caps.get_string_size(stamp, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
	c.draw_rect(Rect2(r.position + Vector2(14, 14), Vector2(sw + 22, 28)), Color(0, 0, 0, 0.6))
	c.draw_string(f_caps, r.position + Vector2(25, 33), stamp, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1, 0.9))
