extends RefCounted

## Allocate the existing map pixels to the part of the world in view.
## The footprint of the diagonal bounds every ray through the viewport.
## Beyond the limb the tangent point sets a tighter limit. The guard
## covers the raised terrain, filter taps and motion between exposures.
const WHOLE := Vector4(0., 0., 1., 1.)
const SPAN := deg_to_rad(139.)
const NORTH := deg_to_rad(82.5)


static func frame(eye: Vector3, aspect: float, vertical_degrees: float) -> Vector4:
	var d := eye.length()
	if d >= 1.95 or d <= 1.: return WHOLE
	var half_angle := atan(tan(deg_to_rad(vertical_degrees) * .5) * sqrt(1. + aspect*aspect))
	var radius := acos(1. / d)
	if d * sin(half_angle) < 1.:
		radius = asin(d * sin(half_angle)) - half_angle
	radius += .062
	var latitude := asin(clampf(eye.y / d, -1., 1.))
	var x := atan2(eye.x, eye.z) / TAU + .5
	var y := (NORTH - latitude) / SPAN
	var width := 1.
	if absf(latitude) + radius < PI*.5:
		width = asin(clampf(sin(radius) / cos(latitude), 0., 1.)) / PI
	# Snap in multiples of whole texels. A slow turn doesn't make the
	# coastline crawl through the sampling grid. Only longitude wraps.
	width = clampf(ceilf(width*16.)/16., .125, 1.)
	var height := clampf(ceilf(32.*radius/SPAN)/16., .25, 1.)
	var left := snappedf(x-width*.5, width/64.)
	var top := snappedf(y-height*.5, height/64.)
	return Vector4(fposmod(left, 1.) if width<1. else 0., clampf(top, 0., 1.-height), width, height)

