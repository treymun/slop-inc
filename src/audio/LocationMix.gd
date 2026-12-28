extends Node
## Match sound to the same street fields as the live view. No simulated
## people on an abandoned street and no archival guess at who was there.
const ROOT:="res://assets/audio/locations/"
const OFFICE:={"e1919":"paper","e2019":"desk","modern":"tower"}
var _channels:Dictionary={}
var _levels:Dictionary={}
var _targets:Dictionary={}
var _seeds:Dictionary={}
var _mix:=.0
var _speech:=false
var _accent:=1.
var _active:=false
var _is_street:=false
var _season:=""
var _withdraw:=false
var _office:=1.
var _fingerprint:=0
var _cam:=0
var _location:Dictionary={}
var _receiver:=false
var _running:=false
var _noise:=.0
var _reel:=false
var _sound_on:=true


func _ready()->void:
	process_mode=Node.PROCESS_MODE_ALWAYS
	set_process(false)


func _exit_tree()->void:
	clear()


func clear()->void:
	_active=false
	_targets.clear()
	_location.clear()
	_receiver=false
	_is_street=false
	for p:AudioStreamPlayer in _channels.values():
		p.stop()
		p.stream=null
		p.queue_free()
	_channels.clear()
	_levels.clear()
	set_process(false)


func mix(gain:float,spoken:bool,tapes:bool) -> void:
	_mix=maxf(0.,gain)
	_speech=spoken
	if tapes!=_sound_on:
		_sound_on=tapes
		_update()
	for id:String in _channels:
		_volume(id)
	if _mix==.0:
		for id:String in _channels:
			var p:AudioStreamPlayer=_channels[id]
			p.stop()
			p.stream=null
			p.queue_free()
		_channels.clear()
		_levels.clear()
		set_process(false)
	elif _active or _receiver or not _channels.is_empty():
		set_process(true)


func _volume(id:String)->void:
	var p:AudioStreamPlayer=_channels[id]
	var gain:=float(_levels[id])
	var local:=id in ["reel","carrier"]
	if local and not _sound_on:gain=.0
	p.volume_linear=_mix*gain*(_accent if not local else 1.)


func map(era:String,on:bool,floor_gain:float,withdraw:bool) -> void:
	_season=era
	_active=on
	_office=floor_gain
	_withdraw=withdraw
	if not on:
		_location={}
		_is_street=false
	_update()


func street(fields:Dictionary,angle:int)->void:
	_location=fields
	_is_street=not fields.is_empty()
	_cam=angle
	_fingerprint=absi(str(fields.get("region","")).hash())
	_update()


func receiver(active:bool,running:bool,film:bool,quality:float) -> void:
	_receiver=active
	_running=running
	_reel=film
	_noise=clampf(1.-quality,0.,1.)
	_update()


static func outdoor(era:String,c:Dictionary,angle:int)->Dictionary:
	if c.is_empty():return {}
	var stopped:=bool(c.get("vacant",false))
	var flow:=.0 if stopped else clampf(c.get("activity",1.),0.,1.)
	var after:=str(c.get("light","")) in ["night","dusk"]
	if after:flow*=.63
	if not c.get("open",true):flow*=.52
	var storm:=str(c.get("weather",""))
	var wind:=clampf(float(c.get("wind",.1)),0.,1.)
	var mixdown:={"wind":.29+.39*wind+.24*(1.-flow)}
	var distant:=angle==0
	var land:=str(c.get("layout",""))
	var quay:=bool(c.get("water",false)) or land in ["quay","lake","river","canal","harbour"]
	if quay:mixdown.tide=.65 if distant else .39
	if storm in ["rain","storm"]:
		mixdown.rain=(.83 if storm=="storm" else .55)*(.84 if distant else 1.)
	elif storm in ["snow","dust"]:mixdown.wind+=.17
	if flow>.035:
		var rolling:="steam" if era=="e1919" else "tram"
		var lane:="pave" if era=="e1919" else "road"
		var weight:=.56 if land=="rail" else (.44 if quay else .95)
		var distance:=.7 if distant else 1.
		mixdown[lane]=flow*distance*weight
		if land=="rail" and not c.get("closed",false):
			mixdown[rolling]=flow*(.67 if distant else .96)
	return mixdown


func _update()->void:
	_targets={}
	if _active and _is_street:
		_targets=outdoor(_season,_location,_cam)
	elif _active and not _withdraw and _office>.015:
		_targets[OFFICE.get(_season,"tower")]=.43*_office if _season=="e1919" else .34*_office
	if _receiver:
		_targets={}
		if _running and _sound_on:
			if _reel:_targets.reel=.18
			elif _noise>.16:_targets.carrier=.085+.31*_noise
	if _mix>0. and (not _targets.is_empty() or not _channels.is_empty()):set_process(true)


func _begin(id:String)->void:
	var s:=load(ROOT+id+".ogg") as AudioStreamOggVorbis
	if not s:return
	s.loop=true
	var p:=AudioStreamPlayer.new()
	_channels[id]=p
	_levels[id]=.0
	p.stream=s
	p.name=id.capitalize().replace(" ","")+"Bed"
	p.volume_db=-80.
	add_child(p)


func _process(delta:float)->void:
	var dt:=minf(.12,delta)
	_accent=move_toward(_accent,.27 if _speech else 1.,dt*(5. if _speech else .6))
	for id:String in _targets:
		if not _channels.has(id):_begin(id)
		var p:AudioStreamPlayer=_channels.get(id)
		if p!=null and not p.playing:
			var seed_value:=(_fingerprint+int(id.hash())+31*int(_seeds.get(id,0)))%127
			var pos:=float(absi(seed_value))/127.
			p.pitch_scale=1.+.034*(pos-.5)
			p.play(p.stream.get_length()*.86*pos)
			_seeds[id]=1+int(_seeds.get(id,0))
	var gone:Array=[]
	for id:String in _channels:
		var goal:=float(_targets.get(id,0.))
		var value:=float(_levels[id])
		var rate:=.64 if _is_street else .44
		if goal<value:rate=.83
		if _receiver or id in ["reel","carrier"]:rate=3.6
		_levels[id]=move_toward(value,goal,dt*rate)
		_volume(id)
		if goal==0. and _levels[id]<=.0:gone.append(id)
	for id:String in gone:
		var p:AudioStreamPlayer=_channels[id]
		p.stop()
		p.stream=null
		p.queue_free()
		_channels.erase(id)
		_levels.erase(id)
	if _channels.is_empty():set_process(false)
