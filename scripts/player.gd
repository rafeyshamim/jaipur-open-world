class_name Player extends CharacterBody3D
## you: a real body with hands and feet, on foot or driving, seen from the eyes or from behind
var cam := Camera3D.new(); var look := Vector2.ZERO; var sens := .0022; var ride: Ride; var locked := true: set = _lock
var step := 0.; var seated := false; var outside := false; var ui: Node; var steps := []; var foot := AudioStreamPlayer.new(); var passenger := false; var shake := 0.; var base_fov := 74.; var sit_y := 0.; var me: Person; var face := 0.; var who := "arjun"; var rag: Rag; var life := 100.; var hit_t := 0.; var act_t := 0.; var act := ""; var jab := false; var bob := 0.; var was_floor := true; var fall_v := 0.; var chase := Vector3.ZERO; var chase_yaw := 0.; var idle_look := 9.; var land := 0.; var reach_t := 0.; var duck := 0.; var fade := []
signal punched; signal died; signal hurt(f: float)
func _lock(v: bool) -> void: locked = v; Pad.locked = v
func _ready() -> void:
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = .28; s.height = 1.72; c.shape = s; c.position.y = .86; c.name = "Shape"; add_child(c); collision_layer = 2; collision_mask = 1 | 4; floor_max_angle = .9; floor_snap_length = .35; cam.top_level = true; cam.near = .05; cam.far = 14000.; cam.fov = base_fov; cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(cam); add_child(foot); foot.volume_db = -14.
	for i in 4: steps.append(load("res://assets/sound/step%d.wav" % i))
	dress(who)
static var _cuts := {}
static func _cut(s: Shader) -> Shader:      # the same surface, but with a hole close to the eye
	if not _cuts.has(s): var n := Shader.new(); n.code = s.code.replace("#include \"", "#include \"res://shaders/").replace("void fragment() {", "uniform float eye = 0.;\nvoid fragment() {\n	if (eye > .5 && !IN_SHADOW_PASS && length(VERTEX) < .20 + .07 * fract(52.98 * fract(dot(FRAGCOORD.xy, vec2(.0671, .00584))))) discard;"); _cuts[s] = n
	return _cuts[s]
## the body you look out of; what is nearer than a hand's width to the eye is not drawn (but still throws a shadow)
func dress(n: String) -> void:
	who = n; var old := me; me = Person.make(n); me.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; fade.clear()
	for mi: MeshInstance3D in me.find_children("*", "MeshInstance3D", true, false):
		mi.visibility_range_end = 0.; mi.extra_cull_margin = 1.; mi.lod_bias = 4.
		for i in mi.mesh.get_surface_count(): var m := mi.get_active_material(i); if m: m = m.duplicate(); mi.set_surface_override_material(i, m); fade.append(m); if m is ShaderMaterial: m.shader = _cut(m.shader)
	if old: old.get_parent().remove_child(old); old.queue_free()
	_home()
func _home() -> void:
	if me.get_parent(): me.get_parent().remove_child(me)
	if ride: ride.model.add_child(me)
	else: me.top_level = true; add_child(me); me.now = ""; me.play("Idle")
	me.top_level = ride == null; me.scale = Vector3.ONE
func _near(on: bool) -> void:
	for m in fade:
		if m is ShaderMaterial: m.set_shader_parameter("eye", 1. if on else 0.); continue
		m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER if on else BaseMaterial3D.DISTANCE_FADE_DISABLED; m.distance_fade_min_distance = .20; m.distance_fade_max_distance = .27
var _was := 9
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: _turn(e.relative * sens)
	elif e is InputEventMouseButton and e.pressed and locked and ride == null and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and e.button_index == MOUSE_BUTTON_LEFT: punch()
func _turn(r: Vector2) -> void:
	idle_look = 0.; look.x -= r.x; look.y = clampf(look.y - r.y, -1.45, 1.4); if ride and not outside: look.x = clampf(look.x, -2.5, 2.5)
func punch() -> void:
	if act_t > .18 or seated or rag or not is_on_floor(): return
	jab = not jab; act = "Punch_Jab" if jab else "Punch_Cross"; act_t = .55; me.now = ""; me.play(act, 1.5); if outside: face = look.x
	await get_tree().create_timer(.17).timeout; punched.emit()
func hurt_by(f: float) -> void:
	life -= f; hit_t = 7.; shake = minf(1.6, shake + f * .03); hurt.emit(f)
	if life <= 0.: life = 0.; died.emit()
