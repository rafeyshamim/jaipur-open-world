class_name Grass extends Node3D
## Real grass blades and small stones around the eye. The city hands over a small map of every tile (road edge, grass); one patch of tufts
## is drawn again and again on 8 m squares, the shader puts it on the ground. Nothing is built while walking.
const C := 8.0              # one square of the ground net, so four heights are enough
const R := 5                # squares around the eye
const N := 256; const SLOTS := 64
const FULL := 2800; const THIN := 620       # tufts on a near square; the first THIN of them are all that is left farther away
var city: City
var map := Texture2DArray.new()
var mat := ShaderMaterial.new(); var smat := ShaderMaterial.new()
var cells := {}             # Vector2i -> [grass, stones]
var pool := []
var free_slots := range(SLOTS)
var fine: MultiMesh; var rough: MultiMesh; var stones: MultiMesh
var last := Vector2i(1 << 20, 0)
func _init(c: City) -> void:
	city = c; name = "Grass"; var l: Array[Image] = []; var im := Image.create_empty(N, N, false, Image.FORMAT_RG8)
	for i in SLOTS: l.append(im)
	map.create_from_images(l); var g := city._mat("ground"); g.set_shader_parameter("road", map); g.set_shader_parameter("col2", g.get_shader_parameter("col"))
	for m in [mat, smat]: m.shader = load("res://shaders/grass.gdshader"); m.set_shader_parameter("road", map); m.set_shader_parameter("noise", city.noise_tex)
	smat.set_shader_parameter("stone", 1.); fine = _patch(_tuft(9, 3), FULL, 5); rough = _patch(_tuft(8, 0), THIN, 5); stones = _patch(_stone(), 220, 9)
	c.grown.connect(_tile)

# ---- the map of a tile, made in the worker thread
static func kerb(a: Array) -> void:          # kerb stones: four corners each, the last two are the top
	var c: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]; var i := 0; var n := c.size()
	while i < n:
		if c[i] == 5 and i + 15 < n: c[i + 10] = 255; c[i + 14] = 255; i += 16
		else: i += 4
	a[Mesh.ARRAY_CUSTOM0] = c
static func scan(a: Array) -> Image:
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var c: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]; var im := Image.create_empty(N * 2, N * 2, false, Image.FORMAT_RG8)
	for t in range(0, ix.size(), 3):
		var i := ix[t]; var m := c[i * 4]; var col: Color
		if m == 1 or m == 2: col = Color(1, 0, 0)
		elif m == 6: col = Color(0, 1, 0)
		elif m == 0: col = Color(0, clampf((c[i * 4 + 1] - c[i * 4 + 3] * .9) / 150. + .25, .14, .8), 0)
		else: continue
		_tri(im, v[i] * 2., v[ix[t + 1]] * 2., v[ix[t + 2]] * 2., col)
	im.shrink_x2(); return im
