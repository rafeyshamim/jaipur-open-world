class_name City extends Node3D
## Puts the real map on screen piece by piece around the player. Tiles are 256 m, made by tools/bake.py.
const T := 256.0
const KINDS := ["win","winhood","jharokha","balcony","shopfront","bazshop","ac","tank","dish","chhatri","pole","lamp","tree1","tree2","tree3","palm","shrub","thela","pbike","pscooter","pcar","pauto","cow","bench","bin","transformer","chai","signal","busstop","cycle","pcar2","dog","goat","pvan","door","tuft"]
const FINE := 6            # kinds below this are parts of house walls
const TREES := [12, 13, 14, 15, 16]
const SMALL := [0, 1, 3, 6, 8, 16, 23, 24, 26, 29, 31, 34, 35]
var near := 2              # full detail tiles around the player
var solid := 1             # tiles with collision
var focus := Vector3.ZERO  # where the player is
var tiles := {}            # Vector2i -> Node3D
var busy := {}
var blocks := {}
var heights: PackedFloat32Array
var gw := 3713; var gh := 4129
var ix0 := -68; var ix1 := 47; var iz0 := -54; var iz1 := 74
var mesh := {}
var mats := {}
var noise_tex: ImageTexture
var mask_img: Image; var mask_tex: ImageTexture
var landmark_info := []
var ready_first := false
var _jobs := {}
signal tile_ready(k: Vector2i)

func _ready() -> void:
	RenderingServer.global_shader_parameter_set("night", 0.0)
	heights = FileAccess.get_file_as_bytes(Disk.at("res://city/height.f32")).to_float32_array()
	var ns := FastNoiseLite.new(); ns.frequency = .012; ns.fractal_octaves = 5
	var im := ns.get_seamless_image(512, 512); im.convert(Image.FORMAT_L8); im.generate_mipmaps(); noise_tex = ImageTexture.create_from_image(im)
	mask_img = Image.create_empty(ix1 - ix0 + 1, iz1 - iz0 + 1, false, Image.FORMAT_R8); mask_tex = ImageTexture.create_from_image(mask_img)
	for n in ["ground", "wall"]:
		var m := _mat(n)
		for s in [["col", "color"], ["nrm", "normal"]]:
			var l: Array[Image] = []
			for i in 16: l.append(load("res://assets/tex_arrays/%s_%s_%d.res" % [n, s[1], i] if ResourceLoader.exists("res://assets/tex_arrays/%s_%s_%d.res" % [n, s[1], i]) else "res://assets/tex_arrays/%s_%s_1.res" % [n, s[1]]))
			var a := Texture2DArray.new(); a.create_from_images(l); m.set_shader_parameter(s[0], a)
	var signs := _png("res://assets/kit/signs.png"); _mat("wall").set_shader_parameter("signs", signs); _mat("sign").set_shader_parameter("signs", signs)
	for n in ["kit", "water", "land", "box", "paint"]: _mat(n)
	for n in KINDS: _kit(n)
	_land(); _landmarks()
func _png(p: String) -> ImageTexture: var i := Disk.image(p); i.generate_mipmaps(); return ImageTexture.create_from_image(i)
func _mat(n: String) -> ShaderMaterial:
	if not mats.has(n):
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n); m.set_shader_parameter("noise", noise_tex); m.set_shader_parameter("mask", mask_tex); m.set_shader_parameter("area", Vector4(ix0 * T, iz0 * T, (ix1 - ix0 + 1) * T, (iz1 - iz0 + 1) * T)); mats[n] = m
	return mats[n]
