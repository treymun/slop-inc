extends Control
## Comparing an envelope requires two known recordings. A separate search
## can find them among finished campaigns without changing a case.
signal closed
signal browse(request:String)
var can_browse:=false
var recovered:=false
var _returns:Button
var _intake:Control
const Post := preload("res://src/ui/DeadLetters.gd")
const Stock := preload("res://src/ui/ArchiveFinish.gd")
const Switch := preload("res://src/ui/ArchiveKey.gd")
const UI := preload("res://src/ui/TapeUI.gd")
const Inspector := preload("res://src/ui/TapeInspector.gd")
const Face := preload("res://src/ui/LetterPage.gd")

var _restore:Control
var _page:=Face.new()
var _keys:Array[Button]=[]
var _states:Array[Label]=[]
var _names:Array[Label]=[]
var _numbers:Array[Label]=[]
var _title:Label
var _count:Label
var _note:Label
var _close:Button
var _route:Button
var _compare:Button
var _hint:Button
var _listen:Button
var _line:=AudioStreamPlayer.new()
var _speaking:=false
var _enclosure:Button
var _inspector:Control
var _current:=-1
var _clues:=false
var _complete:=false
var _available:=false
var _bottom:=0.
var _top:=0.
var _tray:=Rect2()
var _solved:=false
var _packet:Control
var _eye:=-1


func _ready() -> void:
	_restore=get_viewport().gui_get_focus_owner()
	add_to_group("kb_nav_root")
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	texture_repeat=TEXTURE_REPEAT_ENABLED
	mouse_filter=MOUSE_FILTER_STOP
	_title=UI.label(self,"Dead letters",32,UI.STOCK,Stock.IVORY)
	_count=UI.label(self,"",16,UI.BODY,Stock.GILT)
	_note=UI.label(self,"",16,UI.BODY,UI.SUB)
	_close=Switch.build(self,"Close",dismiss,"Return to the archive    Esc")
	_hint=Switch.build(self,"Hint",_clue,"Reveal a clue for each source")
	_listen=Switch.build(self,"Listen    L",_read_aloud)
	add_child(_line)
	_line.finished.connect(_silence)
	set_process(false)
	_route=Switch.build(self,"Campaign setup",_offer,"Open the campaign choices")
	_compare=Switch.build(self,"Play both",_play,"Look for a moment in both recordings    Space",17)
	_returns=Switch.build(self,"Lost & found",_look_back,"Look for these copies in completed campaigns    U")
	_returns.face(true)
	_enclosure=Switch.build(self,"",_watch,"Watch the enclosure after opening three letters")
	for i in Post.LETTERS.size():
		var b:=Button.new()
		b.flat=true
		b.mouse_default_cursor_shape=CURSOR_POINTING_HAND
		b.focus_mode=FOCUS_ALL
		for state in ["normal","hover","pressed","focus"]:
			b.add_theme_stylebox_override(state,StyleBoxEmpty.new())
		b.pressed.connect(_pick.bind(i))
		for s:Signal in [b.focus_entered,b.focus_exited,b.mouse_entered,b.mouse_exited]:
			s.connect(queue_redraw)
		add_child(b)
		_keys.append(b)
		_numbers.append(UI.label(b,"%02d"%(i+1),19,UI.NUMBER))
		_names.append(UI.label(b,Post.LETTERS[i].title,20,UI.BODY))
		_states.append(UI.label(b,"",13,UI.NUMBER))
	add_child(_page)
	_page.inspect.connect(_play)
	resized.connect(_fit)
	var choice:=-1
	for i in Post.LETTERS.size():
		var l:Dictionary=Post.LETTERS[i]
		if Post.ready(l):
			if choice<0:choice=i
			if not Post.filed(l):
				choice=i
				break
	_pick(maxi(0,choice))
	_keys[_current].grab_focus()
	Post.Notes.desk("satchel")


