class_name Person extends Node3D
## a citizen: model, clothes colour, movements
static var info := []; static var _s := {}; static var _l := {}
var ap: AnimationPlayer; var who := ""; var sex := "m"; var now := ""; var acc := 0.; var skel: Skeleton3D
static func names_() -> Array:
	if info.is_empty(): info = JSON.parse_string(FileAccess.get_file_as_string(Disk.at("res://assets/people/people.json")))
	return info
static func make(n := "", r := randi()) -> Person:
	var p := Person.new(); var g := RandomNumberGenerator.new(); g.seed = r; var l := names_(); var d: Dictionary = l[g.randi() % l.size()]
	for q in l: if q.name == n: d = q
	p.who = d.name; p.sex = "f" if str(d.get("sex", "m")).to_lower().begins_with("f") else "m"
	if not _s.has(p.who): _s[p.who] = load("res://assets/people/%s.glb" % p.who); _l[p.who] = load("res://assets/people/%s_anims.res" % p.who)
	var m: Node3D = _s[p.who].instantiate(); p.add_child(m); p.ap = AnimationPlayer.new(); m.add_child(p.ap); p.ap.add_animation_library("", _l[p.who]); p.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for s in m.find_children("*", "Skeleton3D", true, false): p.skel = s
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false): mi.mesh = _covered(mi.mesh, p.skel)
	if n == "":
		var c1 := Color.from_hsv(g.randf(), g.randf_range(.15, .75), g.randf_range(.45, .95)); var c2 := Color.from_hsv(g.randf(), g.randf_range(.05, .5) if p.sex == "m" else .7, g.randf_range(.2, .75)); c1.v *= .86; c1.s *= .9; if p.sex == "m": c1.s *= .62; c2 = ([Color("2b2f38"), Color("3a3d42"), Color("6b5f4c"), Color("8a7d66"), Color("26334d"), Color("4a3b30"), Color("55585c"), Color("1d1e22"), Color("a39a88"), Color("3d5270")] as Array)[g.randi() % 10]
		var sc := g.randf_range(.95, 1.05); m.scale = Vector3(sc, sc, sc)
		for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false): _dress(mi, p.who, c1, c2)
	else: for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false): _dress(mi, p.who)
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false): mi.visibility_range_end = 160.; mi.lod_bias = .8
	p.play("Idle"); p.ap.seek(g.randf() * 2., true); return p
## real skin and woven cloth instead of plain colours
static var _sk := {}
static func _dress(mi: MeshInstance3D, w: String, c1 = null, c2 = null) -> void:
	for i in mi.mesh.get_surface_count():
		var mt := mi.mesh.surface_get_material(i) as BaseMaterial3D; if mt == null: continue
		var n := mt.resource_name; var m: ShaderMaterial = null
		if n.begins_with("Skin"):
			if not _sk.has(w): m = ShaderMaterial.new(); m.shader = load("res://shaders/skin.gdshader"); m.set_shader_parameter("tex", mt.albedo_texture); _sk[w] = m
			m = _sk[w]
		elif n.begins_with("Cloth"): m = ShaderMaterial.new(); m.shader = load("res://shaders/cloth.gdshader"); m.set_shader_parameter("tex", mt.albedo_texture); var c = c1 if n.begins_with("Cloth1") else c2; m.set_shader_parameter("tint", c if c != null else mt.albedo_color); m.set_shader_parameter("seed", randf())
		if m: mi.set_surface_override_material(i, m)
func play(n: String, speed := 1.) -> void:
	ap.speed_scale = speed
	if n != now and ap.has_animation(n):
		if now == "sit": skel.reset_bone_poses(); position = Vector3.ZERO if get_parent() is Friend else position
		now = n; ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR if n not in ["Interact", "Punch_Jab", "Punch_Cross", "Hit_Chest", "Hit_Head", "Jump_Start", "Jump_Land", "Pick_Up"] else Animation.LOOP_NONE; ap.play(n, .25 if not n.begins_with("Punch") else .08)
## far people move their limbs less often: saves time
func tick(d: float, dist: float) -> void:
	acc += d
	if acc > (0. if dist < 18. else .033 if dist < 40. else .1): ap.advance(acc); acc = 0.
## the skin that clothes always cover is left out, so that it cannot show through when the knees or hips bend
static var _cm := {}
static func _covered(me: ArrayMesh, sk: Skeleton3D) -> ArrayMesh:
	if _cm.has(me): return _cm[me]
	var hid := {}; for n in ["pelvis", "spine_01", "spine_02", "thigh_l", "thigh_r"]: hid[sk.find_bone(n)] = 1
	var calf := {}; for n in ["calf_l", "calf_r"]: calf[sk.find_bone(n)] = sk.get_bone_global_rest(sk.find_bone(n)).origin.y
	var out := ArrayMesh.new(); var skin := (sk.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).skin
	for i in me.get_surface_count():
		var a := me.surface_get_arrays(i); var mt := me.surface_get_material(i)
		if mt and mt.resource_name.begins_with("Skin"):
			var bo: PackedInt32Array = a[Mesh.ARRAY_BONES]; var we: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]; var ve: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var per := bo.size() / ve.size(); var no := PackedInt32Array(); var h := PackedByteArray(); h.resize(ve.size()); var map := {}
			for b in skin.get_bind_count(): map[b] = skin.get_bind_bone(b) if skin.get_bind_bone(b) >= 0 else sk.find_bone(skin.get_bind_name(b))
			for v in ve.size():
				var best := 0; for q in per: if we[v * per + q] > we[v * per + best]: best = q
				var b: int = map.get(bo[v * per + best], -1); h[v] = 1 if hid.has(b) or calf.has(b) and ve[v].y > .24 else 0
			for q in range(0, ix.size(), 3): if not (h[ix[q]] and h[ix[q + 1]] and h[ix[q + 2]]): no.append(ix[q]); no.append(ix[q + 1]); no.append(ix[q + 2])
			if no.size(): a[Mesh.ARRAY_INDEX] = no
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, me.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS); out.surface_set_material(i, mt)
	_cm[me] = out; return out
