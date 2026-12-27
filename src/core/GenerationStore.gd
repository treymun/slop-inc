extends RefCounted

## Select and replace a local document without modifying any file on a read.
## The decoder validates exactly one generation. A future or inaccessible
## primary must never silently turn into its older, writable backup.
const SUFFIXES := ["", ".bak", ".writing"]
const STATES := ["clean", "backup", "staged"]


static func inspect(path: String, decode: Callable) -> Dictionary:
	var problem := {}
	for index in SUFFIXES.size():
		var file: String = path + SUFFIXES[index]
		if not FileAccess.file_exists(file):
			continue
		var result: Dictionary = decode.call(file)
		result["path"] = path
		result["source"] = file
		result["recovered"] = index > 0 and result.ok
		if result.ok:
			result["state"] = STATES[index]
			result["error"] = ""
			return result
		if result.get("state") in ["future", "blocked"]:
			return result
		result["state"] = "damaged"
		if problem.is_empty():
			problem = result
	if not problem.is_empty():
		return problem
	return {"ok": false, "state": "missing", "path": path, "source": "", "error": "No saved copy was found."}


static func _problem(message: String, code: Error = OK) -> Dictionary:
	if code != OK:
		message += " " + error_string(code)
	return {"ok": false, "state": "blocked", "error": message}


static func _preserve(file: String) -> Error:
	if not FileAccess.file_exists(file):
		return OK
	var name := file + ".damaged"
	var index := 0
	while FileAccess.file_exists(name):
		index += 1
		name = file + ".damaged.%d" % index
	return DirAccess.rename_absolute(file, name)


static func _halt(observer: Callable, step: String) -> bool:
	return observer.is_valid() and observer.call(step) == false


## An optional observer lets isolated QA stop at the same commit boundaries the
## game uses. A simulated interruption deliberately leaves the actual files.
static func commit(path: String, content: String, current: Dictionary, decode: Callable, observer := Callable()) -> Dictionary:
	var state: String = current.get("state", "missing")
	if state not in ["clean", "missing", "backup", "staged"]:
		return _problem(current.get("error", "Recover this slot before saving."))
	var target := ProjectSettings.globalize_path(path)
	var backup := target + ".bak"
	var temp := target + ".writing"
	var folder := target.get_base_dir()
	while not DirAccess.dir_exists_absolute(folder):
		if FileAccess.file_exists(folder):
			return _problem("A file is blocking the save folder.")
		var parent := folder.get_base_dir()
		if parent == folder:
			break
		folder = parent
	var err := DirAccess.make_dir_recursive_absolute(target.get_base_dir())
	if err != OK:
		return _problem("Cannot create the save folder.", err)
	# A complete stage might be the only surviving generation of a first save.
	# Promote it before opening the staging filename for a new write.
	if state == "staged":
		err = _preserve(backup)
		if err == OK:
			err = DirAccess.rename_absolute(temp, backup)
		if err != OK:
			return _problem("Cannot preserve the surviving save.", err)
		state = "backup"
		if _halt(observer, "promoted"):
			return _problem("Interrupted after preserving a staged copy.")
	var f := FileAccess.open(temp, FileAccess.WRITE)
	if f == null:
		return _problem("Cannot open the save file.", FileAccess.get_open_error())
	if _halt(observer, "opened"):
		f.close()
		return _problem("Interrupted before writing.")
	var written := f.store_string(content)
	f.flush()
	err = f.get_error()
	f.close()
	if _halt(observer, "flushed"):
		return _problem("Interrupted after writing.")
	if not written or err != OK or FileAccess.get_file_as_string(temp) != content:
		DirAccess.remove_absolute(temp)
		return _problem("Could not verify the save. Check available disk space.", err)
	if decode.is_valid():
		var verification: Dictionary = decode.call(temp)
		if not verification.ok:
			DirAccess.remove_absolute(temp)
			return _problem("The saved copy failed validation. " + str(verification.get("error", "")))
	if _halt(observer, "verified"):
		return _problem("Interrupted after verification.")
	if FileAccess.file_exists(target):
		if state == "backup":
			# The damaged primary can never displace the good backup.
			err = _preserve(target)
		elif state == "clean":
			err = DirAccess.rename_absolute(target, backup)
		else:
			return _problem("A save appeared while writing. Reload the library.")
		if err != OK:
			return _problem("Cannot preserve the previous save.", err)
		if _halt(observer, "quarantined" if state == "backup" else "rotated"):
			return _problem("Interrupted before installing the saved copy.")
	err = DirAccess.rename_absolute(temp, target)
	if err != OK:
		# Previous generation is still a valid .bak. Keeping that file in place
		# also avoids restoring a corrupt primary when installation fails.
		return _problem("Cannot install the new save.", err)
	if _halt(observer, "installed"):
		return _problem("Interrupted after installation.")
	return {"ok": true, "path": path, "source": path, "state": "clean", "error": ""}

