extends Control
## The recovered enclosure is not a campaign recording. The soundtrack
## can be heard against a still photo with a full description of the action.
signal closed
const UI:=preload("res://src/ui/TapeUI.gd")
const Stock:=preload("res://src/ui/ArchiveFinish.gd")
const Switch:=preload("res://src/ui/ArchiveKey.gd")
const Notes:=preload("res://src/ui/TapeNotes.gd")
const MOVIE:="res://assets/letters/enclosure.ogv"
const PHOTO:="res://assets/letters/enclosure.jpg"
const FINAL_PHOTO:="res://assets/letters/enclosed.jpg"
const SIGNAL:="res://assets/letters/enclosure.json"
const Monitor:=preload("res://src/ui/TapeMonitor.gd")
const CAPTIONS:=[
	[0.,"[A brass flap creaks.]   Kit — Edie? I've got it open."],
	[2.83,"Edie — Put your key through, love."],
	[5.02,"Kit — I haven't got a key."],
	[7.06,"[A key marked 6 drops through the flap.]"],
	[9.23,"Edie — Don't pick it up."],
	[10.86,"Kit — Why?   [A hand casts a shadow.]"],
	[11.98,"Edie — I can feel your hand.   [The tag moves.]"],
	[14.31,"[The flap closes.]"]
]

var _player:=VideoStreamPlayer.new()
var _paper:=TextureRect.new()
var _mat:=ShaderMaterial.new()
var _cover:Texture2D
var _final_photo:Texture2D
var _label:Label
var _slate:Label
var _keys:Array[Button]=[]
var _only_sound:=false
var _cc:=true
var _mute:=false
var _failed:=false
var _end:=false
var _last_second:=-1
var _ducked:=false
var _prior:Control


func _ready() -> void:
	add_to_group("kb_nav_root")
	_prior=get_viewport().gui_get_focus_owner()
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_STOP
	UI.backdrop(self,Color("09090a"))
	_player.expand=true
	_player.finished.connect(_on_end)
	_player.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(_player)
	_paper.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	_paper.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(_paper)
	_slate=UI.label(self,"ENCLOSURE    /    BELL STREET    /    PRIVATE COPY",15,UI.NUMBER,Stock.GILT)
	_slate.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_label=UI.label(self,"",20,UI.BODY)
	_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	_keys.append(Switch.build(self,"Pause",_play,"Play or pause    Space",17))
	_keys.append(Switch.build(self,"CC",_captions,"Captions    C",17))
	_keys.append(Switch.build(self,"Mute",_sound,"Sound    M",17))
	_keys.append(Switch.build(self,"Close",dismiss,"Return to the mailbag    Esc",17))
	_cc=bool(Notes.get_pref("cc",true))
	_mute=bool(Notes.get_pref("muted",false))
	_only_sound=bool(GameState.settings.get("recording_stills",false)) or bool(GameState.settings.get("reduced_motion",false)) or bool(GameState.settings.get("reduce_flashing",false))
	if ResourceLoader.exists(PHOTO):_cover=load(PHOTO)
	if ResourceLoader.exists(FINAL_PHOTO):_final_photo=load(FINAL_PHOTO)
	if not _only_sound and FileAccess.file_exists(SIGNAL):
		var scan=JSON.parse_string(FileAccess.get_file_as_string(SIGNAL))
		if scan is Dictionary:
			_mat.shader=load("res://assets/shaders/crt_tape.gdshader")
			Monitor.configure_signal(_mat,scan,"vhs")
			_player.material=_mat
	if ResourceLoader.exists(MOVIE):_player.stream=load(MOVIE)
	_failed=_player.stream==null
	for i in 3:_keys[i].disabled=_failed
	resized.connect(_fit)
	_fit()
	_refresh()
	UI.tab_cycle(_keys)
	if _failed:
		_keys.back().grab_focus()
		_label.text="The enclosure is unavailable."
		set_process(false)
		return
	_keys.front().grab_focus()
	_player.play()


