extends "res://src/ui/EditionSheet.gd"

## The programme, a tagged object and the desk that wrote the report. A
## highlight may be explored freely. Only the explicit command starts play.
const Catalogue := preload("res://src/sim/CaseCatalogue.gd")
const Studio := preload("res://src/ui/ScenarioWorkshop.gd")
var tab := "original"
var suggested := ""
var tabs := {}
var rows: Array
var cases: Array[Button]
var upper: HBoxContainer
var sub: Label
var index: ScrollContainer
var detail: VBoxContainer
var contents: HBoxContainer
var half: VBoxContainer
var foot: HBoxContainer
var launch: Button
var readings: ScrollContainer
var selected := -1
var _studio: ScrollContainer
# Teasers are short extracts of the actual calls. Show all of the words
# before the player listens and leave them in place during playback.
const EXCERPTS := {
	"night_shift": ["mara_cover","I said I’d take his Thursday. He wants to hear his daughter sing."],
	"night_shift_alt": ["otto_sunday","She picked up before I dialled."],
	"greenland_zero": ["ane_horn","Terminal light. Six people on the steps."],
	"east_asian_drift": ["lin_late","I was about to fine him."],
	"madagascar_spores": ["vola_wall","The first two are me."],
	"silent_passengers": ["bia_tag","It had a yellow strap."],
	"layover": ["gran_scarf","Come and see me this Sunday."],
	"homeward_bound": ["luc_baker","My mother can tell you how many loaves I burnt the first summer."],
	"the_slow_fold": ["june_sugar","Number one please. We share a wall."]
}
var _line: AudioStreamPlayer
var _playback: Button
var _duck := false
var _monitor: Button
var _observe := false
var _live := false
var _last: Dictionary = {}
var _short := false


func _ready() -> void:
	extent=Vector2(1312,827)
	super._ready()
	caption("Scenarios","PROGRAMME     /     NEW CAMPAIGN")
	_line=AudioStreamPlayer.new()
	_line.name="OpenChannel"
	add_child(_line)
	_line.finished.connect(_stop_extract)
	closed.connect(_stop_extract)
	half=P.col(margin,13,true)
	upper=P.row(half,7)
	for def in [["original","Stories"],["historical","Alternate history"],["community","Scenario workshop"]]:
		var b:=P.button(upper,def[1],_switch.bind(def[0]))
		b.custom_minimum_size.x=124
		tabs[def[0]]=b
	P.gap(upper)
	sub=P.text(upper,"","mono",13,P.color("muted"))
	sub.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	contents=P.row(half,25,true)
	contents.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_switch(tab,false)
	resized.connect(_respond)
	_lay.call_deferred()


func _respond() -> void:
	if not index or not is_instance_valid(index):
		return
	index.custom_minimum_size.x=clampf(size.x*.282,322.,399.)
	var h:=size.y<754.
	if h!=_short and selected>=0 and tab!="community":
		_short=h
		_details(rows[selected])


