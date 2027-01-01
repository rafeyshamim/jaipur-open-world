extends Node3D
## Jaipur: puts everything together
var city := City.new(); var sky := SkyTime.new(); var player := Player.new(); var traffic := Traffic.new(); var people := People.new(); var friend := Friend.new(); var ui := UI.new(); var animals := Animals.new(); var fx3 := Fx.new(); var mirror := Mirror.new(); var blur := Blur.new(); var net: Net; var cam: Camera3D
var money := 3000; var opt := {"sens": 1., "vol": .8, "fov": 74., "people": 44., "cars": 28., "day": 48., "quality": 3, "rain": 1., "outside": false, "who": "arjun"}; var rides := []; var amb := {}; var fx := AudioStreamPlayer.new(); var radio := AudioStreamPlayer.new(); var target := {}; var taxi_ride: Ride; var taxi_path := PackedVector3Array(); var taxi_seg := 0; var taxi_driver: Person; var test := false; var started := false; var bag := {}; var lampson := false; var cols := []
func _ready() -> void:
	mirror.sky = sky; add_child(mirror); blur.enabled = false; var comp := Compositor.new(); comp.compositor_effects = [blur]; sky.we.compositor = comp
	net = Net.new(); add_child(city); add_child(sky); add_child(player); cam = player.cam
	for n in [traffic, people]: n.net = net; n.city = city; n.player = player; add_child(n)
	add_child(fx3); player.punched.connect(_punch); player.died.connect(_faint); player.hurt.connect(func(_f): ui.flash = 1.); traffic.knocked.connect(_wire); people.up_again.connect(func(p): ui.chat({"m": "Man", "f": "Woman"}[p.sex], People.TALK.up[randi() % People.TALK.up.size()]))
	animals.net = net; animals.city = city; animals.player = player; add_child(animals)
	friend.net = net; friend.city = city; friend.player = player; friend.main = self; ui.main = self; player.ui = ui; add_child(ui); add_child(friend); add_child(fx); add_child(radio); radio.stream = load("res://assets/sound/radio.wav"); radio.volume_db = -14.; radio.finished.connect(func(): radio.play())
	for n in ["city", "crowd", "birds", "night"]: var a := AudioStreamPlayer.new(); a.stream = load("res://assets/sound/%s.wav" % n); a.volume_db = -60.; a.finished.connect(a.play); add_child(a); a.play(randf() * 5.); amb[n] = a
	var a := OS.get_cmdline_user_args(); test = a.size() > 0; load_game(); if "check" in a and not ("speed" in a or "fast" in a or "cost" in a or "looks" in a or "zoo" in a or "views" in a): opt.quality = 0
	for k in opt: set_opt(k, opt[k])
	_warm()
	if test and a[0] == "shot": _shots(a); return
	if test: add_child(load("res://tools/check.gd").new()); return
	ui.fade.color.a = 1.; await start(player.global_position); ui.fade.create_tween().tween_property(ui.fade, "color:a", 0., 1.5); hold(false); ui.say("Welcome to Jaipur\nEsc: menu   M: map   T: talk to Claude", 7.); friend.say("Khamma ghani! I am right here. Press T to talk to me, or just say 'follow me'.")
## waits until the ground is solid, then puts the player on it
func start(p: Vector3) -> void:
	player.set_physics_process(false); city.focus = p; var t := Time.get_ticks_msec()
	while not city.has_solid(p) and Time.get_ticks_msec() - t < 20000: await get_tree().process_frame
	await get_tree().physics_frame; await get_tree().physics_frame
	while not _floor(p) and Time.get_ticks_msec() - t < 20000: await get_tree().physics_frame
	player.global_position = free_spot(p); player.velocity = Vector3.ZERO; player.reset_physics_interpolation(); player.set_physics_process(true); started = true
	if friend.pos == Vector3.ZERO: friend.place(player.global_position + Vector3(2.2, 0, -2.5)); friend.order("follow")
func _floor(p: Vector3) -> bool:
	var y := city.ground(p.x, p.z); return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, y + 60., p.z), Vector3(p.x, y - 3., p.z), 1)).is_empty()
## a slow computer can be late with the solid ground: nobody may fall through it
func _hold_up() -> void:
	if not started: return
	for r: Ride in rides:
		if is_instance_valid(r) and not r.freeze: _keep_up(r)
	if player.ride == null and player.rag == null and not player.seated and player.is_physics_processing(): _keep_up(player)
func _keep_up(o: Node3D) -> void:
	var p := o.global_position; var y := city.ground(p.x, p.z); if p.y > y - .25: return
	var solid := city.has_solid(p)
	if solid and (p.y > y - .8 or not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * .5, p + Vector3.DOWN * 4., 1)).is_empty()): return
	o.global_position.y = y + (.3 if solid else .02); o.reset_physics_interpolation()
	if o is RigidBody3D: o.linear_velocity.y = 0.
	else: o.velocity.y = 0.; o.fall_v = 0.
func free_spot(p: Vector3) -> Vector3:
	var ds := get_world_3d().direct_space_state; var best := Vector3(p.x, city.ground(p.x, p.z) + .3, p.z); var s := CapsuleShape3D.new(); s.radius = .4; s.height = 1.7
	for r: float in [0., 1.5, 3., 5., 8., 12.]:
		for i in 8:
			var q := p + Vector3(cos(i * PI / 4), 0, sin(i * PI / 4)) * r; q.y = city.ground(q.x, q.z); var h := ds.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 2.2, q + Vector3.DOWN * 3., 1)); if h.is_empty() or h.normal.y < .7: continue
			var pq := PhysicsShapeQueryParameters3D.new(); pq.shape = s; pq.transform = Transform3D(Basis.IDENTITY, h.position + Vector3.UP * 1.05); pq.collision_mask = 5
			if ds.intersect_shape(pq, 1).is_empty() and ds.intersect_ray(PhysicsRayQueryParameters3D.create(h.position + Vector3.UP, h.position + Vector3.UP * 60., 1)).is_empty(): return h.position + Vector3.UP * .05
	return best
