class_name Rag extends Node3D
## a body that falls by itself: eleven solid parts with joints; stands up again afterwards
const PART := [["pelvis", "spine_03", .15, 14., "", .0], ["spine_03", "neck_01", .17, 20., "pelvis", .45], ["head", "", .11, 5., "spine_03", .6], ["upperarm_l", "lowerarm_l", .05, 2.5, "spine_03", 1.4], ["upperarm_r", "lowerarm_r", .05, 2.5, "spine_03", 1.4], ["lowerarm_l", "hand_l", .042, 2., "upperarm_l", -1.], ["lowerarm_r", "hand_r", .042, 2., "upperarm_r", -1.],
	["thigh_l", "calf_l", .075, 9., "pelvis", .9], ["thigh_r", "calf_r", .075, 9., "pelvis", .9], ["calf_l", "foot_l", .055, 5., "thigh_l", -2.], ["calf_r", "foot_r", .055, 5., "thigh_r", -2.]]
var who: Person; var r: Pose.Rig; var parts := {}; var t := 0.; var quiet := 0.; var done := Callable(); var up := -1.; var k := 1.; var lie := Vector3.ZERO; var long := 2.2
static func start(p: Person, world: Node, vel: Vector3, push := Vector3.ZERO, on_up := Callable(), stay := 2.2) -> Rag:
	var g := Rag.new(); g.who = p; g.done = on_up; g.long = stay; var x := p.global_transform; if p.get_parent(): p.get_parent().remove_child(p)
	world.add_child(g); g.add_child(p); p.global_transform = Transform3D(Basis.from_euler(Vector3(x.basis.get_euler().x, x.basis.get_euler().y, x.basis.get_euler().z)), x.origin); p.set_meta("rag", g); g.r = Pose.rig(p); g.k = p.get_child(0).scale.x; var s := p.skel; var sg := s.global_transform
	for q in PART:
		var b := RigidBody3D.new(); var bg := sg * s.get_bone_global_pose(g.r.i[q[0]]); var a := bg.origin; var e: Vector3 = (sg * s.get_bone_global_pose(g.r.i[q[1]])).origin if q[1] != "" else a + (bg.origin - (sg * s.get_bone_global_pose(g.r.i.neck_01)).origin).normalized() * .16; var L := a.distance_to(e)
		var c := CollisionShape3D.new(); var cp := CapsuleShape3D.new(); cp.radius = q[2]; cp.height = maxf(L + q[2] * .6, q[2] * 2.05); c.shape = cp; b.add_child(c); b.mass = q[3]; b.collision_layer = 8; b.collision_mask = 1 | 4; b.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; b.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; b.linear_damp = .12; b.angular_damp = 1.4; b.continuous_cd = true; var pm := PhysicsMaterial.new(); pm.friction = .8; b.physics_material_override = pm
		g.add_child(b); var y := (e - a).normalized(); var x2 := (y.cross(Vector3.FORWARD) if absf(y.z) < .9 else y.cross(Vector3.UP)).normalized(); b.global_transform = Transform3D(Basis(x2, y, x2.cross(y)), (a + e) / 2.); b.set_meta("off", b.global_transform.affine_inverse() * Transform3D(bg.basis.orthonormalized(), bg.origin)); b.linear_velocity = vel + (push * (1.25 if q[0] in ["spine_03", "head"] else .8 if q[0].begins_with("calf") else 1.)); b.reset_physics_interpolation(); g.parts[q[0]] = b
		if q[4] != "":
			var o: RigidBody3D = g.parts[q[4]]; b.add_collision_exception_with(o); var j: Joint3D
			if q[5] < 0.: var h := HingeJoint3D.new(); g.add_child(h); var ax := sg.basis.x.normalized() * (1. if q[5] < -1.5 else -1.); ax = (ax - y * ax.dot(y)).normalized(); h.global_transform = Transform3D(Basis.looking_at(-ax, y), a); h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true); h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, -.05); h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, 2.1); j = h
			else: var h := ConeTwistJoint3D.new(); g.add_child(h); h.global_transform = Transform3D(Basis(y, x2, y.cross(x2)).orthonormalized(), a); h.set_param(ConeTwistJoint3D.PARAM_SWING_SPAN, q[5]); h.set_param(ConeTwistJoint3D.PARAM_TWIST_SPAN, .35); j = h
			j.node_a = o.get_path(); j.node_b = b.get_path()
	for a in g.parts: for b in g.parts: if a != b: g.parts[a].add_collision_exception_with(g.parts[b])
	return g
