class_name TimelineChart
extends Control

## Public timelines share the same time axis in the campaign, the evolution
## desk and the archive. Later saves can have sparse early samples. Never
## infer equal periods between adjacent elements of the snapshot array.
signal scrubbed(index: int)
signal picked(index: int)
signal scrub_released
signal series_selected(key: String)

const P := preload("res://src/ui/Print.gd")
const Finish := preload("res://src/ui/ArchiveFinish.gd")
const KEYS := ["active_pct","collapsed_pct","risen_pct","recovered_pct","research_pct","gdp_pct"]
const LEGEND := ["Infected","Dead","Walking","Recovered","Cure","GDP lost"]
const ABBREV := ["Inf.","Dead","Walk","Rec.","Cure","GDP−"]
const COLORS := {
	"modern":["ff785e","eee6d4","c2cb64","82d7ac","70baff","e9b561"],
	"e2019":["ff7169","e4eafb","c8ec67","65d6bf","77c8ff","f9bf59"],
	"e1919":["942c22","27201c","5e5849","146344","164772","875016"]
}
const ALT := ["ff943b","ffffff","b2fd60","cb9aff","34daff","ffe45c"]
var era := ""
var snapshots: Array=[]
var events: Array=[]
var highlight_index := -1
var show_card := true
var solo := ""
var interactive := false:
	set(v):
		interactive=v
		mouse_filter=Control.MOUSE_FILTER_STOP if v else Control.MOUSE_FILTER_IGNORE
		mouse_default_cursor_shape=Control.CURSOR_CROSS if v else Control.CURSOR_ARROW
var _hover := -1
var _legend := {}
var _series := []
var _top := 1.
var _first := 0
var _span := 0


func _ready():
	if not interactive: mouse_filter=Control.MOUSE_FILTER_IGNORE
	mouse_exited.connect(_leave)


func _leave():
	if _hover<0: return
	_hover=-1
	z_index=0
	scrub_released.emit()
	queue_redraw()


func set_data(snaps: Array, hl_idx := -1):
	snapshots=snaps
	highlight_index=hl_idx
	if _hover>=snaps.size(): _leave()
	_first=tick(snaps.front()) if not snaps.is_empty() else 0
	_span=maxi(0,tick(snaps.back())-_first) if not snaps.is_empty() else 0
	queue_redraw()


func set_cursor(i: int):
	highlight_index=i
	queue_redraw()


func select_series(key: String):
	solo=key if key in KEYS else ""
	series_selected.emit(solo)
	queue_redraw()


static func tick(snap: Dictionary) -> int:
	return int(snap.get("tick",int(snap.get("day",0))*6))


static func news_tick(ev: Dictionary) -> int:
	var pub := int(ev.get("published_tick",-1))
	return pub if pub>=0 else tick(ev)


static func _series_value(snap: Dictionary, key: String) -> float:
	if key=="gdp_pct": return clampf(1.-float(snap.get(key,1.)),0.,1.)
	return clampf(float(snap.get(key,0.)),0.,1.)


static func percentage(fraction: float) -> String:
	var n := fraction*100.
	if n>0. and n<.01: return "<0.01%"
	if n>=99.95 and n<100.: return ">99.9%"
	if is_equal_approx(n,roundf(n)): return "%d%%" % roundi(n)
	return ("%.2f%%" if n<1. else "%.1f%%") % n


func _era() -> String:
	return era if era!="" else ThemeFactory._skin()


func _print() -> bool:
	return _era()=="e1919" and not ThemeFactory._high_contrast()


func _ink() -> Color:
	return P.color("ink" if _print() else "type",_era())


func series_color(k: int) -> Color:
	return Color(ALT[k]) if ThemeFactory._high_contrast() else Color(COLORS[_era()][k])


func _plot_rect() -> Rect2:
	var left := 63. if size.x>=600. else 50.
	var header := 28. if size.y>=100 else 23.
	var right := 65. if size.x>=570 else 13.
	var base := 29. if size.y>=100 else 22.
	return Rect2(left,header,maxf(8.,size.x-left-right),maxf(12.,size.y-header-base))


func _time_x(at: int, plot: Rect2) -> float:
	return plot.position.x+plot.size.x*clampf(float(at-_first)/maxi(1,_span),0.,1.)


func _index_at(x: float) -> int:
	if snapshots.is_empty(): return -1
	var plot := _plot_rect()
	var at := _first+clampf((x-plot.position.x)/plot.size.x,0.,1.)*_span
	return index_for_time(at)