func _kit(n: String) -> void:
	var s: PackedScene = load("res://assets/kit/%s.glb" % n)
	if s == null: push_warning("no part " + n); return
	var i := s.instantiate(); var mi: MeshInstance3D = i if i is MeshInstance3D else _first(i); if mi == null: return
	var me: ArrayMesh = mi.mesh.duplicate()
	for k in me.get_surface_count():
		var nm: String = me.surface_get_material(k).resource_name if me.surface_get_material(k) else "Kit"
		if nm.begins_with("Leaf_"):
			if not mats.has(nm): var m := ShaderMaterial.new(); m.shader = load("res://shaders/leaf.gdshader"); m.set_shader_parameter("tex", _png("res://assets/kit/leaf_%s.png" % nm.substr(5))); mats[nm] = m
			me.surface_set_material(k, mats[nm])
		elif nm.begins_with("Paint") and (n.begins_with("p") or n == "cycle"): me.surface_set_material(k, _mat("paint"))
		elif nm.begins_with("Atlas") and n == "pbike": var m := ShaderMaterial.new(); m.shader = load("res://shaders/atlas.gdshader"); m.set_shader_parameter("tex", (me.surface_get_material(k) as BaseMaterial3D).albedo_texture); me.surface_set_material(k, m)
		elif nm == "Sign": me.surface_set_material(k, _mat("sign"))
		elif nm == "Kit" or nm == "Bark": me.surface_set_material(k, _mat("kit"))
	mesh[n] = me; i.free()

## height of the bare ground, the same triangles as drawn
func ground(x: float, z: float) -> float:
	var fx := clampf((x - ix0 * T) / 8.0, 0, gw - 1.001); var fz := clampf((z - iz0 * T) / 8.0, 0, gh - 1.001); var i := int(fx); var j := int(fz); var u := fx - i; var v := fz - j
	var a := heights[j * gw + i]; var d := heights[(j + 1) * gw + i + 1]
	if u >= v: var b := heights[j * gw + i + 1]; return a + (b - a) * u + (d - b) * v
	var c := heights[(j + 1) * gw + i]; return a + (d - c) * u + (c - a) * v
static func key(p: Vector3) -> Vector2i: return Vector2i(floori(p.x / T), floori(p.z / T))
func loaded(p: Vector3) -> bool: return tiles.has(key(p))
func has_solid(p: Vector3) -> bool: var t: Node3D = tiles.get(key(p)); return t != null and t.has_node("Body")

func _process(_d: float) -> void:
	var c := key(focus); var want := []
	for r in range(0, near + 1):
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				if maxi(absi(dx), absi(dz)) == r: want.append(c + Vector2i(dx, dz))
	for k: Vector2i in want:
		if _jobs.size() >= 3: break
		if not tiles.has(k) and not busy.has(k) and FileAccess.file_exists(Disk.at("res://city/t/%d_%d.bin" % [k.x, k.y])):
			busy[k] = true; _jobs[k] = WorkerThreadPool.add_task(_build.bind(k), k == c)
	for k: Vector2i in tiles.keys():
		var o := maxi(absi(k.x - c.x), absi(k.y - c.y))
		if o > near + 1: tiles[k].queue_free(); tiles.erase(k); _mask(k, 0); break
		var t: Node3D = tiles[k]
		if o <= solid and not t.has_node("Body") and not t.has_meta("job"): t.set_meta("job", 1); _jobs[[k]] = WorkerThreadPool.add_task(_solidify.bind(k, t.get_meta("faces"), t.get_meta("trees")))
		elif o > solid + 1 and t.has_node("Body"): t.get_node("Body").free(); t.remove_meta("job")
		var fine := Vector2(focus.x - (k.x + .5) * T, focus.z - (k.y + .5) * T).length() < 400.
		if t.get_meta("fine") != fine:
			t.set_meta("fine", fine); (t.get_node("Walls") as MeshInstance3D).set_instance_shader_parameter("detail", 1. if fine else 0.)
			for q in t.get_children():
				if q.has_meta("small"): q.visible = fine
	for k in _jobs.keys():
		if WorkerThreadPool.is_task_completed(_jobs[k]): WorkerThreadPool.wait_for_task_completion(_jobs[k]); _jobs.erase(k)
	_far_blocks()
func _mask(k: Vector2i, v: int) -> void:
	if k.x >= ix0 and k.x <= ix1 and k.y >= iz0 and k.y <= iz1: mask_img.set_pixel(k.x - ix0, k.y - iz0, Color(v, 0, 0)); mask_tex.update(mask_img)

