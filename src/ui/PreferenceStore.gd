extends RefCounted
## A display trial lives outside the profile. Unrelated saves cannot commit
## an unreadable screen while the keep / revert countdown is up.
const Book:=preload("res://src/ui/Preferences.gd")
var pending:={}
var dirty:=false
var dragging:=false
var undo:Array=[]
var _start:={}
var _defer_scale:=false
var _screen:=-1
var _position:=Vector2i.ZERO
var _size:=Vector2i.ZERO


func patch(row:Dictionary,value:Variant) -> Dictionary:
	var key:String=row.key
	if key=="graphics_quality":
		var changes:Dictionary=Book.QUALITY[value].duplicate()
		changes.graphics_quality=value
		return changes
	if key=="display_mode":return {"display_mode":value,"fullscreen":value=="fullscreen"}
	return {key:value}


func reset(rows:Array) -> Dictionary:
	var changes:={}
	for item in rows:
		if not item.has("key"):continue
		var key:String=item.key
		if not GameState.DEFAULT_SETTINGS.has(key):continue
		if key=="map_keys":
			changes.map_keys={}
		elif key=="graphics_quality":
			changes.merge(patch(item,"high"),true)
		else:
			changes.merge(patch(item,GameState.DEFAULT_SETTINGS[key]),true)
	return changes


func previous(values:Dictionary) -> Dictionary:
	var old:={}
	for k in values:
		var now:Variant=GameState.settings.get(k)
		var v:Variant=values[k]
		if (v is float or v is int) and (now is int or now is float):
			if absf(float(now)-float(v))<.0001:continue
		elif now==v:continue
		old[k]=now
	return old


func trial(values:Dictionary) -> bool:
	var old:=previous(values)
	if old.is_empty():return false
	var trial_needed:=false
	for k in Book.DISPLAY:
		if k in old:trial_needed=true
	if not trial_needed:return false
	pending=values.duplicate(true)
	if DisplayServer.get_name()!="headless" and not OS.has_feature("web"):
		_screen=DisplayServer.window_get_current_screen()
		_position=DisplayServer.window_get_position()
		_size=DisplayServer.window_get_size()
		var saved:=GameState.settings
		GameState.settings=saved.duplicate()
		GameState.settings.merge(pending,true)
		GameState._apply_desktop_display()
		GameState.settings=saved
	return true


func resolve(keep:bool,remember:=true) -> void:
	if pending.is_empty():return
	if keep:
		apply(pending,remember)
	elif DisplayServer.get_name()!="headless" and not OS.has_feature("web"):
		if _screen>=0 and _screen<DisplayServer.get_screen_count() and DisplayServer.window_get_current_screen()!=_screen:
			DisplayServer.window_set_current_screen(_screen)
		GameState._apply_desktop_display()
		if GameState.settings.display_mode=="windowed":
			DisplayServer.window_set_size(_size)
			DisplayServer.window_set_position(_position)
	pending={}


func drag(done:bool) -> void:
	dragging=not done
	if not done:
		_start=GameState.settings.duplicate(true)
	elif not _start.is_empty():
		var previous_values:=previous(_start)
		for k in previous_values:previous_values[k]=_start[k]
		_remember(previous_values)
		_start.clear()
		_scale()


func _remember(values:Dictionary) -> void:
	if values.is_empty():return
	undo.append(values.duplicate(true))
	if undo.size()>24:undo.pop_front()


func apply(values:Dictionary,remember:=true) -> void:
	var old:=previous(values)
	if old.is_empty():return
	if not dragging and remember:_remember(old)
	GameState.settings.merge(values,true)
	if old.size()==1 and "ui_scale" in old and dragging:
		_defer_scale=true
	else:
		GameState.apply_changes(old.keys())
	dirty=true


func _scale() -> void:
	if _defer_scale:
		_defer_scale=false
		GameState.apply_changes(["ui_scale"])


func flush() -> Dictionary:
	if dragging:drag(true)
	_scale()
	if not dirty:return {"ok":true}
	var result:=GameState.save_profile()
	dirty=not result.ok
	return result