func index_for_time(at: float) -> int:
	if snapshots.is_empty(): return -1
	var lo := 0
	var hi := snapshots.size()
	while lo<hi:
		var mid := (lo+hi)>>1
		if tick(snapshots[mid])<=at: lo=mid+1
		else: hi=mid
	if lo==0: return 0
	if lo==snapshots.size(): return lo-1
	return lo-1 if at-tick(snapshots[lo-1])<=tick(snapshots[lo])-at else lo


func _gui_input(event: InputEvent):
	if not interactive: return
	if event is InputEventMouseMotion:
		if event.position.y<_plot_rect().position.y:
			_leave()
			mouse_default_cursor_shape=Control.CURSOR_ARROW
			for key in _legend:
				if _legend[key].has_point(event.position):
					mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
			return
		mouse_default_cursor_shape=Control.CURSOR_CROSS
		var i := _index_at(event.position.x)
		if i>=0 and i!=_hover:
			_hover=i
			if show_card: z_index=10
			scrubbed.emit(i)
			queue_redraw()
	elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and event.pressed:
		for key in _legend:
			if _legend[key].has_point(event.position):
				select_series("" if solo==key else key)
				accept_event()
				return
		if event.position.y<_plot_rect().position.y: return
		var i := _index_at(event.position.x)
		if i>=0:
			picked.emit(i)
			accept_event()


func _headline_at(at: int) -> Dictionary:
	var recent := {}
	var latest := -1
	for e in events:
		var t := news_tick(e)
		if t>at or t<latest or e.get("visibility","public")!="public": continue
		if e.get("title","")=="GAME OVER": continue
		recent=e
		latest=t
	return recent


func _headline_for(day: int) -> Dictionary:
	return _headline_at(day*6+5)


func _scale():
	var peak := 0.
	for snap in snapshots:
		for k in _series:
			if solo=="" or solo==KEYS[k]:
				peak=maxf(peak,_series_value(snap,KEYS[k]))
	if peak==0.: return 1.
	for bound in [.001,.002,.005,.01,.02,.05,.1,.2,.5,1.]:
		if peak<=bound: return float(bound)
	return 1.


func _font(role: String) -> Font:
	return P.font(role,_era())


func _draw():
	var plot := _plot_rect()
	var rect := Rect2(Vector2.ZERO,size)
	var fg := _ink()
	var muted := Color(fg,.85)
	if _print(): Finish.paint(self,rect,Finish.PAPER)
	else: draw_rect(rect,P.color("ground",_era()))
	_series=[0,1,3,4,5]
	for row in snapshots:
		if _series_value(row,"risen_pct")>0.:
			_series.insert(2,2)
			break
	if solo=="risen_pct" and 2 not in _series: _series.insert(2,2)
	_top=_scale()
	_draw_legend(plot)
	var mono := _font("number")
	var fs := 14 if size.x>=680 else 12
	if size.y<100: fs=11
	var steps := 4 if plot.size.y>=123 else (2 if plot.size.y>=51 else 1)
	for i in steps+1:
		var f := float(i)/steps
		var y := snappedf(plot.end.y-f*plot.size.y,1.)+.5
		var a:=Vector2(plot.position.x,y)
		var b:=Vector2(plot.end.x,y)
		if i==0: draw_line(a,b,Color(fg,.4))
		else: draw_dashed_line(a,b,Color(fg,.22),1.,4.)
		var lab := percentage(f*_top)
		var font_size := fs-2 if lab.length()>5 else fs
		draw_string(mono,Vector2(1,y+font_size*.34),lab,HORIZONTAL_ALIGNMENT_RIGHT,int(plot.position.x-9),font_size,muted)
	if snapshots.size()<2 or _span<=0:
		draw_string(_font("strong"),plot.position+Vector2(4,plot.size.y*.5+4),"Waiting for the next reading",HORIZONTAL_ALIGNMENT_CENTER,int(plot.size.x)-8,15,fg)
		return
	var ends := []
	for k in _series:
		var key: String=KEYS[k]
		if solo!="" and key!=solo: continue
		var points := PackedVector2Array()
		var c := series_color(k)
		var last := 0.
		for snap in snapshots:
			last=_series_value(snap,key)
			points.append(Vector2(_time_x(tick(snap),plot),plot.end.y-plot.size.y*last/_top))
		# Broad, uninterrupted strokes preserve one-sample spikes. A stippled
		# grey baseline avoids painting a false area when a value is zero.
		if points.size()>1:
			draw_polyline(points,Color(c,.12),4.,true)
			draw_polyline(points,c,2. if solo!="" else 1.7,true)
		draw_circle(points[-1],2.7,c,true,-1,true)
		ends.append({"y":points[-1].y,"name":percentage(last),"c":c})
	if size.x>=570: _draw_ends(plot,ends,fs)
	_draw_pins(plot)
	var start_day := int(snapshots.front().day)
	var end_day := int(snapshots.back().day)
	var ticks := mini(maxi(1,end_day-start_day),4 if size.x>425 else 2)
	for i in ticks+1:
		var frac:=float(i)/ticks
		var day:=roundi(lerpf(start_day,end_day,frac))
		var x := _time_x(day*6,plot) if i<ticks else plot.end.x
		if end_day==start_day and i==0: continue
		var px:=clampf(x-31.,0.,size.x-62.)
		draw_string(mono,Vector2(px,size.y-6.),"D%d"%day,HORIZONTAL_ALIGNMENT_CENTER,62,fs,muted)
	var current := _hover if _hover>=0 else highlight_index
	if current<0 or current>=snapshots.size(): return
	var snap:Dictionary=snapshots[current]
	var cursor:=_time_x(tick(snap),plot)
	draw_line(Vector2(cursor,plot.position.y),Vector2(cursor,plot.end.y),fg,1.4)
	for k in _series:
		if solo!="" and KEYS[k]!=solo: continue
		var pos:=Vector2(cursor,plot.end.y-plot.size.y*_series_value(snap,KEYS[k])/_top)
		draw_circle(pos,4.2,fg,true,-1,true)
		draw_circle(pos,3.,series_color(k),true,-1,true)
	if _hover>=0 and show_card: _draw_card(cursor,snap)
	elif show_card and size.y>100:
		var left := clampf(cursor-29.,plot.position.x,plot.end.x-58.)
		draw_rect(Rect2(left,plot.end.y-20.,58,18),fg)
		draw_string(mono,Vector2(left,plot.end.y-6.),"D%d"%int(snap.day),HORIZONTAL_ALIGNMENT_CENTER,58,12,P.color("paper" if _print() else "ink",_era()))