func _read(path: String) -> PackedByteArray:
	var f := FileAccess.open(path, FileAccess.READ); var n := f.get_32(); return f.get_buffer(f.get_length() - 4).decompress(n, FileAccess.COMPRESSION_ZSTD)
func _surface(b: PackedByteArray, o: int, uv: bool) -> Array:
	var nv := b.decode_u32(o); var ni := b.decode_u32(o + 4); o += 8
	if nv == 0: return [null, o, PackedVector3Array(), PackedInt32Array()]
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = b.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12; a[Mesh.ARRAY_NORMAL] = b.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12; a[Mesh.ARRAY_CUSTOM0] = b.slice(o, o + nv * 4); o += nv * 4; a[Mesh.ARRAY_INDEX] = b.slice(o, o + ni * 4).to_int32_array(); o += ni * 4
	if uv: a[Mesh.ARRAY_TEX_UV] = b.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8; a[Mesh.ARRAY_TEX_UV2] = b.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return [m, o, a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_INDEX]]
func _faces(v: PackedVector3Array, i: PackedInt32Array, out: PackedVector3Array) -> void:
	var n := out.size(); out.resize(n + i.size())
	for k in i.size(): out[n + k] = v[i[k]]
func _build(k: Vector2i) -> void:
	var b := _read(Disk.at("res://city/t/%d_%d.bin" % [k.x, k.y])); var t := Node3D.new(); t.name = "T%d_%d" % [k.x, k.y]; t.position = Vector3(k.x * T, 0, k.y * T); var o := 0; var faces := []
	for s in [["Ground", false, "ground"], ["Walls", true, "wall"], ["Water", false, "water"]]:
		var r := _surface(b, o, s[1]); o = r[1]; var mi := MeshInstance3D.new(); mi.name = s[0]
		if r[0]: mi.mesh = r[0]; mi.material_override = _mat(s[2]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if s[1] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; if s[0] != "Water": faces.append([r[2], r[3]])
		t.add_child(mi)
	var nw := b.decode_u32(o); o += 4
	if nw:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = b.slice(o, o + nw * 12).to_vector3_array(); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, a); var mi := MeshInstance3D.new(); mi.mesh = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.material_override = _wire(); mi.set_meta("small", 1); mi.visible = false; t.add_child(mi)
	o += nw * 12; var nk := b.decode_u32(o); o += 4; var solidthings := PackedVector3Array(); var spots := {}
	for i in nk:
		var n := b.decode_u32(o); o += 4
		if n and mesh.has(KINDS[i]):
			var buf := b.slice(o, o + n * 64).to_float32_array(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = mesh[KINDS[i]]; mm.instance_count = n; mm.buffer = buf; var mi := MultiMeshInstance3D.new(); mi.name = KINDS[i]; mi.multimesh = mm
			if i < FINE or i in SMALL: mi.set_meta("small", 1); mi.visible = false
			if i in [0, 1, 6, 8, 16, 35]: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			t.add_child(mi)
			if i in TREES or KINDS[i] in ["pole", "lamp", "thela", "chai", "transformer", "signal", "bench", "bin", "cow"]:
				for q in n: solidthings.append(Vector3(buf[q * 16 + 3], buf[q * 16 + 7], buf[q * 16 + 11])); solidthings.append(Vector3(i, atan2(-buf[q * 16 + 8], buf[q * 16]), 0))
			if i >= 17 and i < 34: spots[KINDS[i]] = buf
		o += n * 64
	t.set_meta("faces", faces); t.set_meta("trees", solidthings); t.set_meta("spots", spots); t.set_meta("fine", false); _add.call_deferred(k, t)
var _wm: StandardMaterial3D
func _wire() -> StandardMaterial3D:
	if _wm == null: _wm = StandardMaterial3D.new(); _wm.albedo_color = Color(.09, .09, .1); _wm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _wm
func _add(k: Vector2i, t: Node3D) -> void:
	busy.erase(k); tiles[k] = t; add_child(t); _mask(k, 1); tile_ready.emit(k)
func _solidify(k: Vector2i, faces: Array, things: PackedVector3Array) -> void:
	var b := StaticBody3D.new(); b.name = "Body"; b.collision_layer = 1
	for f in faces: var v := PackedVector3Array(); _faces(f[0], f[1], v); var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(v); var c := CollisionShape3D.new(); c.shape = s; b.add_child(c)
	for i in range(0, things.size(), 2):
		var n: String = KINDS[int(things[i + 1].x)]; var c := CollisionShape3D.new(); var w: Vector3 = {"thela": Vector3(1.6, 1.2, 1.2), "chai": Vector3(2.1, 1.2, 1.), "transformer": Vector3(2.4, 3, .7), "bench": Vector3(1.4, .5, .5), "bin": Vector3(.8, .9, .4), "cow": Vector3(.9, 1.4, .9)}.get(n, Vector3(.36, 6, .36)); var s := BoxShape3D.new(); s.size = w; c.shape = s; c.position = things[i] + Vector3(0, w.y / 2, 0); c.rotation.y = things[i + 1].y; b.add_child(c)
	(func():
		if tiles.has(k): tiles[k].add_child(b)
		else: b.free()).call_deferred()

# ---- far away: one coarse land and simple houses
func _land() -> void:
	var st := 8; var w := (gw - 1) / st + 1; var h := (gh - 1) / st + 1; var v := PackedVector3Array(); v.resize(w * h); var ix := PackedInt32Array(); ix.resize((w - 1) * (h - 1) * 6); var q := 0
	for j in h:
		for i in w: v[j * w + i] = Vector3(ix0 * T + i * 64., heights[j * st * gw + i * st] - .4, iz0 * T + j * 64.)
	for j in h - 1:
		for i in w - 1: var a := j * w + i; for e in [a, a + 1, a + w + 1, a, a + w + 1, a + w]: ix[q] = e; q += 1
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_INDEX] = ix; var stt := SurfaceTool.new(); stt.create_from_arrays(arr); stt.generate_normals(); var mi := MeshInstance3D.new(); mi.mesh = stt.commit(); mi.name = "Land"; var m := _mat("land")
	var im := Disk.image("res://city/land.jpg"); im.resize(4096, 4096); im.generate_mipmaps(); im.compress(Image.COMPRESS_S3TC); m.set_shader_parameter("pic", ImageTexture.create_from_image(im)); mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