## thrown to the ground
func fall(vel: Vector3, push := Vector3.ZERO, stay := 1.6) -> void:
	if rag: return
	if ride: var r := ride; leave(); global_position = r.to_global(r.eye()) - Vector3.UP * 1.
	seated = false; me.top_level = false; me.global_position = global_position; me.rotation = Vector3(0, face, 0); rag = Rag.start(me, get_parent(), vel, push, _up, stay); $Shape.disabled = true
func _up(w: Person, at: Vector3, y: float) -> void: rag = null; me = w; global_position = at + Vector3.UP * .05; velocity = Vector3.ZERO; $Shape.disabled = false; _home(); face = y; reset_physics_interpolation(); sit_y = 1.
func _physics_process(d: float) -> void:
	hit_t -= d; if hit_t < 0. and life < 100.: life = minf(100., life + d * 4.)
	act_t = maxf(0., act_t - d)
	if rag: global_position = rag.middle(); return
	if ride:
		global_position = ride.global_position
		if not passenger: ride.gas = Pad.gas(); ride.side = Pad.side(); ride.brake = Pad.hand_brake()
		return
	var mv := Pad.move()
	if seated:
		if mv.length() > .1 or Pad.jump(): seated = false
		velocity = Vector3.ZERO; return
	var ducked := Pad.duck(); duck = move_toward(duck, 1. if ducked else 0., d * 5.); var sp := (6.4 if Pad.run() and mv.y < .3 else 1.4 if ducked else 2.7) * (.35 if act_t > .1 else 1.); var w := Basis(Vector3.UP, look.x) * Vector3(mv.x, 0, mv.y) * sp; var a := (13. if w.length() > .1 else 17.) if is_on_floor() else 2.2; var hv := Vector3(velocity.x, 0, velocity.z).move_toward(w, a * d); velocity.x = hv.x; velocity.z = hv.z
	if is_on_floor():
		if not was_floor and fall_v < -7.: hurt_by((-fall_v - 6.) * 7.); land = .3; if fall_v < -11. and life > 0.: fall(velocity, Vector3.ZERO, 1.2); was_floor = true; fall_v = 0.; return
		if not was_floor: land = .22
		if Pad.jump() and land <= 0.: velocity.y = 4.7; me.now = ""
	else: velocity.y -= 11.8 * d
	land = maxf(0., land - d); was_floor = is_on_floor(); fall_v = velocity.y; var flat := Vector2(velocity.x, velocity.z).length(); move_and_slide()
	for i in get_slide_collision_count(): var o := get_slide_collision(i).get_collider(); if o is RigidBody3D and not o.freeze and o.mass < 400.: o.apply_impulse(-get_slide_collision(i).get_normal() * 9., get_slide_collision(i).get_position() - o.global_position)
	if is_on_wall() and mv.length() > .1 and is_on_floor():                    # step onto kerbs and stairs
		var f := w.normalized() * .32
		if not test_move(global_transform.translated(Vector3.UP * .42), f) and test_move(global_transform, f): global_position += Vector3.UP * .42 + f * .5; apply_floor_snap(); move_and_collide(Vector3.DOWN * .45)
	if is_on_floor() and flat > .6:
		bob += flat * d; step += flat * d
		if step > (1.25 if flat > 4 else .74): step = 0.; foot.stream = steps[randi() % 4]; foot.pitch_scale = randf_range(.85, 1.15); foot.volume_db = -17. + flat; foot.play()
