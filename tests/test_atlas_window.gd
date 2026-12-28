extends SceneTree
## Shoot independent camera rays through the visible rectangle. Every
## intersection on the playable globe must fall on the part of the atlas
## currently exposed. The polar ice outside the atlas is shaded separately.
const Crop := preload("res://src/map/AtlasWindow.gd")
const FIELD := 38.
var rays := 0
var frames := 0


func _initialize() -> void:
	for ratio in [.6, 1., 1.333, 1.6, 1.777778, 2., 2.37, 3.56]:
		for d in [1.35, 1.387, 1.54, 1.69, 1.867, 1.949, 1.95, 2.1, 3.1, 4.5]:
			for pitch in [-1.25, -1.11, -.85, -.57, -.1, .0, .68, .96, 1.203, 1.25]:
				for yaw in [0., .61, -PI, PI-.012, .26-PI, .76-PI, -1.7]:
					if not cover(ratio,d,pitch,yaw):
						quit(1)
						return
	print("Globe coverage ", rays, " visible points across ", frames, " frames, 0 failures")
	quit()


func cover(ratio: float, d: float, pitch: float, yaw: float) -> bool:
	var basis := (Basis(Vector3.RIGHT,pitch)*Basis(Vector3.UP,yaw)).inverse()
	var eye := basis * Vector3(0.,0.,d)
	var area := Crop.frame(eye,ratio,FIELD)
	if area.x<0 or area.x>1 or area.y<0 or area.y+area.w>1: return false
	if d<1.5 and absf(pitch)<.1 and ratio<2 and area.z>.32: return false
	if d>1.951 and area!=Crop.WHOLE: return false
	frames += 1
	var k := tan(deg_to_rad(FIELD)*.5)
	for j in range(-4,5):
		for i in range(-8,9):
			var ray := basis * Vector3(k*ratio*i/8.,k*j/4.,-1.).normalized()
			var along := -eye.dot(ray)
			var disc := along*along-(d*d-1.)
			if disc<0: continue
			var point := (eye + ray*(along-sqrt(disc))).normalized()
			var uv := Vector2(.5+atan2(point.x,point.z)/TAU,(82.5-rad_to_deg(asin(clampf(point.y,-1.,1.))))/139.)
			if uv.y<0. or uv.y>1.: continue
			var local := Vector2(fposmod(uv.x-area.x,1.)/area.z,(uv.y-area.y)/area.w)
			if local.x>1.00001 or local.y<-.00001 or local.y>1.00001:
				push_error("Missing geography at %s in %s, aspect %.3f d %.3f pitch %.3f yaw %.3f"%[uv,area,ratio,d,pitch,yaw])
				return false
			rays += 1
	return true

