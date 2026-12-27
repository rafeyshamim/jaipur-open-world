class_name People extends Node3D
## people who walk, stand, talk and sell around the player
var net: Net; var city: City; var focus := Vector3.ZERO; var player: Node3D; var walkers := []; var sellers := {}; var want := 34; var rng := RandomNumberGenerator.new(); var pool: Array[Person] = []; var t0 := 0.; var pigeons := []; var animals := []
const TALK := {"walk": ["Ram Ram sa! Khamma ghani. Welcome to Jaipur.", "Hawa Mahal is straight ahead. Mind the traffic.", "It is a warm day. Get yourself a glass of buttermilk.", "Have you tried the onion kachori? Don't leave Jaipur without one.", "You can see the whole city from Nahargarh in the evening. Go there.", "Johari Bazaar has the finest kundan jewellery.", "Don't even ask me about the traffic!", "Bapu Bazaar is the place for mojri shoes and tie-dye. And do bargain.", "Maharaja Jai Singh founded this city in 1727.", "Sorry, I am in a hurry. Let's talk later.", "The kite season is coming. On Makar Sankranti the sky is full of them.", "If you go to Amber Fort, go early in the morning."], "sell": ["Come in, come in! Looking is free.", "Best quality, my friend. Real Jaipur work.", "You are my first customer today, so I will give you a good price.", "Look at this lahariya dupatta. All made by hand.", "Take a quilt. Light as a feather, and warm.", "Come inside. Shall I order some tea?"], "scared": ["Hey! Watch it!", "Are you mad?", "Help! Somebody stop this person!", "Leave me alone!", "What did I do to you?"], "up": ["Ouch... look where you are going!", "My back! Learn to drive!", "I am all right... I think.", "You could have killed me!"]}
class W:
	var p: Person; var i: int; var back: bool; var s := 0.; var L := 0.; var pts: PackedVector3Array; var off := 1.; var sp := 1.3; var seg := 0; var base := 0.; var wait := 0.; var yaw := 0.; var kind := "walk"; var flee := 0.; var from := Vector3.ZERO
func _get_person() -> Person: 
	if pool.size() > 6: return pool.pop_at(rng.randi() % pool.size())
	return Person.make("", rng.randi())
func _spawn(first: bool) -> void:
	var l := net.around(focus, 1); if l.is_empty(): return
	for tr in 12:
		var i: int = l[rng.randi() % l.size()]; var k := i * Net.F; if net.e[k + 6] or net.e[k + 4] > 5: continue
		if net.e[k + 11] == 0 and rng.randf() < .45: continue
		var w := W.new(); w.i = i; w.back = rng.randf() < .5; _lane(w); w.s = rng.randf() * w.L; _seek(w); var at := _at(w); var d := at.distance_to(focus)
		if d < (6. if first else 45.) or d > 95. or not city.loaded(at): continue
		w.p = _get_person(); add_child(w.p); w.sp = rng.randf_range(.95, 1.5) * (.85 if w.p.sex == "f" else 1.); w.p.position = at; w.kind = "walk"; if rng.randf() < .28: w.wait = rng.randf_range(20, 90)
		w.yaw = rng.randf() * TAU; walkers.append(w); return
func _lane(w: W) -> void:
	var k := w.i * Net.F; w.pts = net.pts(w.i, w.back); w.L = Net.length(w.pts); w.s = 0.; w.seg = 0; w.base = 0.; var h := net.e[k + 8] / 200.; w.off = (h + rng.randf_range(.7, 1.7) if net.e[k + 4] >= 3 else h * rng.randf_range(.45, .85)) * (1. if rng.randf() < .5 or net.e[k + 5] else -1.)
func _seek(w: W) -> void:
	while w.seg < w.pts.size() - 2 and w.s > w.base + w.pts[w.seg].distance_to(w.pts[w.seg + 1]): w.base += w.pts[w.seg].distance_to(w.pts[w.seg + 1]); w.seg += 1