func _process(d: float) -> void:
	shake = move_toward(shake, 0., d * 1.8); idle_look += d; reach_t = maxf(0., reach_t - d); var js := Vector2(Pad.ax(JOY_AXIS_RIGHT_X), Pad.ax(JOY_AXIS_RIGHT_Y)); if js.length() > .02: _turn(js * js.length() * d * 3.4)
	var st := 1 if outside or rag else 0; if st != _was: _was = st; _near(st == 0)
	var ds := get_world_3d().direct_space_state; var jit := Vector3(randf() - .5, randf() - .5, randf() - .5) * shake * .07
	if rag:
		var m := rag.middle(); chase = chase.lerp(m, minf(1., 9. * d)) if chase.distance_to(m) < 6. else m; _orbit(ds, chase + Vector3.UP * .7, Basis(Vector3.UP, look.x) * Basis(Vector3.RIGHT, clampf(look.y - .25, -1.2, .4)), 3.6, jit); return
	if ride: _drive(d, ds, jit); return
	var o := get_global_transform_interpolated().origin; var vf := Vector3(velocity.x, 0, velocity.z); var flat := vf.length()
	if outside:
		if flat > .4 and act_t <= 0.: face = lerp_angle(face, atan2(-vf.x, -vf.z), minf(1., 11. * d))
	else: face = look.x
	_move_body(flat, vf); var bb := Basis(Vector3.UP, face); me.global_transform = Transform3D(bb, o); me.tick(d, 0.)
	if not outside: var hd := me.skel.global_transform * me.skel.get_bone_global_pose(Pose.rig(me).i.head).origin - o; me.global_position = o - Vector3(hd.x, 0, hd.z) + bb.z * (.13 + clampf(-look.y - .5, 0., 1.) * .02)             # the head stays where the eyes are, whatever the body does
	if act_t > 0.: for e in ["_l", "_r"]: Pose.curl(Pose.rig(me), e, 1.25)
	if not outside and not seated and act_t <= 0.: _hands(d, flat)
	var h := lerpf(1.62, 1.08, duck) - (.52 if seated else 0.) - land * .35; sit_y = lerpf(sit_y if sit_y > 0 else h, h, minf(1., 11. * d))
	if outside: var y := Basis(Vector3.UP, look.x) * Basis(Vector3.RIGHT, look.y - .08); _orbit(ds, o + Vector3.UP * (sit_y - .08) + y.x * .42, y, 2.7, jit)
	else: cam.global_transform = Transform3D(Basis(Vector3.UP, look.x) * Basis(Vector3.RIGHT, look.y) * Basis(Vector3.BACK, sin(bob * 2.2) * .0025 * flat), o + Vector3(0, sit_y + sin(bob * 4.4) * .006 * minf(flat, 5.), 0) + Basis(Vector3.UP, look.x).x * cos(bob * 2.2) * .004 * minf(flat, 5.) + jit)
	cam.fov = lerpf(cam.fov, base_fov - (8. if outside else 0.) + (6. if flat > 4.5 else 0.), minf(1, 6 * d))
func _move_body(flat: float, vf: Vector3) -> void:
	if act_t > 0.: return
	if seated: me.play("Sitting_Idle")
	elif not is_on_floor() and absf(velocity.y) > 1.6: me.play("Jump_Loop")
	elif duck > .5: me.play("Crouch_Walk" if flat > .3 else "Crouch_Idle", clampf(flat / 1.1, .6, 1.5))
	elif flat > 4.9: me.play("Sprint", clampf(flat / 6.2, .7, 1.2))
	elif flat > 3.2: me.play("Jog", flat / 4.3)
	elif flat > .25: me.play("Walk", clampf(flat / 1.55, .6, 1.8) * (-1. if not outside and vf.dot(Basis(Vector3.UP, look.x).z) > .3 else 1.))
	else: me.play("Idle")
var _hk := 0.
## seen from the eyes: the hands swing where you can see them
func _hands(d: float, flat: float) -> void:
	var r := Pose.rig(me); var run := clampf((flat - 3.2) / 2., 0., 1.); _hk = lerpf(_hk, .25 + .75 * maxf(run, clampf(reach_t * 4., 0., 1.)), minf(1., 7. * d)); var ph := bob * (2.2 if run < .5 else 2.0); var inv := me.skel.global_transform.affine_inverse(); var cb := Basis(Vector3.UP, look.x) * Basis(Vector3.RIGHT, look.y * .55); var eye := get_global_transform_interpolated().origin + Vector3.UP * sit_y
	if _hk < .4 and reach_t <= 0.: return
	for q in 2:
		var sx := -1. if q == 0 else 1.; var e: String = ["_l", "_r"][q]; var sw := sin(ph + (PI if q else 0.)); var to: Vector3 = eye + cb * Vector3(sx * (.23 - .05 * maxf(0., sw)), -.265 + sw * .06, -.42 - sw * .10)
		if q == 1 and reach_t > 0.: to = to.lerp(eye + cb * Vector3(.10, -.20, -.62), sin(clampf(reach_t / .5, 0., 1.) * PI))
		var k := smoothstep(.4, 1., _hk); var now := me.skel.global_transform * me.skel.get_bone_global_pose(r.i["hand" + e]).origin; Pose.reach(r, "upperarm" + e, "lowerarm" + e, "hand" + e, inv * now.lerp(to, k), Vector3(sx * .7, -1., .3)); var fw := inv.basis.orthonormalized() * (cb * Vector3(-sx * .25, .35, -1.)); Pose.hand(r, e, fw, inv.basis.orthonormalized() * (cb * Vector3(-sx * .25, 1., .2))); Pose.curl(r, e, .2 if q == 1 and reach_t > .1 else .95)
