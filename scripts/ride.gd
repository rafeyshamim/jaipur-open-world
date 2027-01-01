class_name Ride extends RigidBody3D
## anything with wheels: springs, tyres, engine and gears work on every wheel by themselves
## kind: mass kg, power W, top m/s, start pull m/s2, tyre grip, spring sag m, height of the mass m, driven axle (0 rear 1 front 2 both), biggest steering angle
const P := {"auto": [430., 8500., 16., 2.8, .86, .07, .40, 0, .60], "erickshaw": [380., 3200., 9.5, 2., .80, .06, .42, 0, .55], "hatchback": [980., 62000., 44., 4.4, .98, .085, .42, 1, .60], "sedan": [1180., 82000., 50., 4.8, 1.0, .085, .42, 1, .58], "suv": [1650., 118000., 48., 4.9, .98, .10, .52, 2, .56],
	"nano": [680., 28000., 30., 3.6, .90, .07, .42, 0, .62], "van": [960., 36000., 33., 3.5, .90, .08, .50, 0, .60], "truck": [7800., 130000., 23., 1.9, .80, .10, .85, 0, .60], "bus": [9200., 150000., 24., 1.8, .80, .11, .85, 0, .66],
	"motorbike": [265., 19500., 36., 6.4, 1.05, .07, .50, 0, .55], "scooter": [190., 6400., 24., 3.9, .95, .06, .48, 0, .60], "cyclerickshaw": [210., 420., 5., 1.1, .80, .03, .50, 0, .60], "bicycle": [95., 480., 9.5, 1.7, .90, .03, .62, 0, .60]
	,"superbike": [275., 118000., 74., 10.4, 1.28, .045, .52, 0, .50], "sportbike": [270., 90000., 66., 9.6, 1.24, .045, .52, 0, .50], "commuter": [215., 10500., 31., 5., 1.02, .06, .50, 0, .56],
	"saloon": [1080., 56000., 41., 4., .92, .10, .42, 0, .60], "jeep": [1650., 78000., 37., 4.2, .92, .12, .60, 2, .60], "pickup": [1720., 105000., 44., 4.3, .95, .11, .55, 2, .58]}
const LIKE := {"superbike": "motorbike", "sportbike": "motorbike", "commuter": "motorbike"}
## the family a kind belongs to, for everything that is the same for all motorbikes
static func like(k: String) -> String: return LIKE.get(k, k)
const GEARS := [.17, .33, .54, .78, 1.12]
const PEDAL := ["bicycle", "cyclerickshaw"]
static var spec := {}; static var _sc := {}; static var wet := 0.
class Wheel:
	var n: Node3D; var rest: Transform3D; var p: Vector3; var r: float; var front: bool; var share := 1.; var comp := 0.; var hit := false; var at := Vector3.ZERO; var nor := Vector3.UP; var slide := 0.; var spin := 0.; var turnrate := 0.; var drive := 0.
var kind := "auto"; var d := {}; var p := []; var model: Node3D; var wheels: Array[Wheel] = []; var steer: Node3D; var steer_rest: Transform3D; var v := 0.; var turn := 0.; var gas := 0.; var side := 0.; var brake := false; var foot := 0.; var driver: Node = null; var npc: Person; var two := false; var fallen := false; var lean := 0.; var gear := 0; var rpm := 0.; var shift := 0.; var still := 0.; var air := 0.; var old_v := Vector3.ZERO; var base := 2.; var flip := 0.; var hurt := 0.; var steer_ax := Vector3(0, .914, .407); var tint = null
var snd: AudioStreamPlayer3D; var horn: AudioStreamPlayer3D; var skid: AudioStreamPlayer3D; var lamps := []; var tail := []; var slide := 0.
signal crashed(force: float)
static func specs() -> Dictionary:
	if spec.is_empty(): spec = JSON.parse_string(FileAccess.get_file_as_string(Disk.at("res://assets/vehicles/vehicles.json")))
	return spec
