class_name Traffic extends Node3D
## vehicles that drive on the real roads around the player (on the left, as in India)
var net: Net; var city: City; var cars := []; var want := 24; var focus := Vector3.ZERO; var vel := Vector3.ZERO; var player: Node3D; var rng := RandomNumberGenerator.new(); var honk := 0.; var pool := {}; var loose := []; var fast: Ride; signal knocked(r: Ride, force: float)
const MIX := ["motorbike", "scooter", "auto", "motorbike", "hatchback", "scooter", "erickshaw", "sedan", "auto", "nano", "van", "suv", "bus", "cyclerickshaw", "motorbike", "truck", "bicycle", "auto", "hatchback", "scooter", "commuter", "commuter", "commuter", "saloon", "jeep", "pickup", "sedan", "superbike", "sportbike"]
class Car: 
	var n: AnimatableBody3D; var m: Node3D; var kind: String; var i: int; var back: bool; var s := 0.; var L := 0.; var v := 0.; var top := 8.; var pts: PackedVector3Array; var off := 2.; var w := 0.; var who: Person; var wh := []; var horn: AudioStreamPlayer3D; var snd: AudioStreamPlayer3D; var len := 3.; var spin := 0.; var stuck := 0.; var hire := false; var yaw := 0.; var seg := 0; var base := 0.; var eye := Vector3.ZERO; var tint = null; var pal: Person; var lean := 0.; var tail := []; var bl := false
func _ready() -> void: rng.randomize()
func _spawn(first: bool) -> void:
	var l := net.around(focus, 2); if l.is_empty(): return
	for tr in 14:
		var i: int = l[rng.randi() % l.size()]; var k := i * Net.F; var r := net.e[k + 4]
		if r < 2 or (r == 2 and rng.randf() < .75) or net.e[k + 8] < 380: continue
		var q := net.pts(i); var at := q[rng.randi() % q.size()]; var d := at.distance_to(focus)
		if d < (25. if first else 120.) or d > 260. or not city.loaded(at): continue
		var free := true
		for c: Car in cars: if c.n.position.distance_to(at) < 12.: free = false; break
		if not free: continue
		var kind: String = MIX[rng.randi() % MIX.size()]; if kind in ["bus", "truck"] and r < 4: kind = "motorbike"
		var c := _new(kind); c.i = i; c.back = net.e[k + 5] == 0 and rng.randf() < .5; _lane(c, 0.); c.s = rng.randf() * c.L; cars.append(c); _place(c, 0.); c.n.reset_physics_interpolation(); return