func hold(stop: bool) -> void: player.locked = not stop; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if stop else Input.MOUSE_MODE_CAPTURED
func beep(n: String, db := -6.) -> void: fx.stream = load("res://assets/sound/%s.wav" % n); fx.volume_db = db; fx.play()
func nearest_landmark(p: Vector3, r: float) -> Dictionary:
	var b := {}; for l in city.landmark_info: var d: float = Vector2(l.pos.x - p.x, l.pos.z - p.z).length() - maxf(l.size[0], l.size[1]) * .5; if d < r: r = d; b = l
	return b
func _process(d: float) -> void:
	if not started: return
	var p := player.global_position; city.focus = cam.global_position if cam.global_position.distance_to(p) < 60. else p; traffic.focus = p; people.focus = p
	if player.ride: city.focus += player.ride.linear_velocity * 2.5
	var town := net.around(p, 0).size() if Engine.get_process_frames() % 60 == 0 else -1
	if town >= 0: var dens := clampf(town / 60., .15, 1.); var day := 1. - sky.night; for k in [["city", linear_to_db(dens * (.35 + .65 * day)) - 15.], ["crowd", linear_to_db(clampf(people.walkers.size() / 40., .02, 1.) * (.2 + .8 * day)) - 14.], ["birds", linear_to_db(maxf(.01, (1.2 - dens) * day)) - 20.], ["night", linear_to_db(maxf(.01, sky.night)) - 24.]]: amb[k[0]].create_tween().tween_property(amb[k[0]], "volume_db", k[1], 1.)
	people.want = int(opt.people * (1. - .7 * sky.night)); traffic.want = int(opt.cars * (1. - .5 * sky.night)); _aim(); _taxi(d)
	_weather(d); if Engine.get_process_frames() % 25 == 0: _lamps(p)
	_beams(p); _fare(d); blur.enabled = opt.quality > 0 and player.ride != null and player.ride.linear_velocity.length() > 4.
	if player.ride and not player.passenger: player.ride.lights(sky.night > .35 or lampson)
	if player.global_position.y < city.ground(p.x, p.z) - 12.: player.global_position = free_spot(p)
	for i in range(rides.size() - 1, -1, -1): if rides[i] != player.ride and rides[i].global_position.distance_to(p) > 200. and rides[i] != taxi_ride: rides[i].queue_free(); rides.remove_at(i)
func _physics_process(d: float) -> void:
	_hold_up()
	if started: _smash(d)
## a shower now and then: grey sky, wet streets, thunder
var rain_want := 0.; var rain_t := 240.; var thunder := 20.
func _weather(d: float) -> void:
	rain_t -= d; if rain_t < 0.: rain_want = 1. if rain_want == 0. and randf() < .3 * opt.rain else 0.; rain_t = randf_range(90., 200.) if rain_want > 0. else randf_range(240., 600.)
	fx3.storm = move_toward(fx3.storm, rain_want, d * .06); fx3.wetness = move_toward(fx3.wetness, 1. if fx3.storm > .5 else 0., d * (.05 if fx3.storm > .5 else .012)); sky.overcast = fx3.storm; RenderingServer.global_shader_parameter_set("wet", fx3.wetness)
	if not amb.has("rain"): var a := AudioStreamPlayer.new(); a.stream = load("res://assets/sound/rain.wav"); a.finished.connect(a.play); add_child(a); a.play(); amb.rain = a
	amb.rain.volume_db = linear_to_db(maxf(.0001, clampf(fx3.storm * 2. - .3, 0., 1.))) - 12.
	if fx3.storm > .8:
		thunder -= d; if thunder < 0.: thunder = randf_range(14., 45.); sky.flash = 1.; await get_tree().create_timer(randf_range(.6, 2.5)).timeout; beep("thunder", -6.)
## real light under the nearest street lamps and in the nearest shops at night
var bulbs := []
func _lamps(p: Vector3) -> void:
	if bulbs.is_empty():
		for i in 58:
			var l: Light3D
			if i < 44: var q := SpotLight3D.new(); q.spot_range = 20.; q.spot_angle = 74.; q.spot_attenuation = .7; q.spot_angle_attenuation = .8; q.light_energy = 15.; q.light_color = Color(1., .74, .44); q.rotation.x = -PI / 2; l = q
			elif i < 54: var o := OmniLight3D.new(); o.omni_range = 7.; o.light_energy = 2.4; o.omni_attenuation = 1.3; o.light_color = Color(1., .86, .66); l = o
			else: var q := SpotLight3D.new(); q.spot_range = 30.; q.spot_angle = 30.; q.spot_attenuation = .9; q.light_energy = 14.; q.light_color = Color(1., .95, .84); l = q
			l.distance_fade_enabled = true; l.distance_fade_begin = 85. if i < 44 else 55.; l.distance_fade_length = 25.; l.distance_fade_shadow = 32.; l.light_volumetric_fog_energy = 1.4; l.shadow_bias = .06; l.visible = false; add_child(l); bulbs.append(l)
	var on: bool = sky.night > .3; var a := []; var b := []
	if on:
		for kk in city.tiles:
			var t: Node3D = city.tiles[kk]; if Vector2(t.position.x + 128 - p.x, t.position.z + 128 - p.z).length() > 290: continue
			for n in ["lamp", "pole", "bazshop", "shopfront"]:
				var m := t.get_node_or_null(n) as MultiMeshInstance3D; if m == null: continue
				if not m.has_meta("pos"): m.set_meta("pos", m.multimesh.buffer)
				var q: PackedFloat32Array = m.get_meta("pos"); var st: bool = n in ["lamp", "pole"]
				for i in q.size() / 16:
					var o := Vector3(q[i * 16 + 2], 0, q[i * 16 + 10]).normalized(); var v := Vector3(q[i * 16 + 3], q[i * 16 + 7], q[i * 16 + 11]) + t.position; var ds := v.distance_squared_to(p)
					if ds < (12100. if st else 2500.): v += Vector3(0, 8.15, 0) - o * 1.7 if n == "lamp" else Vector3(0, 6.2, 0) - o * 1.2 if n == "pole" else Vector3(0, 2.2, 0) + o * .3; (a if st else b).append([ds, v, n])
		a.sort_custom(func(x, y): return x[0] < y[0]); b.sort_custom(func(x, y): return x[0] < y[0])
	var kept := []                                      # two lamps close together: one light is enough
	for q in a:
		if kept.size() >= 44: break
		if not kept.any(func(o): return o[1].distance_squared_to(q[1]) < 64.): kept.append(q)
	a = kept
	# a light stays with its lamp as long as that lamp is among the nearest, so nothing jumps
	for g in [[0, 44, a], [44, 54, b]]:
		var want := {}; for k in mini(g[1] - g[0], g[2].size()): want[g[2][k][1]] = [k, g[2][k][2]]
		var free := []
		for i in range(g[0], g[1]):
			if bulbs[i].visible and want.has(bulbs[i].position): bulbs[i].shadow_enabled = opt.quality > 0 and want[bulbs[i].position][0] < 2 + 2 * int(opt.quality) and i < 44; want.erase(bulbs[i].position)
			else: bulbs[i].visible = false; free.append(i)
		for v in want: var l: Light3D = bulbs[free.pop_back()]; l.position = v; l.shadow_enabled = false; l.light_color = Color(1., .74, .44) if want[v][1] == "lamp" else Color(1., .9, .74); l.light_energy = 15. if want[v][1] == "lamp" else 8.5 if want[v][1] == "pole" else 2.4; l.visible = true
