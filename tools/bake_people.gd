extends SceneTree
## Copies the CC0 Quaternius (UAL) movements onto every person's game_engine skeleton.
## Run: godot --headless --path . --import  then  godot --headless --path . -s tools/bake_people.gd [-- name ...]
## Writes assets/people/<name>_anims.res (one per person: hip height differs, see the printed check).
## Track paths are relative to the root of the instantiated <name>.glb.
const CLIPS := {"Idle_Loop": "Idle", "Walk_Loop": "Walk", "Jog_Fwd_Loop": "Jog", "Idle_Talking_Loop": "Idle_Talking",
	"Sitting_Idle_Loop": "Sitting_Idle", "Sitting_Talking_Loop": "Sitting_Talking", "Driving_Loop": "Driving", "Interact": "Interact",
	"Sprint_Loop": "Sprint", "Jump_Start": "Jump_Start", "Jump_Loop": "Jump_Loop", "Jump_Land": "Jump_Land", "Punch_Jab": "Punch_Jab", "Punch_Cross": "Punch_Cross", "Hit_Chest": "Hit_Chest", "Hit_Head": "Hit_Head",
	"Crouch_Idle_Loop": "Crouch_Idle", "Crouch_Fwd_Loop": "Crouch_Walk", "Dance_Loop": "Dance", "PickUp_Table": "Pick_Up"}
const FPS := 30.0
# the library's standing clips are a fighter's crouch: pull legs and hips towards an upright stance
const CALM := {"Idle_Loop": 0.8, "Idle_Talking_Loop": 0.8, "Interact": 0.8}
# limbs whose rest direction differs between the A-pose people and the T-pose source
const AIM := {"upperarm": "lowerarm", "lowerarm": "hand", "hand": "middle_01", "thigh": "calf", "calf": "foot"}

func bone_map() -> Dictionary:
	var m := {"DEF-hips": "pelvis", "DEF-spine001": "spine_01", "DEF-spine002": "spine_02", "DEF-spine003": "spine_03",
		"DEF-neck": "neck_01", "DEF-head": "head"}
	for s in [["L", "l"], ["R", "r"]]:
		for p in [["shoulder", "clavicle"], ["upper_arm", "upperarm"], ["forearm", "lowerarm"], ["hand", "hand"], ["thigh", "thigh"], ["shin", "calf"], ["foot", "foot"], ["toe", "ball"]]:
			m["DEF-%s%s" % [p[0], s[0]]] = "%s_%s" % [p[1], s[1]]
		for p in [["thumb", "thumb"], ["f_index", "index"], ["f_middle", "middle"], ["f_ring", "ring"], ["f_pinky", "pinky"]]:
			for i in [1, 2, 3]: m["DEF-%s0%d%s" % [p[0], i, s[0]]] = "%s_0%d_%s" % [p[1], i, s[1]]
	return m

