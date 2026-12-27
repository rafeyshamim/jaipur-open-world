class_name Fx extends Node3D
## tyre marks, smoke, dust, sparks and rain
const N := 700
var marks := MultiMeshInstance3D.new(); var at := 0; var last := {}; var rain := GPUParticles3D.new(); var pools := {}; var turn := {}; var wetness := 0.; var storm := 0.; var flash := 0.
static func _soft(size := 64) -> GradientTexture2D: var t := GradientTexture2D.new(); var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 1)); g.set_color(1, Color(1, 1, 1, 0)); t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(.5, .5); t.fill_to = Vector2(1., .5); t.width = size; t.height = size; return t
func _ready() -> void:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; var pl := PlaneMesh.new(); pl.size = Vector2(1, 1); mm.mesh = pl; mm.instance_count = N; for i in N: mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * .0001), Vector3(0, -900, 0))); mm.set_instance_color(i, Color(0, 0, 0, 0))
	var m := StandardMaterial3D.new(); m.albedo_color = Color(.02, .02, .02, .75); m.vertex_color_use_as_albedo = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.roughness = .7; m.render_priority = 1; marks.multimesh = mm; marks.material_override = m; marks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; marks.custom_aabb = AABB(Vector3(-20000, -500, -20000), Vector3(40000, 2000, 40000)); marks.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(marks)
	for k in [["smoke", 6, 26, 1.5], ["dust", 6, 16, 1.1], ["spark", 5, 22, .5]]:
		pools[k[0]] = []; turn[k[0]] = 0
		for i in k[1]: var p := _part(k[0], k[2], k[3]); add_child(p); pools[k[0]].append(p)
	var rm := ParticleProcessMaterial.new(); rm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; rm.emission_box_extents = Vector3(16, 1, 16); rm.direction = Vector3(.08, -1, 0); rm.spread = 1.; rm.initial_velocity_min = 15.; rm.initial_velocity_max = 19.; rm.gravity = Vector3.ZERO; rain.process_material = rm; var q := QuadMesh.new(); q.size = Vector2(.012, .55); var qm := StandardMaterial3D.new(); qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; qm.albedo_color = Color(.75, .8, .88, .28); qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; qm.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y; q.material = qm; rain.draw_pass_1 = q; rain.amount = 2600; rain.lifetime = .75; rain.emitting = false; rain.visibility_aabb = AABB(Vector3(-20, -16, -20), Vector3(40, 22, 40)); rain.top_level = true; add_child(rain)
func _part(k: String, n: int, life: float) -> GPUParticles3D:
	var p := GPUParticles3D.new(); p.amount = n; p.lifetime = life; p.emitting = false; var m := ParticleProcessMaterial.new(); var q := QuadMesh.new(); var s := StandardMaterial3D.new(); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.vertex_color_use_as_albedo = true; s.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; s.albedo_texture = _soft(); m.direction = Vector3.UP; var g := Gradient.new(); var gt := GradientTexture1D.new(); gt.gradient = g; m.color_ramp = gt
	if k == "spark": p.one_shot = true; p.explosiveness = .95; m.spread = 80.; m.initial_velocity_min = 2.; m.initial_velocity_max = 8.; m.gravity = Vector3(0, -9.8, 0); q.size = Vector2(.035, .035); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.emission_enabled = true; s.emission = Color(1, .6, .2); s.emission_energy_multiplier = 4.; g.set_color(0, Color(1, .8, .4, 1)); g.set_color(1, Color(1, .3, .05, 0))
	else: m.spread = 35.; m.initial_velocity_min = .4; m.initial_velocity_max = 1.4; m.gravity = Vector3(0, .5, 0); m.scale_min = .7; m.scale_max = 1.6; var c := Curve.new(); c.add_point(Vector2(0, .3)); c.add_point(Vector2(1, 1.)); var ct := CurveTexture.new(); ct.curve = c; m.scale_curve = ct; q.size = Vector2(1.5, 1.5); m.angle_max = 360.; s.proximity_fade_enabled = true; s.proximity_fade_distance = .5; s.roughness = 1.; var col := Color(.86, .86, .88) if k == "smoke" else Color(.62, .48, .34); col.a = .34; g.set_color(0, col); col.a = 0.; g.set_color(1, col)
	p.process_material = m; q.material = s; p.draw_pass_1 = q; p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.visibility_aabb = AABB(Vector3(-5, -2, -5), Vector3(10, 8, 10)); p.top_level = true; p.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; return p
func burst(k: String, p: Vector3) -> void: var l: Array = pools[k]; var i: int = turn[k]; turn[k] = (i + 1) % l.size(); var q: GPUParticles3D = l[i]; q.global_position = p; if k == "spark": q.restart()
## called every step for the vehicles near you
func wheels(r: Ride) -> void:
	var n := 0
	for w in r.wheels:
		n += 1; var key := r.get_instance_id() * 8 + n
		if w.hit and w.slide > .22 and absf(r.v) > 2.5 and not r.kind in Ride.PEDAL:
			var p := w.at + w.nor * .018
			if last.has(key):
				var a: Vector3 = last[key]; var l := a.distance_to(p)
				if l > .28:
					if l < 3.: var z := (p - a) / l; var x := z.cross(w.nor).normalized(); var i := at; at = (at + 1) % N; marks.multimesh.set_instance_transform(i, Transform3D(Basis(x * (.11 if r.two else .19), w.nor, z * (l + .05)), (a + p) / 2.)); marks.multimesh.set_instance_color(i, Color(1, 1, 1, clampf(w.slide * .9, 0., .8) * (1. - wetness * .8)))
					last[key] = p
			else: last[key] = p
			_puff("smoke" if wetness < .4 else "dust", key, p, w.slide)
		else: last.erase(key)
var own := {}; var ot := {}
func _puff(k: String, key: int, p: Vector3, s: float) -> void:
	if s < .45: return
	if not own.has(key): var l: Array = pools[k]; own[key] = l[turn[k]]; turn[k] = (turn[k] + 1) % l.size()
	var q: GPUParticles3D = own[key]; q.global_position = p + Vector3.UP * .1; q.emitting = true; ot[key] = .12
func _process(d: float) -> void:
	for k in ot.keys(): ot[k] -= d; if ot[k] < 0.: own[k].emitting = false; ot.erase(k); own.erase(k)
	var c := get_viewport().get_camera_3d(); if c: rain.global_position = c.global_position + Vector3.UP * 7.5 - c.global_basis.z * Vector3(1, 0, 1) * 6.
	rain.emitting = wetness > .15 and storm > .1