func _switch(key: String, click:=true) -> void:
	_stop_extract()
	tab=key
	if click:
		AudioManager.play_sfx("ui_click")
	for value in tabs:
		P.action(tabs[value],"chosen" if tab==value else "quiet")
	contents.visible=tab!="community"
	if _studio:
		_studio.visible=not contents.visible
	if tab=="community":
		sub.text="CHALLENGES    /    LOCAL DRAFTS"
		if not _studio:
			_studio=scroll(half)
			var studio:=Studio.new()
			studio.size_flags_horizontal=Control.SIZE_EXPAND_FILL
			_studio.add_child(studio)
		tabs[key].grab_focus()
		return
	rows=Catalogue.originals(GameState.career) if tab=="original" else Catalogue.history(GameState.career)
	sub.text="FICTION    /    %02d FILES"%rows.size() if tab=="original" else "ALTERNATE HISTORY    /    %02d FILES"%rows.size()
	P.clear(contents)
	index=scroll(contents)
	index.size_flags_horizontal=Control.SIZE_FILL
	index.custom_minimum_size.x=clampf(size.x*.282,322.,399.)
	var list:=P.col(index,1,true)
	P.rule(contents,P.color("line"),1,true)
	var leading:=P.col(contents,11,true)
	readings=scroll(leading)
	detail=P.col(readings,9,true)
	P.rule(leading,P.color("line"))
	foot=P.row(leading,11,true)
	cases.clear()
	_short=size.y<754.
	selected=-1
	for n in range(rows.size()):
		var entry:Dictionary=rows[n]
		var keycap:=IndexKey.new()
		keycap.record=entry
		keycap.index=n
		keycap.text=entry.title
		keycap.custom_minimum_size.y=67. if _short else 73.
		keycap.pressed.connect(_choose.bind(n,true))
		keycap.focus_entered.connect(_choose.bind(n,false))
		list.add_child(keycap)
		cases.append(keycap)
		P.rule(list,P.color("line"))
	for i in range(cases.size()):
		var keycap:=cases[i]
		keycap.focus_neighbor_top=keycap.get_path_to(cases[i-1] if i else tabs[key])
		keycap.focus_neighbor_bottom=keycap.get_path_to(cases[mini(i+1,cases.size()-1)])
	var chosen:int=mini(_last.get(tab,0),rows.size()-1)
	if not suggested.is_empty() and tab=="original":
		for i in rows.size():
			if rows[i].id==suggested:
				chosen=i
				break
		suggested=""
	if chosen>=0:
		_choose(chosen,false)
		cases[chosen].grab_focus()
		if chosen>0: index.ensure_control_visible.call_deferred(cases[chosen])
	_lay.call_deferred()


func _choose(n: int, click: bool) -> void:
	if not is_visible_in_tree() or n<0 or n>=rows.size() or tab=="community":
		return
	if click:
		AudioManager.play_sfx("ui_click")
	if n==selected:
		return
	_last[tab]=n
	selected=n
	for i in range(cases.size()):
		var b:=cases[i] as IndexKey
		b.chosen=i==selected
		b.queue_redraw()
	_details(rows[n])


func _details(item: Dictionary) -> void:
	_stop_extract()
	P.clear(detail)
	P.clear(foot)
	var historical:=bool(item.historical)
	var e:=str(item.era)
	var featured:Color=P.color("soft",e)
	var name_line:=P.text(detail,str(item.title),"title",31 if _short else 38,P.color("type"),e,true)
	name_line.add_theme_constant_override("line_spacing",-1)
	P.text(detail,str(item.tag).replace("ORIGIN: ",""),"label",13,featured,e,true)
	var art:=Proof.new()
	art.record=item
	art.custom_minimum_size.y=146 if _short else (188 if historical else 221)
	detail.add_child(art)
	P.text(detail,str(item.desc),"body",18 if _short else 19,P.color("type"),e,true)
	if historical and str(item.get("history",""))!="":
		P.rule(detail,P.color("line"))
		P.text(detail,"HISTORICAL RECORD    /    "+str(item.get("years","")),"label",13,P.color("soft"),"",true)
		P.text(detail,str(item.history),"body",16,P.color("muted"),"",true)
	elif EXCERPTS.has(item.id):
		var entry: Array=EXCERPTS[item.id]
		P.gap(detail,3)
		var quotation:=P.panel(detail,P.color("raised",e),15,13)
		var cue:=P.row(quotation,14)
		var by:=P.col(cue,4,true)
		var speaker:=str(item.witness)
		if item.id=="layover":
			speaker="Eli’s grandmother"
		elif item.id=="night_shift_alt":
			speaker="Otto Kern"
		P.text(by,"FROM  /  "+speaker.to_upper(),"label",12,featured,e,true)
		P.text(by,"“"+entry[1]+"”","body",17,P.color("type",e),e,true)
		_playback=P.button(cue,"Listen",_listen.bind(str(entry[0])), "quiet",e,14)
		_playback.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		_playback.custom_minimum_size=Vector2(96,38)
		_playback.tooltip_text="Play the recorded words, with the text shown alongside."
		if float(GameState.settings.get("voice_volume",.85))<=.001 or float(GameState.settings.get("master_volume",.85))<=.001:
			_playback.disabled=true
			_playback.tooltip_text="Raise the voice and master levels in Options to hear the extract."
	var progress:="%d of %d endings found"%[int(item.discovered),int(item.endings)]
	var record:=P.col(foot,3,true)
	P.text(record,str(item.interaction),"strong",16,featured,e,true)
	P.text(record,progress,"mono",13,P.color("muted"),"",true)
	_monitor=P.button(foot,"Observe",_toggle_observe,"quiet",e,15)
	_monitor.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	_monitor.custom_minimum_size=Vector2(113,43)
	_monitor.tooltip_text="Watch local decisions unfold automatically. Observed worlds keep a record without awarding career credit."
	launch=P.button(foot,"Play alternate history" if historical else "Play story",_play.bind(item),"main",e,17)
	launch.custom_minimum_size=Vector2(183,45)
	launch.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	_set_mode()
	for b in cases:
		b.focus_neighbor_right=b.get_path_to(_playback if is_instance_valid(_playback) and not _playback.disabled and _playback.is_inside_tree() else launch)
	launch.focus_neighbor_left=launch.get_path_to(cases[selected])
	readings.scroll_vertical=0


