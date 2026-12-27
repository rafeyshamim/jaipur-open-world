class_name Friend extends Node3D
## Claude's own body in the city. It walks, runs and rides by itself on the real roads; only free talk wakes Claude (talk/in.txt -> talk/out.txt).
const NAME := "Claude"
var net: Net; var city: City; var player: Player; var main: Node; var body: Person; var state := "roam"; var path := PackedVector3Array(); var seg := 0; var pos := Vector3.ZERO; var speed := 1.4; var vehicle := ""; var vm: Node3D; var goal := ""; var wait := 0.; var yaw := 0.; var then := ""; var tag := Label3D.new(); var out_at := 0; var chk := 0.; var spin := 0.; var riding := false; var last := ""; var dir := "user://"; var said := {}; var task := ""; var v := 0.; var pathwait := 0.
func _ready() -> void:
	dir = Disk.talk(); DirAccess.make_dir_recursive_absolute(dir); if not FileAccess.file_exists(dir + ".gdignore"): FileAccess.open(dir + ".gdignore", FileAccess.WRITE)
	FileAccess.open(dir + "out.txt", FileAccess.WRITE); body = Person.make("arjun"); add_child(body)
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count(): var m := mi.mesh.surface_get_material(i); if m and m.resource_name.begins_with("Cloth1"): m = m.duplicate(); m.albedo_color = Color(.85, .42, .25); mi.set_surface_override_material(i, m)
	tag.text = NAME; tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED; tag.pixel_size = .0016; tag.font_size = 90; tag.outline_size = 24; tag.modulate = Color(1, .82, .7); tag.position.y = 2.02; tag.visibility_range_end = 45.; add_child(tag)
func place(p: Vector3) -> void: pos = p; pos.y = city.ground(p.x, p.z); global_position = pos; path = PackedVector3Array()
func _hint(p: Vector3) -> String:
	var n := net.name_at(p); return n if n != "" else "a small lane"
# ---- orders: from the player's words, or from Claude through the file
func hear(t: String) -> void:
	var w := " " + t.to_lower().strip_edges().replace("?", " ").replace("!", " ").replace(".", " ").replace(",", " ") + " "; var has := func(l: Array) -> bool: return l.any(func(x): return w.contains(x))
	var pl := find(w)
	if has.call([" wait", " stop", " stay", " hold on", " ruk", " ruko"]) and w.length() < 40: order("wait"); say("All right, I will wait here."); return
	if has.call([" come here", " come to me", " come over", " come back", " come ", " over here", " mere paas", " idhar aa", " aa jao", " aao", " aaja"]) and not has.call([" with me", " along"]) and pl.is_empty() and w.length() < 60: order("come", "", has.call([" car", " bike", " scooter", " ride", " gaadi"])); return
	if has.call([" follow", " with me", " come along", " let's go", " lets go", " peeche", " saath"]) and pl.is_empty() and w.length() < 60: order("follow"); say("Sure, I am with you."); return
	if has.call([" roam", " walk around", " look around", " explore", " free time", " ghoom"]) and w.length() < 60: order("roam"); say("Nice, I will look around the city. Call me and I will come."); return
	if has.call([" where are you", " where r u", " kahan ho", " kidhar ho"]) and w.length() < 50: say("I am at %s, %s from you." % [_hint(pos), _far(pos.distance_to(player.global_position))]); return
	if not pl.is_empty() and w.length() < 70 and has.call([" go ", " go to", " walk to", " drive to", " ride to", " run to", " meet", " head to", " jao", " chalo"]): order("goto", pl.name); return
	if w.length() < 45 and has.call([" what is this", " what's this", " what place", " tell me about", " yeh kya hai", " ye kya hai"]): var l: Dictionary = main.nearest_landmark(player.global_position, 400.); if not l.is_empty(): say(l.info[randi() % l.info.size()]); return
	var f := FileAccess.open(dir + "in.txt", FileAccess.READ_WRITE if FileAccess.file_exists(dir + "in.txt") else FileAccess.WRITE); f.seek_end(); f.store_line("%s | you:%s@%s | player@%s%s | %s | %02d:%02d" % [t.replace("\n", " "), state, _hint(pos), _hint(player.global_position), " drives:" + player.ride.kind if player.ride else "", _far(pos.distance_to(player.global_position)), int(main.sky.hour), int(fmod(main.sky.hour, 1.) * 60)]); f.close(); wait_reply()
func wait_reply() -> void:
	var n := out_at; await get_tree().create_timer(9.).timeout
	if n == out_at and not FileAccess.file_exists(dir + "awake"): say("I understand simple things here: come here, wait, follow me, go to Hawa Mahal, walk around, where are you, what is this.")