func _at(w: W) -> Vector3:
	var a := w.pts[w.seg]; var b := w.pts[w.seg + 1]; var l := maxf(.01, a.distance_to(b)); var f := (b - a) / l; var q := a + f * clampf(w.s - w.base, 0, l) + Vector3(f.z, 0, -f.x).normalized() * w.off * (1. if not w.back else 1.); q.y = city.ground(q.x, q.z) + (.15 if net.e[w.i * Net.F + 4] >= 3 else 0.); return q
func _process(dt: float) -> void:
	if net == null or not net.ready(): return
	t0 += dt; for k in (4 if walkers.size() < want / 2 else 1): if walkers.size() < want: _spawn(t0 < 12. or walkers.size() < want / 3)
	var ds := get_world_3d().direct_space_state
	for n in range(walkers.size() - 1, -1, -1):
		var w: W = walkers[n]; var d := w.p.position.distance_to(focus)
		if d > 125. or not city.loaded(w.p.position): remove_child(w.p); pool.append(w.p); walkers.remove_at(n); continue
		if w.flee > 0.:
			w.flee -= dt; var aw := w.p.position - w.from; aw.y = 0.; aw = aw.normalized(); w.yaw = lerp_angle(w.yaw, atan2(-aw.x, -aw.z), minf(1., 6. * dt)); var hb := ds.intersect_ray(PhysicsRayQueryParameters3D.create(w.p.position + Vector3(0, .9, 0), w.p.position + Vector3(0, .9, 0) - w.p.global_basis.z * 1.1, 1)) if d < 60. else {}; if hb: w.yaw += 2.6 * dt * 9.
			w.p.rotation.y = w.yaw; w.p.position -= w.p.basis.z * 4.6 * dt * (0. if hb else 1.); w.p.position.y = lerpf(w.p.position.y, city.ground(w.p.position.x, w.p.position.z) + .05, minf(1., 10. * dt)); w.p.play("Jog", 1.15)
			if w.flee <= 0.: _join(w)
		elif w.wait > 0.:
			w.wait -= dt; w.p.play("Idle_Talking" if int(w.wait / 9.) % 2 else "Idle"); w.p.rotation.y = lerp_angle(w.p.rotation.y, w.yaw, minf(1, 4 * dt))
		else:
			var near_p := player and d < 1.3; w.s += w.sp * dt * (0. if near_p else 1.); _seek(w)
			if w.s >= w.L:
				var k := w.i * Net.F; var nd := net.e[k + 2] if w.back else net.e[k + 3]; var o := []
				for j in range(net.adj[nd], net.adj[nd + 1]): if net.lst[j] != w.i and net.e[net.lst[j] * Net.F + 6] == 0: o.append(net.lst[j])
				var sg := signf(w.off)
				if o.is_empty(): w.back = not w.back
				else: w.i = o[rng.randi() % o.size()]; w.back = net.e[w.i * Net.F + 2] != nd
				_lane(w); w.off = absf(w.off) * sg; if rng.randf() < .12: w.wait = rng.randf_range(4, 25)
			var q := _at(w); var mv := q - w.p.position; mv.y = 0.
			if mv.length() > .01: w.p.rotation.y = lerp_angle(w.p.rotation.y, atan2(-mv.x, -mv.z), minf(1., 5. * dt))
			var st := minf(mv.length(), w.sp * 1.5 * dt); w.p.position += mv.normalized() * st; w.p.position.y = lerpf(w.p.position.y, q.y, minf(1., 10. * dt)); w.p.play("Idle" if near_p else "Walk", w.sp / 1.35)
			if d < 25. and (Engine.get_process_frames() + n) % 12 == 0 and city.has_solid(w.p.position):
				var h := ds.intersect_ray(PhysicsRayQueryParameters3D.create(w.p.position + Vector3(0, .9, 0), w.p.position + Vector3(0, .9, 0) - w.p.global_basis.z * .8, 1))
				if h: w.off = move_toward(w.off, 0., .45)
		w.p.tick(dt, d)
	if Engine.get_process_frames() % 20 == 0: _shops()
	for k in sellers: sellers[k].tick(dt, sellers[k].position.distance_to(focus))