## the nearest cars in the traffic really light up the road
func _beams(p: Vector3) -> void:
	if bulbs.is_empty(): return
	var c := []; if sky.night > .3: c = traffic.cars.filter(func(q): return is_instance_valid(q.m) and q.m.global_position.distance_squared_to(p) < 3000.); c.sort_custom(func(x, y): return x.m.global_position.distance_squared_to(p) < y.m.global_position.distance_squared_to(p))
	for i in 4: var l: Light3D = bulbs[54 + i]; l.visible = i < c.size(); if l.visible: l.global_transform = c[i].m.global_transform.orthonormalized() * Transform3D(Basis(Vector3.RIGHT, -.10), Vector3(0, .85, -1.4))
# ---- driving for money: stop an auto or a car beside somebody, take them where they want to go
var hail := []; var guest: Person; var guest_ride: Ride; var goal := {}; var fare_t := 0.
func _fare(d: float) -> void:
	hail = []
	if guest:
		if not is_instance_valid(guest_ride): guest = null; return
		if player.ride != guest_ride:
			fare_t += d; if fare_t > 25.: ui.chat("Passenger", "I will find somebody else then."); _drop()
			return
		fare_t = 0.; Pose.sit(guest, guest_ride.model, guest_ride.kind, guest_ride.seat(2 if guest_ride.kind in ["auto", "erickshaw"] else 1), 1)
		var g := guest_ride.global_position; if Vector2(g.x - goal.pos.x, g.z - goal.pos.z).length() < 26. and absf(guest_ride.v) < 1.2: var c: int = goal.pay; money += c; beep("coin", -8.); ui.chat("Passenger", "Thank you! Here are ₹%d." % c); ui.mark = Vector3.INF; ui.route = PackedVector3Array(); _drop()
		return
	if player.ride and not player.passenger and absf(player.ride.v) < 1.5 and player.ride.kind in ["auto", "erickshaw", "hatchback", "sedan", "saloon", "suv", "nano"] and not friend.riding:
		var h := people.nearest(player.ride.global_position, 5.5); if h.size() and h[1] == "walk" and h[2]: hail = h; h[2].wait = maxf(h[2].wait, 1.5)
func _pick_up() -> void:
	if hail.is_empty() or guest or not net.ready(): return
	var p := player.ride.global_position; var l := net.points.filter(func(q): var e := Vector2(q[0] - p.x, q[1] - p.z).length(); return e > 450. and e < 1700. and str(q[3]).length() > 3); if l.is_empty(): return
	var q: Array = l[randi() % l.size()]; var n: Dictionary = net.nearest(Vector3(q[0], 0, q[1]), 1, 3); if n.i < 0: return
	var way := net.route(p, n.at); if way.size() < 2: return
	var o: Person = hail[0]; guest = o; guest_ride = player.ride; people.walkers.erase(hail[2]); o.get_parent().remove_child(o); guest_ride.model.add_child(o); var km := Net.length(way) / 1000.
	goal = {"pos": n.at, "pay": 30 + int(km * 45.)}; ui.mark = n.at; ui.route = way; hail = []; ui.chat("Passenger", "To %s, please. I will pay ₹%d." % [q[3], goal.pay])
func _drop() -> void:
	if is_instance_valid(guest): guest.queue_free()
	guest = null; guest_ride = null