func _exit_tree() -> void:
	_stop_extract()

func _stop_extract() -> void:
	if _duck:
		AudioManager.duck_music(false)
		_duck=false
	if is_instance_valid(_line):
		_line.stop()
	if is_instance_valid(_playback):
		_playback.text="Listen"


func _listen(cue: String) -> void:
	if _line.playing:
		_stop_extract()
		return
	var path:="res://assets/audio/testimony/lead_%s.ogg"%cue
	var sound:AudioStream=load(path)
	if not sound or DisplayServer.get_name()=="headless":
		return
	_line.stream=sound
	var volume:=float(GameState.settings.get("master_volume",.85))*float(GameState.settings.get("voice_volume",.85))
	_line.volume_db=linear_to_db(maxf(.0001,volume))
	_line.play()
	_playback.text="Stop"
	_duck=true
	AudioManager.duck_music(true)


func _notification(what: int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_inside_tree() and GameState.settings.get("mute_unfocused",false):
		_stop_extract()


func _toggle_observe() -> void:
	_observe=not _observe
	_set_mode()

func _set_mode() -> void:
	var item:Dictionary=rows[selected]
	_monitor.text="Watching" if _observe else "Observe"
	P.action(_monitor,"chosen" if _observe else "quiet",item.era)
	launch.text="Watch this world" if _observe else ("Play alternate history" if item.historical else "Play story")
	var record:=foot.get_child(0)
	record.get_child(1).text="Automatic decisions. No career credit." if _observe else "%d of %d endings found"%[int(item.discovered),int(item.endings)]


func _play(item: Dictionary) -> void:
	if _live:
		return
	_live=true
	AudioManager.play_sfx("ui_click")
	var cfg:Dictionary=item.cfg.duplicate(true)
	cfg.civic=true
	cfg.cases=true
	cfg.observer=_observe
	cfg.civic_observer=_observe
	cfg.case_observer=_observe
	_stop_extract()
	GameState.pending_loaded_state=null
	GameState.pending_campaign_config=cfg
	GameState.career["last_era"]=item.era
	GameState.goto_scene("res://src/scenes/GameSession.tscn")


class IndexKey extends Button:
	const Pal := preload("res://src/ui/Print.gd")
	var record: Dictionary
	var index: int
	var chosen := false

	func _ready() -> void:
		focus_mode=Control.FOCUS_ALL
		clip_text=true
		mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		for key in ["normal","hover","pressed","focus","disabled"]:
			add_theme_stylebox_override(key,StyleBoxEmpty.new())
		for key in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]:
			add_theme_color_override(key,Color.TRANSPARENT)

	func _draw() -> void:
		var fg:=Pal.color("ink") if chosen else Pal.color("type")
		var dim:=Color(fg,.81) if chosen else Pal.color("muted")
		var key:=Pal.color("mark") if chosen else Pal.color("soft",record.era)
		if chosen or is_hovered():
			draw_rect(Rect2(Vector2.ZERO,size),Pal.color("paper") if chosen else Pal.color("raised"))
		var mid:=roundf(size.y*.5)
		var stamp:="%02d"%(index+1)
		draw_string(Pal.font("mono"),Vector2(13,mid+5),stamp,HORIZONTAL_ALIGNMENT_LEFT,-1,14,key)
		var available:=size.x-67.
		var pt:=17
		var f:=Pal.font("strong","modern")
		while pt>12 and f.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x>available:
			pt-=1
		draw_string(f,Vector2(49,mid-3),text,HORIZONTAL_ALIGNMENT_LEFT,available,pt,fg)
		var subtitle:=str(record.locality)+"   /   "+str(record.witness)
		draw_string(Pal.font("body","modern"),Vector2(49,mid+18),subtitle,HORIZONTAL_ALIGNMENT_LEFT,available,14,dim)
		if chosen:
			draw_rect(Rect2(0,0,4,size.y),Pal.color("action"))
		if has_focus():
			draw_rect(Rect2(Vector2(1.5,1.5),size-Vector2(3,3)),key,false,1.2)


