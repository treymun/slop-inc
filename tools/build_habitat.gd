extends SceneTree
## Made with Natural Earth. The public-domain Natural Earth I with Shaded
## Relief 1:50m raster v3.2.0 uses satellite-derived land cover categories.
## The two channels below are visual weights for vegetation and substrate.
## They do not measure actual plant growth, temperatures, or historical land use.
##
## https://www.naturalearthdata.com/downloads/50m-raster-data/50m-natural-earth-1/
## https://www.naturalearthdata.com/about/terms-of-use/
## https://naturalearth.s3.amazonaws.com/50m_raster/NE1_50M_SR.zip
## SHA256 ae930744c0cf3d10e73c292726b74c81a40490a75829f8299dec9069e5d0e934
##
## Extract NE1_50M_SR/NE1_50M_SR.tif from that archive. Convert the raster
## bands to consecutive 8-bit triplets and pass them to Godot from the project.
## ffmpeg -i NE1_50M_SR.tif -pix_fmt rgb24 -f rawvideo /path/to/bands.raw
## godot --headless --path . --script tools/build_habitat.gd -- /path/to/bands.raw

const SRC_W := 10800
const SRC_H := 5400
const W := 4096
const H := 2048
const FILE := "res://assets/map/world_habitat.res"


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		push_error("Provide the path to the 10800 by 5400 land cover data")
		quit(1)
		return
	var raw := FileAccess.get_file_as_bytes(args[0])
	if raw.size() != SRC_W*SRC_H*3:
		push_error("Unexpected geodata size")
		quit(2)
		return
	var field := PackedByteArray()
	field.resize(W*H*2)
	var coast := PackedInt32Array()
	# WGS84 extent of the playable map is +82.5 to -56.5 degrees
	# north. Four measurements fall within a single output texel.
	for y in H:
		var north := floori((7.5+(float(y)+.5)*139./H)*30.)*SRC_W*3
		for x in W:
			var index := north + floori((float(x)+.5)*SRC_W/W)*3
			var weight := 0
			var land := Vector3.ZERO
			for dy in 2:
				for dx in 2:
					var k := index+(dy*SRC_W+dx)*3
					var r := raw[k]
					var g := raw[k+1]
					var b := raw[k+2]
					# The source uses neutral unclassified water.
					if r>=248 and absi(r-b)<=1 and absi(g-b)<=1: continue
					land += Vector3(r,g,b)
					weight += 1
			var loc := (y*W+x)*2
			if weight==0: continue
			land /= float(weight)
			var vigour := land.y-land.x
			var warmth := land.y-land.z
			# Pale sand and salt flats, low in both chromatic bands.
			var dune := smoothstep(217.,247.,land.x)*(1.-smoothstep(20.,32.,warmth))
			dune *= (1.-smoothstep(.5,7.5,vigour))*smoothstep(2.,9.,warmth)
			# Keep zero as the no-data flag, including at the coast.
			field[loc] = clampi(roundi(93.+5.78*vigour-66.*dune),1,255)
			field[loc+1] = clampi(roundi((warmth+4.)*5.88),0,255)
			if weight<4: coast.append(loc)
	# Give the higher-resolution coastline room to feather over the raster.
	# This is only material padding. The region and water masks remain in
	# charge of geography even at the closest zoom.
	for pass_id in 5:
		var fringe := PackedInt32Array()
		for address in coast:
			for delta in [-W*2,-2,2,W*2]:
				var next := address+int(delta)
				if next<0 or next>=field.size() or field[next]!=0: continue
				field[next] = field[address]
				field[next+1] = field[address+1]
				fringe.append(next)
		coast = fringe
	var image := Image.create_from_data(W,H,false,Image.FORMAT_RG8,field)
	image.generate_mipmaps()
	var habitat := ImageTexture.create_from_image(image)
	var output := args[1] if args.size()>1 else FILE
	var result := ResourceSaver.save(habitat,output,ResourceSaver.FLAG_COMPRESS)
	print("Terrain material weights ",habitat.get_size()," saved ",output," ",error_string(result))
	quit(0 if result==OK else 3)

