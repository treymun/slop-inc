extends Node
## Two independently gain-ramped transports, neither of them set to loop.
## Keep only the playing files resident. Never seek a running Vorbis stream.
const Plan:=preload("res://src/audio/ScorePlan.gd")
const PATH:="res://assets/audio/score/"
var _players:Array[AudioStreamPlayer]=[]
var _faders:=[0.,0.]
var _incoming:=-1
var _current:=""
var _age:=0.
var _history:Array=[]
var _mood:=""
var _pending:=""
var _era:=""
var _wait:=.0
var _held:=.0
var _sent:=0
var _rate:=1.
var _bus:=.0
var _duck:=1.
var _duck_target:=1.
var _close:=1.
var _close_target:=1.
var _running:=false
var _speaker:=false
var _place:=""
var _level:=1.
var _pad:=0.
var _seen_ward:=false


func _ready() -> void:
	process_mode=Node.PROCESS_MODE_ALWAYS
	for i in 2:
		var ch:=AudioStreamPlayer.new()
		ch.name="Player%d"%i
		ch.volume_db=-80.
		add_child(ch)
		_players.append(ch)
		ch.finished.connect(_finished.bind(i))
	set_process(false)


func mix(gain:float,spoken:bool,direct:=false) -> void:
	_bus=maxf(0.,gain)
	_speaker=spoken
	_duck_target=.23 if spoken else 1.
	if direct or _bus==0.:_duck=_duck_target
	_apply()


func street(on:bool) -> void:
	_close_target=.58 if on else 1.


func _apply() -> void:
	for i in 2:
		if _players[i].stream:
			_players[i].volume_linear=_bus*_duck*_close*_level*smoothstep(.0,1.,float(_faders[i]))


func stop() -> void:
	_running=false
	_mood=""
	_era=""
	_pending=""
	_place=""
	_current=""
	_history.clear()
	_incoming=-1
	_wait=.0
	_age=.0
	_seen_ward=false
	for i in 2:_free_track(i)
	set_process(false)


func _free_track(i:int)->void:
	var p:=_players[i]
	p.stop()
	p.stream=null
	p.volume_db=-80.
	_faders[i]=0.


func follow(era:String,place:String,emotion:String) -> void:
	if not _running or _place!=place or (era!=_era and place=="map"):
		_place=place
		_era=era
		_running=true
		_seen_ward=false
		_sent=0
		_level=.90 if place=="map" else 1.
		_pad=2.35 if place=="record" else .0
		if place!="map":street(false)
		set_process(true)
		_turn(emotion,true)
		return
	_era=era
	if _pending!=emotion:
		_pending=emotion
		_held=.0
		if _pending=="silence" or (_pending=="ward" and not _seen_ward):
			_turn(emotion,true)


func _turn(next:String,cut:bool) -> void:
	var previous:=_mood
	_mood=next
	_pending=next
	_held=.0
	_rate=.76 if cut else .32
	_age=.0
	if next in ["ward","recall"]:_seen_ward=true
	_incoming=-1
	_current=""
	_wait=_pad
	_pad=.0
	if next=="silence":return
	if previous=="silence":_wait=maxf(_wait,1.5)
	if _wait<=.0:_play(true)


func _play(first:bool) -> void:
	var name_list:=Plan.order(_era,_mood)
	if name_list.is_empty():return
	var title:=str(name_list[0]) if first else Plan.pick(_era,_mood,_history)
	if first and not _history.is_empty() and title==_history.back():
		title=Plan.pick(_era,_mood,_history)
	var i:=0 if _faders[0]<=_faders[1] else 1
	_free_track(i)
	var source:=load(PATH+title+".ogg") as AudioStreamOggVorbis
	if source==null:
		_wait=10.
		return
	_incoming=i
	var p:=_players[i]
	_current=title
	p.stream=source
	_age=.0
	_sent+=1
	_history.append(title)
	if _history.size()>12:_history.pop_front()
	p.play()


func _finished(i:int) -> void:
	if _players[i].playing:return
	_free_track(i)
	if i!=_incoming:return
	_incoming=-1
	_current=""
	_wait=Plan.waiting(_mood,_sent)


func _process(delta:float) -> void:
	if not _running:return
	_age+=delta
	_held+=delta
	# Don't restart on momentary jumps in the meter, or play the first
	# second of several tracks in succession on fast forward.
	if _pending!=_mood:
		var urgent:=_pending in ["after","crisis","recall"]
		if (_age>=(7.5 if urgent else 21.) or _mood=="silence") and _held>=(1.3 if urgent else 4.):
			_turn(_pending,false)
	if _incoming<0 and _mood!="silence":
		_wait-=delta
		if _wait<=0 and (not _speaker or (_place=="record" and _sent==0)):_play(_sent==0)
	var dt:=minf(.1,delta)
	_duck=move_toward(_duck,_duck_target,dt*(5. if _speaker else .54))
	_close=move_toward(_close,_close_target,dt*.58)
	for i in 2:
		if _players[i].stream==null:continue
		if i==_incoming:
			_faders[i]=minf(1.,float(_faders[i])+dt*maxf(.31,_rate))
		else:
			_faders[i]=maxf(.0,float(_faders[i])-dt*_rate)
			if _faders[i]<=0:_free_track(i)
	_apply()