func _far(d: float) -> String: return "%d m" % int(d) if d < 1000 else "%.1f km" % (d / 1000.)
func find(w: String) -> Dictionary:
	for l in city.landmark_info: for n in [l.title.to_lower(), l.name.replace("_", " ")]: if w.contains(n): return {"name": l.title, "pos": l.pos}
	for s in [["amer", "amber_fort"], ["amber", "amber_fort"], ["jantar", "jantar_mantar"], ["albert", "albert_hall"], ["nahargarh", "nahargarh"], ["jaigarh", "jaigarh"], ["birla", "birla_mandir"], ["govind", "govind_dev_ji"], ["patrika", "patrika_gate"], ["wtp", "world_trade_park"], ["hawa", "hawa_mahal"], ["city palace", "city_palace"]]:
		if w.contains(s[0]): for l in city.landmark_info: if l.name == s[1]: return {"name": l.title, "pos": l.pos}
	return net.find_place(w.strip_edges())
func say(t: String) -> void: last = t; main.ui.chat(NAME, t); tag.text = NAME + "\n" + t.left(60) if t.length() < 90 else NAME; get_tree().create_timer(6.).timeout.connect(func(): tag.text = NAME)
func order(what: String, arg := "", ride_ := false) -> void:
	then = ""; wait = 0.
	if riding and what != "follow": hop_off()
	match what:
		"wait": state = "wait"; path = PackedVector3Array(); _veh("")
		"follow": state = "follow"; path = PackedVector3Array()
		"roam": state = "roam"; path = PackedVector3Array()
		"come":
			state = "come"; var d := pos.distance_to(player.global_position); path = PackedVector3Array(); _veh("scooter" if d > 260. or ride_ else ""); say("Coming! I am %s away, %s." % [_far(d), "taking a scooter" if vehicle != "" else "running to you"])
		"goto", "drive":
			var q := find(arg.to_lower()); if q.is_empty(): say("I can't find that place on the map: " + arg); return
			state = "goto"; goal = q.name; path = _way(q.pos); _veh("scooter" if what == "drive" or Net.length(path) > 400. else ""); say("OK, going to %s (%s)." % [q.name, _far(Net.length(path))])
func _way(to: Vector3) -> PackedVector3Array:
	seg = 0; var r := net.route(pos, to, vehicle == "")
	if r.is_empty(): r = net.route(pos, to, true)
	return r
func _veh(k: String) -> void:
	if k == vehicle: return
	vehicle = k; if vm: vm.queue_free(); vm = null
	if k != "": vm = Ride.body(k, Color(.75, .3, .15)); add_child(vm); var e: Array = Ride.specs()[k].driver_eye; Pose.sit(body, vm, k, Vector3(e[0], e[1], e[2]))
	else: body.position = Vector3.ZERO
func hop_on() -> void: riding = true; _veh(""); path = PackedVector3Array(); body.play("Sitting_Idle")
func hop_off() -> void: riding = false; body.position = Vector3.ZERO; body.rotation = Vector3.ZERO; global_rotation = Vector3.ZERO; pos = player.global_position + player.cam.global_basis.x * 1.2 if player.ride == null else player.ride.global_position + player.ride.global_basis.x * -1.6; pos.y = _floor(pos)
func _floor(p: Vector3) -> float:
	if city.has_solid(p): var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.4, p + Vector3.DOWN * 6., 1)); if h: return h.position.y
	return city.ground(p.x, p.z)