func _new(kind: String) -> Car:
	var key: Array = pool.get(kind, [])
	if key.size(): var o: Car = key.pop_back(); add_child(o.n); o.hire = false; o.v = 4.; o.stuck = 0.; o.lean = 0.; return o
	var c := Car.new(); c.kind = kind; var sp: Dictionary = Ride.specs()[kind]; var tint = null
	if kind in ["hatchback", "sedan", "suv", "nano", "van", "motorbike", "scooter", "commuter", "saloon", "jeep", "pickup", "superbike", "sportbike"]: tint = [Color(.85, .85, .83), Color(.7, .7, .72), Color(.32, .33, .35), Color(.5, .06, .06), Color(.1, .16, .32), Color(.85, .84, .8), Color(.05, .05, .06), Color(.45, .4, .32)][rng.randi() % 8]
	c.n = AnimatableBody3D.new(); c.n.sync_to_physics = false; c.n.collision_layer = 4; c.n.collision_mask = 0; c.m = Ride.body(kind, tint); c.n.add_child(c.m); c.len = sp.length; var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(sp.width * .9, sp.height, sp.length); cs.shape = b; cs.position.y = sp.height / 2 + .1; c.n.add_child(cs)
	for w in c.m.find_children("Wheel*", "", true, false): c.wh.append([w, w.basis, float(sp.wheel_radius.front if str(w.name).contains("_F") else sp.wheel_radius.rear)])
	c.who = Person.make(["imran", "mohan", "arjun", "ramesh", "vikram"][rng.randi() % 5], rng.randi()); c.m.add_child(c.who); Pose.sit(c.who, c.m, kind, Vector3(sp.driver_eye[0], sp.driver_eye[1], sp.driver_eye[2])); c.eye = Vector3(sp.driver_eye[0], sp.driver_eye[1], sp.driver_eye[2]); c.tint = tint
	if Ride.like(kind) in ["motorbike", "scooter", "cyclerickshaw", "auto", "erickshaw"] and rng.randf() < .4: c.pal = Person.make("", rng.randi()); c.m.add_child(c.pal); var pe := c.eye + (Vector3(0, .02, .40) if Ride.like(kind) in ["motorbike", "scooter"] else Vector3(-.24, .05, 1.2) if kind == "cyclerickshaw" else Vector3(-.3, -.02, .95)); Pose.sit(c.pal, c.m, kind, pe, 1)
	c.top = {"superbike": 17., "sportbike": 16., "motorbike": 11., "scooter": 9., "auto": 8., "erickshaw": 5.5, "bus": 9., "truck": 8., "cyclerickshaw": 3., "bicycle": 3.8}.get(kind, 11.) * rng.randf_range(.8, 1.15); c.horn = AudioStreamPlayer3D.new(); c.horn.stream = load("res://assets/sound/%s.wav" % ("horn_big" if kind in ["bus", "truck"] else "bell" if kind in ["bicycle", "cyclerickshaw"] else "horn")); c.horn.unit_size = 5.; c.horn.max_distance = 110.; c.horn.volume_db = -5.; c.horn.pitch_scale = rng.randf_range(.88, 1.15); c.n.add_child(c.horn)
	var sn: String = {"auto": "engine_auto", "motorbike": "engine_bike", "scooter": "engine_scooter", "bicycle": "", "cyclerickshaw": "", "erickshaw": "engine_ev", "truck": "engine_diesel", "bus": "engine_diesel", "jeep": "engine_diesel", "superbike": "engine_super", "sportbike": "engine_super"}.get(Ride.like(kind) if kind == "commuter" else kind, "engine_car")
	if sn != "": c.snd = AudioStreamPlayer3D.new(); c.snd.stream = load("res://assets/sound/%s.wav" % sn); c.snd.unit_size = 2.6; c.snd.max_distance = 55.; c.snd.volume_db = -7.; c.snd.autoplay = true; c.n.add_child(c.snd)
	c.v = 4.; add_child(c.n); return c
func _lane(c: Car, s: float) -> void:
	var k := c.i * Net.F; c.pts = net.pts(c.i, c.back); c.L = Net.length(c.pts); c.s = s; c.w = net.e[k + 8] / 100.; var one := net.e[k + 5] == 1; c.seg = 0; c.base = 0.
	c.off = (rng.randf_range(-.28, .28) * c.w if one and c.w > 5. else 0. if one else c.w * .25) if c.kind not in ["cyclerickshaw", "bicycle", "erickshaw"] else (c.w * .33 if one else c.w * .36)
	if c.kind in ["bus", "truck"] and not one: c.off = c.w * .22
func _next(c: Car) -> bool:
	var k := c.i * Net.F; var n := net.e[k + 2] if c.back else net.e[k + 3]; var opt := []; var tot := 0.; var dir := (c.pts[-1] - c.pts[maxi(0, c.pts.size() - 2)]).normalized()
	for j in range(net.adj[n], net.adj[n + 1]):
		var i := net.lst[j]; var q := i * Net.F
		if i == c.i or net.e[q + 4] < 2 or net.e[q + 8] < (560 if c.kind in ["bus", "truck"] else 330): continue
		var b := net.e[q + 2] != n
		if b and net.e[q + 5] == 1: continue
		var p := net.pts(i, b); var a := maxf(.02, .55 + .5 * dir.dot((p[1] - p[0]).normalized())) * pow(net.e[q + 4], 1.6); opt.append([i, b, a]); tot += a
	if opt.is_empty(): return false
	var u := rng.randf() * tot
	for o in opt:
		u -= o[2]
		if u <= 0.: c.i = o[0]; c.back = o[1]; break
	_lane(c, 0.); return true
