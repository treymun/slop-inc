extends SceneTree
## Exercise the provenance of every envelope, mixed clocks, proof through
## captions, personal marks and persistence in an isolated archive.
const Lab := preload("res://tests/foundations/Lab.gd")
var game
var post
var bag
var checks:=0
var failures:=0


func _initialize():
	if not Lab.isolated():
		quit(9)
		return
	run.call_deferred()


func check(value:bool,what:String):
	checks+=1
	if not value:
		print("FAIL ",what)
		failures+=1


func settle():
	for i in 3:
		await process_frame


func mail(i:int):
	var letter=post.LETTERS[i]
	var id:String=letter.id
	bag._pick(i)
	check(not bag._available and bag._compare.disabled,"no evidence "+id)
	for row in [letter.a,letter.b]:
		var source=post.address(row)
		check(source.sealed and source.size()==2 and not source.ref.ends_with(" 000"),"number only "+id)
	check(not post.file(letter,0.),"no filing sealed "+id)
	bag._read_aloud()
	check(not bag._listen.visible and not bag._line.stream,"no reading under seal "+id)
	check(not bag._page._eyes[0].visible and not bag._page._eyes[1].visible and post.photograph(letter,{},0).is_empty(),"no proof "+id)
	for side in 2:
		var ref:String=post.missing(letter,side)
		check(ref==[letter.a[0],letter.b[0]][side] and post.find_letter(ref)==i,"lead "+ref)
		var lead=post.route(ref)
		if id=="face":
			check(lead.request=="night_shift" and not lead.has("era"),"case file "+ref)
		else:
			check(lead.request==ref and (lead.era=="e1919")==ref.begins_with("film:"),"edition "+ref)
			check((lead.role=="parasite")==ref.ends_with("ab_hive"),"hive "+ref)
			check((lead.role=="revenant")==ref.ends_with("ab_risen"),"risen "+ref)
	bag._clue()
	check(not bag._page._eyes[0].visible and not bag._page._eyes[1].visible,"no exit from nested view "+id)
	check(bag._page._body.text.contains(post.ROUTES[letter.a[0]]) and bag._page._body.text.contains(post.ROUTES[letter.b[0]]),"two route hints "+id)
	bag._clue()
	check(not bag._page._photos[0].texture and not bag._page._photos[1].texture,"no photos "+id)
	bag.can_browse=true
	bag._clue()
	check(bag._route.visible and bag._page._eyes[0].visible and bag._page._eyes[1].visible,"follow either lead "+id)
	game.career.tapes_seen[letter.a[0]]=true
	check(post.missing(letter)==letter.b[0] and post.missing(letter,0).is_empty(),"only unclaimed "+id)
	bag._pick(i)
	check(not bag._page._eyes[0].visible and bag._page._eyes[1].visible,"second lead "+id)
	bag.can_browse=false
	bag._clue()
	check(bag._page._photos[0].texture!=null and not bag._page._photos[1].texture,"one photo "+id)
	check(not post.ready(letter) and post.match_pair(letter).is_empty(),"one copy "+id)
	game.career.tapes_seen[letter.b[0]]=true
	bag._pick(i)
	check(post.count_waiting()==1 and not bag._compare.disabled,"pair available "+id)
	check(not bag._listen.visible and not bag._line.stream,"reading still hidden "+id)
	var pair=post.match_pair(letter)
	check(not pair.is_empty(),"shared time "+id)
	if pair.is_empty():return
	for row in [pair.a,pair.b]:
		var frame:float=(pair.at+row.offset)*row.rate
		check(abs(frame-round(frame))<.001,"exposed frame "+id)
		check(not row.captions.is_empty(),"transcript available "+id)
	check(not post.file(letter,NAN) and not post.file(letter,INF) and not post.file(letter,-.01),"finite only "+id)
	check(not post.file(letter,pair.at+pair.margin+.01),"outside late "+id)
	check(not post.file(letter,pair.at-pair.margin-.01),"outside early "+id)
	bag._clue()
	check(bag._page._body.text.contains(letter.b_hint),"paired hint "+id)
	bag._play()
	await settle()
	var deck=bag._inspector
	check(not deck._failure and deck.bench.sources.size()==2,"threaded "+id)
	if deck._failure:
		deck.dismiss()
		return
	deck.bench.seek(0.,true)
	deck.mark_frame()
	check(deck._status.text.contains("Too early") and deck.bench.paused,"early held "+id)
	check(not post.filed(letter) and deck._marks.is_empty(),"private mark "+id)
	deck.bench.seek(pair.at+.19,true)
	check(not deck._status.text.contains("Too early"),"clear old feedback "+id)
	var listening:int=1 if i%2 or i==2 else 0
	var at:float=deck.bench.at
	deck.bench.choose(listening,true)
	deck.mark_frame()
	await settle()
	check(bag._inspector==null and post.filed(letter),"letter "+id)
	check(bag._page._body.text==letter.letter and not bag._hint.visible,"open page "+id)
	check(post.count_filed()==i+1 and post.count_waiting()==0,"count "+id)
	check(bag._listen.visible and not bag._listen.disabled and not bag._line.stream,"reading opt-in "+id)
	var voice:AudioStream=load("res://assets/letters/%s.ogg"%id)
	check(voice!=null and voice.get_length()>20. and voice.get_length()<30. and not voice.loop,"complete reading "+id)
	game.settings.voice_volume=0.
	bag._pick(i)
	bag._read_aloud()
	check(bag._listen.disabled and not bag._line.stream,"voice slider "+id)
	game.settings.voice_volume=.8
	bag._pick(i)
	check(not bag._listen.disabled,"voice restored "+id)
	check(bag._enclosure.disabled==(i+1<post.ENCLOSURE),"enclosure lock "+id)
	check(post.file(letter,pair.at),"second answer "+id)
	check(absf(at-post.replay_position(letter,pair))<.0001,"first answer kept "+id)
	# Both prints are taken from the held pair, including the reference
	# clock that did not supply the player's audio at the time.
	for probe in [-pair.margin,0.,pair.margin,at-pair.at]:
		game.career.viewing_shelf.letters[id].at=pair.at+probe
		for side in 2:
			var image:Dictionary=post.photograph(letter,pair,side)
			var row=pair.a if side==0 else pair.b
			var expected=floori((pair.at+probe+row.offset)*row.rate+.001)
			check(image.get("local",-1)==expected and image.get("fps",0)==row.rate,"photo time "+id)
			check(image.get("print") is Texture2D and image["print"].get_size()==Vector2(288,216),"proof "+id)
	game.career.viewing_shelf.letters[id].at=at
	for side in 2:
		check(bag._page._eyes[side].visible and bag._page._photos[side].texture is ImageTexture,"attached "+id)
		bag._play(side)
		await settle()
		var at_print=bag._inspector
		check(at_print.bench.active==side and at_print.bench.paused and at_print.bench.split,"held from print "+id)
		check(absf(at_print.bench.at-at)<.0001,"time from print "+id)
		at_print.dismiss()
		await settle()
		check(post.replay_source(letter)==listening,"saved ear from print "+id)
	bag._play()
	await settle()
	deck=bag._inspector
	check(deck.bench.active==listening and deck.bench.paused,"saved ear "+id)
	check(absf(deck.bench.at-at)<.0001,"no time drift "+id)
	deck.dismiss()
	await settle()