func _pick(index:int) -> void:
	_silence()
	if _current!=index:
		if _current!=-1:Post.Notes.desk("fold")
		_clues=false
	_current=index
	var opened:=Post.count_filed()
	_count.text="%d of %d opened     /     %d ready to compare"%[opened,Post.LETTERS.size(),Post.count_waiting()]
	_enclosure.text="Enclosure    %d / %d"%[opened,Post.ENCLOSURE] if opened<Post.ENCLOSURE else "Play enclosure"
	_enclosure.disabled=opened<Post.ENCLOSURE
	_enclosure.face(true,not _enclosure.disabled)
	_enclosure.tooltip_text="Open any three letters to play the enclosure." if _enclosure.disabled else "Play the film found at the bottom of the bag"
	for i in _keys.size():
		var letter:Dictionary=Post.LETTERS[i]
		var current:=i==_current
		var opened_it:=Post.filed(letter)
		var ready:=Post.ready(letter)
		var tag:="OPENED" if opened_it else ("READY" if ready else "ON HOLD")
		_states[i].text=tag
		_states[i].add_theme_color_override("font_color",(Stock.OXIDE if not opened_it else Color("224c45")) if current else (Stock.GILT if ready and not opened_it else Color("bbb7ac")))
		_numbers[i].add_theme_color_override("font_color",Stock.OXIDE if current else Stock.GILT)
		_names[i].add_theme_color_override("font_color",Stock.INK if current else Stock.IVORY)
		_keys[i].accessibility_name="%d. %s. %s"%[i+1,letter.title,tag]
		_keys[i].tooltip_text="Read the letter again." if opened_it else ("Both recordings recovered." if ready else "Recover both recordings to open this letter.")
	var current:Dictionary=Post.LETTERS[_current]
	_complete=Post.filed(current)
	_available=Post.ready(current)
	_page.present(current,_available,_complete,_clues,can_browse)
	_route.visible=not _available and can_browse
	_route.text=Post.route(Post.missing(current)).get("button","Campaign setup")
	_route.tooltip_text="Find the scenario without starting a game" if current.id=="face" else "Choose a year and campaign. Nothing starts until you confirm."
	_route.face(true)
	_compare.visible=not _route.visible
	_compare.disabled=not _available
	_compare.text="Replay pair" if _complete else "Play both"
	_compare.face(true,_available)
	_listen.visible=_complete
	_returns.visible=not _available and can_browse and current.id!="face"
	_hint.visible=not _complete
	_hint.text="Hide hint" if _clues else ("Hint" if _available else "Where to look")
	_hint.tooltip_text="Reveal the clues" if _available else "Show recovery instructions for both copies"
	_hint.face(true,_clues)
	_note.text="Find both recordings in play. They can come from different campaigns."
	if not _available and _clues and can_browse:
		_note.text="Select a sealed envelope to follow that lead. Nothing starts until you confirm."
	if not _available and _clues and not bool(GameState.settings.get("symptom_tapes",true)) and current.id not in ["wire","face"]:
		_note.text="To preview a trait, turn on Trait Tapes in Gameplay options."
	if _complete:
		_reading_key()
	elif _available:
		_note.text="Choose Mark or press B at the same moment. Use Notes to follow the sounds."
	_fit()
	UI.tab_cycle(_keys+_page._eyes+[_compare,_route,_hint,_returns,_listen,_enclosure,_close])
	queue_redraw()


# These are spoken letters on the voice channel. They are always opt-in.
# Toggling a reading never changes the state of either projection deck.
func _reading_level() -> float:
	var s:=GameState.settings
	return float(s.get("master_volume",.85))*float(s.get("voice_volume",.85))


func _reading_key() -> void:
	_listen.visible=_complete
	if not _complete:return
	_listen.disabled=_reading_level()<=0.
	_listen.text="Pause    L" if _speaking else ("Resume    L" if _line.stream_paused else "Listen    L")
	_listen.tooltip_text="Pause the reading. M stops it." if _speaking else "Hear this letter read aloud. The projector stays silent."
	_listen.face(true,_speaking)
	if _listen.disabled:
		_listen.tooltip_text="Turn up Master and Voices in the sound options."
		_note.text=_listen.tooltip_text
	elif _speaking or _line.stream_paused:
		_clock_line()
	elif Post.Notes.get_pref("muted",false) or not GameState.settings.get("tape_sound",true):
		_note.text="Tape sound is off. Listen plays just the voice reading."
	else:
		_note.text="Select a print or press 1 or 2 to inspect your mark."


func _clock_line() -> void:
	if not _line.stream:return
	var pos:=_line.get_playback_position()
	var letter:Dictionary=Post.LETTERS[_current]
	var who:=str(letter.from)
	if letter.id=="face":who="Edie" if pos>=7.23 and pos<18.51 else "Kit"
	var label:="Reading" if _speaking else "Paused"
	_note.text="%s    /    %s       %s of %s       M to stop"%[label,who,UI.seconds_text(floorf(pos)),UI.seconds_text(_line.stream.get_length())]


func _process(_delta:float) -> void:
	if _speaking:_clock_line()


func _read_aloud() -> void:
	if not _complete or _listen.disabled or not UI.topmost(self):return
	if _speaking:
		_line.stream_paused=true
		_duck(false)
	elif _line.stream_paused:
		_line.stream_paused=false
		_duck(true)
	else:
		var path:="res://assets/letters/%s.ogg"%Post.LETTERS[_current].id
		if not ResourceLoader.exists(path) or DisplayServer.get_name()=="headless":
			_note.text="The reading could not be played."
			return
		_line.stream=load(path)
		_line.volume_db=linear_to_db(_reading_level())
		_line.play()
		_duck(true)
	_reading_key()


