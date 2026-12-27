extends SceneTree
## godot --path . -s tools/view.gd -- out.jpg kind ... : the vehicles in a row, from the front and from behind
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var r := Node3D.new(); root.add_child(r); var x := 0.; root.size = Vector2i(2400, 1300)
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_SKY; var s := Sky.new(); s.sky_material = ProceduralSkyMaterial.new(); e.environment.sky = s; e.environment.tonemap_mode = Environment.TONE_MAPPER_AGX; e.environment.ssao_enabled = true; r.add_child(e); var l := DirectionalLight3D.new(); l.rotation = Vector3(-.8, .7, 0); l.shadow_enabled = true; l.light_energy = 1.6; r.add_child(l); root.msaa_3d = Viewport.MSAA_4X
	var fl := MeshInstance3D.new(); fl.mesh = PlaneMesh.new(); fl.mesh.size = Vector2(90, 90); r.add_child(fl)
	for row in 2:
		x = 0.
		for k in a.slice(1): var m: Node3D = Ride.body(k, [Color(.05, .15, .5), Color(.65, .04, .03), Color(.8, .8, .78), Color(.1, .12, .1)][a.slice(1).find(k) % 4]); m.position = Vector3(x, 0, row * 6.); m.rotation.y = PI * .75 if row else -PI * .25; r.add_child(m); x += 2.2 if Ride.specs()[k].length < 2.5 else 4.6
	var c := Camera3D.new(); c.fov = 26.; r.add_child(c); var w := x; if OS.get_environment("Q") == "1": pass
	c.look_at_from_position(Vector3(w * .5 - 1., 5.5, maxf(w * 1.0, 8.) + 5.), Vector3(w * .5 - 1.1, .3, 2.4)); c.current = true
	for i in 12: await process_frame
	root.get_texture().get_image().save_jpg(a[0], .92); quit()