# ---- what can be done here
const CARS := {"pbike": "motorbike", "pscooter": "scooter", "pcar": "hatchback", "pcar2": "sedan", "pauto": "auto", "pvan": "van", "cycle": "bicycle"}
const SAY := {"superbike": "superbike", "sportbike": "sports bike", "commuter": "motorbike", "saloon": "car", "jeep": "jeep", "pickup": "pickup", "motorbike": "motorbike", "scooter": "scooter", "hatchback": "car", "sedan": "car", "auto": "auto-rickshaw", "van": "van", "bicycle": "bicycle", "erickshaw": "e-rickshaw", "cyclerickshaw": "cycle rickshaw", "nano": "car", "suv": "SUV", "truck": "truck", "bus": "bus"}
var _in := 0
func _aim() -> void:
	target = {}; if ui.busy(): ui.prompt.text = ""; return
	if player.ride: ui.prompt.text = "Somebody wants a ride. F  Pick up" if hail.size() else "E   Get out" if Time.get_ticks_msec() < _in + 6000 else ""; return
	var p := player.global_position; var f := -cam.global_basis.z; f.y = 0; f = f.normalized(); var bd := 2.6
	for r in rides: var dd: float = r.global_position.distance_to(p) - r.d.length * .35; if dd < bd: bd = dd; target = {"k": "ride", "r": r, "t": ("Pick up and ride the %s" if r.fallen else "Ride the %s" if r.two else "Drive the %s") % SAY[r.kind]}
	for kk in city.tiles:
		var t: Node3D = city.tiles[kk]; if p.x < t.position.x - 4 or p.z < t.position.z - 4 or p.x > t.position.x + 260 or p.z > t.position.z + 260: continue
		var s: Dictionary = t.get_meta("spots")
		for n in s:
			if n in ["bin", "transformer", "signal", "busstop", "dog", "goat"]: continue
			var b: PackedFloat32Array = s[n]
			for i in b.size() / 16:
				if b[i * 16 + 5] == 0.: continue
				var q := Vector3(b[i * 16 + 3] + t.position.x - p.x, 0, b[i * 16 + 11] + t.position.z - p.z); var dd := q.length() - (.9 if n.begins_with("pc") or n in ["pvan", "pauto"] else 0.); if dd < bd and (dd < 1. or q.normalized().dot(f) > .3): bd = dd; target = {"k": n, "tile": t, "i": i, "t": {"thela": "Buy fruit", "chai": "Have some chai", "cow": "Pet the cow", "bench": "Sit down"}.get(n, "Drive the %s" % SAY.get(CARS.get(n, ""), n))}
	if bd > 1.: 
		var h := people.nearest(p + f * 1.2, 2.2); if h.size() and (target.is_empty() or h[1] == "walk"): target = {"k": "talk", "who": h, "t": "Look at the shop" if h[1] == "sell" and h[0].get_meta("sell") in ["bazshop", "shopfront"] else "Buy something" if h[1] == "sell" else "Talk"}
	if friend.pos.distance_to(p + f) < 1.8 and not friend.riding: target = {"k": "friend", "t": "Talk to Claude"}
	ui.prompt.text = "E  " + target.t if not target.is_empty() else ""
func act() -> void:
	if player.ride:
		if taxi_ride and player.ride == taxi_ride: _taxi_end(false); return
		player.leave(); radio.stop(); return
	if target.is_empty() or player.rag: return
	player.reach_t = .5
	match target.k:
		"ride": _in = Time.get_ticks_msec(); player.enter(target.r)
		"friend": open_chat()
		"thela": ui.open_shop("Fruit cart", [["Bananas (a dozen)", 60], ["Apples (1 kg)", 160], ["Guavas", 40], ["Oranges", 80]])
		"chai": ui.open_shop("Tea stall", [["Kulhad chai", 15], ["Masala chai", 20], ["Biscuits", 10], ["Kachori", 30]])
		"cow": beep("moo", -8.); ui.say("The cow likes you.", 2.5)
		"bench": var b: PackedFloat32Array = target.tile.get_meta("spots").bench; player.global_position = Vector3(b[target.i * 16 + 3], b[target.i * 16 + 7] + .06, b[target.i * 16 + 11]) + target.tile.position; player.look.x = atan2(-b[target.i * 16 + 2], -b[target.i * 16 + 10]); player.seated = true; player.reset_physics_interpolation(); ui.say("Move to stand up", 2.)
		"talk":
			var h: Array = target.who; var o: Person = h[0]; var m := player.global_position - o.global_position; o.rotation.y = atan2(-m.x, -m.z); if h[2]: h[2].wait = 5.; h[2].yaw = o.rotation.y
			ui.chat({"m": "Man", "f": "Woman"}[o.sex], People.TALK[h[1]][randi() % People.TALK[h[1]].size()])
			if h[1] == "sell":
				var k: String = o.get_meta("sell")
				if k == "chai": target.k = "chai"; act()
				elif k == "thela": target.k = "thela"; act()
				else: ui.open_shop("Bazaar shop", [["Jaipuri quilt", 1200], ["Lahariya dupatta", 350], ["Mojri shoes", 450], ["Lac bangles", 150], ["Blue pottery cup", 220], ["Ghevar (sweet)", 280]])
		_: if CARS.has(target.k): _take(target.tile, target.k, target.i)
func _out(t: Node3D, n: String, i: int) -> Ride:
	var b: PackedFloat32Array = t.get_meta("spots")[n]; var at := Vector3(b[i * 16 + 3], b[i * 16 + 7] + .04, b[i * 16 + 11]) + t.position; var yaw := atan2(b[i * 16 + 2], b[i * 16 + 10]); var u := int(b[i * 16 + 12] * 9.99); b[i * 16 + 5] = 0.; t.get_meta("spots")[n] = b; city.take_away(t, n, Vector3(b[i * 16 + 3], b[i * 16 + 7], b[i * 16 + 11]))
	var col := [Color(.72, .72, .72), Color(.55, .56, .58), Color(.06, .06, .07), Color(.36, .02, .02), Color(.03, .07, .22), Color(.70, .68, .62), Color(.16, .17, .18), Color(.02, .16, .14), Color(.50, .22, .02), Color(.26, .20, .13)][clampi(u, 0, 9)] as Color; return spawn(CARS[n], at, yaw, col.linear_to_srgb() if CARS[n] not in ["auto", "bicycle"] else null)