func cassette():
	var sound=root.get_node("AudioManager")
	var enclosure=load("res://src/ui/Enclosure.gd")
	var start:int=sound._duck_count
	var prev:=-1.
	for line in enclosure.CAPTIONS:
		check(line[0]>prev and line[0]<15.2 and line[1].length()<=64,"transcript "+str(line[0]))
		prev=line[0]
	for guard in ["","reduce_flashing","reduced_motion","recording_stills"]:
		for key in ["reduce_flashing","reduced_motion","recording_stills"]:game.settings[key]=key==guard
		game.career.viewing_shelf.muted=false
		game.career.viewing_shelf.cc=true
		game.settings.tape_sound=true
		bag._watch()
		var film=bag._packet
		await settle()
		check(not film._failed and film._final_photo and film._cover,"all media "+guard)
		if film._failed:
			film.dismiss()
			await settle()
			continue
		check(film._paper.visible==(guard!="") and film._player.visible==(guard==""),"safe presentation "+guard)
		if guard=="":
			check(film._mat.get_shader_parameter("revision")==8.,"correct deck")
			check(film._mat.get_shader_parameter("strain_at")>7.,"handling cue")
		check(sound._duck_count==start+1,"listening "+guard)
		film._play()
		check(film._player.paused and sound._duck_count==start,"pause "+guard)
		film._captions()
		await settle()
		check(film._label.text.is_empty(),"captions off "+guard)
		film._captions()
		film._play()
		film._sound()
		check(film._player.volume_db<=-79. and sound._duck_count==start,"mute "+guard)
		film._sound()
		check(sound._duck_count==start+1,"resume "+guard)
		film.dismiss()
		await settle()
		check(sound._duck_count==start and bag._packet==null,"clean close "+guard)