static func body(kind: String, tint = null) -> Node3D:
	specs(); if not _sc.has(kind): _sc[kind] = load("res://assets/vehicles/%s.glb" % kind)
	var m: Node3D = _sc[kind].instantiate()
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		mi.visibility_range_end = 420.
		for i in mi.mesh.get_surface_count():
			var mt := mi.mesh.surface_get_material(i); if mt == null: continue
			var wh := str(mi.name).begins_with("Wheel") or str(mi.get_parent().name).begins_with("Wheel"); mi.set_surface_override_material(i, look(kind, mt, tint, wh))
	if kind in ["auto", "erickshaw"]: var sb := m.find_child("Steer*", true, false); if sb: sb.visible = false              # the body already has a handlebar
	return m
## real surfaces for every part of a vehicle, chosen by the name of its material: paint, glass, lamps and "Atlas" (rubber, alloy, plastic)
static var _mk := {}
static func _sh(n: String) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n); return m
static func look(kind: String, mt: Material, tint = null, wheel := false) -> Material:
	var n := mt.resource_name; var c: Color = tint if tint != null else (mt as BaseMaterial3D).albedo_color if mt is BaseMaterial3D else Color.WHITE
	if n.begins_with("HeadLight") or n.begins_with("TailLight"): return _lamp(n.begins_with("Head"))
	var part := "Paint" if n.begins_with("Paint") else "Glass" if n.begins_with("Glass") else "Atlas" if n.begins_with("Atlas") else ""; if part == "": return mt
	var key := "Glass" if part == "Glass" else "%s %s %s %s" % [kind, part, wheel, c.to_html() if part == "Paint" or tint != null else ""]
	if not _mk.has(key):
		var m := _sh({"Paint": "paint", "Glass": "glass", "Atlas": "atlas"}[part]); _mk[key] = m
		if part != "Glass": m.set_shader_parameter("wheel", 1. if wheel else 0.); m.set_shader_parameter("seed", fposmod(hash(key) * .001, 1.))
		if part == "Paint": m.set_shader_parameter("own", true); m.set_shader_parameter("one", c)
		if part == "Atlas":
			var re: bool = kind == "motorbike" and tint != null; m.set_shader_parameter("tex", mt.albedo_texture); m.set_shader_parameter("bike", like(kind) in ["motorbike", "scooter", "bicycle"]); m.set_shader_parameter("recolor", 1. if re else 0.); if re: m.set_shader_parameter("one", c)
	return _mk[key]
## the same for parked ones, which city.gd draws many at a time: their colour comes from the instance
const PARKED := {"pbike": "motorbike", "pscooter": "scooter", "pcar": "hatchback", "pcar2": "sedan", "pauto": "auto", "pvan": "van", "cycle": "bicycle"}
static func parked(n: String, mt: Material) -> Material:
	var k: String = PARKED[n]; var q := mt.resource_name; if q.begins_with("Glass"): return look(k, mt)
	if q.begins_with("HeadLight") or q.begins_with("TailLight"): var l := _lamp(q.begins_with("Head")).duplicate() as ShaderMaterial; l.set_shader_parameter("lit", 0.); return l
	if q.begins_with("Atlas"): var a := _sh("atlas"); a.set_shader_parameter("tex", mt.albedo_texture); a.set_shader_parameter("bike", n in ["pbike", "pscooter", "cycle"]); a.set_shader_parameter("recolor", 1. if n == "pbike" else 0.); return a
	if not q.begins_with("Paint"): return mt
	var p := _sh("paint"); var w: Dictionary = specs()[k].wheels; var f: Array = w.get("Wheel_FL", w.get("Wheel_F")); var r: Array = w.get("Wheel_RL", w.get("Wheel_R")); if n in ["pcar", "pcar2", "pvan"]: p.set_shader_parameter("hub", Vector4(f[2], r[2], f[1], float(specs()[k].wheel_radius.front) * .74))
	return p