func _far_blocks() -> void:
	var c := Vector2i(floori(focus.x / 1024.), floori(focus.z / 1024.))
	for r in range(0, 6):
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				var k := c + Vector2i(dx, dz)
				if maxi(absi(dx), absi(dz)) != r or blocks.has(k): continue
				var p := Disk.at("res://city/b/%d_%d.bin" % [k.x, k.y])
				if not FileAccess.file_exists(p): blocks[k] = null; continue
				var f := FileAccess.open(p, FileAccess.READ); var n := f.get_32(); var cnt := f.get_32(); var big := f.get_32(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = _box(); mm.instance_count = cnt; mm.buffer = f.get_buffer(f.get_length() - 12).decompress(n, FileAccess.COMPRESSION_ZSTD).to_float32_array(); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = _mat("box"); mi.position = Vector3(k.x * 1024., 0, k.y * 1024.); mi.set_meta("big", big); mi.set_meta("all", cnt); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); blocks[k] = mi; return
	for k: Vector2i in blocks.keys():
		var o := maxi(absi(k.x - c.x), absi(k.y - c.y)); var m: MultiMeshInstance3D = blocks[k]
		if o > 7: (m.queue_free() if m else null); blocks.erase(k); continue
		if m: m.multimesh.visible_instance_count = m.get_meta("all") if o <= 1 else m.get_meta("big")
var _bm: ArrayMesh
func _box() -> ArrayMesh:
	if _bm: return _bm
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f in [[Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1)], [Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(0, 1, 0)], [Vector3(-1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0)], [Vector3(0, 0, 1), Vector3(-1, 0, 0), Vector3(0, 1, 0)], [Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(0, 1, 0)]]:
		var q := []
		for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]: q.append(f[0] * .5 + f[1] * .5 * e[0] + f[2] * .5 * e[1] + Vector3(0, .5, 0))
		for e in ([0, 1, 2, 0, 2, 3] if f[1].cross(f[2]).dot(f[0]) < 0 else [0, 2, 1, 0, 3, 2]): s.set_normal(f[0]); s.add_vertex(q[e])
	_bm = s.commit(); return _bm