func _initialize() -> void:
	var src: Node = load("res://assets/anim/ual1.glb").instantiate()
	root.add_child(src)
	var ss: Skeleton3D = src.find_children("*", "Skeleton3D", true, false)[0]
	var ap: AnimationPlayer = src.find_children("*", "AnimationPlayer", true, false)[0]
	var by_clean := {}
	for b in ss.get_bone_count(): by_clean[ss.get_bone_name(b).replace(".", "").replace("_0", "0").replace("_L", "L").replace("_R", "R")] = b
	var pairs := {}
	var m := bone_map()
	for k in m:
		if by_clean.has(k): pairs[m[k]] = by_clean[k]
		else:
			printerr("missing source bone ", k, " have ", by_clean.keys()); quit(1); return
	var clip := func(n: String) -> Animation:
		for a in ap.get_animation_list():
			if a == n or a.get_file() == n or a == n.replace("_Loop", ""): return ap.get_animation(a)
		printerr("missing clip ", n, " in ", ap.get_animation_list()); return null
	var order := []
	for b in ss.get_bone_count():
		var chain := []
		var q := b
		while q >= 0 and not order.has(q):
			chain.push_front(q)
			q = ss.get_bone_parent(q)
		order.append_array(chain)
	var sample := func(a: Animation, t: float) -> Array:
		var pose := []
		for b in ss.get_bone_count(): pose.append(ss.get_bone_rest(b))
		for tr in a.get_track_count():
			var b := ss.find_bone(String(a.track_get_path(tr).get_concatenated_subnames()))
			if b < 0: continue
			if a.track_get_type(tr) == Animation.TYPE_ROTATION_3D: pose[b].basis = Basis(a.rotation_track_interpolate(tr, t))
			elif a.track_get_type(tr) == Animation.TYPE_POSITION_3D: pose[b].origin = a.position_track_interpolate(tr, t)
		var g := []
		g.resize(pose.size())
		for b in order: g[b] = pose[b] if ss.get_bone_parent(b) < 0 else g[ss.get_bone_parent(b)] * pose[b]
		return g
	var tpose: Array = sample.call(clip.call("A_TPose"), 0.0)
	var sh: int = pairs["pelvis"]
	var src_fwd: Vector3 = tpose[pairs["ball_l"]].origin - tpose[pairs["foot_l"]].origin
	var chosen := OS.get_cmdline_user_args()
	var people: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/people.json"))
	var libs := {}
	for person in people:
		var who: String = person.name
		if chosen.size() and not chosen.has(who): continue
		var ch: Node = load("res://assets/people/%s.glb" % who).instantiate()
		root.add_child(ch)
		var ts: Skeleton3D = ch.find_children("*", "Skeleton3D", true, false)[0]
		var path := String(ch.get_path_to(ts))
		var hips := ts.find_bone("pelvis")
		var rest := func(n: String) -> Vector3: return ts.get_bone_global_rest(ts.find_bone(n)).origin
		var tgt_fwd: Vector3 = rest.call("ball_l") - rest.call("foot_l")
		var turn := Quaternion.IDENTITY if Vector2(src_fwd.x, src_fwd.z).dot(Vector2(tgt_fwd.x, tgt_fwd.z)) > 0 else Quaternion(0, 1, 0, 0)
		var fix := {}
		for b in ts.get_bone_count():     # parents come first
			var n := ts.get_bone_name(b)
			var stem := n.trim_suffix("_l").trim_suffix("_r")
			var side := n.right(2)
			if AIM.has(stem):
				var child: String = AIM[stem] + side
				var want: Vector3 = turn * (tpose[pairs[child]].origin - tpose[pairs[n]].origin).normalized()
				var have: Vector3 = (rest.call(child) - rest.call(n)).normalized()
				fix[b] = Quaternion(have, want)
			elif stem.begins_with("thumb") or stem.begins_with("index") or stem.begins_with("middle") or stem.begins_with("ring") or stem.begins_with("pinky"):
				fix[b] = fix.get(ts.get_bone_parent(b), Quaternion.IDENTITY)
		var ratio: float = ts.get_bone_global_rest(hips).origin.y / tpose[sh].origin.y
		var lib := AnimationLibrary.new()
		for n in CLIPS:
			var a: Animation = clip.call(n)
			if a == null:
				quit(1); return
			var o := Animation.new()
			o.length = a.length
			o.loop_mode = Animation.LOOP_LINEAR if n.ends_with("_Loop") else Animation.LOOP_NONE
			var tracks := {}
			for b in ts.get_bone_count():
				if pairs.has(ts.get_bone_name(b)):
					tracks[b] = o.add_track(Animation.TYPE_ROTATION_3D)
					o.track_set_path(tracks[b], "%s:%s" % [path, ts.get_bone_name(b)])
			var pt := o.add_track(Animation.TYPE_POSITION_3D)
			o.track_set_path(pt, "%s:pelvis" % path)
			var frames := int(ceil(a.length * FPS))
			for f in frames + 1:
				var t := minf(f / FPS, a.length)
				var g: Array = sample.call(a, t)
				var world := {}
				for b in ts.get_bone_count():
					var p := ts.get_bone_parent(b)
					var pq: Quaternion = world[p] if p >= 0 else Quaternion.IDENTITY
					if tracks.has(b):
						var s: int = pairs[ts.get_bone_name(b)]
						var delta: Quaternion = g[s].basis.get_rotation_quaternion() * tpose[s].basis.get_rotation_quaternion().inverse()
						world[b] = (turn * delta * turn.inverse() * fix.get(b, Quaternion.IDENTITY) * ts.get_bone_global_rest(b).basis.get_rotation_quaternion()).normalized()
						var name := ts.get_bone_name(b)
						var stem := name.trim_suffix("_l").trim_suffix("_r")
						if stem in ["pelvis", "thigh", "calf", "foot", "ball"]:
							var stand: Quaternion = ts.get_bone_global_rest(b).basis.get_rotation_quaternion()
							if stem in ["thigh", "calf"]:     # legs nearly straight down, not spread like the A-pose
								var side := name.right(2)
								var leg: Vector3 = (rest.call("foot" + side) - rest.call("thigh" + side)).normalized()
								stand = Quaternion(leg, Vector3(signf(leg.x) * 0.03, -1, leg.z).normalized()) * stand
							world[b] = world[b].slerp(stand, CALM.get(n, 0.0))
						elif name.count("_0") and n != "Driving_Loop":     # fingers: half open
							world[b] = world[b].slerp(pq * ts.get_bone_rest(b).basis.get_rotation_quaternion(), 0.6)
						o.rotation_track_insert_key(tracks[b], t, (pq.inverse() * world[b]).normalized())
					else: world[b] = pq * ts.get_bone_rest(b).basis.get_rotation_quaternion()
				var move: Vector3 = turn * ((g[sh].origin - tpose[sh].origin) * ratio) * (1.0 - CALM.get(n, 0.0))
				var parent := ts.get_bone_parent(hips)
				var base: Transform3D = ts.get_bone_global_rest(parent) if parent >= 0 else Transform3D.IDENTITY
				o.position_track_insert_key(pt, t, base.affine_inverse() * (ts.get_bone_global_rest(hips).origin + move))
			lib.add_animation(CLIPS[n], o)
		var err := ResourceSaver.save(lib, "res://assets/people/%s_anims.res" % who, ResourceSaver.FLAG_COMPRESS)
		libs[who] = [lib, ts, ts.get_bone_global_rest(hips).origin.y]
		print(who, " saved ", err, " hip ", snappedf(libs[who][2], 0.001))
	# would one shared library do? apply the first person's tracks to the others and compare bone directions
	var first: String = libs.keys()[0]
	var worst := 0.0
	var hip_err := 0.0
	for who in libs:
		hip_err = maxf(hip_err, absf(libs[who][2] - libs[first][2]))
		var ts: Skeleton3D = libs[who][1]
		for n in libs[who][0].get_animation_list():
			var dirs := []
			for lib in [libs[who][0], libs[first][0]]:
				var a: Animation = lib.get_animation(n)
				ts.reset_bone_poses()
				for tr in a.get_track_count():
					if a.track_get_type(tr) == Animation.TYPE_ROTATION_3D:
						ts.set_bone_pose_rotation(ts.find_bone(a.track_get_path(tr).get_concatenated_subnames()), a.rotation_track_interpolate(tr, a.length * 0.3))
				var d := {}
				for pair in [["upperarm", "lowerarm"], ["lowerarm", "hand"], ["thigh", "calf"], ["calf", "foot"]]:
					for s in ["_l", "_r"]:
						d[pair[0] + s] = (ts.get_bone_global_pose(ts.find_bone(pair[1] + s)).origin - ts.get_bone_global_pose(ts.find_bone(pair[0] + s)).origin).normalized()
				dirs.append(d)
			for k in dirs[0]: worst = maxf(worst, rad_to_deg(dirs[0][k].angle_to(dirs[1][k])))
	print("SHARED check: worst limb error ", snappedf(worst, 0.1), " deg, hip height spread ", snappedf(hip_err, 0.001), " m")
	quit()