static var _lm := {}
static func _lamp(head: bool) -> ShaderMaterial:
	if not _lm.has(head):
		var m := _sh("lamp"); m.set_shader_parameter("c", Vector3(1, .93, .75) if head else Vector3(.8, .03, .02)); _lm[head] = m
	return _lm[head]
static func make(k: String, tint_ = null) -> Ride:
	var r := Ride.new(); r.kind = k; r.tint = tint_; r.d = specs()[k]; r.p = P[k]; r.model = body(k, tint_); r.add_child(r.model); r.two = like(k) in ["motorbike", "scooter", "bicycle"]; r.mass = r.p[0]; var zf := 0.; var zr := 0.; var nf := 0; var nr := 0
	for n: Node3D in r.model.find_children("Wheel*", "", true, false):
		if n.get_parent() is Node3D and str(n.get_parent().name).begins_with("Wheel"): continue
		var w := Wheel.new(); w.n = n; w.rest = n.transform; w.front = str(n.name).contains("_F"); w.r = float(r.d.wheel_radius.front if w.front else r.d.wheel_radius.rear); var q: Array = r.d.wheels[str(n.name)] if r.d.wheels.has(str(n.name)) else [n.position.x, w.r, n.position.z]; w.p = Vector3(q[0], q[1], q[2]); r.wheels.append(w)
		if w.front: zf += w.p.z; nf += 1
		else: zr += w.p.z; nr += 1
	zf /= maxi(1, nf); zr /= maxi(1, nr); r.base = zr - zf; var zc := lerpf(zf, zr, .46 if r.p[7] == 1 else .55); r.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; r.center_of_mass = Vector3(0, r.p[6], zc)
	for w in r.wheels: w.share = (zr - zc) / r.base / nf if w.front else (zc - zf) / r.base / nr; w.drive = [0. if w.front else 1. / nr, 1. / nf if w.front else 0., 1. / (nf + nr)][r.p[7]]; w.comp = r.p[5]
	var h: float = r.d.height; var hw: float = maxf(.36, r.d.width * .9) / 2.; var l: float = r.d.length / 2.; var lo := .30 if not r.two else .34; var pts := PackedVector3Array()
	for x: float in [-hw, hw]: for z: Array in [[-l * .82, lo], [l * .82, lo], [-l * .97, lo + .22], [l * .97, lo + .22], [-l * .95, minf(h, .85)], [l * .95, minf(h, .95)], [-l * .35, h], [l * .7, h]]: pts.append(Vector3(x * (.86 if z[1] == h else 1.), z[1], z[0]))
	var c := CollisionShape3D.new(); var cv := ConvexPolygonShape3D.new(); cv.points = pts; c.shape = cv; r.add_child(c); r.collision_layer = 4; r.collision_mask = 1 | 4 | 8; var pm := PhysicsMaterial.new(); pm.friction = .35; pm.bounce = .12; r.physics_material_override = pm; r.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; r.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; r.linear_damp = 0.; r.angular_damp = .1; r.can_sleep = false; r.continuous_cd = true
	var w2: float = r.d.width * r.d.width; var l2: float = r.d.length * r.d.length; r.inertia = Vector3(h * h * .6 + l2, w2 + l2, w2 + h * h * .6) * r.mass / 12.
	if r.two: r.inertia = Vector3(l2 * .9, l2 * .8, 1.2) * r.mass / 12.
	r.steer = r.model.find_child("Steer*", true, false); if r.steer: r.steer_rest = r.steer.transform; if r.d.get("steer_axis"): r.steer_ax = Vector3(r.d.steer_axis[0], r.d.steer_axis[1], r.d.steer_axis[2]).normalized()
	r.snd = AudioStreamPlayer3D.new(); var sp: String = {"auto": "engine_auto", "motorbike": "engine_bike", "scooter": "engine_scooter", "bicycle": "", "cyclerickshaw": "", "erickshaw": "engine_ev", "truck": "engine_diesel", "bus": "engine_diesel", "jeep": "engine_diesel", "superbike": "engine_super", "sportbike": "engine_super"}.get(like(k) if k == "commuter" else k, "engine_car")
	if sp != "": r.snd.stream = load("res://assets/sound/%s.wav" % sp)
	r.snd.unit_size = 5.; r.snd.max_distance = 90.; r.add_child(r.snd); r.horn = AudioStreamPlayer3D.new(); r.horn.stream = load("res://assets/sound/%s.wav" % ("bell" if k in PEDAL else "horn_big" if k in ["truck", "bus"] else "horn")); r.horn.unit_size = 9.; r.horn.max_distance = 160.; r.add_child(r.horn)
	r.skid = AudioStreamPlayer3D.new(); r.skid.stream = load("res://assets/sound/skid.wav"); r.skid.unit_size = 6.; r.skid.max_distance = 110.; r.add_child(r.skid)
	for s in ([-1, 1] if not r.two and r.d.wheel_count > 3 else [0]):
		var l3 := SpotLight3D.new(); l3.position = Vector3(s * r.d.width * .33, .75, -r.d.length * .5 - .05); l3.rotation.x = -.07; l3.spot_range = 45.; l3.spot_angle = 34.; l3.light_energy = 7.; l3.light_color = Color(1, .9, .7); l3.visible = false; l3.distance_fade_enabled = true; l3.distance_fade_begin = 90.; r.add_child(l3); r.lamps.append(l3)
	for mi: MeshInstance3D in r.model.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count(): var mt := mi.mesh.surface_get_material(i); if mt and mt.resource_name.begins_with("TailLight"): r.tail.append([mi, i])
	return r