## back to the nearest street
func _join(w: W) -> void:
	var q := net.nearest(w.p.position, 0, 2); if q.i < 0: return
	w.i = q.i; _lane(w); var acc := 0.; var bd := 1e9
	for j in w.pts.size() - 1:
		var e := w.pts[j].distance_to(w.p.position)
		if e < bd: bd = e; w.s = acc
		acc += w.pts[j].distance_to(w.pts[j + 1])
	_seek(w)
func scare(at: Vector3, r: float) -> void:
	for w: W in walkers: if w.p.position.distance_to(at) < r and w.flee <= 0.: w.flee = rng.randf_range(4., 9.); w.from = at; w.wait = 0.; w.yaw = w.p.rotation.y
## somebody is thrown over
func knock(p: Person, vel: Vector3, push: Vector3, stay := 2.2) -> void:
	for n in walkers.size(): if walkers[n].p == p: walkers.remove_at(n); break
	for k in sellers.keys(): if sellers[k] == p: sellers.erase(k); gone[k] = Time.get_ticks_msec() + 60000
	Rag.start(p, self, vel, push, _again, stay)
func _again(p: Person, at: Vector3, y: float) -> void:
	add_child(p); p.global_transform = Transform3D(Basis(Vector3.UP, y), at); p.reset_physics_interpolation(); p.now = ""; p.play("Idle"); var w := W.new(); w.p = p; w.sp = 1.2; w.yaw = y; w.wait = 2.5; walkers.append(w); _join(w); if at.distance_to(focus) < 25.: up_again.emit(p)
var gone := {}
signal up_again(p: Person)
## a seller stands in the nearest open shops
func _shops() -> void:
	var near := []
	for kk in city.tiles:
		var t: Node3D = city.tiles[kk]; if Vector2(t.position.x + 128 - focus.x, t.position.z + 128 - focus.z).length() > 230: continue
		for kn in ["bazshop", "shopfront", "chai", "thela"]:
			var m := t.get_node_or_null(kn) as MultiMeshInstance3D; if m == null: continue
			var b: PackedFloat32Array
			if not m.has_meta("pos"): m.set_meta("pos", m.multimesh.buffer)
			b = m.get_meta("pos")
			for i in b.size() / 16:
				var p := Vector3(b[i * 16 + 3], b[i * 16 + 7], b[i * 16 + 11]) + t.position; var d := p.distance_squared_to(focus)
				if d < 1100.: var o := Vector3(b[i * 16 + 2], 0, b[i * 16 + 10]).normalized(); near.append([d, p, o, kn])
	near.sort_custom(func(a, b): return a[0] < b[0]); near = near.slice(0, 9); var keep := {}
	for q in near:
		var key := Vector3i(q[1] * 4.); keep[key] = 1
		if not sellers.has(key) and Time.get_ticks_msec() > gone.get(key, 0): var s := Person.make(["ramesh", "vikram", "mohan", "suresh", "kamla", "imran"][absi(hash(key)) % 6], hash(key)); s.set_meta("sell", q[3]); s.position = q[1] - q[2] * (1.25 if q[3] in ["bazshop", "shopfront"] else .95) + Vector3(0, .32 if q[3] in ["bazshop", "shopfront"] else .02, 0) + q[2].cross(Vector3.UP) * (-.55 if q[3] in ["bazshop", "shopfront"] else 0.); s.rotation.y = atan2(-q[2].x, -q[2].z); s.play("Idle"); add_child(s); sellers[key] = s
	for k in sellers.keys(): if not keep.has(k): sellers[k].queue_free(); sellers.erase(k)
func nearest(at: Vector3, r := 2.6) -> Array:
	var b := []; var bd := r
	for w: W in walkers: var d := w.p.position.distance_to(at); if d < bd: bd = d; b = [w.p, "walk", w]
	for k in sellers: var d: float = sellers[k].position.distance_to(at); if d < bd + .8: bd = d; b = [sellers[k], "sell", null]
	return b