func _take(t: Node3D, n: String, i: int) -> Ride: var r := _out(t, n, i); player.enter(r); return r
func spawn(kind: String, at: Vector3, yaw: float, tint = null) -> Ride: var r := Ride.make(kind, tint); r.position = at; r.rotation.y = yaw; add_child(r); r.reset_physics_interpolation(); rides.append(r); _wire(r, 0.); return r
func _wire(r: Ride, _f: float) -> void: r.crashed.connect(_crash.bind(r))
## a hard knock: noise, sparks, a shaken view; from a two-wheeler you are thrown off
func _crash(f: float, r: Ride) -> void:
	var d := r.global_position.distance_to(player.global_position); if d > 90.: return
	var a := AudioStreamPlayer3D.new(); a.stream = load("res://assets/sound/crash.wav" if f > 3.6 else "res://assets/sound/thud.wav"); a.volume_db = clampf(-14. + f * 1.3, -14., 2.); a.pitch_scale = randf_range(.8, 1.15) * (.8 if r.mass > 3000. else 1.); a.unit_size = 9.; add_child(a); a.global_position = r.global_position; a.play(); a.finished.connect(a.queue_free)
	if f > 3.6: fx3.burst("spark", r.global_position - r.global_basis.z * r.d.length * .45 + Vector3.UP * .5); people.scare(r.global_position, 14.)
	if player.ride == r:
		player.shake = minf(1.6, f * .16)
		if r.fallen and not player.passenger: var v := r.old_v; player.hurt_by(f * 2.2); if player.life > 0.: player.fall(v * .8 + Vector3.UP * 1.5)
		elif f > 9.: player.hurt_by((f - 8.) * 4.)
	elif r.npc and r.fallen: _throw(r)
## the riders of a fallen two-wheeler roll over the road and get up again
func _throw(r: Ride) -> void:
	for p: Person in r.model.get_children().filter(func(x): return x is Person): if p != player.me: people.knock(p, r.linear_velocity * .8 + Vector3.UP * 1.2, Vector3.ZERO)
	r.npc = null; r.gas = 0.
func _punch() -> void:
	var f := -cam.global_basis.z; f.y = 0.; f = f.normalized(); var at := player.global_position + f * .85; var h := people.nearest(at, .95)
	if h.is_empty(): return
	beep("punch", -4.); var p: Person = h[0]; people.scare(at, 16.); p.set_meta("hits", int(p.get_meta("hits", 0)) + 1); ui.chat({"m": "Man", "f": "Woman"}[p.sex], People.TALK.scared[randi() % People.TALK.scared.size()])
	if p.get_meta("hits") > 1: p.set_meta("hits", 0); people.knock(p, f * 1.6, f * 1.8 + Vector3.UP * .6, 3.)
	elif h[2]: h[2].wait = 0.; h[2].flee = 6.; h[2].from = player.global_position; h[2].yaw = p.rotation.y; p.play("Hit_Chest")
## what your vehicle runs into: people, parked vehicles
func _smash(_d: float) -> void:
	var r := player.ride; traffic.fast = r if r and not r.freeze else null; Ride.wet = fx3.wetness
	for q in rides: if is_instance_valid(q) and q != r and r and q.freeze and q.global_position.distance_to(r.global_position) < 5. + (q.d.length + r.d.length) * .5 and r.linear_velocity.length() > 1.: q.wake()
	for q in rides: if is_instance_valid(q) and q.global_position.distance_to(player.global_position) < 70.: fx3.wheels(q)
	for q in traffic.loose: if is_instance_valid(q[0]): fx3.wheels(q[0]); if q[0].fallen and q[0].npc: _throw(q[0])
	var list: Array = traffic.loose.map(func(q): return q[0]).filter(func(q): return is_instance_valid(q)); if r: list.append(r)
	for c: Ride in list:
		var v := c.linear_velocity; if v.length() < 2.2: continue
		var inv := c.global_transform.affine_inverse(); var hx: float = c.d.width * .5 + .22; var hz: float = c.d.length * .5 + .25; var hit := []
		for w in people.walkers:
			var l: Vector3 = inv * w.p.global_position
			if absf(l.x) < hx and absf(l.z) < hz and absf(l.y) < 1.6: hit.append(w.p)
			elif c == r and w.flee <= 0. and v.length() > 7. and absf(l.x) < hx + 1.3 and l.z < 0. and l.z > -v.length() * 1.1: w.flee = 1.6; w.from = c.global_position; w.yaw = w.p.rotation.y
		for k in people.sellers: var l: Vector3 = inv * people.sellers[k].global_position; if absf(l.x) < hx and absf(l.z) < hz and absf(l.y) < 1.6: hit.append(people.sellers[k])
		for p: Person in hit: people.knock(p, v * .85 + Vector3.UP * minf(3., v.length() * .22), Vector3.ZERO, 3.); people.scare(c.global_position, 18.); beep("body", -5.); c.apply_central_impulse(-v.normalized() * minf(60. * v.length(), c.mass * 1.2)); if c == r: player.shake = maxf(player.shake, .35)
	if r and absf(r.v) > 1. or player.ride == null: _solid(player.global_position, 5. if r == null else 8. + absf(r.v) * .55)
	if player.ride == null and player.rag == null: _run_over()
## parked vehicles become real ones when you are near
func _solid(p: Vector3, far: float) -> void:
	for kk in city.tiles:
		var t: Node3D = city.tiles[kk]; if p.x < t.position.x - far or p.z < t.position.z - far or p.x > t.position.x + 256 + far or p.z > t.position.z + 256 + far: continue
		var s: Dictionary = t.get_meta("spots")
		for n in CARS:
			if not s.has(n): continue
			var b: PackedFloat32Array = s[n]
			for i in b.size() / 16: if b[i * 16 + 5] != 0. and Vector2(b[i * 16 + 3] + t.position.x - p.x, b[i * 16 + 11] + t.position.z - p.z).length() < far: _out(t, n, i).rest_now.call_deferred(); return
func _run_over() -> void:
	for c in traffic.cars:
		if c.v < 2.5: continue
		var l: Vector3 = c.n.global_transform.affine_inverse() * player.global_position; if absf(l.x) < .95 and absf(l.z) < c.len * .5 + .3 and absf(l.y) < 1.: var v: Vector3 = -c.n.global_basis.z * c.v; player.hurt_by(c.v * 3.); if player.life > 0.: beep("body", -3.); player.fall(v * .8 + Vector3.UP * 1.4); return
