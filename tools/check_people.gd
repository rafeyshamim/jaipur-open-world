extends SceneTree
## Contact-sheet helper: skins each person in a pose and dumps rest/posed vertex pairs for render_check.py.
## Run: godot --headless --path . -s tools/check_people.gd -- <out_dir>
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var people: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/people.json"))
	var shots := []
	for p in people: shots.append([p.name, "Idle", 0.3])
	for w in ["suresh", "sunita", "pooja"]:
		shots.append([w, "Walk", 0.2]); shots.append([w, "Sitting_Idle", 0.3])
	shots.append(["imran", "Driving", 0.3]); shots.append(["ramesh", "Interact", 0.5])
	var index := []
	for i in shots.size():
		var who: String = shots[i][0]
		var ch: Node = load("res://assets/people/%s.glb" % who).instantiate()
		root.add_child(ch)
		var ts: Skeleton3D = ch.find_children("*", "Skeleton3D", true, false)[0]
		var lib: AnimationLibrary = load("res://assets/people/%s_anims.res" % who)
		var a := lib.get_animation(shots[i][1])
		for tr in a.get_track_count():
			var b := ts.find_bone(a.track_get_path(tr).get_concatenated_subnames())
			var t: float = a.length * shots[i][2]
			if a.track_get_type(tr) == Animation.TYPE_ROTATION_3D: ts.set_bone_pose_rotation(b, a.rotation_track_interpolate(tr, t))
			else: ts.set_bone_pose_position(b, a.position_track_interpolate(tr, t))
		var f := FileAccess.open("%s/shot%02d.bin" % [out, i], FileAccess.WRITE)
		for mi: MeshInstance3D in ch.find_children("*", "MeshInstance3D", true, false):
			var skin := mi.skin
			var xf := []
			for k in skin.get_bind_count():
				var bone := skin.get_bind_bone(k)
				if bone < 0: bone = ts.find_bone(skin.get_bind_name(k))
				xf.append(ts.get_bone_global_pose(bone) * skin.get_bind_pose(k))
			for s in mi.mesh.get_surface_count():
				var arr := mi.mesh.surface_get_arrays(s)
				var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				var bones: PackedInt32Array = arr[Mesh.ARRAY_BONES]
				var wts: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
				var n := bones.size() / v.size()
				for j in v.size():
					var q := Vector3.ZERO
					for k in n: q += (xf[bones[j * n + k]] * v[j]) * wts[j * n + k]
					for c in [v[j], q]: for x in [c.x, c.y, c.z]: f.store_float(x)
		index.append(shots[i])
		ch.free()
	FileAccess.open(out + "/shots.json", FileAccess.WRITE).store_string(JSON.stringify(index))
	quit()
