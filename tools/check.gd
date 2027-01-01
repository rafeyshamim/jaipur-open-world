extends Node
## plays the game by itself and checks it: ./check.sh [part ...]   parts: base drive friend taxi places
var m: Node; var bad := 0; var ran := 0
func ok(n: String, c: bool, x = "") -> void: print("PASS " if c else "FAIL ", n, "  ", x); bad += 0 if c else 1
func w(t: float) -> void: await get_tree().create_timer(t).timeout
func press(k: Key, on: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = on; Input.parse_input_event(e)
func _ready() -> void:
	m = get_parent(); if not "speed" in OS.get_cmdline_user_args(): get_window().mode = Window.MODE_WINDOWED; get_window().size = Vector2i(960, 540)
	await get_tree().process_frame; var a := OS.get_cmdline_user_args(); var t0 := Time.get_ticks_msec(); await m.start(m.player.global_position); m.hold(false); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; while not m.net.ready(): await get_tree().process_frame
	print("ready in ", Time.get_ticks_msec() - t0, " ms")
	for p in ["base", "drive", "drive2", "friend", "taxi", "places", "views", "speed", "zoo", "phys", "looks", "fast", "cost", "fight", "fare"]:
		if (a.size() < 2 and p not in ["views", "speed", "zoo", "looks", "fast", "cost"]) or p in a: ran += 1; await call(p)
	ok("something was tested", ran > 0)
	print("RESULT ", "ALL GOOD" if bad == 0 else "%d FAILED" % bad); get_tree().quit()
func base() -> void:
	var g := Geo.xz(26.98547, 75.85397); ok("map projection", g.distance_to(Vector2(2705.6, -6968.0)) < 60., g); var p: Player = m.player; await w(.5); ok("stands on the ground", p.is_on_floor(), p.global_position); ok("height is right", absf(p.global_position.y - m.city.ground(p.global_position.x, p.global_position.z)) < 1.)
	var s := p.global_position; press(KEY_W, true); await w(2.5); press(KEY_W, false); ok("walks", s.distance_to(p.global_position) > 2.5, s.distance_to(p.global_position)); s = p.global_position; press(KEY_SPACE, true); await w(.25); press(KEY_SPACE, false); ok("jumps", p.global_position.y > s.y + .2); await w(1.); await w(4.)
	ok("street name", m.net.name_at(p.global_position) != "", m.net.name_at(p.global_position)); ok("people", m.people.walkers.size() > 15, m.people.walkers.size()); ok("traffic", m.traffic.cars.size() > 10, m.traffic.cars.size()); ok("sellers in shops", m.people.sellers.size() > 0, m.people.sellers.size()); var c: int = m.money; m.buy("Kulhad chai", 15); ok("buying", m.money == c - 15)
	var tt: Node3D = m.city.tiles[City.key(p.global_position)]; var sp: Dictionary = tt.get_meta("spots")
	for k in ["pbike", "pscooter", "pcar", "pcar2"]:
		if not sp.has(k): continue
		var last := -1
		for i in sp[k].size() / 16: if sp[k][i * 16 + 5] != 0. and Vector3(sp[k][i * 16 + 3], sp[k][i * 16 + 7], sp[k][i * 16 + 11]).distance_to(p.global_position - tt.position) > 30.: last = i; break      # near ones are real vehicles already
		if last < 0: continue
		var o := Vector3(sp[k][last * 16 + 3], sp[k][last * 16 + 7], sp[k][last * 16 + 11]); var seen := func() -> int: return tt.get_children().filter(func(e): return e.get_meta("kind", "") == k and range(e.multimesh.instance_count).any(func(i): return e.multimesh.get_instance_transform(i).origin.distance_to(o) < .05)).size()
		var a0: int = seen.call(); var r: Ride = m._out(tt, k, last); await w(.3); ok("a parked vehicle is taken from the street: " + k, a0 == 1 and seen.call() == 0 and r.global_position.distance_to(o + tt.position) < 1., "%d then %d, %.2f m" % [a0, seen.call(), r.global_position.distance_to(o + tt.position)]); m.rides.erase(r); r.queue_free(); break
	var h := {}; for q in m.people.walkers: h[q.p.who] = 1
	ok("different people", h.size() > 4, h.keys()); var r: PackedVector3Array = m.net.route(p.global_position, m.friend.find("amer").pos); ok("way to Amer (really about 10 km)", Net.length(r) > 7500. and Net.length(r) < 13000., Net.length(r))
	m.ui.toggle_map(); await w(.4); ok("map opens", m.ui.big.visible); m.ui.toggle_map(); var f := Time.get_ticks_usec(); for i in 60: await get_tree().process_frame
	ok("speed", true, "%.1f ms a frame" % ((Time.get_ticks_usec() - f) / 60000.))
func _road() -> Array:
	var p := Geo.xz(26.92258, 75.8262); var at := Vector3(p.x, 0, p.y); var b := {}; var bl := 0.
	for i in m.net.around(Vector3(at.x, 0, at.z + 300), 2): var k: int = i * Net.F; if m.net.e[k + 4] >= 4 and m.net.e[k + 9] > bl and m.net.e[k + 9] < 400: bl = m.net.e[k + 9]; b = {"i": i}
	return [m.net.pts(b.i)]
func drive() -> void: await _drive(0)
func drive2() -> void: await _drive(1)
func _drive(half: int) -> void:
	var q: PackedVector3Array = _road()[0]; m.traffic.want = 0; m.traffic.clear(); m.opt.cars = 0.; m.friend.order("wait"); await m.jump(q[0]); var f := (q[2] - q[0]).normalized(); m.people.want = 0; m.opt.people = 0.; for w0 in m.people.walkers: w0.p.queue_free()
	m.people.walkers.clear()
	for k in Ride.P:
		if (Ride.P.keys().find(k) % 2) != half: continue
		var r: Ride = m.spawn(k, q[1] + Vector3.UP * .25, atan2(-f.x, -f.z)); m.player.enter(r); await w(.8); var tilt: float = r.global_basis.y.y; var y: float = r.global_position.y - m.city.ground(r.global_position.x, r.global_position.z); var a := r.global_position; press(KEY_W, true); await w(2.5); var v1 := r.v; var gone := a.distance_to(r.global_position); press(KEY_W, false); press(KEY_S, true); var t := 0.
		while r.v > .6 and t < 5.: await get_tree().physics_frame; t += 1. / 60.
		press(KEY_S, false); ok("drives " + k, v1 > minf(2., Ride.P[k][2] * .25) and tilt > .97 and r.global_basis.y.y > .9 and absf(y) < .25 and t < 4., "%s f %.1f m in 2.5 s, %d km/h, stops in %.1f s, stands %.2f m off" % [Engine.get_frames_per_second(), gone, v1 * 3.6, t, y]); r.stop(); m.player.leave(); m.rides.erase(r); r.queue_free(); await get_tree().physics_frame
	var z: Ride = m.spawn("sedan", q[1] + Vector3.UP * .3, 0.); await w(.5); z.global_position.y -= 5.; await w(1.); ok("a car under the ground comes back up", absf(z.global_position.y - m.city.ground(z.global_position.x, z.global_position.z)) < .3); m.rides.erase(z); z.queue_free()
	ok("out of the vehicle", m.player.ride == null); m.opt.cars = 28.; m.opt.people = 44.
## the garage and a paid ride with a passenger
func fare() -> void:
	m.friend.order("wait"); var r: Ride = m.deliver("superbike"); ok("the garage brings a superbike", r != null and r.global_position.distance_to(m.player.global_position) < 45., r.global_position.distance_to(m.player.global_position) if r else ""); await w(2.); ok("it stands upright", r.global_basis.y.y > .93, "%.2f fallen %s mount %s" % [r.global_basis.y.y, r.fallen, r.global_position - m.player.global_position]); m.player.global_position = r.global_position + r.global_basis.x * 1.6; await w(.3); m._aim(); ok("it can be used", m.target.get("k") == "ride", m.target.get("t", "")); m.act(); await w(.3); ok("rides it", m.player.ride == r); m.player.leave(); await w(.3)
	var a: Ride = m.deliver("auto"); await w(1.); m.player.enter(a); var t := 0
	while m.people.walkers.is_empty() and t < 100: t += 1; await w(.1)
	var q = m.people.walkers[0]; q.p.position = a.global_position + a.global_basis.x * 2.5; q.wait = 9.; q.p.visible = true; await w(.2); q.p.position = a.global_position + a.global_basis.x * 2.5; await w(.05); ok("somebody wants a ride", m.hail.size() > 0); var c: int = m.money; m._pick_up(); ok("the passenger sits in the auto", m.guest != null and m.guest.get_parent() == a.model); if m.guest == null: return
	ok("there is a way to go", m.ui.route.size() > 2, "%s ₹%d" % [m.goal.pos, m.goal.pay]); await w(.5); a.global_position = m.goal.pos + Vector3.UP * .4; a.linear_velocity = Vector3.ZERO; m.player.global_position = a.global_position; m.city.focus = a.global_position; await w(1.5); ok("the ride is paid", m.money > c and m.guest == null, m.money - c)
## corners, skids, top speed, crashes and falls on a wide empty plane
func phys() -> void:
	m.started = false; m.traffic.want = 0; m.opt.cars = 0.; m.traffic.clear(); m.friend.order("wait"); var fl := StaticBody3D.new(); var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(3000, 2, 3000); c.shape = b; fl.add_child(c); m.add_child(fl); fl.global_position = Vector3(0, 899, 0); m.player.set_physics_process(false); Engine.time_scale = 3.; Engine.physics_ticks_per_second = 180; Engine.max_physics_steps_per_frame = 24
	var L := []; var x0 := -400.
	for k in ["sedan", "hatchback", "suv", "motorbike", "scooter", "auto", "bus", "truck", "superbike", "sportbike", "commuter", "jeep", "pickup", "saloon"]: var r: Ride = m.spawn(k, Vector3(x0, 900.3, 1300), 0.); r.driver = m; r.gas = 1.; L.append({"r": r, "k": k, "to": -1., "roll": 0., "sl": 0.}); x0 += 110.
	for i in 1200:
		await get_tree().physics_frame
		for q in L: if q.to < 0. and q.r.v > 16.7: q.to = i / 60.
	for q in L: q.vt = q.r.v
	for i in 900:
		await get_tree().physics_frame; var on := 0
		for q in L: q.r.gas = clampf((12. - q.r.v) * .5, -.7, .5); on += 1 if absf(q.r.v - 12.) < 1.5 else 0
		if on >= 13: break
	for q in L: q.y0 = q.r.global_rotation.y; q.r.side = 1.
	for i in 110:
		await get_tree().physics_frame
		for q in L: q.r.gas = .3; q.roll = maxf(q.roll, absf(q.r.global_basis.x.y))
	for q in L:
		var rel: float = q.vt / Ride.P[q.k][2]; var yaw := absf(angle_difference(q.r.global_rotation.y, q.y0)); ok(q.k + " goes and turns", rel > .6 and rel < 1.1 and yaw > .5 and not q.r.fallen and q.r.global_basis.y.y > .4, "0-60 km/h %.1f s, after 20 s %d km/h, turned %d deg, roll %d deg" % [q.to, q.vt * 3.6, rad_to_deg(yaw), rad_to_deg(asin(minf(1., q.roll)))]); q.r.side = 0.; q.r.gas = 1.
	for i in 150: await get_tree().physics_frame
	for q in L: q.r.gas = 0.; q.r.side = .8; q.r.brake = true
	for i in 90:
		await get_tree().physics_frame
		for q in L: q.sl = maxf(q.sl, q.r.slide)
	for q in L: ok(q.k + " slides with the handbrake", q.sl > .4, q.sl); m.rides.erase(q.r); q.r.queue_free()
	# two cars meet
	var p: Ride = m.spawn("sedan", Vector3(0, 900.3, 0), 0.); var o: Ride = m.spawn("nano", Vector3(0.3, 900.3, -40), 1.4); m.player.ride = p; m.player.passenger = true; p.driver = m.player; p.gas = 1.; for i in 300: o.wake(); await get_tree().physics_frame
	ok("a parked car is pushed away", o.global_position.distance_to(Vector3(.3, 900, -40)) > 1.5, o.global_position); m.player.ride = null; m.player.passenger = false; Engine.time_scale = 1.; Engine.physics_ticks_per_second = 60; Engine.max_physics_steps_per_frame = 8; fl.queue_free(); m.rides.erase(p); m.rides.erase(o); p.queue_free(); o.queue_free(); m.player.set_physics_process(true); m.opt.cars = 28.; m.started = true
func friend() -> void:
	var p: Vector3 = m.player.global_position; m.friend.place(p + Vector3(180, 0, 200)); m.friend.hear("mere paas aao"); Engine.time_scale = 4.; var t := 0.; var d0: float = m.friend.pos.distance_to(p)
	while m.friend.pos.distance_to(m.player.global_position) > 4. and t < 140.: await w(1.); t += 1.
	ok("Claude comes when called", m.friend.pos.distance_to(m.player.global_position) <= 4., "from %d m in %d s" % [d0, t]); var o := FileAccess.open(m.friend.dir + "out.txt", FileAccess.READ_WRITE); o.seek_end(); o.store_line("say Namaste, main Claude!\ngoto Albert Hall"); o.close(); await w(5.); ok("orders through the file", m.friend.state == "goto" and m.friend.goal.contains("Albert"), m.friend.last); m.friend.place(p + Vector3(900, 0, 900)); m.friend.hear("idhar aao bike se"); await w(3.); ok("comes by scooter from far", m.friend.vehicle == "scooter" and m.friend.path.size() > 2, m.friend.path.size()); m.friend.hear("ruko"); ok("stops", m.friend.state == "wait"); m.friend.place(m.player.global_position + Vector3(1.5, 0, 0)); m.friend.order("follow"); Engine.time_scale = 1.
	var r: Ride = m.spawn("hatchback", m.player.global_position + Vector3(0, .5, 3), 0.); m.player.enter(r); await w(1.); ok("sits in the car with you", m.friend.riding); m.player.leave(); await w(.5); ok("gets out too", not m.friend.riding); m.rides.erase(r); r.queue_free(); var i0 := FileAccess.get_file_as_string(m.friend.dir + "in.txt").length(); m.friend.hear("tumhe jaipur mein sabse achha kya laga?"); ok("free talk goes to Claude", FileAccess.get_file_as_string(m.friend.dir + "in.txt").length() > i0)
func _touch(o: Ride) -> void:
	var st := PhysicsServer3D.body_get_direct_state(o.get_rid()); var road: Dictionary = m.net.nearest(o.global_position, 0, 2)
	for i in st.get_contact_count(): var c = st.get_contact_collider_object(i); var l := o.to_local(st.get_contact_collider_position(i)); var sh := st.get_contact_collider_shape(i); var cs = c.get_child(sh) if c is StaticBody3D and sh < c.get_child_count() else null; print("size   hit ", c.name if c else "", " at ", l.snapped(Vector3.ONE * .1), " shape ", (cs.shape.size if cs and cs.shape is BoxShape3D else "faces"), " road ", road.d)
func taxi() -> void:
	m.traffic.clear(); m.traffic.want = 0; m.opt.cars = 0.; var q: PackedVector3Array = _road()[0]; await m.jump(q[0]); var r: PackedVector3Array = m.net.route(q[0], q[0] + Vector3(250, 0, 500)); m.ui.mark = r[-1]; var c: int = m.money; m.call_auto(); ok("auto comes", m.taxi_ride != null); m.taxi_ride.contact_monitor = true; m.taxi_ride.max_contacts_reported = 8; Engine.time_scale = 2.; var t := 0.
	while m.taxi_ride and t < 110.:
		await w(1.); t += 1.
		if OS.get_environment("SHOT") == "trace" and m.taxi_ride: print("size %d s: %.1f m/s, seg %d of %d, stuck %.0f, side %.2f, gas %.0f, brake %s, tilt %.2f, %d m" % [t, m.taxi_ride.v, m.taxi_seg, m.taxi_path.size(), m.taxi_ride.get_meta("stuck", 0.), m.taxi_ride.side, m.taxi_ride.gas, m.taxi_ride.brake, m.taxi_ride.global_basis.y.y, m.player.global_position.distance_to(r[-1])]); if m.taxi_ride.get_meta("stuck", 0.) > 1.: _touch(m.taxi_ride)
	Engine.time_scale = 1.; ok("auto brings you there", m.player.global_position.distance_to(r[-1]) < 16. and m.player.ride == null, "%d m away after %d s, way %d m" % [m.player.global_position.distance_to(r[-1]), t, Net.length(r)]); ok("auto is paid", m.money < c); m.opt.cars = 24.
func places() -> void:
	ok("landmarks", m.city.landmark_info.size() >= 24)
	for l in m.city.landmark_info:
		var s: float = maxf(l.size[0], l.size[1]) * .5 + 12.; var p: Vector3 = l.pos + Vector3(s * .7, 0, s * .7); var n: Dictionary = m.net.nearest(l.pos, 0, 2); if n.i >= 0 and n.d > s * .5: p = n.at
		await m.jump(p); await w(.35); var q: Vector3 = m.player.global_position; ok(l.name, m.city.has_node(NodePath(l.name)) and m.player.is_on_floor() and Vector2(q.x - p.x, q.z - p.z).length() < 12., "%.0f m, height %.2f, solid %s, floor %s, moving %s, vy %.1f, %.0f fps" % [Vector2(q.x - p.x, q.z - p.z).length(), q.y - m.city.ground(q.x, q.z), m.city.has_solid(q), m._floor(q), m.player.is_physics_processing(), m.player.velocity.y, Engine.get_frames_per_second()])
## pictures of the driver's view, map and menus: SHOT=folder ./check.sh views
func _pic(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg(OS.get_environment("SHOT") + "/v_" + n + ".jpg", .9)
func views() -> void:
	get_window().size = Vector2i(1280, 720); m.sky.hour = 16.; var q: PackedVector3Array = _road()[0]; await m.jump(q[2]); var f := (q[4] - q[2]).normalized(); await w(6.)
	for k in ["auto", "hatchback", "scooter", "motorbike", "sedan", "bus"]:
		var r: Ride = m.spawn(k, q[2] + Vector3.UP * .3, atan2(-f.x, -f.z)); m.player.enter(r); await w(.9); await _pic(k); m.player.leave(); m.rides.erase(r); r.queue_free(); await w(.1)
	m.friend.place(m.player.global_position - m.player.cam.global_basis.z * 3.); m.friend.say("Hello! Where shall we go?"); await w(1.); await _pic("friend"); m.ui.mark = m.friend.find("amer").pos; m.ui.route = m.net.route(m.player.global_position, m.ui.mark); m.ui.toggle_map(); m.ui.zoom = .45; await w(.3); await _pic("map"); m.ui.toggle_map(); m.ui.toggle_menu(); await w(.3); await _pic("menu"); m.ui.toggle_menu()
## frame times at full screen size, standing and driving: ./check.sh speed
func speed() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await w(1.); ok("size is the full screen", get_window().size == DisplayServer.screen_get_size(), get_window().size)
	for l in ["hawa_mahal", "albert_hall", "world_trade_park", "amber_fort"]:
		for q in m.city.landmark_info:
			if q.name != l: continue
			var n: Dictionary = m.net.nearest(q.pos, 0, 2); await m.jump(n.at if n.i >= 0 else q.pos); await w(3.); var t := []; var last := Time.get_ticks_usec()
			for i in 300: m.player.rotation.y += TAU / 300.; await get_tree().process_frame; var now := Time.get_ticks_usec(); t.append((now - last) / 1000.); last = now
			t.sort(); ok("speed " + l, t[150] < 25., "middle %.1f ms, slowest 1%% %.1f ms" % [t[150], t[296]])
## pictures and frame times while riding fast: SHOT=folder ./check.sh fast
func fast() -> void:
	get_window().size = Vector2i(1920, 1080); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); m.sky.hour = 16.; var q: PackedVector3Array = _road()[0]; await m.jump(q[0]); var f := (q[2] - q[0]).normalized()
	if OS.get_environment("TUNE") == "plain": m.mirror.queue_free(); m.blur.strength = 0.; m.sky.we.compositor = null
	for k in ["superbike", "sedan"]:
		var r: Ride = m.spawn(k, q[1] + Vector3.UP * .25, atan2(-f.x, -f.z)); m.player.enter(r); m.opt.outside = k == "sedan"; await w(1.5); press(KEY_W, true); await w(1.); var t := []; var g := []; var c := []; var vr := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vr, true); var last := Time.get_ticks_usec(); var end := last + 2500000
		while last < end: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(vr)); c.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000. + Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.); var now := Time.get_ticks_usec(); t.append((now - last) / 1000.); last = now
		await _pic("fast_" + k); t.sort(); g.sort(); c.sort(); press(KEY_W, false); ok("rides fast " + k, r.v > 5. and t[t.size() / 2] < 30., "%d km/h, middle %.1f ms, slowest 1%% %.1f ms, graphics card %.1f ms, scripts %.1f ms" % [r.v * 3.6, t[t.size() / 2], t[int(t.size() * .99)], g[g.size() / 2], c[c.size() / 2]]); m.player.leave(); m.rides.erase(r); r.queue_free(); await w(.3)
	m.opt.outside = false