func eye() -> Vector3: return Vector3(d.driver_eye[0], d.driver_eye[1], d.driver_eye[2])
func seat(n: int) -> Vector3:
	var e := eye(); if two: return e + Vector3(0, .02 * n, .40 * n)
	if d.wheel_count == 3: return Vector3([0, -.3, .3][n], e.y - .02, e.z + (.95 if n else 0.)) if kind != "cyclerickshaw" else Vector3([0, -.24, .24][n], e.y + .05, e.z + (1.2 if n else 0.))
	return Vector3(-e.x if n == 1 else e.x if n == 0 else 0., e.y, e.z + (.85 if n > 1 else 0.))
func stop() -> void: linear_velocity = Vector3.ZERO; angular_velocity = Vector3.ZERO; gas = 0.; side = 0.
func wake() -> void:
	still = 0.
	if freeze: freeze = false
## a vehicle nobody uses stands like a stone until something comes near
func rest_now() -> void: freeze_mode = RigidBody3D.FREEZE_MODE_STATIC; freeze = true
func set_right() -> void: var y := global_rotation.y; global_transform = Transform3D(Basis(Vector3.UP, y), global_position + Vector3.UP * .5); stop(); fallen = false; hurt = 0.; reset_physics_interpolation()
func _physics_process(t: float) -> void:
	if freeze:
		if driver: wake()
		else: _sound(); return
	var b := global_basis; var g := 9.8; v = -linear_velocity.dot(b.z); var sp := linear_velocity.length(); hurt = maxf(0., hurt - t)
	var dv := (linear_velocity - old_v + Vector3.UP * g * t).length(); old_v = linear_velocity
	if dv > 2.2: crash(dv)
	# steering: less at speed, as much as the tyres can use
	var grip: float = p[4] * (1. - .3 * wet); var mx: float = minf(p[8], atan(base * grip * g / maxf(1., v * v)) * 1.15 + .035); turn = move_toward(turn, side * mx, (2.2 if absf(side) > .1 else 3.4) * mx * t * (1.6 if two else 1.25) + .15 * t)
	# engine, gears, brakes
	var dead := driver == null and npc == null or fallen; var gs := 0. if dead else gas; foot = 0.
	if absf(gs) > .05 and gs * v < 0. and absf(v) > .8: foot = absf(gs); gs = 0.
	if dead: foot = .35
	var top: float = p[2]; var pull := 0.
	if kind in PEDAL or kind == "erickshaw": rpm = clampf(absf(v) / top, 0., 1.)
	else:
		rpm = clampf(absf(v) / (top * GEARS[gear]), .12, 1.05); shift = maxf(0., shift - t)
		if rpm > .93 and gear < 4 and v > 0.: gear += 1; shift = .16 if two else .24
		elif gear > 0 and absf(v) < top * GEARS[gear - 1] * .72: gear -= 1
	if absf(gs) > .05 and shift <= 0.:
		if gs > 0. or v > -top * .28: pull = signf(gs) * minf(p[1] / maxf(1.5, absf(v)), p[3] * mass) * absf(gs) * (.8 + .2 * sin(clampf(rpm, 0., 1.) * PI))
	apply_central_force(-linear_velocity * sp * (p[1] * .93 / pow(top, 3)) - (linear_velocity * mass * .012 if sp > .1 else Vector3.ZERO) - (linear_velocity * mass * .06 if absf(gs) < .05 else Vector3.ZERO))
	# wheels
	var ds := get_world_3d().direct_space_state; var com := to_global(center_of_mass); var sag: float = p[5]; var on := 0; slide = 0.
	for w in wheels:
		var c := to_global(w.p); var up := .45; var q := PhysicsRayQueryParameters3D.create(c + b.y * up, c - b.y * (w.r + sag), 1); var h := ds.intersect_ray(q); var was := w.comp
		if h.is_empty() or fallen: w.hit = false; w.comp = move_toward(w.comp, 0., t * 1.5); w.slide = 0.; continue
		w.hit = true; on += 1; w.at = h.position; w.nor = h.normal if h.normal.y > .35 else Vector3.UP; w.comp = sag + w.r + (h.position - c).dot(b.y); var m: float = mass * w.share; var k := m * g / sag; var damp := 2. * .42 * sqrt(k * m)
		var n := k * w.comp + damp * clampf((w.comp - was) / t, -4., 4.); if w.comp > sag * 2.3: n += k * 5. * (w.comp - sag * 2.3)
		n = clampf(n, 0., m * g * 6.); var off := h.position - global_position as Vector3; apply_force(w.nor * n, off)
		var f := -b.z.rotated(b.y, -turn if w.front else 0.); f = (f - w.nor * f.dot(w.nor)).normalized(); var s := f.cross(w.nor); var vp := linear_velocity + angular_velocity.cross(h.position - com); var vl := vp.dot(f); var vs := vp.dot(s); var lim := grip * n; var lock := brake and not w.front and not dead
		var al := atan2(vs, maxf(absf(vl), 2.5)); var fy := -lim * sin(1.45 * atan(11. * al)) * (.5 if lock and absf(vl) > 2. else 1.); fy = clampf(fy, -absf(vs) * m / t * .75, absf(vs) * m / t * .75)
		var fx: float = pull * w.drive; var stopf := foot * (1.05 if w.front else .75) * lim; if lock: stopf = maxf(stopf, lim * .8)
		if stopf > 0.: fx += -clampf(vl * m / t * .8, -stopf, stopf)
		var sum := sqrt(fx * fx + fy * fy); w.slide = 0.
		if sum > lim and sum > 0.: fx *= lim / sum; fy *= lim / sum
		if absf(vl) > 2. or pull != 0.: w.slide = clampf((absf(vs) - 1.6) / 4., 0., 1.); if absf(pull * w.drive) > lim * .97 or lock and absf(vl) > 2. or foot > .9 and absf(vl) > 7. and stopf > lim * .97: w.slide = maxf(w.slide, .55)
		slide = maxf(slide, w.slide); apply_force(f * fx + s * fy, off + b.y * (.12 if two else .10)); w.turnrate = 0. if lock else vl / w.r
	air = 0. if on else air + t
	if two: _balance(t, b, dead, on)
	elif on == 0: angular_velocity -= b.z * b.z.dot(angular_velocity) * .4 * t
	if b.y.y < .35 and sp < 2.5 and not two:
		flip += t; if flip > 2.6 and driver: flip = 0.; set_right()
	else: flip = 0.
	still = still + t if dead and sp < .12 and angular_velocity.length() < .15 else 0.
	if still > .7: rest_now()
	for w in wheels: w.spin += w.turnrate * t; _wheel(w)
	if steer and kind != "nano": steer.basis = Basis(steer_ax, -turn * (1. if two or d.wheel_count == 3 else 5.)) * steer_rest.basis
	_sound()