func recover():
	var player=load("res://src/ui/TapeMonitor.gd").new()
	player.inspection=true
	root.add_child(player)
	await settle()
	var st=load("res://src/sim/SimState.gd").new()
	st.era_id="e1919"
	player.show_tape("sy_sweating","Preview",1)
	player.show_recorded(st,"sy_sweating","In progress")
	st.status="victory"
	st.civic.observer=true
	player.show_recorded(st,"sy_sweating","Observer")
	st.civic.clear()
	st.is_tutorial=true
	player.show_recorded(st,"sy_sweating","Tutorial")
	st.is_tutorial=false
	player.show_recorded(st,"not_a_recording","Missing")
	check(not player._showing and game.career.tapes_seen.is_empty(),"no credit for absent or ineligible records")
	player.stamp="MAR 21, 1919"
	player.show_recorded(st,"tr_water_1","Shared reel")
	check(player._showing and game.career.tapes_seen.has("film:tx_water"),"resolve era and alias")
	check(game.career.tape_dates.get("film:tx_water")==player.stamp and player._sticker._date=="MAR 1919","source month follows campaign")
	player.stamp=""
	player.show_tape("tx_water","Archive",1)
	check(player._sticker._date=="MAR 1919","month survives in archive")
	player.stamp="MAY 19, 1921"
	player.show_tape("hi_wireless","Wireless",1)
	check(player._sticker._date=="NOV 1920","historical date independent")
	st.era_id="modern"
	player.show_recorded(st,"ns_berlin","Needs a case receipt")
	check(game.career.tapes_seen.size()==1,"no receipt substitution")
	player.stamp="JAN 3, 2026"
	player.show_recorded(st,"ev_discovered","Report")
	player.stamp="FEB 6, 2027"
	player.show_recorded(st,"ev_discovered","Another report")
	check(game.career.tapes_seen.size()==2 and game.career.tapes_seen.has("tape:ev_discovered"),"seen across worlds")
	check(game.career.tape_dates.get("tape:ev_discovered")=="JAN 3, 2026","preserve first event date")
	player.hide_tape(true)
	player.queue_free()
	await settle()
	game.career.tapes_seen={}
	game.career.tape_dates={}


func run():
	game=root.get_node("GameState")
	post=load("res://src/ui/DeadLetters.gd")
	game.career["tapes_seen"]={}
	var personal={"tape:sy_sweating":[.31]}
	game.career["viewing_shelf"]={"marks":personal.duplicate(true),"cc":true}
	game.settings.tape_sound=false
	game.settings.recording_stills=true
	await recover()
	bag=load("res://src/ui/MailBag.gd").new()
	root.add_child(bag)
	await settle()
	check(not post.count_filed() and not post.count_waiting(),"empty profile")
	bag._watch()
	check(bag._packet==null,"enclosure protected")
	for fx in ["satchel","fold","margin","unseal","pencil","spool","deck","index","clip","file"]:
		var f:AudioStream=load("res://assets/audio/sfx/desk_%s.wav"%fx)
		check(f and f.get_length()>.1 and f.get_length()<.9,"desk prop "+fx)
	for i in post.LETTERS.size():await mail(i)
	check(game.career.viewing_shelf.marks==personal,"personal marks unchanged")
	check(game.career.tapes_seen.size()==14,"no extra discoveries")
	var saved=game.career.duplicate(true)
	game.career.viewing_shelf={}
	check(post.count_filed()==0,"another shelf")
	game.load_profile()
	check(post.count_filed()==7,"seven restored")
	for letter in post.LETTERS:
		var expected=saved.viewing_shelf.letters.get(letter.id,{})
		var reopened=game.career.viewing_shelf.letters.get(letter.id,{})
		check(expected.get("ear")==reopened.get("ear"),"saved ear "+letter.id)
		check(absf(float(expected.get("at",0.))-float(reopened.get("at",-1.)))<.00001,"saved frame "+letter.id)
		check(post.replay_source(letter)==int(expected.get("ear",-1)),"ear from disk "+letter.id)
	game.career.tapes_seen.erase(post.LETTERS[0].a[0])
	check(post.count_filed()==6,"lost source reseals")
	game.career.viewing_shelf.letters={"cup":"bad record","wire":{"at":NAN}}
	check(post.count_filed()==0,"invalid records")
	game.career=saved
	bag._pick(6)
	if post.count_filed()==7:await cassette()
	bag.dismiss()
	await settle()
	print("Dead letters ",checks," checks, failures ",failures)
	quit(1 if failures else 0)