func _place(c: Car, dt: float) -> void:
	while c.seg < c.pts.size() - 2 and c.s > c.base + c.pts[c.seg].distance_to(c.pts[c.seg + 1]): c.base += c.pts[c.seg].distance_to(c.pts[c.seg + 1]); c.seg += 1
	var a := c.pts[c.seg]; var b := c.pts[c.seg + 1]; var l := maxf(.01, a.distance_to(b)); var f := (b - a) / l; var left := Vector3(f.z, 0, -f.x).normalized(); var q := a + f * clampf(c.s - c.base, 0, l) + left * c.off
	if c.i >= 0 and net.e[c.i * Net.F + 6] == 0: q.y = city.ground(q.x, q.z)
	var y := atan2(-f.x, -f.z)
	if dt == 0.: c.n.position = q; c.yaw = y
	else: c.n.position = Vector3(lerpf(c.n.position.x, q.x, minf(1., 5. * dt)), lerpf(c.n.position.y, q.y + .02, minf(1., 9. * dt)), lerpf(c.n.position.z, q.z, minf(1., 5. * dt))); c.yaw = lerp_angle(c.yaw, y, minf(1., 3.6 * dt))
	if Ride.like(c.kind) in ["motorbike", "scooter", "bicycle"] and dt > 0.: c.lean = lerpf(c.lean, clampf(angle_difference(c.yaw, y) * c.v * .22, -.5, .5), minf(1., 4. * dt))
	c.n.rotation = Vector3(asin(clampf(f.y, -.4, .4)), c.yaw, c.lean)
func _physics_process(dt: float) -> void:
	if net == null or not net.ready(): return
	for tries in (3 if cars.size() < want / 2 else 1):
		if cars.size() < want: _spawn(cars.size() < want / 2 and Engine.get_physics_frames() < 1200)
	_loose(dt); honk -= dt; var grid := {}
	for c: Car in cars:
		var g := Vector2i(floori(c.n.position.x / 12.), floori(c.n.position.z / 12.)); if not grid.has(g): grid[g] = []
		grid[g].append(c)
	for n in range(cars.size() - 1, -1, -1):
		var c: Car = cars[n]; var pos := c.n.position; var d := pos.distance_to(focus)
		if d > 330. or not city.loaded(pos) or c.stuck > 14. and d > 40.: _drop(n); continue
		var f := -c.n.basis.z; var gap := 99.; var g := Vector2i(floori(pos.x / 12.), floori(pos.z / 12.))
		for x in range(-1, 2):
			for z in range(-1, 2):
				for q: Array in loose if x == 0 and z == 0 else []: if is_instance_valid(q[0]): var r: Vector3 = q[0].global_position - pos; var a := r.dot(f); if a > 0. and a < 30. and absf(r.dot(c.n.basis.x)) < 1.7: gap = minf(gap, a - (c.len + q[0].d.length) / 2.)
				for o: Car in grid.get(g + Vector2i(x, z), []):
					if o == c: continue
					var r := o.n.position - pos; var a := r.dot(f); if a > 0. and absf(r.dot(c.n.basis.x)) < 1.25 and f.dot(-o.n.basis.z) > -.3: gap = minf(gap, a - (c.len + o.len) / 2.)
		if fast and d < 40. and _meets(c, dt): _free(n); continue
		if player:
			var r := player.global_position - pos; var a := r.dot(f); if a > 0. and a < 22. and absf(r.dot(c.n.basis.x)) < 1.5 and absf(r.y) < 3.: gap = minf(gap, a - c.len / 2. - 1.2); if gap < 7. and honk < 0.: c.horn.play(); honk = rng.randf_range(1.5, 5.)
		if rng.randf() < dt * .02 and d < 90. and honk < 0.: c.horn.play(); honk = rng.randf_range(.8, 4.)
		var to := c.top * (.62 if net.e[c.i * Net.F + 4] <= 2 else 1.); if c.L - c.s < 9.: to = minf(to, 4.5)
		to = minf(to, maxf(0., (gap - 1.) * .9)); c.v = move_toward(c.v, to, (7. if to < c.v else 2.2) * dt); c.stuck = c.stuck + dt if c.v < .3 else 0.; c.s += c.v * dt
		if c.s >= c.L:
			var over := c.s - c.L; if not _next(c): _drop(n); continue
			c.s = over
		_place(c, dt)
		if d < 110.:
			c.spin += c.v * dt
			for w in c.wh: (w[0] as Node3D).basis = w[1] * Basis((w[1].inverse() * Vector3.RIGHT).normalized(), -c.spin / maxf(.1, w[2]))
		if c.snd: c.snd.pitch_scale = .8 + c.v / 14.