static func _tri(im: Image, a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	var z0 := maxi(0, ceili(minf(a.z, minf(b.z, c.z)) - .5)); var z1 := mini(N * 2 - 1, ceili(maxf(a.z, maxf(b.z, c.z)) - .5) - 1)
	for z in range(z0, z1 + 1):
		var y := z + .5; var lo := 1e9; var hi := -1e9
		for e in [[a, b], [b, c], [c, a]]:
			var p: Vector3 = e[0]; var q: Vector3 = e[1]
			if (p.z <= y) != (q.z <= y): var x := p.x + (q.x - p.x) * (y - p.z) / (q.z - p.z); lo = minf(lo, x); hi = maxf(hi, x)
		var x0 := ceili(lo - .5); var n := ceili(hi - .5) - x0
		if n > 0: im.fill_rect(Rect2i(x0, z, n, 1), col)
## no grass under houses: every flat roof is cut out; then the metres to the edge of the road are counted
static func finish(im: Image, walls: Array) -> Image:
	if walls.size():
		var v: PackedVector3Array = walls[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = walls[Mesh.ARRAY_INDEX]; var nr: PackedVector3Array = walls[Mesh.ARRAY_NORMAL]; var big := Image.create_empty(N * 2, N * 2, false, Image.FORMAT_RG8)
		for t in range(0, ix.size(), 3):
			if nr[ix[t]].y > .9: _tri(big, v[ix[t]] * 2., v[ix[t + 1]] * 2., v[ix[t + 2]] * 2., Color(1, 0, 0))
		big.shrink_x2(); var h := big.get_data(); var o := im.get_data()
		for i in range(0, h.size(), 2):
			if h[i] > 20: o[i + 1] = 0
		im = Image.create_from_data(N, N, false, Image.FORMAT_RG8, o)
	var b := im.get_data(); var d := PackedFloat32Array(); d.resize(N * N)
	for i in N * N: var q := b[i * 2]; d[i] = 0. if q < 8 else 99. if q > 247 else q / 255.
	for i in range(N + 1, N * N):
		if d[i] > 1. and i % N < N - 1 and i % N > 0: d[i] = minf(minf(d[i], d[i - 1] + 1.), minf(d[i - N] + 1., minf(d[i - N - 1], d[i - N + 1]) + 1.414))
	for i in range(N * N - N - 2, -1, -1):
		if d[i] > 1. and i % N < N - 1 and i % N > 0: d[i] = minf(minf(d[i], d[i + 1] + 1.), minf(d[i + N] + 1., minf(d[i + N + 1], d[i + N - 1]) + 1.414))
	for i in N * N: b[i * 2] = mini(255, int(d[i] * 16.))
	return Image.create_from_data(N, N, false, Image.FORMAT_RG8, b)

# ---- in the main thread
func _tile(k: Vector2i) -> void:
	var t: Node3D = city.tiles[k]
	if not t.has_meta("map") or free_slots.is_empty(): return
	var s: int = free_slots.pop_back(); map.update_layer(t.get_meta("map"), s); t.set_meta("slot", s); (t.get_node("Ground") as MeshInstance3D).set_instance_shader_parameter("slot", float(s)); t.tree_exiting.connect(func(): free_slots.append(s)); last.x = 1 << 20
func _process(_d: float) -> void:
	var cam := get_viewport().get_camera_3d(); if cam == null: return
	var p := cam.global_position; var k := Vector2i(floori(p.x / C), floori(p.z / C)); if k == last: return
	last = k; var high := p.y - city.ground(p.x, p.z) > 45.
	for q: Vector2i in cells.keys():
		if high or maxi(absi(q.x - k.x), absi(q.y - k.y)) > R: pool.append(cells[q]); cells[q][0].visible = false; cells[q][1].visible = false; cells.erase(q)
	if high: return
	for dx in range(-R, R + 1):
		for dz in range(-R, R + 1):
			var q := k + Vector2i(dx, dz); var o := maxi(absi(dx), absi(dz))
			if not cells.has(q) and not _place(q): continue
			var e: Array = cells[q]; e[0].multimesh = fine if o <= 1 else rough; e[1].visible = o <= 2
func _place(q: Vector2i) -> bool:
	var tk := Vector2i(floori(q.x / 32.), floori(q.y / 32.)); var t: Node3D = city.tiles.get(tk); if t == null or not t.has_meta("slot"): return false
	var im: Image = t.get_meta("map"); var any := false; var px := posmod(q.x, 32) * 8; var pz := posmod(q.y, 32) * 8
	for i in 16:
		if im.get_pixel(px + (i % 4) * 2, pz + (i / 4) * 2).g > .1: any = true; break
	if not any: return false
	var e: Array = pool.pop_back() if pool.size() else [_node(mat), _node(smat)]; var x := q.x * C; var z := q.y * C; var h := Vector4(city.ground(x, z), city.ground(x + C, z), city.ground(x, z + C), city.ground(x + C, z + C)); var y := minf(minf(h.x, h.y), minf(h.z, h.w)); var top := maxf(maxf(h.x, h.y), maxf(h.z, h.w))
	for m: MultiMeshInstance3D in e:
		m.position = Vector3(x, y, z); m.custom_aabb = AABB(Vector3(-.3, -.1, -.3), Vector3(C + .6, top - y + .8, C + .6)); m.set_instance_shader_parameter("h", h - Vector4(y, y, y, y)); m.set_instance_shader_parameter("slot", float(t.get_meta("slot"))); m.visible = true
	e[1].multimesh = stones; cells[q] = e; return true
func _node(m: ShaderMaterial) -> MultiMeshInstance3D:
	var i := MultiMeshInstance3D.new(); i.material_override = m; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(i); return i
func _patch(me: Mesh, n: int, sd: int) -> MultiMesh:
	var r := RandomNumberGenerator.new(); r.seed = sd; var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = me; m.instance_count = n
	for i in n: var s := r.randf_range(.7, 1.3); m.set_instance_transform(i, Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(r.randf() * C, 0, r.randf() * C))); m.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), float(i) / FULL))
	return m
func _tuft(n: int, bent: int) -> ArrayMesh:      # n blades, the first ones bent (three triangles), the others only one triangle
	var r := RandomNumberGenerator.new(); r.seed = 3; var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in n:
		var a := r.randf() * TAU; var o := Vector3(cos(a), 0, sin(a)) * r.randf_range(.01, .11); var y := r.randf() * TAU; var side := Vector3(cos(y), 0, sin(y)) * r.randf_range(.0032, .006); var lean := Vector3(-sin(y), 0, cos(y)) * r.randf_range(.02, .11); var h := r.randf_range(.06, .2); var v := [o - side, o + side, o + lean * .35 + side * .8 + Vector3(0, h * .6, 0), o + lean * .35 - side * .8 + Vector3(0, h * .6, 0), o + lean + Vector3(0, h, 0)]; var uy := [0., 0., .6, .6, 1.]
		for e in ([0, 1, 2, 0, 2, 3, 3, 2, 4] if i < bent else [0, 1, 4]): s.set_normal((Vector3.UP + lean * 4.).normalized()); s.set_uv(Vector2(i / 9., uy[e])); s.add_vertex(v[e])
	s.index(); return s.commit()
func _stone() -> ArrayMesh:      # a flat, broken pebble
	var r := RandomNumberGenerator.new(); r.seed = 8; var ring := []; var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_smooth_group(-1)
	for y in 2:
		for i in 6: var a := (i + r.randf_range(-.3, .3)) * TAU / 6.; var d: float = [.5, .33][y] * r.randf_range(.75, 1.15); ring.append(Vector3(cos(a) * d, [-.12, .3][y] * r.randf_range(.8, 1.25), sin(a) * d))
	for i in 6:
		var j := (i + 1) % 6
		for e: Vector3 in [ring[i], ring[j], ring[j + 6], ring[i], ring[j + 6], ring[i + 6], ring[i + 6], ring[j + 6], Vector3(.03, .4, -.04)]: s.add_vertex(e)
	s.generate_normals(); return s.commit()