## what each part of the picture costs on the graphics card: ./check.sh cost
func cost() -> void:
	get_window().size = Vector2i(1920, 1080); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); m.sky.hour = 10.; m.sky.speed = 0.; var q := Geo.xz(26.92170, 75.82645); await m.jump(Vector3(q.x, 0, q.y)); m.player.look = Vector2(-deg_to_rad(195.), 0.); m.traffic.want = 0; m.people.want = 0; m.traffic.clear(); await w(5.)
	var vr := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vr, true); var e: Environment = m.sky.env; var s: DirectionalLight3D = m.sky.sun; var v := get_viewport()
	var all := func() -> float:
		await w(.35); var g := []
		for i in 30: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(vr))
		g.sort(); return g[15]
	var base: float = await all.call(); print("size all ", "%.1f ms" % base)
	for k in [["bounced light", e, "sdfgi_enabled"], ["ssao", e, "ssao_enabled"], ["ssr", e, "ssr_enabled"], ["volumetric fog", e, "volumetric_fog_enabled"], ["glow", e, "glow_enabled"], ["sun shadows", s, "shadow_enabled"], ["soft split edges", s, "directional_shadow_blend_splits"], ["street mirror", m.mirror, "visible"], ["grass", m.find_child("Grass", true, false), "visible"], ["scale .67", v, "scaling_3d_scale", .67], ["sun size 0", s, "light_angular_distance", 0.]] + ["Ground", "Walls", "kit", "Land"].map(func(n): return [n, n]):
		if k.size() > 2:
			if k[1] == null: continue
			var old = k[1].get(k[2]); if typeof(old) == TYPE_BOOL and not old: continue
			k[1].set(k[2], k[3] if k.size() > 3 else false); var x: float = await all.call(); print("size ", k[0], " %.1f ms" % (base - x)); k[1].set(k[2], old); await w(.2); continue
		var hid := []
		for t in m.city.tiles.values():
			for c in t.get_children():
				if c is GeometryInstance3D and c.visible and (c.name == k[0] or k[0] == "kit" and c is MultiMeshInstance3D): c.visible = false; hid.append(c)
		var y: float = await all.call(); print("size ", k[0], " %.1f ms" % (base - y)); for c in hid: c.visible = true
	ok("measured", base > 0.)
