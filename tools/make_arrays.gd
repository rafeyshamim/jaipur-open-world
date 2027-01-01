extends SceneTree
# Packs the photo textures into texture arrays the shaders read: godot --headless --path . -s tools/make_arrays.gd
const G := ["dirt_floor","asphalt_02","worn_asphalt","pavement_03","sandy_gravel","concrete_floor_worn_001","leafy_grass","park_sand","rocky_terrain_02","asphalt_04","concrete_pavers_02","brown_mud_dry","asphalt_04","aerial_rocks_02","aerial_grass_rock","red_sandstone_pavement"]
const W := ["painted_plaster_wall","worn_plaster_wall","plastered_wall_04","concrete_wall_008","rough_plaster_brick_04","red_sandstone_wall","sandstone_blocks_05","corrugated_iron_02","marble_01","white_sandstone_blocks_02","weathered_brown_planks","old_sandstone_02","painted_concrete","white_plaster_rough_01","red_brick_03","red_sandstone_pavement"]
func _init() -> void:
	var only := OS.get_cmdline_user_args()          # for example: -- ground arm
	for s in [["ground", G], ["wall", W]]:
		for k in ["color", "normal", "arm"]:         # arm = AO, roughness, metal
			if only.size() == 2 and (only[0] != s[0] or only[1] != k): continue
			for n in s[1]:
				var i := Image.load_from_file(ProjectSettings.globalize_path("res://assets/tex/%s_%s.jpg" % [n, k])); i.resize(1024, 1024); i.convert(Image.FORMAT_RGB8); i.generate_mipmaps(k == "normal"); i.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC); ResourceSaver.save(i, "res://assets/tex_arrays/%s_%s_%d.res" % [s[0], k, s[1].find(n)], ResourceSaver.FLAG_COMPRESS)
	quit()
