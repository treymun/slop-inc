extends RefCounted
## Share the exact typesetting box between the flat and round projections.
## Store measurements by name and size so high-density panning doesn't ask the
## text server to shape the whole atlas on each frame.

class Plate:
	var lines:=PackedStringArray()
	var offsets:=PackedVector2Array()
	var size:=Vector2()
	var font_size:int
	var baseline:float

	func paint(canvas:Control,font:Font,origin:Vector2,paper:Color,stroke:int,alpha:float) -> void:
		var edge:=Color(.018,.024,.029,alpha)
		for i in lines.size():
			var point:=(origin+offsets[i]).round()
			canvas.draw_string_outline(font,point,lines[i],HORIZONTAL_ALIGNMENT_LEFT,-1,font_size,stroke,edge)
			canvas.draw_string(font,point,lines[i],HORIZONTAL_ALIGNMENT_LEFT,-1,font_size,paper)


var _cache:Dictionary={}
var _face:Font


func measure(font:Font,name:String,fs:int) -> Plate:
	if _face!=font:
		_cache.clear()
		_face=font
	if not _cache.has(fs):_cache[fs]={}
	var names:Dictionary=_cache[fs]
	if names.has(name):return names[name]
	var p:=Plate.new()
	p.font_size=fs
	p.lines.append(name)
	var single:=font.get_string_size(name,HORIZONTAL_ALIGNMENT_LEFT,-1,fs)
	# Upper-case labels have a shallow descent. Preserve breathing room
	# between rows even at the smallest display scale and stroke width.
	var leading:=ceilf(fs*1.127)
	p.baseline=roundf(fs*.343)
	p.size=single
	p.offsets.append(Vector2.ZERO)
	if name.length()>=15 and single.x>fs*8.4:
		var best:=single.x*.81
		var split:=-1
		var sizes:=Vector2.ZERO
		for i in range(2,name.length()-2):
			if name[i]!=" " or name[i+1]=="&":continue
			if name.substr(i+1,4) in ["AND ","REP."]:continue
			var left:=font.get_string_size(name.left(i),HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x
			var right:=font.get_string_size(name.substr(i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x
			if maxf(left,right)<best:
				split=i
				sizes=Vector2(left,right)
				best=maxf(left,right)
		if split>0:
			p.lines=PackedStringArray([name.left(split),name.substr(split+1)])
			p.size=Vector2(best,single.y+leading)
			p.baseline+=roundf(leading*.5)
			p.offsets[0]=Vector2((best-sizes.x)*.5,-leading)
			p.offsets.append(Vector2((best-sizes.y)*.5,.0))
	names[name]=p
	return p

