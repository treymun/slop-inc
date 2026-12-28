extends Button

## All countries retain real button focus, search metadata and names for
## accessibility. A single draw pass keeps a 156-row roster cheap to open.
const P := preload("res://src/ui/Print.gd")
const Chart := preload("res://src/ui/TimelineChart.gd")
const WIDTHS := [.275,.135,.14,.15,.14,.16]
const MODES := ["name","active","loss","response","closed","gdp"]
const NAMES := ["Country","Infected","Dead %","Response","Closed","Output"]
var row:Dictionary
var era: String
var anchor:=false:
	set(v):
		anchor=v
		queue_redraw()


func setup(data:Dictionary, when: String):
	row=data
	era=when
	focus_mode=Control.FOCUS_ALL
	mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	custom_minimum_size.y=39
	set_meta("query",row.query)
	accessibility_name="%s, %s infected, %s dead. Open on map." % [row.name,FormatUtil.format_commas(row.active),FormatUtil.format_commas(row.dead)]
	tooltip_text="Show %s on the world map" % row.name
	var c:=P.color("ink" if era=="e1919" else "type",era)
	for key in ["normal","hover","pressed","focus"]:
		var opacity:=0. if key=="normal" else .1
		add_theme_stylebox_override(key,P.style(Color(c,opacity),0,0,c,1 if key=="focus" else 0))


func _draw():
	if row.is_empty():return
	var paper:=era=="e1919"
	var ink:=P.color("ink" if paper else "type",era)
	var mark:=P.color("mark" if paper else "soft",era)
	var alarm:=P.color("mark" if paper else "key",era)
	var small:=size.x<750.
	var text_size:=14 if small else 16
	var flags: Array=[]
	for item in row.shut: flags.append(str(item).capitalize())
	var closures:=" / ".join(flags)
	if row.gates.is_empty(): closures="—"
	elif row.shut.is_empty(): closures="None"
	elif row.shut.size()==row.gates.size(): closures="All"
	var data:=[row.name,FormatUtil.format_pop(row.active),Chart.percentage(row.loss),Chart.percentage(row.response),closures,FormatUtil.format_money(row.gdp)]
	if anchor:
		draw_rect(Rect2(Vector2.ZERO,size),Color(mark,.10))
		draw_rect(Rect2(0,0,4,size.y),mark)
	var x:=0.
	for i in WIDTHS.size():
		var width:float=size.x*WIDTHS[i]
		var label:String=data[i]
		var shade:=ink
		if i==1 and row.active>=.5:shade=alarm
		elif i==4 and row.closed>0:shade=alarm
		elif i==3 and row.response>.75:shade=mark
		var face:=P.font("strong" if i in [0,4] else "number",era)
		var fs:=text_size
		var max_w:=width-18
		if i==0 and row.share>0.: max_w-=13
		if face.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x>max_w:
			fs=13 if small else 14
			if face.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x>max_w:
				var cut:=label.length()-1
				while cut>0 and face.get_string_size(label.left(cut)+"…",HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x>max_w:cut-=1
				label=label.left(cut)+"…"
		var at:=Vector2(x+9,size.y*.5+fs*.32)
		draw_string(face,at,label,HORIZONTAL_ALIGNMENT_LEFT if i==0 else HORIZONTAL_ALIGNMENT_RIGHT,int(max_w),fs,shade)
		if i==0 and row.share>0.:
			draw_rect(Rect2(x+width-15,size.y*.5-4,7,7),mark)
		if i==3:
			draw_rect(Rect2(x+9,size.y-6,width-18,2),Color(ink,.14))
			if row.response>0:draw_rect(Rect2(x+9,size.y-6,(width-18)*clampf(row.response,0.,1.),2),mark)
		x+=width
	draw_line(Vector2(0,size.y-1),size-Vector2(0,1),Color(ink,.13))