func _faint() -> void:
	if player.has_meta("out"): return
	player.set_meta("out", 1); if player.rag == null: player.fall(Vector3.ZERO, Vector3.ZERO, 3.)
	ui.fade.create_tween().tween_property(ui.fade, "color:a", 1., 2.2); await get_tree().create_timer(2.6).timeout
	while player.rag: await get_tree().process_frame
	var h := Geo.xz(26.9052, 75.8155); money = maxi(0, money - 300); player.life = 100.; await jump(Vector3(h.x, 0, h.y)); player.remove_meta("out"); ui.fade.create_tween().tween_property(ui.fade, "color:a", 0., 1.5); ui.say("You wake up near SMS Hospital  (-₹300)", 5.)
func buy(n: String, c: int) -> void:
	if money < c: ui.say("You don't have enough money. Drive an auto-rickshaw and pick up passengers to earn some."); return
	money -= c; bag[n] = bag.get(n, 0) + 1; beep("coin", -10.); ui.say("Bought: %s  (-₹%d)" % [n, c], 3.); if n.contains("chai"): await get_tree().create_timer(.7).timeout; beep("sip", -8.); ui.say("Ahh... hot chai.", 3.)
# ---- an auto that drives you
func call_auto() -> void:
	if taxi_ride or player.ride: return
	if ui.mark == Vector3.INF: ui.say("Open the map (M) and click a place first."); return
	var n := net.nearest(player.global_position, 1, 2); if n.i < 0: ui.say("An auto cannot get here. Walk to a street."); return
	taxi_path = net.route(n.at, ui.mark); if taxi_path.size() < 2: ui.say("No way to that place was found."); return
	var f := (taxi_path[1] - taxi_path[0]).normalized(); taxi_ride = spawn("auto", n.at + Vector3.UP * .4, atan2(-f.x, -f.z)); taxi_driver = Person.make("mohan"); taxi_ride.model.add_child(taxi_driver); taxi_ride.driver = taxi_driver; taxi_seg = 0; taxi_try = -1; taxi_back = 0.; player.enter(taxi_ride, true); player.look = Vector2.ZERO; var km := Net.length(taxi_path) / 1000.; ui.chat("Auto driver", "Have a seat. It is %.1f km and costs ₹%d. (E: get out early)" % [km, 25 + int(km * 14)])
func _taxi(d: float) -> void:
	if taxi_ride == null or not is_instance_valid(taxi_ride): return
	Pose.sit(taxi_driver, taxi_ride.model, "auto", taxi_ride.eye(), 0, taxi_ride.turn); var p := taxi_ride.global_position
	while taxi_seg < taxi_path.size() - 1 and Vector2(taxi_path[taxi_seg].x - p.x, taxi_path[taxi_seg].z - p.z).length() < 5. + absf(taxi_ride.v) * .35: taxi_seg += 1
	var a := taxi_path[maxi(0, taxi_seg - 1)]; var b := taxi_path[taxi_seg]; var f := (b - a); f.y = 0.; f = f.normalized(); var to := b + Vector3(f.z, 0, -f.x) * _keep(p, d) - p; var ang := angle_difference(taxi_ride.rotation.y, atan2(-to.x, -to.z)); taxi_ride.side = clampf(-ang * 2.2, -1., 1.); var top := lerpf(13., 3.2, clampf(absf(ang) * 1.5, 0., 1.)); var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * .8, p + Vector3.UP * .8 - taxi_ride.global_basis.z * (4. + absf(taxi_ride.v) * 1.3), 4 | 2, [taxi_ride.get_rid(), player.get_rid()]))
	if h: top = minf(top, maxf(0., (h.position.distance_to(p) - 3.2) * .75)); if randf() < d * .6: taxi_ride.horn.play()
	taxi_ride.gas = 1. if taxi_ride.v < top else 0.; taxi_ride.brake = taxi_ride.v > top + 1.5; taxi_ride.set_meta("stuck", (taxi_ride.get_meta("stuck", 0.) + d) if absf(taxi_ride.v) < .5 else 0.)
	if taxi_back > 0.: taxi_back -= d; taxi_ride.gas = -.8; taxi_ride.brake = false; taxi_ride.side = -taxi_side * .8
	elif taxi_ride.get_meta("stuck") > 1.6 and h.is_empty() and taxi_seg > taxi_try: taxi_try = taxi_seg + 1; taxi_back = 1.4; taxi_side = -1. if _gap(p, -.6) < _gap(p, .6) else 1.; taxi_ride.set_meta("stuck", 0.)
	if taxi_ride.get_meta("stuck") > 3.5 and taxi_seg < taxi_path.size() - 1: taxi_ride.global_position = taxi_path[taxi_seg] + Vector3.UP * .5; taxi_ride.reset_physics_interpolation(); taxi_ride.set_meta("stuck", 0.)
	if Vector2(taxi_path[-1].x - p.x, taxi_path[-1].z - p.z).length() < 9.: _taxi_end(true)
var taxi_back := 0.; var taxi_try := -1; var taxi_side := 1.; var taxi_off := 1.3; var taxi_look := 0.
## how far ahead it is free, x metres beside the middle of the auto
func _gap(p: Vector3, x: float) -> float:
	var g := taxi_ride.global_basis; var o := p + g.x * x + Vector3.UP * .7; var q := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o - g.z * 9., 1 | 4, [taxi_ride.get_rid(), player.get_rid()])); return 9. if q.is_empty() else q.position.distance_to(o)
## metres to keep left of the middle: less in narrow lanes, and away from what stands in the way
func _keep(p: Vector3, d: float) -> float:
	taxi_look -= d
	if taxi_look < 0.:
		taxi_look = .15; var n: Dictionary = net.nearest(p, 0, 1); var half: float = net.e[n.i * Net.F + 8] / 200. if n.i >= 0 else 3.; var want := clampf(half - 1.4, 0., 1.3); var l := _gap(p, -.75); var r := _gap(p, .75)
		if minf(l, r) < 8.5: want = clampf(want + (-1.5 if l < r else 1.), -maxf(half - 1., .4), 1.8)
		taxi_off = lerpf(taxi_off, want, .5)
	return taxi_off