func label_for(k: int, walking: bool) -> String:
	if k==4 and _era()=="e1919": return "Serum"
	if k==1 and walking: return "At rest"
	return LEGEND[k]


func _draw_legend(plot: Rect2):
	_legend.clear()
	var width := size.x if size.x<750 else minf(size.x-14.,900.)
	var cell := width/_series.size()
	var face := _font("strong")
	var px := 15 if cell>=110 else (13 if cell>=80 else 11)
	var y := plot.position.y*.5
	for i in _series.size():
		var k: int=_series[i]
		var box := Rect2((size.x-width)*.5+cell*i,0,cell,plot.position.y-2.)
		var key: String = KEYS[k]
		var name: String=label_for(k,2 in _series) if cell>=96 else ABBREV[k]
		if k==4 and _era()=="e1919": name="Serum"
		_legend[key]=box
		var on := solo=="" or solo==key
		var ink := _ink()
		var c := series_color(k)
		if solo==key: draw_rect(box,Color(c,.18))
		var text_w := face.get_string_size(name,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
		var left := box.position.x+maxf(2.,(box.size.x-16.-text_w)*.5)
		var line_w := 11. if cell>60 else 7.
		draw_line(Vector2(left,y),Vector2(left+line_w,y),c if on else Color(c,.44),3.)
		draw_string(face,Vector2(left+line_w+4,y+px*.32),name,HORIZONTAL_ALIGNMENT_LEFT,int(box.end.x-left-line_w-5),px,ink if on else Color(ink,.7))


func _draw_ends(plot: Rect2, ends: Array, fs: int):
	ends.sort_custom(func(a,b):return a.y<b.y)
	var marked := []
	var next := plot.position.y-2.
	for item in ends:
		if not marked.is_empty() and item.name==marked.back().name: continue
		if next>plot.end.y+1.: break
		var y:=maxf(next,item.y)
		if y>plot.end.y+1.: continue
		if y-item.y>4.:
			draw_line(Vector2(plot.end.x+2.,item.y),Vector2(plot.end.x+6.,y),Color(item.c,.8))
		draw_string(_font("number"),Vector2(plot.end.x+8.,y+fs*.36),item.name,HORIZONTAL_ALIGNMENT_LEFT,57,fs-2 if item.name.length()>5 else fs,item.c)
		marked.append(item)
		next=y+fs+2.


func _extract_milestones() -> Array:
	var out := []
	var seen := {}
	for e in events:
		if e.get("visibility","public")!="public": continue
		var key := str(e.get("kind",""))
		var title := str(e.get("title","")).to_upper()
		var label := ""
		var shade := 1
		if title in ["DISEASE DISCOVERED","SPREAD ALERT","CURE MOBILIZED"]:
			label="Alert" if title!="CURE MOBILIZED" else "Labs"
			shade=4
		elif key in ["civic","case","correction","collapse","combo"]:
			label=key.capitalize()
			shade=3 if key in ["civic","case"] else 0
		if label=="" or seen.has(label): continue
		seen[label]=true
		out.append({"tick":news_tick(e),"tag":label,"color":series_color(shade)})
	for point in [["research_pct",.5,"50%",4],["research_pct",1.,"100%",4],["collapsed_pct",.10,"10% dead",0]]:
		for snap in snapshots:
			var metric:=_series_value(snap,point[0])
			if point[0]=="collapsed_pct": metric+=_series_value(snap,"risen_pct")
			if metric>=point[1]:
				out.append({"tick":tick(snap),"tag":point[2],"color":series_color(point[3])})
				break
	out.sort_custom(func(a,b):return a.tick<b.tick)
	return out


func _draw_pins(plot: Rect2):
	var label_end := plot.position.x-3.
	for marker in _extract_milestones():
		if marker.tick<_first or marker.tick>_first+_span: continue
		var x := _time_x(marker.tick,plot)
		var pt:=Vector2(x,plot.end.y)
		var accent:Color=marker.color
		draw_dashed_line(pt,Vector2(x,plot.position.y+3.),Color(accent,.4),1.,4.)
		draw_colored_polygon(PackedVector2Array([pt+Vector2(0,-4),pt+Vector2(4,0),pt+Vector2(0,4),pt+Vector2(-4,0)]),accent)
		if plot.size.y<128.: continue
		var face := _font("strong")
		var w := face.get_string_size(marker.tag,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x+12.
		var left := clampf(x-w*.5,plot.position.x,plot.end.x-w)
		if left<label_end: continue
		draw_rect(Rect2(left,plot.position.y+4,w,21),P.color("paper" if _print() else "ground",_era()))
		draw_string(face,Vector2(left,plot.position.y+19),marker.tag,HORIZONTAL_ALIGNMENT_CENTER,int(w),13,accent)
		label_end=left+w+6.


func _draw_card(x: float, snap: Dictionary):
	var w := minf(328.,size.x-12.)
	var ev := _headline_at(tick(snap))
	var body := _font("body")
	var h := 31.+21.*_series.size()+(48. if not ev.is_empty() else 0.)
	var left := x+16. if x+16.+w<size.x else x-16.-w
	var top := 36.
	# Compact charts are frequently at the bottom of a page. Lift the
	# readout over the chart so it remains inside the viewport.
	if size.y<h+42: top=size.y-h-6.
	top=maxf(top,-global_position.y+4.)
	left=clampf(left,5.,size.x-w-5.)
	draw_rect(Rect2(left+3,top+4,w,h),Color(0,0,0,.35))
	draw_rect(Rect2(left,top,w,h),P.color("stock",_era()))
	draw_rect(Rect2(left,top,w,h),P.color("line",_era()),false)
	draw_rect(Rect2(left,top,4,h),P.color("key",_era()))
	var fg:=P.color("type",_era())
	draw_string(_font("number"),Vector2(left+14,top+20),"DAY %d"%int(snap.day),HORIZONTAL_ALIGNMENT_LEFT,int(w)-28,14,P.color("soft",_era()))
	var y:=top+41.
	for k in _series:
		var title:=label_for(k,2 in _series)
		draw_string(body,Vector2(left+14,y),title,HORIZONTAL_ALIGNMENT_LEFT,int(w)-115,15,fg)
		draw_string(_font("number"),Vector2(left+14,y),percentage(_series_value(snap,KEYS[k])),HORIZONTAL_ALIGNMENT_RIGHT,int(w)-28,14,fg)
		y+=21.
	if not ev.is_empty():
		var face:=_font("strong")
		var title:=str(ev.get("title",""))
		if title in ["","NEWS"]: title="News brief"
		draw_string(face,Vector2(left+14,y+4),_fit(face,title,w-28,15),HORIZONTAL_ALIGNMENT_LEFT,int(w)-26,15,P.color("soft",_era()))
		draw_string(body,Vector2(left+14,y+23),_fit(body,str(ev.get("text","")),w-28,14),HORIZONTAL_ALIGNMENT_LEFT,int(w)-26,14,fg)


func _fit(face:Font, text:String, width:float, fs:int) -> String:
	text=text.replace("\n"," ")
	if face.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x<=width: return text
	var head:=0
	var end:=text.length()
	while end-head>1:
		var middle:=(head+end)>>1
		if face.get_string_size(text.left(middle)+"…",HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x>width: end=middle
		else: head=middle
	var trimmed:=text.left(head)
	var space:=trimmed.rfind(" ")
	if space>head*.6: trimmed=trimmed.left(space)
	return trimmed.strip_edges()+"…"
