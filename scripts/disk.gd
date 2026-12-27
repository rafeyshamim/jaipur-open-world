class_name Disk
## where the big raw files lie: in the project while developing, in "data" next to the program in a finished build
static var base := "res://" if OS.has_feature("editor") else OS.get_executable_path().get_base_dir() + "/data/"
static func at(p: String) -> String: return base + p.trim_prefix("res://")
static func image(p: String) -> Image: return Image.load_from_file(ProjectSettings.globalize_path(at(p)))
## messages to and from Claude need a folder that can be written
static func talk() -> String: return ProjectSettings.globalize_path("res://talk/") if OS.has_feature("editor") else ProjectSettings.globalize_path("user://talk/")