func _taxi_end(there: bool) -> void:
	var c := 25 + int(Net.length(taxi_path) / 1000. * 14); money = maxi(0, money - c); beep("coin", -10.); taxi_ride.driver = null; taxi_ride.gas = 0.; taxi_ride.stop(); taxi_driver.queue_free(); var r := taxi_ride; taxi_ride = null; player.leave(); ui.chat("Auto driver", "Here we are. ₹%d, please." % c if there else "All right, you can get out here. ₹%d." % c); get_tree().create_timer(6.).timeout.connect(func(): if is_instance_valid(r) and player.ride != r: rides.erase(r); r.queue_free())
## at once to any place (from the map)
func taxi(p: Vector3) -> void:
	if player.ride: player.leave()
	var n := net.nearest(p, 0, 6); if n.i >= 0: p = n.at
	money = maxi(0, money - 60); started = false; ui.fade.color.a = 1.; await jump(p); ui.fade.create_tween().tween_property(ui.fade, "color:a", 0., 1.); ui.say(net.name_at(p) if net.name_at(p) != "" else "You have arrived", 3.)
func jump(p: Vector3) -> void: started = false; traffic.clear(); p.y = city.ground(p.x, p.z); await start(p); if friend.state == "follow": friend.place(player.global_position + Vector3(1.5, 0, 1.5))
func open_chat() -> void: ui.entry.visible = true; ui.entry.text = ""; hold(true); ui.entry.grab_focus.call_deferred()
## the garage: any vehicle is brought to the street beside the player, free of charge
const GARAGE := [["Superbike", "superbike"], ["Sports bike", "sportbike"], ["Cruiser", "motorbike"], ["Commuter bike", "commuter"], ["Scooter", "scooter"], ["Bicycle", "bicycle"], ["Sedan", "sedan"], ["SUV", "suv"], ["Jeep", "jeep"], ["Pickup", "pickup"], ["Hatchback", "hatchback"], ["Old saloon", "saloon"], ["Small car", "nano"], ["Van", "van"], ["Auto-rickshaw", "auto"], ["E-rickshaw", "erickshaw"], ["City bus", "bus"], ["Truck", "truck"]]
var mine: Ride; var tints := 0
func deliver(kind: String) -> Ride:
	if player.ride: ui.say("Get out first, then ask for another one.", 3.); return null
	if mine and is_instance_valid(mine) and mine != player.ride: rides.erase(mine); mine.queue_free()
	var p := player.global_position; var n: Dictionary = net.nearest(p, 1, 3); var f := Vector3(-sin(player.look.x), 0, -cos(player.look.x)); var at := p + f * 4.
	if n.i >= 0 and n.at.distance_to(p) < 45.: at = n.at; var n2: Dictionary = net.nearest(n.at + f * 4., 1, 3); if n2.i >= 0 and n2.at.distance_to(n.at) > .5: f = (n2.at - n.at).normalized()
	at = free_spot(at); if at.distance_to(p) < 1.6: at += f.cross(Vector3.UP) * 2.2
	var c := [Color(.03, .12, .55), Color(.68, .03, .03), Color(.06, .06, .07), Color(.86, .86, .84), Color(.05, .32, .14), Color(.85, .42, .03)]; tints += 1
	mine = spawn(kind, at + Vector3.UP * .25, atan2(-f.x, -f.z), null if kind in ["auto", "erickshaw", "bicycle", "bus"] else c[(tints - 1) % c.size()]); ui.say("Your %s is here, %d m away." % [SAY.get(kind, kind), at.distance_to(p)], 4.); return mine
func _unhandled_input(e: InputEvent) -> void:              # gamepad buttons
	if not e is InputEventJoypadButton or not e.pressed: return
	if e.button_index == JOY_BUTTON_START: ui.toggle_menu(); return
	if ui.big.visible and e.button_index in [JOY_BUTTON_BACK, JOY_BUTTON_B]: ui.toggle_map(); return
	if ui.entry.visible or ui.menu.visible or ui.shop.visible or player.rag: return
	match e.button_index:
		JOY_BUTTON_Y: act()
		JOY_BUTTON_BACK: ui.toggle_map()
		JOY_BUTTON_RIGHT_STICK: _swap()
		JOY_BUTTON_LEFT_STICK: if player.ride: player.ride.horn.play()
		JOY_BUTTON_DPAD_UP: ui.open_garage()
		JOY_BUTTON_DPAD_DOWN: lampson = not lampson
		JOY_BUTTON_X: _pick_up()
		JOY_BUTTON_DPAD_LEFT: call_auto()
		JOY_BUTTON_DPAD_RIGHT: if player.ride: radio.stop() if radio.playing else radio.play()
func _swap() -> void: player.outside = not player.outside; opt.outside = player.outside; player.chase = player.global_position
func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo: return
	if e.keycode == KEY_ESCAPE:
		if ui.entry.visible: ui.entry.visible = false; hold(false)
		elif ui.shop.visible: ui.shop.visible = false; hold(false)
		elif ui.big.visible: ui.toggle_map()
		else: ui.toggle_menu()
		return
	if ui.entry.visible or ui.menu.visible or ui.shop.visible or player.rag: return
	match e.physical_keycode:
		KEY_M: ui.toggle_map()
		KEY_T: open_chat()
		KEY_E: act()
		KEY_H: call_auto()
		KEY_C: _swap()
		KEY_B: ui.open_garage()
		KEY_F: _pick_up()
		KEY_L: lampson = not lampson
		KEY_G: if player.ride: player.ride.horn.play()
		KEY_R: if player.ride: radio.stop() if radio.playing else radio.play()
		KEY_F11: get_window().mode = Window.MODE_WINDOWED if get_window().mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