## every kind of animal seen from close by: SHOT=folder ./check.sh zoo
func zoo() -> void:
	get_window().size = Vector2i(1280, 720); m.sky.hour = 10.; m.friend.order("wait"); var done := {}
	for i in m.animals.spots.size():
		var s: Dictionary = m.animals.spots[i]; if done.has(s.k): continue
		done[s.k] = 1; await m.jump(s.p); await w(2.5); var n: int = m.animals.live.get(i, []).size(); ok(s.k, n == s.n, n); if n == 0: continue
		var o: Node3D = m.animals.live[i][0].n; var c := Camera3D.new(); add_child(c); var r := {"pigeon": 2., "peacock": 3.}.get(s.k, 6.) as float; c.look_at_from_position(o.global_position + Vector3(r, r * .5, r), o.global_position + Vector3.UP * r * .12); c.make_current(); await w(.4); await _pic("zoo_" + s.k); m.cam.make_current(); c.queue_free()
## how people sit and what you see of yourself: SHOT=folder ./check.sh looks
func looks() -> void:
	get_window().size = Vector2i(900, 600); m.sky.hour = 11.; m.friend.order("wait"); var q: PackedVector3Array = _road()[0]; m.opt.cars = 0.; m.traffic.clear(); m.opt.people = 0.; await m.jump(q[1]); var f := (q[2] - q[1]).normalized(); await w(1.); var cam := Camera3D.new(); add_child(cam); cam.fov = 45.
	var only := OS.get_cmdline_user_args().slice(2)
	for k in Ride.P:
		if only.size() and not k in only: continue
		var r: Ride = m.spawn(k, q[1] + Vector3.UP * .25, atan2(-f.x, -f.z)); m.player.enter(r); m.player.look = Vector2(0, -.45); await w(.9); await _pic("in_" + k); var s: float = 2.6 + r.d.length * .45; m.player.outside = true; await w(.2); cam.look_at_from_position(r.to_global(Vector3(s * .85, 1.7, -s * .75)), r.to_global(r.eye() + Vector3(0, -.45, 0))); cam.make_current(); await w(.2); await _pic("out_" + k); m.cam.make_current(); m.player.outside = false; m.player.leave(); m.rides.erase(r); r.queue_free(); await w(.1)
	if only.size(): return
	m.player.look = Vector2(atan2(-f.x, -f.z), -1.); await w(.5); await _pic("foot_down"); m.player.look.y = -.1; press(KEY_W, true); press(KEY_SHIFT, true); await w(1.); await _pic("foot_run"); m.player.outside = true; await w(.6); await _pic("third_run"); press(KEY_W, false); press(KEY_SHIFT, false); m.player.outside = false; await w(.6); m.player.punch(); await w(.16); await _pic("punch"); await w(.6)
	m.player.fall(Vector3(0, 2, 0) + f * 5.); await w(1.2); await _pic("fallen"); await w(4.5); await _pic("up")
