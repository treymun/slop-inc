extends RefCounted

## The host owns input, focus, speed selection and every reason to halt.
## Return false from step immediately after opening a modal or ending play.
## No elapsed time from a blocked surface can be spent on a later frame.
var fraction := 0.0


func reset() -> void:
	fraction = 0.0


func advance(delta: float, ticks_per_second: float, halted: bool, step: Callable, limit: int = 12) -> int:
	if halted or not step.is_valid() or delta <= 0.0 or ticks_per_second <= 0.0 or limit <= 0:
		return 0
	var elapsed := delta * ticks_per_second
	if not is_finite(elapsed):
		return 0
	# Keep ordinary sub-tick interpolation. Discard whole overdue steps from a
	# stall, including the excess wall time on returning from a system dialog.
	var amount := fraction + elapsed
	var due := floorf(amount + 1.0e-9)
	fraction = clampf(amount - due, 0.0, 1.0)
	var budget := int(minf(due, float(limit)))
	for index in budget:
		if step.call() == false:
			reset()
			return index + 1
	return budget

