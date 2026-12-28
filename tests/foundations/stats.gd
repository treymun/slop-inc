extends "res://tests/foundations/replay.gd"

## Scrub an uneven campaign clock, compare two dates, inspect a decision
## made between snapshots and prove the reader left the simulation intact.
const Record := preload("res://src/sim/CampaignRecord.gd")
const Chart := preload("res://src/ui/TimelineChart.gd")
var jumped: Array=[]
var closed_count:=0


func pad(code: int):
	for down in [true,false]:
		var input := InputEventJoypadButton.new()
		input.button_index=code
		input.pressed=down
		root.push_input(input,true)
		await process_frame


func clock_cases():
	var chart:=Chart.new()
	chart.size=Vector2(820,245)
	chart.interactive=true
	chart.era=era
	root.add_child(chart)
	var readings:=[{"day":0,"tick":0},{"day":31,"tick":188},{"day":32,"tick":192},{"day":32,"tick":195}]
	chart.set_data(readings)
	await frames()
	var plot:=chart._plot_rect()
	var x:=chart._time_x(188,plot)
	verify(x>plot.position.x+plot.size.x*.95 and chart._index_at(x)==1,"thinned dates use real elapsed time")
	verify(chart._index_at(plot.end.x)==3 and chart.index_for_time(191.)==2,"same-day observations stay distinct")
	chart.events=[{"title":"early","tick":180},{"title":"late","tick":176,"published_tick":191},
		{"title":"secret","tick":187,"visibility":"private"},{"title":"GAME OVER","tick":192}]
	verify(chart._headline_at(189).title=="early" and chart._headline_at(194).title=="late","wire follows publication, no spoilers")
	verify(Chart.percentage(.00000001)=="<0.01%" and Chart.percentage(.9999999)==">99.9%","small positive numbers and near completion")
	chart.queue_free()
	await frames()


func report():
	var st:=story_fixture()
	var mark:=st.tick
	Record.append(st,{"title":"PRIVATE WITNESS","visibility":"private"})
	Record.append(st,{"title":"LATER","published_tick":mark+2})
	Record.append(st,{"title":"GAME OVER","kind":"outcome"})
	for k in 55: Record.append(st,{"title":"Issue %03d"%k,"kind":"case","region_id":"ury"})
	var guard:Dictionary=st.to_dict().duplicate(true)
	var reader=load("res://src/ui/WorldStatsOverlay.gd").new()
	root.add_child(reader)
	reader.jump_to_region.connect(func(rid):jumped.append(rid))
	reader.closed.connect(func():closed_count+=1)
	reader.open(st)
	await frames()
	var review=reader._review
	verify(reader._tab==0 and reader.visible,"opens timeline")
	verify(reader._sheet.get_global_rect().end.y<=reader.size.y+1 and reader._sheet.get_global_rect().end.x<=reader.size.x+1,"fits screen")
	verify(review.countries.size()==st.regions.size(),"all present countries")
	verify(review.samples.back().tick==st.tick and review.samples.size()==st.snapshots.size(),"no duplicate today")
	verify(review.samples.back().active_pct==st.global_active/st.total_pop,"today uses exact active count")
	verify(not review.reports.any(func(r):return r.title in ["PRIVATE WITNESS","LATER","GAME OVER"]),"no private, queued or outcome")
	var x:int=review.samples[2].tick
	reader._slider.value=x
	verify(reader._pin==2 and reader._chart.highlight_index==2,"slider on chart time")
	await key(KEY_F)
	verify(reader._big and reader._pin==2 and reader._slider.has_focus(),"enlargement keeps reading")
	await pad(JOY_BUTTON_DPAD_RIGHT)
	verify(reader._pin==3,"gamepad step")
	await pad(JOY_BUTTON_B)
	verify(reader.visible and not reader._big and reader._pin==3,"shrink keeps date")
	reader._period(2)
	verify(reader._history.front().tick>=mark-30*6,"past month")
	reader._chart.select_series("gdp_pct")
	verify(reader._measure.selected==reader._measure.item_count-1,"isolating a series updates the selector")
	await pad(JOY_BUTTON_RIGHT_SHOULDER)
	verify(reader._tab==1,"next tab")
	reader._sort("name")
	verify(reader._rows.front().name<=reader._rows.back().name,"country sort")
	reader._sort("name")
	verify(reader._rows.front().name>=reader._rows.back().name,"reverse sort")
	await key(KEY_SLASH)
	verify(reader._search_edit.has_focus(),"focus filter")
	reader._filter_regions("zzzzz")
	verify(reader._rows.is_empty() and reader._no_match.visible,"empty filter")
	reader._filter_regions("Montevideo")
	verify(reader._rows.size()==1 and reader._selected=="ury","city filter")
	await key(KEY_ESCAPE)
	verify(reader.visible and reader._rows.size()==review.countries.size(),"escape clears search")
	reader._row_data.ury.pressed.emit()
	verify(not reader.visible and jumped.back()=="ury","country jump and close")
	reader.open(st,2)
	await frames()
	verify(reader.visible and reader._tab==2 and reader._rows.size()==18,"historical routes")
	await key(KEY_HOME)
	verify(reader._network_index==0 and reader._rows[0].tick==0,"opening ledger")
	reader._network(1)
	verify(reader._rows.size()==Civic.stations(st,0).size(),"station roster at start")
	await key(KEY_END)
	verify(reader._rows[0].tick==st.tick and reader._rows.size()==Civic.stations(st).size(),"stations at present")
	await pad(JOY_BUTTON_Y)
	verify(not reader._rows.any(func(r):return r.source.on_air),"silent stations only")
	await pad(JOY_BUTTON_Y)
	reader._network(2)
	await frames()
	var first:Dictionary=reader._rows.back()
	reader._row_data[first.id].grab_focus()
	verify(reader._focus_key==first.id,"focus updates detail")
	reader._network_at(0)
	await frames()
	verify(reader._row_data[first.id].has_focus() and reader._primary.get_global_rect().intersects(reader._row_data[first.id].get_global_rect()),"historical service selection preserved")
	verify(reader._rows.back().source==Civic.place(st,first.rid,0),"correct past service")
	await key(KEY_4)
	var position:int=reader._results.find_custom(func(x):return st.civic.sites.has(x.region_id))
	verify(position>=0,"at least one local order")
	if position>=0:
		var entry:Dictionary=reader._results[position]
		reader._record_card(position)
		reader._destination.get_child(0).pressed.emit()
		await frames()
		verify(reader._tab==2 and reader._mode==2 and reader._focus_key==entry.region_id,"decision to service")
		verify(review.occasions[reader._network_index]==entry.tick,"event dates independent of global readings")
		var actual:Dictionary=Civic.place(st,entry.region_id,entry.tick)
		var row:Dictionary=reader._rows.filter(func(x):return x.rid==entry.region_id).front()
		verify(row.source==actual and review.change_for(2,row).tick<=entry.tick,"historical site and its most recent change")
		await key(KEY_ESCAPE)
		verify(reader._tab==3 and reader._focus_key==str(position),"back to same entry")
	reader._index(1)
	reader._find("issue")
	verify(reader._results.size()==55 and reader._results[0].title=="Issue 054","wire filter and newest first")
	reader._row_data["1"].grab_focus()
	await key(KEY_PAGEDOWN)
	await frames()
	verify(reader._page==1 and reader._row_data["26"].has_focus(),"paging keeps controller on list")
	reader._index(2)
	verify(not reader._results.is_empty(),"receipts and hearings")
	reader._index(3)
	verify(not reader._results.any(func(x):return x.get("kind")=="civic"),"own case file separate from council")
	await key(KEY_5)
	reader._rank(false)
	verify(reader._tab==4 and reader._list.get_child_count()>0,"output losses or no-change note")
	await key(KEY_ESCAPE)
	verify(not reader.visible and guard==st.to_dict(),"review is read-only")
	reader.queue_free()
	await frames()


