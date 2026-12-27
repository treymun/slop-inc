extends RefCounted

## Never exercise the writer against an installed campaign directory.
## Run python tests/run_foundations.py from a working project.
static func isolated() -> bool:
	var lab := OS.get_environment("FOUNDATION").replace("\\", "/").simplify_path()
	var user := OS.get_user_data_dir().replace("\\", "/").simplify_path()
	return lab.is_absolute_path() and lab.get_file().begins_with("lab-") and user.begins_with(lab + "/profile/")


static func output_path(name: String) -> String:
	assert(isolated() and name.get_file() == name)
	var lab := OS.get_environment("FOUNDATION")
	if OS.get_environment("CIVIC_QA") == "1":
		return lab.path_join(name)
	return lab.get_base_dir().path_join(name)

