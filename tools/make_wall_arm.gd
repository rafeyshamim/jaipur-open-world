extends SceneTree
# Packs shade/roughness/metal of the wall photos into the layers of wall.gdshader and stone.gdshader: godot --headless --path . -s tools/make_wall_arm.gd
func _init() -> void:
	var w: Array = load("res://tools/make_arrays.gd").get_script_constant_map()["W"]
	for i in w.size():
		var m := Image.load_from_file(ProjectSettings.globalize_path("res://assets/tex/%s_arm.jpg" % w[i])); m.resize(1024, 1024); m.convert(Image.FORMAT_RGB8); m.generate_mipmaps(); m.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC); ResourceSaver.save(m, "res://assets/tex_arrays/wall_arm_%d.res" % i, ResourceSaver.FLAG_COMPRESS)
	quit()