func opening():
	var e:=SimEngine.new()
	e.start_new_campaign({"seed":903,"era":era,"civic":false,"cases":false})
	var st:=e.state
	st.record={}
	st.snapshots=[]
	st.event_log=[{"tick":0,"day":0,"title":"Old news","text":"Entry."},
		{"tick":1,"title":"Future","day":0},{"tick":0,"day":0,"title":"Private","visibility":"private"}]
	var reader=load("res://src/ui/WorldStatsOverlay.gd").new()
	root.add_child(reader)
	reader.closed.connect(func():closed_count+=1)
	reader.open(st)
	await frames()
	verify(reader._history.size()==1 and not reader._slider.editable,"single reading, no phantom dates")
	verify(not reader._review.reports.any(func(r):return r.title in ["Private","Future"]),"unmigrated wire filters")
	await pad(JOY_BUTTON_Y)
	verify(reader._big and reader._zoom_action.has_focus(),"single reading restore focus")
	await pad(JOY_BUTTON_B)
	verify(reader._pages==[0,1,3,4] and not reader._tabs.has(2),"regular game omits district controls")
	await key(KEY_3)
	verify(reader._tab==3 and reader._mode==1 and reader._buttons.is_empty(),"regular log opens public news only")
	verify(reader._results.size()==1 and reader._results[0].title=="Old news","historic report stays available")
	await pad(JOY_BUTTON_LEFT_SHOULDER)
	verify(reader._tab==1,"bumper skips missing district section")
	await pad(JOY_BUTTON_RIGHT_SHOULDER)
	verify(reader._tab==3 and reader._mode==1,"bumper returns to news")
	await key(KEY_4)
	verify(reader._tab==4,"economy is fourth regular tab")
	await pad(JOY_BUTTON_RIGHT_SHOULDER)
	verify(reader._tab==0,"bumper wraps at the last visible page")
	await key(KEY_3)
	reader._find("nobody")
	verify(reader._results.is_empty() and reader._destination.get_child_count()==0,"no stale location links")
	reader.close()
	reader.queue_free()
	await frames()


func run():
	gs=root.get_node("GameState")
	gs.settings.reduced_motion=true
	gs.settings.end_broadcast=false
	root.content_scale_factor=1.30
	for style in ["modern","e1919","e2019"]:
		era=style
		load("res://src/ui/ThemeFactory.gd").set_skin(era)
		await clock_cases()
		await report()
		await opening()
	verify(closed_count==9 and jumped==["ury","ury","ury"],"one signal per activation (%d closures, %s)" % [closed_count,jumped])
	print("Statistics checks ",checks," failures ",failures)
	quit(1 if failures else 0)