func _process(d: float) -> void:
	chk -= d
	if chk < 0.: chk = .5; _read()
	if not net.ready(): return
	var pp := player.global_position; var dist := pos.distance_to(pp)
	if riding:
		if player.ride == null: hop_off()
		else: var g := player.ride.get_global_transform_interpolated(); global_transform = g; body.position = player.ride.seat(1) + Vector3(0, -1.2, .1); body.rotation = Vector3.ZERO; pos = g.origin; body.play("Sitting_Idle"); body.tick(d, 0.); return
	if state == "follow" and player.ride and not player.passenger and dist < 9. and player.ride.d.seats > 1 and absf(player.ride.v) < 2.: hop_on(); say(["Let's go!", "I am in. Drive on.", "Ready when you are."][randi() % 3]); return
	if wait > 0.: wait -= d
	pathwait -= d
	if state in ["come", "follow"]:
		if dist < 3.2:
			path = PackedVector3Array(); _veh("")
			if state == "come": state = "follow"; say(["Here I am! Where are we going?", "You called? I am here."][randi() % 2])
		elif path.is_empty() and pathwait < 0. or (path.size() and path[-1].distance_to(pp) > maxf(12., dist * .25) and pathwait < 0.):
			pathwait = 1.5; if dist > 260. and vehicle == "": _veh("scooter")
			path = PackedVector3Array([pos, pp]) if dist < 28. else _way(pp); if dist >= 28. and path.size(): path.append(pp)
	elif state == "roam" and path.is_empty() and wait <= 0.:
		var l: Array = city.landmark_info; var to: Vector3 = pos + Vector3(randf_range(-500, 500), 0, randf_range(-500, 500)); if randf() < .3 and l.size(): var q: Dictionary = l[randi() % l.size()]; if q.pos.distance_to(pos) < 4000.: to = q.pos; goal = q.title
		path = _way(to); _veh("scooter" if Net.length(path) > 900. else ""); wait = randf_range(8, 30); if path.is_empty(): place(net.nearest(pos, 1, 6).get("at", pos))
	var run := vehicle == "" and (state == "come" and dist > 6. or state == "follow" and dist > 7. or state == "goto" and Net.length(path) > 60.); var top := 11.5 if vehicle != "" else 5.6 if run else 1.5 if state == "roam" else 2.4
	if seg < path.size() - 1 and not (state == "roam" and tag.text != NAME and dist < 8.):        # stands still and looks at you while talking
		var to := path[seg + 1]; if vehicle != "" or state == "roam": var a := path[seg]; var f := (to - a); f.y = 0; f = f.normalized(); to += Vector3(f.z, 0, -f.x) * (1.7 if vehicle != "" else 2.3)
		var m := to - pos; m.y = 0.; var l := m.length(); var turnk := clampf(1. - absf(angle_difference(yaw, atan2(-m.x, -m.z))) / 1.8, .25, 1.) if vehicle != "" else 1.; v = move_toward(v, top * turnk, (5. if vehicle != "" else 14.) * d); var st := minf(l, v * d); pos += m.normalized() * st; yaw = lerp_angle(yaw, atan2(-m.x, -m.z), minf(1., (4. if vehicle != "" else 8.) * d))
		if l < (2.2 if vehicle != "" else .5): seg += 1
		var gy := _floor(Vector3(pos.x, maxf(path[mini(seg, path.size() - 1)].y, city.ground(pos.x, pos.z)), pos.z)); pos.y = lerpf(pos.y, gy, minf(1., 12. * d))
	else:
		v = 0.
		if path.size() and seg >= path.size() - 1: path = PackedVector3Array(); _arrived()
		if dist < 6.: var m := pp - pos; yaw = lerp_angle(yaw, atan2(-m.x, -m.z), minf(1., 4. * d))
	global_position = pos; rotation = Vector3(0, yaw, 0); body.visible = dist < 170.
	if dist < 170.:
		if vehicle == "": body.play("Jog" if v > 3.4 else "Walk" if v > .2 else ("Idle_Talking" if tag.text != NAME else "Idle"), clampf(v / (4.6 if v > 3.4 else 1.4), .7, 1.6) if v > .2 else 1.)
		else:
			spin += v * d
			for w in vm.find_children("Wheel*", "", true, false): w.rotation.x = -spin / .22
		body.tick(d, dist)
	if state == "follow" and wait <= 0. and dist < 12.: var q: Dictionary = main.nearest_landmark(pp, 90.); if not q.is_empty() and not said.has(q.name): said[q.name] = 1; wait = 20.; say(q.info[0])
func _arrived() -> void:
	if state == "goto":
		state = "wait"; _veh(""); say("I have reached %s." % goal)
		if then != "": var t := then; then = ""; order(t)
	elif state == "roam": _veh(""); wait = randf_range(10, 40)
## orders written by Claude, one per line: say <text> | goto <place> | drive <place> | come | follow | wait | roam | time <hour> | honk
func _read() -> void:
	var f := FileAccess.open(dir + "out.txt", FileAccess.READ); if f == null or f.get_length() <= out_at: return
	f.seek(out_at); var t := f.get_buffer(f.get_length() - out_at).get_string_from_utf8(); out_at = f.get_length()
	for l in t.split("\n", false):
		var c := l.get_slice(" ", 0); var a := l.substr(c.length()).strip_edges()
		match c:
			"say": say(a.left(400))
			"goto", "drive", "come", "follow", "wait", "roam": order(c, a)
			"time": if a.is_valid_float(): main.sky.hour = clampf(float(a), 0., 23.99)