func _duck(on:bool) -> void:
	if on==_speaking:return
	AudioManager.duck_music(on)
	_speaking=on
	set_process(on)


func _silence() -> void:
	_duck(false)
	if is_instance_valid(_line):
		_line.stop()
		_line.stream_paused=false
		_line.stream=null
	if is_inside_tree() and is_instance_valid(_listen):_reading_key()


func _exit_tree() -> void:
	_duck(false)


func _notification(what:int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and _speaking and GameState.settings.get("mute_unfocused",false):
		_line.stream_paused=true
		_duck(false)
		_reading_key()


func _look_back() -> void:
	if not _returns.visible or is_instance_valid(_intake):return
	var letter:Dictionary=Post.LETTERS[_current]
	_intake=preload("res://src/ui/ReturnsDesk.gd").new()
	_intake.addresses=[letter.a[0],letter.b[0]]
	_intake.request=letter.title
	_intake.closed.connect(_letters_back)
	add_child(_intake)


func _letters_back(changed:bool) -> void:
	_intake=null
	recovered=recovered or changed
	if Post.ready(Post.LETTERS[_current]):_clues=false
	_pick(_current)
	if _available:_compare.grab_focus()
	else:_returns.grab_focus()


func _offer(side:=-1) -> void:
	if _available or not can_browse:return
	var route:=Post.route(Post.missing(Post.LETTERS[_current],side))
	if not route.is_empty():browse.emit(route.request)


func follow(source:String) -> void:
	var i:=Post.find_letter(source)
	if i<0:return
	_pick(i)
	if not _available and not _clues:_clue()
	_keys[i].grab_focus()


func _clue() -> void:
	if _complete:return
	Post.Notes.desk("margin")
	_clues=not _clues
	_pick(_current)


func _play(eye:=-1) -> void:
	if not _available and eye>=0 and _clues:
		_offer(eye)
		return
	if is_instance_valid(_inspector) or not _available:return
	var letter:Dictionary=Post.LETTERS[_current]
	var pair:=Post.match_pair(letter)
	if pair.is_empty():
		_note.text="One copy could not be threaded. Return to the archive to check it."
		return
	_silence()
	_eye=eye
	_solved=false
	Post.Notes.desk("spool" if pair.a.film else "deck")
	_inspector=Inspector.new()
	add_child(_inspector)
	_inspector.closed.connect(_back)
	_inspector.marked.connect(_test)
	var options:={"title":letter.clue,"transient":true,"score":false,"paused":_complete,
		"at":Post.replay_position(letter,pair),"restore_pair":_complete,"active":_eye if _eye>=0 else Post.replay_source(letter)}
	_inspector.open_recording(pair.a,pair.b,options)
	if _complete:
		_inspector._announce("Held at your original mark. Press Space to play from here.")
	else:
		_inspector._announce("Listen with 1 or 2. Press 3 for both pictures. B marks your answer.")


func _test(_host:String,_source:String,_mark:String,at:float) -> void:
	if not is_instance_valid(_inspector):return
	var letter:Dictionary=Post.LETTERS[_current]
	if Post.file(letter,at,_inspector.bench.active):
		_solved=true
		_inspector.dismiss()
		return
	var pair:=Post.match_pair(letter)
	if pair.is_empty():return
	Post.Notes.desk("pencil")
	_inspector.reply_to_mark("Too early. Move forward and mark again." if at<pair.at else "Too late. Step back and mark again.")


func _back() -> void:
	_inspector=null
	_pick(_current)
	if _solved:
		_page.opened()
		Post.Notes.desk("unseal")
	if _eye>=0 and _page._eyes[_eye].visible:_page._eyes[_eye].grab_focus()
	else:_compare.grab_focus()
	_eye=-1


func _watch() -> void:
	if _enclosure.disabled:return
	if is_instance_valid(_packet) or Post.count_filed()<Post.ENCLOSURE:return
	_silence()
	_packet=preload("res://src/ui/Enclosure.gd").new()
	add_child(_packet)
	_packet.closed.connect(_put_away)


func _put_away() -> void:
	_packet=null
	_enclosure.grab_focus()


func _fit() -> void:
	if _current<0:return
	var mx:=floorf(maxf((size.x-1490.)*.5,clampf(size.x*.031,16.,60.)))
	var w:=size.x-mx*2.
	var h:=size.y
	var short:=h<720.
	_top=69. if short else 85.
	_bottom=h-(58. if short else 73.)
	var left:=floorf(clampf(w*.249,249.,386.))
	var edge:=floorf(clampf(w*.024,13.,57.))
	var middle:=mx+left+edge
	var wide:=w-left-edge
	_tray=Rect2(mx,_top,left,_bottom-_top)
	UI.position(_title,mx,8.,left,_top-15.)
	UI.position(_count,middle,10.,wide-315.,_top-19.)
	UI.position(_close,mx+w-89.,_top*.5-18.,89.,35.)
	UI.position(_enclosure,mx+w-288.,_top*.5-18.,185.,35.)
	UI.position(_page,middle,_top,wide,_bottom-_top)
	var pitch:=(_bottom-_top-18.)/float(_keys.size())
	for i in _keys.size():
		var key:=_keys[i]
		var kh:=floorf(pitch)-4.
		var kw:=left-20.
		UI.position(key,mx+10.,_top+11.+pitch*i,kw,kh)
		UI.position(_numbers[i],14.,0.,37.,kh)
		UI.position(_names[i],57.,kh*.5-22.,kw-65.,25.)
		_names[i].add_theme_font_size_override("font_size",16 if kw<244 else (18 if short else 20))
		UI.position(_states[i],58.,kh*.5+3.,kw-66.,18.)
	var y:=(_bottom+h)*.5-19.
	UI.position(_compare,mx+w-163.,y,163.,39.)
	UI.position(_route,mx+w-163.,y,163.,39.)
	UI.position(_hint,mx+w-305.,y,131.,39.)
	UI.position(_listen,mx+w-305.,y,131.,39.)
	UI.position(_returns,mx+w-447.,y,131.,39.)
	UI.position(_note,mx,y,w-(464. if _returns.visible else 325.),39.)
	_note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	queue_redraw()


func _draw() -> void:
	if _current<0:return
	var r:=Rect2(Vector2.ZERO,size)
	Stock.paint(self,r,Stock.WOOD,Color("716c6a"))
	Stock.paint(self,Rect2(0,_top-2.,size.x,_bottom-_top+4.),Stock.CLOTH,Color("605951"))
	Stock.paint(self,_tray,Stock.WOOD,Color("bdb5b1"))
	Stock.bevel(self,_tray,Color("866247"),Stock.DEPTH,2.)
	for i in _keys.size():
		var key:=_keys[i]
		var focused:=key.has_focus() or key.is_hovered()
		var rect:=key.get_rect()
		var light:=i==_current
		draw_rect(rect.grow(2.),Stock.DEPTH)
		Stock.paint(self,rect,Stock.PAPER if light else Stock.VULCANITE,Color.WHITE if light or focused else Color("d0c8be"))
		Stock.bevel(self,rect,Stock.IVORY if light else Color("595854"),Stock.INK)
		draw_line(rect.position+Vector2(44,6),Vector2(rect.position.x+44.,rect.end.y-6.),Stock.OXIDE if light else Stock.EDGE)
		if focused:draw_rect(rect.grow(2.),Stock.TUNGSTEN,false,2.5)
		var corner:=Vector2(rect.end.x-18.,rect.position.y+15.)
		if _states[i].text=="READY":draw_circle(corner,3.,Stock.OXIDE if light else Stock.TUNGSTEN)
		if _states[i].text=="OPENED":
			draw_polyline(PackedVector2Array([corner+Vector2(-6.,0.),corner+Vector2(-2.,3.),corner+Vector2(5.,-5.)]),Stock.OXIDE if light else Stock.GILT,2.,true)


func _input(event:InputEvent) -> void:
	if not UI.topmost(self):return
	# A lead can change scene before the key handler returns.
	var screen:=get_viewport()
	if event.is_action_pressed("ui_cancel"):
		dismiss()
	elif event is InputEventKey and event.pressed and not event.echo and not event.alt_pressed and not event.ctrl_pressed:
		match event.keycode:
			KEY_BRACKETLEFT, KEY_BRACKETRIGHT:
				_pick(posmod(_current+(-1 if event.keycode==KEY_BRACKETLEFT else 1),_keys.size()))
				_keys[_current].grab_focus()
			KEY_1, KEY_2:
				var side:=0 if event.keycode==KEY_1 else 1
				if _page._eyes[side].visible:_play(side)
			KEY_U:_look_back()
			KEY_L:_read_aloud()
			KEY_M:_silence()
			KEY_SPACE:
				if _returns.has_focus():_look_back()
				elif _listen.has_focus():_read_aloud()
				elif _page._eyes[0].has_focus():_play(0)
				elif _page._eyes[1].has_focus():_play(1)
				else:_play()
			_:return
	else:return
	screen.set_input_as_handled()


func dismiss() -> void:
	if is_queued_for_deletion():return
	_silence()
	hide()
	if is_instance_valid(_restore) and _restore.is_visible_in_tree():_restore.grab_focus()
	closed.emit()
	queue_free()