class Proof extends Control:
	const Pal := preload("res://src/ui/Print.gd")
	var record: Dictionary
	var pic: Texture2D
	var tint: Color
	var paper: Color
	var scratch: Texture2D

	func _ready() -> void:
		mouse_filter=Control.MOUSE_FILTER_IGNORE
		var stock:="film" if record.era=="e1919" else "vhs"
		var src:="res://assets/tape_thumbs/%s/%s.jpg"%[stock,str(record.get("tape",""))]
		var fallback:="res://assets/art/countries/%s.jpg"%str(record.cfg.starting_region_id)
		if str(record.get("tape",""))=="" or not ResourceLoader.exists(src):
			var old:="res://assets/art/countries/era_1919/%s.jpg"%str(record.cfg.starting_region_id)
			src=old if record.era=="e1919" and ResourceLoader.exists(old) else fallback
		if ResourceLoader.exists(src):
			pic=load(src)
		tint=Pal.color("mark",record.era)
		paper=Pal.color("paper",record.era)
		scratch=ThemeFactory.grain_texture() if DisplayServer.get_name()!="headless" else null

	func _draw() -> void:
		var w:=size.x
		var h:=size.y
		var sep:=floorf(w*.468)
		var ink:=Pal.color("ink",record.era)
		draw_rect(Rect2(Vector2.ZERO,size),paper)
		var area:=Rect2(0,0,sep,h)
		if pic:
			var src:=pic.get_size()
			var s:=maxf(sep/src.x,h/src.y)
			var crop:=area.size/s
			draw_texture_rect_region(pic,area,Rect2((src-crop)*.5,crop),Color("fff2df") if record.era=="e1919" else Color.WHITE)
		else:
			draw_rect(area,Pal.color("raised",record.era))
		if scratch:
			draw_texture_rect(scratch,Rect2(Vector2.ZERO,size),true,Color(1,1,1,.072))
		var n:=record.hash()
		var x:=sep+19.
		var span:=w-x-19.
		var tag:="ALTERNATE HISTORY" if record.historical else "PERSONAL EFFECTS"
		draw_string(Pal.font("label","modern"),Vector2(x,24),tag,HORIZONTAL_ALIGNMENT_LEFT,span,12,tint)
		draw_line(Vector2(x,34),Vector2(x+span,34),Color(ink,.51))
		draw_string(Pal.font("strong","modern"),Vector2(x,h*.5),str(record.item),HORIZONTAL_ALIGNMENT_LEFT,span,19 if h<150 else 22,ink)
		draw_string(Pal.font("type"),Vector2(x,h*.5+26.),str(record.witness),HORIZONTAL_ALIGNMENT_LEFT,span,17,ink)
		draw_string(Pal.font("mono"),Vector2(x,h-14.),str(record.locality).to_upper(),HORIZONTAL_ALIGNMENT_LEFT,span-99,13,ink)
		if record.era=="e1919":
			var c:=Vector2(w-50,h-41)
			for r in [28.,32.]:
				draw_arc(c,r,0,TAU,52,Color(tint,.61),1.47,true)
			draw_string(Pal.font("type"),c+Vector2(-18,7),"1919",HORIZONTAL_ALIGNMENT_LEFT,-1,16,tint)
		else:
			for i in range(36):
				var wide:float=1.5 if ((n>>(i%24))&1) else .5
				draw_line(Vector2(w-20.-i*2.,h-29.),Vector2(w-20.-i*2.,h-12.),Color(ink,.79),wide)
		draw_rect(Rect2(sep-2.,0,4.,h),tint)
		for i in range(4):
			draw_circle(Vector2(sep,16.+float(i)*(h-32.)/3.),3.7,Pal.color("ground"))