# ---- the famous places
const LOOK := {"Pink": ["wall", Color(.52, .205, .135)], "White": ["", Color(.70, .66, .60)], "Cream": ["", Color(.80, .70, .52)], "YellowStone": ["", Color(.72, .54, .30)], "RedStone": ["", Color(.50, .23, .16)], "Marble": ["", Color(.86, .84, .80)], "Stone": ["", Color(.55, .47, .38)], "Green": ["", Color(.035, .15, .10)], "Glass": ["", Color(.05, .085, .11)]}
func _landmarks() -> void:
	if not FileAccess.file_exists(Disk.at("res://tools/landmarks.json")): return
	landmark_info = JSON.parse_string(FileAccess.get_file_as_string(Disk.at("res://tools/landmarks.json")))
	for l: Dictionary in landmark_info:
		var p := Geo.xz(l.lat, l.lon); l.pos = Vector3(p.x, ground(p.x, p.y), p.y)
		if l.get("y") != null: l.pos.y = l.y
		var f := "res://assets/landmarks/%s.glb" % l.name
		if not ResourceLoader.exists(f): continue
		var s: Node3D = load(f).instantiate(); s.position = l.pos; s.name = l.name; add_child(s); var col := s.find_children("*-colonly", "", true, false).size() + s.find_children("*", "StaticBody3D", true, false).size() > 0
		for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i)
				if m: mi.set_surface_override_material(i, _landmark_mat(m))
			mi.visibility_range_end = 9000.
			if not col: mi.create_trimesh_collision()
var _lm := {}
func _landmark_mat(m: Material) -> Material:
	var n := m.resource_name.get_slice(".", 0)
	if _lm.has(n): return _lm[n]
	var s := StandardMaterial3D.new(); var c: Color = m.albedo_color if m is StandardMaterial3D else Color.WHITE; if LOOK.has(n): c = LOOK[n][1]
	s.albedo_color = c.linear_to_srgb() if LOOK.has(n) else c; s.roughness = .9; var t: String = {"Pink": "plastered_wall_04", "White": "white_plaster_rough_01", "Cream": "painted_plaster_wall", "YellowStone": "old_sandstone_02", "RedStone": "red_sandstone_wall", "Marble": "marble_01", "Stone": "sandstone_blocks_05", "Wood": "weathered_brown_planks", "Grass": "leafy_grass"}.get(n, "")
	if t != "":
		var im := Disk.image("res://assets/tex/%s_color.jpg" % t); im.resize(1024, 1024); im.convert(Image.FORMAT_RGB8); im.generate_mipmaps(); var by := im.get_data(); var k := Color8(by[-3], by[-2], by[-1]).srgb_to_linear(); im.compress(Image.COMPRESS_S3TC); s.albedo_texture = ImageTexture.create_from_image(im); var q := c if n != "Grass" else Color(.2, .25, .1); s.albedo_color = Color(minf(q.r / k.r, 3.), minf(q.g / k.g, 3.), minf(q.b / k.b, 3.)).linear_to_srgb() if LOOK.has(n) else Color.WHITE
		var nm := Disk.image("res://assets/tex/%s_normal.jpg" % t); nm.generate_mipmaps(true); s.normal_enabled = true; s.normal_texture = ImageTexture.create_from_image(nm); s.normal_scale = .7; s.uv1_scale = Vector3(.33, .33, .33); s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if n == "Glass" or n == "Green": s.roughness = .15; s.metallic_specular = .7
	if n == "Brass": s.metallic = .85; s.roughness = .35
	if n == "Water": _lm[n] = _mat("water"); return _lm[n]
	_lm[n] = s; return s
func _first(n: Node) -> MeshInstance3D: var l := n.find_children("*", "MeshInstance3D", true, false); return l[0] if l.size() else null