func _balance(t: float, b: Basis, dead: bool, on: int) -> void:
	lean = asin(clampf(b.x.y, -1., 1.)); if fallen: return
	if absf(lean) > 1.15 or b.y.y < .25: fallen = true; return
	var yaw := -v * tan(turn) / base; var want := .14 if dead else clampf(atan(v * lerpf(yaw, angular_velocity.y, .35) / 9.8), -.85, .85) if on else lean * .9
	var wz := b.z.dot(angular_velocity); angular_velocity += b.z * ((want - lean) * 7.5 - wz) * minf(1., 14. * t); var wx := b.x.dot(angular_velocity); angular_velocity -= b.x * wx * minf(1., 5. * t)
	if on and not dead: var wy := b.y.dot(angular_velocity); angular_velocity += b.y * (yaw * cos(lean) - wy) * minf(1., 6. * t) * (1. - .8 * slide)
func _wheel(w: Wheel) -> void:
	w.n.transform = Transform3D((Basis(Vector3.UP, -turn) if w.front else Basis.IDENTITY) * w.rest.basis * Basis((w.rest.basis.inverse() * Vector3.RIGHT).normalized(), -w.spin), w.rest.origin + Vector3.UP * clampf(w.comp - p[5], -.12, .14))
func _sound() -> void:
	var on := driver != null or npc != null
	if snd.stream:
		if on and not snd.playing: snd.play()
		elif not on and snd.playing: snd.stop()
		snd.pitch_scale = clampf(.62 + rpm * 1.15 + absf(gas) * .1, .5, 2.2); snd.volume_db = -10. + absf(gas) * 5. + rpm * 2.
	if slide > .3 and not kind in PEDAL:
		if not skid.playing: skid.play(randf())
		skid.volume_db = lerpf(-22., -7., slide); skid.pitch_scale = .85 + .25 * slide
	elif skid.playing: skid.stop()