func _orbit(ds: PhysicsDirectSpaceState3D, from: Vector3, y: Basis, l: float, jit: Vector3) -> void:
	var ex: Array[RID] = []; if ride: ex.append(ride.get_rid())
	var q := PhysicsShapeQueryParameters3D.new(); var s := SphereShape3D.new(); s.radius = .16; q.shape = s; q.transform.origin = from; q.motion = y.z * l; q.collision_mask = 1; q.exclude = ex; var f := ds.cast_motion(q); cam.global_transform = Transform3D(y, from + y.z * maxf(.5, l * (f[0] if f.size() else 1.)) + jit)
func _drive(d: float, ds: PhysicsDirectSpaceState3D, jit: Vector3) -> void:
	var g := ride.get_global_transform_interpolated(); var b := g.basis.orthonormalized(); var n := 0 if not passenger else 2 if ride.kind in ["auto", "erickshaw"] else 1; var sp := absf(ride.v)
	if me.get_parent() != ride.model: _home()
	Pose.sit(me, ride.model, ride.kind, ride.seat(n), n, ride.turn, ride.wheels[0].spin * .4 if ride.wheels.size() else 0.); face = ride.global_rotation.y
	if outside:
		var fl := Vector3(ride.linear_velocity.x, 0, ride.linear_velocity.z); var aim := atan2(b.z.x, b.z.z); if fl.length() > 3. and ride.v > 0.: aim = lerp_angle(aim, atan2(-fl.x, -fl.z), .55)
		chase_yaw = lerp_angle(chase_yaw, aim, minf(1., (2.2 + sp * .12) * d)); if idle_look > 1.6 and sp > 2.: look.x = lerp_angle(look.x, 0., minf(1., 2. * d)); look.y = lerpf(look.y, 0., minf(1., 2. * d))
		var l: float = ride.d.length * 1.05 + 2.9 + minf(sp * .03, 1.2); var to: Vector3 = g.origin + Vector3.UP * (ride.d.height * .72 + .55); chase = to if chase.distance_to(to) > 8. else chase.lerp(to, minf(1., 16. * d)); _orbit(ds, chase, Basis(Vector3.UP, chase_yaw + look.x) * Basis(Vector3.RIGHT, clampf(look.y - .17, -1.3, .6)), l, jit * .7)
	else:
		if idle_look > 2.5 and sp > 3. and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: look.x = lerpf(look.x, 0., minf(1., 1.5 * d))
		var bb := b if not ride.two else b * Basis(Vector3.BACK, -ride.lean * .45); cam.global_transform = Transform3D(bb * Basis(Vector3.UP, look.x - ride.turn * .25) * Basis(Vector3.RIGHT, look.y), g.origin + b * (ride.seat(n) + Vector3(0, .03, -.06)) + jit + Vector3(randf() - .5, randf() - .5, 0) * sp * .00012); chase_yaw = atan2(b.z.x, b.z.z); chase = g.origin
	cam.fov = lerpf(cam.fov, base_fov - (6. if outside else 0.) + minf(sp * .42, 16.), minf(1, 4 * d))
func enter(r: Ride, as_passenger := false) -> void:
	ride = r; passenger = as_passenger; seated = false; act_t = 0.; if not passenger: r.driver = self
	r.wake(); if r.fallen: r.set_right()
	$Shape.disabled = true; look = Vector2(0, -.05); chase_yaw = r.global_rotation.y; _home()
func leave() -> void:
	var r := ride; if r == null: return
	r.gas = 0.; r.side = 0.; r.brake = false; if not passenger: r.driver = null
	look.x = atan2(r.global_basis.z.x, r.global_basis.z.z) + (look.x if not outside else 0.); face = look.x; ride = null; passenger = false; $Shape.disabled = false; sit_y = 1.4; velocity = r.linear_velocity * .5; _home(); fall_v = 0.; was_floor = true
	for s: float in [1.1, -1.1, 2., -2., 0.]:
		var p: Vector3 = r.global_position + r.global_basis.x * s * (r.d.width * .5 + .5) + (Vector3.UP * .25 if s != 0. else Vector3.UP * (r.d.height + .2)); global_position = p; reset_physics_interpolation()
		if not test_move(global_transform, Vector3.UP * .05): break