## will the player's vehicle touch this one within the next steps?
func _meets(c: Car, dt: float) -> bool:
	var rel := fast.global_position - c.n.position; var r := c.n.basis.inverse() * rel; var rv := c.n.basis.inverse() * (fast.linear_velocity + c.n.basis.z * c.v); var w: float = Ride.specs()[c.kind].width; var a: float = .5 * (fast.d.length + fast.d.width) * .5; var m := .25 + dt * 3. * rv.length()
	return absf(r.z) < c.len * .5 + a + m and absf(r.x) < w * .5 + a + m * .6 and absf(r.y) < 2. and (rv.dot(r) < 0. or absf(r.z) < c.len * .5 + a * .7 and absf(r.x) < w * .5 + a * .7)
func _free(n: int) -> Ride:
	var c: Car = cars[n]; cars.remove_at(n); var r := Ride.make(c.kind, c.tint); var x := c.n.transform; remove_child(c.n); r.transform = Transform3D(x.basis, x.origin); r.linear_velocity = -x.basis.z * c.v; r.old_v = r.linear_velocity; r.npc = c.who; for q in [c.who, c.pal]: if q: q.get_parent().remove_child(q); r.model.add_child(q)
	add_child(r); r.reset_physics_interpolation(); loose.append([r, c, 0.]); knocked.emit(r, 0.); return r
## after a crash the driver brakes, waits a moment and then finds the lane again
func _loose(dt: float) -> void:
	for n in range(loose.size() - 1, -1, -1):
		var q: Array = loose[n]; var r: Ride = q[0]; var c: Car = q[1]
		if not is_instance_valid(r): c.n.free(); loose.remove_at(n); continue
		q[2] += dt; var d := r.global_position.distance_to(focus)
		if d > 260. or not city.loaded(r.global_position): if r.driver == null: r.queue_free(); c.n.free(); loose.remove_at(n); continue
		if r.driver or r.npc == null: continue
		if r.fallen or r.global_basis.y.y < .5 or q[2] < 3.5 or r.hurt > 0. and q[2] < 8.: r.gas = 0.; r.brake = true; r.side = 0.; continue
		var at := net.nearest(r.global_position, 2, 2); if at.i < 0: continue
		var k: int = at.i * Net.F; var f := -r.global_basis.z; var p := net.pts(at.i); var pd := (p[-1] - p[0]).normalized(); c.i = at.i; c.back = f.dot(pd) < 0. and net.e[k + 5] == 0; _lane(c, 0.); var s0 := 0.; var bd := 1e9; var acc := 0.; var lp := Vector3.ZERO
		for j in c.pts.size() - 1:
			var a := c.pts[j]; var b := c.pts[j + 1]; var l := maxf(.01, a.distance_to(b)); var u := clampf((r.global_position - a).dot(b - a) / (l * l), 0., 1.); var h := a.lerp(b, u); var e := Vector2(h.x - r.global_position.x, h.z - r.global_position.z).length(); if e < bd: bd = e; s0 = acc + u * l; var g := (b - a) / l; lp = h + g * 7. + Vector3(g.z, 0, -g.x) * c.off; c.yaw = atan2(-g.x, -g.z)
			acc += l
		var busy := fast and fast.global_position.distance_to(r.global_position) < 6.
		if not busy and absf(angle_difference(r.global_rotation.y, c.yaw)) < .22 and absf(bd - absf(c.off)) < 1.3 and s0 < c.L - 3.: 
			for o in [c.who, c.pal]: if o: o.get_parent().remove_child(o); c.m.add_child(o)
			c.s = s0; c.v = maxf(0., r.v); c.n.transform = Transform3D(Basis.from_euler(Vector3(0, r.global_rotation.y, 0)), r.global_position); c.yaw = r.global_rotation.y; c.seg = 0; c.base = 0.; add_child(c.n); c.n.reset_physics_interpolation(); cars.append(c); loose.remove_at(n); r.queue_free(); continue
		r.go_to(lp, 0. if busy and q[2] < 6. else 4.5)
		if q[2] > 25. and r.v < .4 and d > 35.: r.queue_free(); c.n.free(); loose.remove_at(n)
func _drop(n: int) -> void:
	var c: Car = cars[n]; cars.remove_at(n); remove_child(c.n)
	if not pool.has(c.kind): pool[c.kind] = []
	pool[c.kind].append(c)
func clear() -> void:
	for q in loose: if is_instance_valid(q[0]) and q[0].driver == null: q[0].queue_free(); q[1].n.free()
	loose.clear()
	while cars.size(): _drop(cars.size() - 1)
