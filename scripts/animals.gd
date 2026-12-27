class_name Animals extends Node3D
## elephants at Amer, camels at Jal Mahal, pigeons on the squares, peacocks in the hills and gardens; only near ones exist
var city: City; var net: Net; var player: Node3D; var spots := []; var live := {}; var chk := 0.
const AT := [["pigeon", 26.92258, 75.82671, 34, 9.], ["pigeon", 26.92500, 75.82365, 26, 8.], ["pigeon", 26.91230, 75.81950, 40, 14.], ["pigeon", 26.92460, 75.82690, 24, 7.],
	["elephant", 26.98600, 75.85330, 4, 40.], ["elephant", 26.98480, 75.85250, 2, 25.], ["camel", 26.95330, 75.84280, 3, 16.], ["camel", 26.95450, 75.84400, 2, 12.],
	["peacock", 26.93560, 75.81250, 4, 22.], ["peacock", 26.98510, 75.84560, 4, 25.], ["peacock", 26.91000, 75.81900, 4, 40.], ["peacock", 26.94200, 75.81900, 3, 20.], ["peacock", 26.89250, 75.81540, 3, 20.]]
func _ready() -> void:
	for a in AT: var p := Geo.xz(a[1], a[2]); spots.append({"k": a[0], "p": Vector3(p.x, 0, p.y), "n": a[3], "r": a[4]})
func _spawn(s: Dictionary) -> Array:
	var out := []; var ps: PackedScene = load("res://assets/animals/%s.glb" % s.k); var c: Vector3 = s.p
	if s.k in ["elephant", "camel"]: var q := net.nearest(c, 0, 3); if q.i >= 0: c = q.at
	for i in s.n:
		var n := Node3D.new(); var m: Node3D = ps.instantiate(); n.add_child(m); add_child(n); var a := randf() * TAU; var p: Vector3 = c + Vector3(cos(a), 0, sin(a)) * s.r * sqrt(randf()); p.y = city.ground(p.x, p.z)
		var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 60., p + Vector3.UP * .5, 1)); if not hit.is_empty(): p = Vector3(c.x, city.ground(c.x, c.z), c.z)
		if s.k == "pigeon": m.scale *= .42
		if s.k == "elephant":
			for g in m.find_children("*", "MeshInstance3D", true, false):
				for j in g.mesh.get_surface_count():
					var mt := g.mesh.surface_get_material(j) as BaseMaterial3D
					if mt: mt = mt.duplicate(); mt.albedo_color *= Color(.50, .47, .45); g.set_surface_override_material(j, mt)
		var ap: AnimationPlayer = m.find_child("AnimationPlayer", true, false)
		if ap: var an := ap.get_animation(ap.get_animation_list()[0]); an.loop_mode = Animation.LOOP_LINEAR; ap.play(ap.get_animation_list()[0]); ap.seek(randf() * an.length, true); if s.k == "pigeon": ap.pause()
		n.global_position = p; n.rotation.y = randf() * TAU; for g in m.find_children("*", "GeometryInstance3D", true, false): g.visibility_range_end = 60. if s.k == "pigeon" else 220.
		out.append({"n": n, "ap": ap, "home": p, "to": p, "fly": 0., "t": randf() * 6., "path": PackedVector3Array(), "seg": 0})
	return out
func _process(d: float) -> void:
	if not net.ready(): return
	var pp := player.global_position; chk -= d
	if chk < 0.:
		chk = 1.
		for i in spots.size():
			var near: bool = Vector2(spots[i].p.x - pp.x, spots[i].p.z - pp.z).length() < (260. if live.has(i) else 220.) and city.loaded(spots[i].p)
			if near and not live.has(i): live[i] = _spawn(spots[i])
			elif not near and live.has(i):
				for o in live[i]: o.n.queue_free()
				live.erase(i)
	for i in live:
		var k: String = spots[i].k
		for o in live[i]:
			var n: Node3D = o.n; var away: Vector3 = n.global_position - pp; away.y = 0.; o.t -= d
			if k == "pigeon":
				if o.fly <= 0. and away.length() < 4.5: o.fly = 1.; o.ap.play(); var a := randf() * TAU; o.from = n.global_position; o.to = o.home + Vector3(cos(a), 0, sin(a)) * randf_range(8., 18.); o.to.y = city.ground(o.to.x, o.to.z); o.home = o.home if o.to.distance_to(pp) > 6. else o.to
				if o.fly > 0.:
					o.fly = maxf(0., o.fly - d / 3.2); var u: float = 1. - o.fly; var q: Vector3 = o.from.lerp(o.to, u); q.y += sin(u * PI) * 6.; n.global_position = q; var f: Vector3 = o.to - o.from; n.rotation.y = lerp_angle(n.rotation.y, atan2(-f.x, -f.z), minf(1., 8. * d))
					if o.fly == 0.: o.ap.pause()
				elif o.t < 0.: o.t = randf_range(1., 6.); n.rotation.y += randf_range(-1., 1.)
			elif k == "elephant":
				if o.path.is_empty() and o.t < 0.: o.t = 5.; o.path = net.route(n.global_position, spots[i].p + Vector3(randf_range(-150, 150), 0, randf_range(-150, 150))); o.seg = 0
				var go := false
				if o.seg < o.path.size() - 1:
					var m: Vector3 = o.path[o.seg + 1] - n.global_position; m.y = 0.; go = away.length() > 3.2 or away.dot(m) > 0.
					if m.length() < 1.: o.seg += 1
					elif go: n.global_position += m.normalized() * 1.1 * d; n.rotation.y = lerp_angle(n.rotation.y, atan2(-m.x, -m.z), minf(1., 1.5 * d)); n.global_position.y = lerpf(n.global_position.y, city.ground(n.global_position.x, n.global_position.z), minf(1., 6. * d))
				else: o.path = PackedVector3Array()
				o.ap.speed_scale = move_toward(o.ap.speed_scale, 1. if go else 0., d * 2.)
			elif k == "peacock":
				if away.length() < 5.: o.to = n.global_position + away.normalized() * 6.
				elif o.t < 0.: o.t = randf_range(4., 14.); var a := randf() * TAU; o.to = o.home + Vector3(cos(a), 0, sin(a)) * randf_range(1., 7.)
				var m: Vector3 = o.to - n.global_position; m.y = 0.
				if m.length() > .3: n.global_position += m.normalized() * (2.4 if away.length() < 7. else .5) * d; n.rotation.y = lerp_angle(n.rotation.y, atan2(-m.x, -m.z), minf(1., 5. * d)); n.global_position.y = city.ground(n.global_position.x, n.global_position.z)