func middle() -> Vector3: return (parts.pelvis as RigidBody3D).global_position
func head() -> Vector3: return (parts.head as RigidBody3D).global_position
func _physics_process(d: float) -> void:
	if up >= 0.: return
	t += d; var sp: float = parts.pelvis.linear_velocity.length(); quiet = quiet + d if sp < .5 else 0.
	if t > long and quiet > .5 or t > 9.: _rise()
func _process(d: float) -> void:
	if not is_instance_valid(who) or who.get_parent() != self: queue_free(); return
	if up < 0.:
		var pv := (parts.pelvis as RigidBody3D).get_global_transform_interpolated() * (parts.pelvis.get_meta("off") as Transform3D); var yaw := who.global_rotation.y; who.global_transform = Transform3D(Basis(Vector3.UP, yaw), pv.origin - Vector3.UP * (r.rest.pelvis.origin.y * k)); var sg := who.skel.global_transform; var inv := sg.basis.orthonormalized().inverse()
		r.s.set_bone_pose_position(r.i.pelvis, r.s.get_bone_global_pose(r.s.get_bone_parent(r.i.pelvis)).affine_inverse() * (sg.affine_inverse() * pv.origin))
		for q in PART: Pose.turn_to(r, q[0], inv * ((parts[q[0]] as RigidBody3D).get_global_transform_interpolated().basis * (parts[q[0]].get_meta("off") as Transform3D).basis))
	else:                                              # from lying to standing: the pose slides into the standing one
		up += d / 1.15; var u := smoothstep(0., 1., minf(1., up))
		for i in r.s.get_bone_count(): r.s.set_bone_pose_rotation(i, (from[i] as Quaternion).slerp(to[i], u))
		r.s.set_bone_pose_position(r.i.pelvis, pf.lerp(pt, u) + Vector3(0, -.22 * sin(u * PI) * (1. - u), 0)); who.global_position = lie
		if up >= 1.: _finish()
var from := []; var to := []; var pf := Vector3.ZERO; var pt := Vector3.ZERO
func _rise() -> void:
	var m := middle(); var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(m + Vector3.UP * .5, m + Vector3.DOWN * 3., 1)); lie = h.position if h else m - Vector3.UP * .15; up = 0.
	for b in parts.values(): b.process_mode = Node.PROCESS_MODE_DISABLED; b.collision_layer = 0; b.collision_mask = 0
	for i in r.s.get_bone_count(): from.append(r.s.get_bone_pose_rotation(i))
	var pg := r.s.global_transform * r.s.get_bone_global_pose(r.i.pelvis).origin; who.global_position = lie; pf = r.s.get_bone_global_pose(r.s.get_bone_parent(r.i.pelvis)).affine_inverse() * (r.s.global_transform.affine_inverse() * pg)
	who.now = ""; who.ap.play("Idle", 0.); who.ap.advance(.01); who.now = "Idle"; for i in r.s.get_bone_count(): to.append(r.s.get_bone_pose_rotation(i))
	pt = r.s.get_bone_pose_position(r.i.pelvis); for i in r.s.get_bone_count(): r.s.set_bone_pose_rotation(i, from[i])
	r.s.set_bone_pose_position(r.i.pelvis, pf)
func _finish() -> void:
	who.remove_meta("rag"); var w := who; var at := lie; var y := who.global_rotation.y; remove_child(w); queue_free()
	if done.is_valid(): done.call(w, at, y)
	else: w.queue_free()