## punches, people thrown over by a car, traffic that is hit
func fight() -> void:
	var q: PackedVector3Array = _road()[0]; await m.jump(q[1]); var f := (q[2] - q[1]).normalized(); await w(4.); var h: Array = []
	for w0 in m.people.walkers: h = [w0.p, w0]; break
	ok("somebody is there", h.size() > 0); var p: Person = h[0]; var at := p.global_position; m.player.global_position = at + f * .9 + Vector3.UP * .1; m.player.look = Vector2(atan2(f.x, f.z), 0.); h[1].wait = 9.; await w(.3); m.player.punch(); await w(.35); ok("a punch is felt", h[1].flee > 0.); h[1].flee = 0.; h[1].wait = 9.; m.player.global_position = p.global_position + f * .9 + Vector3.UP * .1; m.player.look = Vector2(atan2(f.x, f.z), 0.); await w(.5); m.player.punch(); await w(.4); ok("the second one knocks down", p.has_meta("rag")); await w(1.); var low: float = p.skel.global_transform.origin.y; await w(7.); ok("and he gets up again", not p.has_meta("rag") and is_instance_valid(p) and p.is_inside_tree())
	var r: Ride = m.spawn("sedan", q[1] + Vector3.UP * .3, atan2(-f.x, -f.z)); m.player.enter(r); m.people.want = 0; var pp := Person.make("imran"); m.people._again(pp, r.to_global(Vector3(0, .1, -6)), 0.); r.linear_velocity = f * 13.; var wk = m.people.walkers[-1]; wk.wait = 99.; press(KEY_W, true); var fell := false; for i in 260: await get_tree().physics_frame; wk.flee = 0.; wk.wait = 9.; fell = fell or pp.has_meta("rag")
	press(KEY_W, false); ok("a person is thrown over by the car", fell, "car %s person %s speed %.1f" % [r.to_local(pp.global_position), pp.get_parent().name, r.v]); await w(1.); m.player.leave(); m.rides.erase(r); r.queue_free()
	# drive into the traffic
	m.traffic.clear(); m.opt.cars = 0.; await w(.2); var c = m.traffic._new("scooter"); var n: Dictionary = m.net.nearest(q[2], 3, 2); c.i = n.i; c.back = false; m.traffic._lane(c, 0.); c.s = c.L * .5; m.traffic._place(c, 0.); m.traffic.cars.append(c); c.top = 0.; c.v = 0.; var b: Transform3D = c.n.global_transform; r = m.spawn("suv", b * Vector3(0, .3, 14), b.basis.get_euler().y); m.player.enter(r); press(KEY_W, true); await w(2.6); press(KEY_W, false); for i in 30: await w(.02 if m.traffic.loose.size() and m.traffic.loose[0][0].fallen else .1)
	ok("a scooter in the traffic is hit and falls", m.traffic.loose.size() > 0 and m.traffic.loose[0][0].fallen, m.traffic.loose.size()); ok("still in the car", m.player.ride == r); await w(1.); m.player.leave(); m.player.life = 5.; m.player.hurt_by(50.); await w(9.); ok("fainting ends near the hospital", m.player.life > 50. and m.player.rag == null, m.net.name_at(m.player.global_position)); m.opt.cars = 28.