var _tl := false
func lights(on: bool) -> void:
	for l in lamps: l.visible = on and not fallen
	var bl := foot > .1 and (driver != null or npc != null) or brake
	if bl != _tl:
		_tl = bl; for q in tail: (q[0] as MeshInstance3D).set_surface_override_material(q[1], _brake() if bl else _lamp(false))
static var _bm: StandardMaterial3D
static func _brake() -> StandardMaterial3D:
	if _bm == null: _bm = StandardMaterial3D.new(); _bm.albedo_color = Color(.9, .05, .03); _bm.emission_enabled = true; _bm.emission = Color(1, .06, .03); _bm.emission_energy_multiplier = 5.
	return _bm
## an autopilot: steers to a point and keeps a speed
func go_to(to: Vector3, top: float) -> void:
	var l := to - global_position; var a := angle_difference(global_rotation.y, atan2(-l.x, -l.z)); side = clampf(-a * 2.4, -1., 1.); top = minf(top, lerpf(top, 3.4, clampf(absf(a) * 1.4, 0., 1.))); gas = clampf((top - v) * .6, -1., 1.) if top > .2 else (-1. if v > .8 else 0.); brake = false; if top <= .2 and v < .8: brake = true
var _ct := 0
func crash(f: float) -> void:
	if Time.get_ticks_msec() - _ct > 350: _ct = Time.get_ticks_msec(); hurt = 1.; if two and f > 6.5: fallen = true
	else: return
	crashed.emit(f)
