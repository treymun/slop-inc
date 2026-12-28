extends SceneTree
## Reduces the shipped geographic rasters to one 2k studio negative. Its
## channels are *data*. Never apply an sRGB transform to this texture. The
## nearest country index (and thus historical boundaries) travels separately.
## Make it with godot --headless --path . --script tools/studio_surface.gd
const ROOT := "res://assets/map/"
const DEST := "res://assets/station/surface.res"
const W := 2048
const H := 1024

func _source(image:Image) -> PackedByteArray:
	if image.has_mipmaps():image.clear_mipmaps()
	image.convert(Image.FORMAT_RGBA8)
	image.resize(W,H,Image.INTERPOLATE_BILINEAR)
	return image.get_data()

func _initialize() -> void:
	var relief := _source(Image.load_from_file(ROOT+"world_terrain.png"))
	var lamps := _source(Image.load_from_file(ROOT+"world_population.png"))
	var cover := _source((load(ROOT+"world_habitat.res") as Texture2D).get_image())
	var index := _source(Image.load_from_file(ROOT+"world_region_id.png"))
	var packed := PackedByteArray()
	packed.resize(W*H*4)
	for i in W*H:
		var p:=4*i
		var height:=relief[p+1]/255.
		var paper:=relief[p]/255.
		var plant:=cover[p]/255.
		var snow:=1.-cover[p+1]/255.
		var y:=82.5-float(i/W)/H*139.
		var ice:=smoothstep(.72,.98,snow)*smoothstep(41.,61.,absf(y)+height*28.)
		var mix_value:=.47+(paper-.626)*1.86+height*.21+ice*.21-relief[p+2]/1550.
		packed[p]=clampi(roundi(255.*mix_value),4,255)
		packed[p+1]=clampi(roundi(255.*lerpf(plant,.45,ice)),1,255)
		packed[p+2]=lamps[p+1]
		packed[p+3]=255 if index[p]>0 else 0
	var surface:=Image.create_from_data(W,H,false,Image.FORMAT_RGBA8,packed)
	surface.generate_mipmaps()
	var spec:=ImageTexture.create_from_image(surface)
	var status:=ResourceSaver.save(spec,DEST,ResourceSaver.FLAG_COMPRESS)
	print("Studio surface ",spec.get_size()," ",error_string(status))
	quit(0 if status==OK else 1)

