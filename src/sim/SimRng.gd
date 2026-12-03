class_name SimRng
extends RefCounted

## Deterministic 32-bit Mulberry/Xorshift PRNG with exact integer state (<= 2^31-1).
## Fits completely inside IEEE-754 double precision so JSON save/resume is 100% bit-exact.

var _state: int = 1


func _init(seed_value: int = 123456789) -> void:
	# self. matters: a bare seed() is Godot's global seed(), which left every campaign on state 1 whatever its
	# seed (fixed in 6.2). Loading a save restores the exact state with set_state, so old saves are unaffected.
	self.seed(seed_value)


func seed(seed_value: int) -> void:
	var s: int = abs(seed_value) % 2147483647
	_state = s if s > 0 else 1337421
	next_u32()
	next_u32()


func get_state() -> int:
	return _state


func set_state(saved_state: int) -> void:
	var s: int = abs(saved_state) % 2147483647
	_state = s if s > 0 else 1337421


func next_u32() -> int:
	# Park-Miller / Lehmer 31-bit MCG + Weyl-mix output (period 2^31-2, zero overflow, JSON-safe)
	_state = (_state * 48271) % 2147483647
	var z: int = _state
	z = (z ^ (z >> 13)) & 0x7FFFFFFF
	z = ((z * 1103515245 + 12345) & 0x7FFFFFFF)
	return z


func next_float() -> float:
	return float(next_u32()) / 2147483648.0


func range_float(min_val: float, max_val: float) -> float:
	return min_val + (max_val - min_val) * next_float()


func range_int(min_val: int, max_val: int) -> int:
	if max_val <= min_val:
		return min_val
	return min_val + (next_u32() % (max_val - min_val + 1))


func chance(prob: float) -> bool:
	if prob <= 0.0:
		return false
	if prob >= 1.0:
		return true
	return next_float() < prob


func pick(arr: Array) -> Variant:
	if arr.is_empty():
		return null
	return arr[next_u32() % arr.size()]