func _refresh() -> void:
	var s:=GameState.settings
	var level:=float(s.get("master_volume",.85))*float(s.get("sfx_volume",.85))*.55
	var audible:=not _failed and not _mute and bool(s.get("tape_sound",true)) and level>0.
	_player.volume_db=linear_to_db(level) if audible else -80.
	var duck:=audible and not _player.paused and not _end
	if duck!=_ducked:
		AudioManager.duck_music(duck)
		_ducked=duck
	_keys[0].text="Replay" if _end else ("Play" if _player.paused else "Pause")
	_keys[0].face(false,true)
	_keys[1].face(false,_cc)
	_keys[2].text="Unmute" if _mute else "Mute"
	_keys[2].face(false,_mute)
	_keys[3].face(false)
	for button in _keys:button.accessibility_name=button.text
	_keys[1].accessibility_name="Captions on" if _cc else "Captions off"
	_player.visible=not _only_sound and not _end
	_paper.texture=_final_photo if _end else _cover
	_paper.visible=_only_sound or _end


func _play() -> void:
	if _failed:return
	if _end:
		_player.paused=false
		_player.play()
		_end=false
	else:
		_player.paused=not _player.paused
	_refresh()


func _captions() -> void:
	if _failed:return
	_cc=not _cc
	Notes.set_pref("cc",_cc)
	_refresh()


func _sound() -> void:
	if _failed:return
	_mute=not _mute
	Notes.set_pref("muted",_mute)
	_refresh()


func _on_end() -> void:
	_end=true
	_refresh()
	_keys[0].grab_focus()


func _fit() -> void:
	var h:=size.y
	var w:=size.x
	var ww:=floorf(minf(w-34.,(h-152.)/.75)/4.)*4.
	var x:=(w-ww)*.5
	var y:=maxf(39.,(h-70.-ww*.75)*.5)
	UI.position(_slate,x,4.,ww,31.)
	for item in [_paper,_player]:UI.position(item,x,y,ww,ww*.75)
	UI.position(_label,12.,h-107.,w-24.,48.)
	var bw:=clampf(w*.148,91.,181.)
	for i in 4:UI.position(_keys[i],w*.5+(i-2)*(bw+9.)+5.,h-53.,bw,39.)


func _process(_dt:float) -> void:
	# The timestamp on a still belongs to that photo. The playback clock
	# above it keeps time even if the player also has captions muted.
	var sec:=15 if _end else clampi(floori(_player.stream_position),0,15)
	if _last_second!=sec:
		_last_second=sec
		var mode:="STILL" if _only_sound else "PRIVATE COPY"
		_slate.text="BELL STREET    /    %s    /    00:%02d    OF    00:15"%[mode,sec]
	if _mat.shader!=null and not _end:
		_mat.set_shader_parameter("cue_time",_player.stream_position)
	var say:="End of enclosure" if _end else ""
	if not _end and _cc:
		for cue in CAPTIONS:
			if _player.stream_position<cue[0]:break
			say=cue[1]
	if _label.text!=say:_label.text=say


func _input(event:InputEvent) -> void:
	if not UI.topmost(self):return
	if event.is_action_pressed("ui_cancel"):dismiss()
	elif event is InputEventKey and event.pressed and not event.echo and not event.ctrl_pressed and not event.alt_pressed:
		match event.keycode:
			KEY_C:_captions()
			KEY_M:_sound()
			KEY_SPACE:_play()
			_:return
	else:return
	get_viewport().set_input_as_handled()


func dismiss() -> void:
	if is_queued_for_deletion():return
	if not _failed:_player.stop()
	_player.stream=null
	hide()
	if is_instance_valid(_prior) and _prior.is_visible_in_tree():_prior.grab_focus()
	closed.emit()
	queue_free()


func _exit_tree() -> void:
	if _ducked:AudioManager.duck_music(false)