func set_opt(k: String, v) -> void:
	if k == "hour": sky.hour = v; return
	opt[k] = v
	match k:
		"sens": player.sens = .0022 * v
		"vol": AudioServer.set_bus_volume_db(0, linear_to_db(maxf(.001, v)))
		"fov": player.base_fov = v
		"outside": player.outside = v
		"who": if v != player.who: player.dress(v)
		"day": sky.speed = 24. / (v * 60.)
		"quality": _quality(int(v))
## 0 fast, 1 balanced, 2 best, 3 ray traced light (light really bounces from wall to wall)
func _quality(q: int) -> void:
	var vp := get_viewport(); var e: Environment = sky.env; vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2; vp.scaling_3d_scale = [.62, .85, 1., .85][q]; vp.fsr_sharpness = .2; vp.mesh_lod_threshold = [2., 1., .7, .7][q]
	e.ssao_enabled = q > 0; e.ssil_enabled = q == 2; e.ssr_enabled = q > 1; e.volumetric_fog_enabled = q > 0; e.sdfgi_enabled = q == 3; mirror.visible = q > 1
	sky.sun.directional_shadow_max_distance = [130., 240., 320., 280.][q]; RenderingServer.directional_shadow_atlas_set_size([2048, 4096, 8192, 4096][q], true); RenderingServer.directional_soft_shadow_filter_set_quality([1, 2, 3, 3][q]); RenderingServer.positional_soft_shadow_filter_set_quality([1, 2, 3, 3][q]); vp.positional_shadow_atlas_size = [1024, 2048, 4096, 4096][q]; city.near = [1, 2, 3, 2][q]
func save() -> void: if not test: FileAccess.open("user://save.json", FileAccess.WRITE).store_string(JSON.stringify({"ver": 2, "x": player.global_position.x, "z": player.global_position.z, "yaw": player.look.x, "money": money, "opt": opt, "hour": sky.hour, "bag": bag}))
func load_game() -> void:
	var h := Geo.xz(26.92345, 75.82697); player.position = Vector3(h.x, 0, h.y); player.look.x = 0.
	if test or not FileAccess.file_exists("user://save.json"): return
	var s = JSON.parse_string(FileAccess.get_file_as_string("user://save.json")); if s is Dictionary: player.position = Vector3(s.x, 0, s.z); player.look.x = s.yaw; money = int(s.money); sky.hour = s.hour; bag = s.bag; for k in s.opt: if opt.has(k): opt[k] = s.opt[k]
	if s is Dictionary and int(s.get("ver", 1)) < 2: opt.quality = 3      # saved before the better picture existed
## one of each vehicle surface deep under the ground while the game loads: their shaders are ready before the first ride
func _warm() -> void:
	var l := []; for k in ["auto", "motorbike"]: var r := Ride.make(k, Color.RED); r.process_mode = Node.PROCESS_MODE_DISABLED; r.collision_layer = 0; r.position = Vector3(player.position.x, -400., player.position.z); add_child(r); l.append(r)
	await get_tree().create_timer(4.).timeout; for r in l: r.queue_free()
func _notification(w: int) -> void: if w == NOTIFICATION_WM_CLOSE_REQUEST: save()
# ---- pictures for checking: -- shot name lat lon height yaw pitch hour ...
func _shots(a: PackedStringArray) -> void:
	get_window().mode = Window.MODE_WINDOWED; ui.visible = false; player.set_process(false); friend.visible = false
	for i in range(1, a.size(), 7):
		var q := Geo.xz(float(a[i + 1]), float(a[i + 2])); var pos := Vector3(q.x, 0, q.y); var t := Time.get_ticks_msec(); sky.hour = float(a[i + 6]); await jump(pos); var ms := Time.get_ticks_msec() - t; if float(a[i + 3]) < 3.: pos = player.global_position
		else: pos.y = city.ground(pos.x, pos.z)
		cam.position = pos + Vector3.UP * float(a[i + 3]); cam.rotation = Vector3(deg_to_rad(float(a[i + 5])), -deg_to_rad(float(a[i + 4])), 0); if OS.get_environment("Q") != "": set_opt("quality", int(OS.get_environment("Q")))
		if float(a[i + 4]) >= 999.:                     # stand on the nearest street and look along it
			while net.p.is_empty(): await get_tree().process_frame
			var n: Dictionary = net.nearest(pos, 1, 6); var n2: Dictionary = net.nearest(n.at + Vector3(3, 0, 3), 1, 6); var dr: Vector3 = n2.at - n.at; if dr.length() < .5: dr = net.nearest(n.at + Vector3(3, 0, -3), 1, 6).at - n.at
			cam.position = Vector3(n.at.x, city.ground(n.at.x, n.at.z) + float(a[i + 3]), n.at.z); cam.rotation.y = atan2(-dr.x, -dr.z) + (PI if float(a[i + 4]) > 999. else 0.)
		_lamps(pos); await get_tree().create_timer(2.5).timeout; t = Time.get_ticks_usec()
		for k in 40: await get_tree().process_frame
		print("SHOT ", a[i], " load ", ms, " ms, frame ", (Time.get_ticks_usec() - t) / 40000., " ms, draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000), "k vram ", int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1e6), " cars ", traffic.cars.size(), " people ", people.walkers.size())
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("SHOT") + "/" + a[i] + ".jpg", .9)
		if OS.get_environment("TUNE") != "":            # the same picture with other values: [{"name": "x", "K": {}, "env": {}, "sun": {}, "vp": {}}]
			for v: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TUNE"))):
				sky.K.merge(v.get("K", {}), true); 
				for o in [["env", sky.env], ["sun", sky.sun], ["vp", get_viewport()], ["mirror", mirror]]:
					for p in v.get(o[0], {}): o[1].set(p, v[o[0]][p])
				await get_tree().create_timer(1.2).timeout; get_viewport().get_texture().get_image().save_jpg(OS.get_environment("SHOT") + "/" + a[i] + "_" + v.name + ".jpg", .9)
	get_tree().quit()
