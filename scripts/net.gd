class_name Net extends RefCounted
## the real road network: pieces between junctions, names, routes
const F := 12     # start, count, node a, node b, rank, one-way, bridge, name, width cm, length, old city, bazaar
var e: PackedInt32Array; var p: PackedVector3Array; var adj: PackedInt32Array; var lst: PackedInt32Array; var cs: PackedInt32Array; var cl: PackedInt32Array
var names := []; var points := []; var star := AStar3D.new(); var foot := AStar3D.new(); var done := false
var x0 := -68; var nx := 232; var z0 := -54; var nz := 258; var _task := 0
func _init() -> void:
	var f := FileAccess.open(Disk.at("res://city/net.bin"), FileAccess.READ); var n := f.get_32(); var b := f.get_buffer(f.get_length() - 4).decompress(n, FileAccess.COMPRESSION_ZSTD); var h := b.slice(0, 24).to_int32_array(); var o := 24
	e = b.slice(o, o + h[0] * F * 4).to_int32_array(); o += h[0] * F * 4; p = b.slice(o, o + h[1] * 12).to_vector3_array(); o += h[1] * 12; adj = b.slice(o, o + (h[2] + 1) * 4).to_int32_array(); o += (h[2] + 1) * 4; lst = b.slice(o, o + h[3] * 4).to_int32_array(); o += h[3] * 4; cs = b.slice(o, o + h[4] * 4).to_int32_array(); o += h[4] * 4; cl = b.slice(o, o + h[5] * 4).to_int32_array()
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Disk.at("res://city/names.json"))); names = j.roads; points = j.points; _task = WorkerThreadPool.add_task(_stars)
func _stars() -> void:
	var nn := adj.size() - 1; star.reserve_space(nn * 2); foot.reserve_space(nn * 2)
	for i in e.size() / F:
		var k := i * F; var a := e[k + 2]; var b := e[k + 3]; var pa := p[e[k]]; var pb := p[e[k] + e[k + 1] - 1]; var r := e[k + 4]
		if not foot.has_point(a): foot.add_point(a, pa)
		if not foot.has_point(b): foot.add_point(b, pb)
		if a == b: continue
		foot.connect_points(a, b)
		if r >= 1:
			var w: float = [1., 3.2, 2.0, 1.35, 1.15, 1.05, 1.][r]
			if not star.has_point(a): star.add_point(a, pa, w)
			if not star.has_point(b): star.add_point(b, pb, w)
			star.connect_points(a, b, e[k + 5] == 0)
	done = true
func ready() -> bool:
	if _task and WorkerThreadPool.is_task_completed(_task): WorkerThreadPool.wait_for_task_completion(_task); _task = 0
	return done
func around(at: Vector3, r := 1) -> PackedInt32Array:
	var out := PackedInt32Array(); var cx := floori(at.x / 128.) - x0 * 2; var cz := floori(at.z / 128.) - z0 * 2
	for z in range(maxi(0, cz - r), mini(nz, cz + r + 1)):
		for x in range(maxi(0, cx - r), mini(nx, cx + r + 1)): out.append_array(cl.slice(cs[z * nx + x], cs[z * nx + x + 1]))
	return out
## nearest road piece: {i, d, at, s} with s = metres from its start
func nearest(at: Vector3, min_rank := 0, r := 1) -> Dictionary:
	var best := {"i": -1, "d": 1e9}
	for i in around(at, r):
		var k := i * F
		if e[k + 4] < min_rank: continue
		var s := 0.
		for j in range(e[k], e[k] + e[k + 1] - 1):
			var a := p[j]; var b := p[j + 1]; var u := Vector2(b.x - a.x, b.z - a.z); var l := u.length(); var t := clampf(Vector2(at.x - a.x, at.z - a.z).dot(u) / maxf(l * l, .001), 0, 1); var q := a.lerp(b, t); var d := Vector2(at.x - q.x, at.z - q.z).length()
			if d < best.d: best = {"i": i, "d": d, "at": q, "s": s + l * t}
			s += l
	return best
func name_at(at: Vector3) -> String:
	var b := nearest(at)
	if b.i < 0 or b.d > 40: return ""
	var n: String = names[e[b.i * F + 7]]
	if n == "":
		var bd := 90.
		for i in around(at, 1):
			var q: String = names[e[i * F + 7]]
			if q != "": var d := p[e[i * F]].distance_to(at); if d < bd: bd = d; n = "Near " + q
	return n
func _piece(a: int, b: int) -> Array:
	for j in range(adj[a], adj[a + 1]):
		var i := lst[j]; var k := i * F
		if e[k + 2] == a and e[k + 3] == b: return [i, false]
		if e[k + 3] == a and e[k + 2] == b: return [i, true]
	return [-1, false]
func pts(i: int, back := false) -> PackedVector3Array:
	var k := i * F; var q := p.slice(e[k], e[k] + e[k + 1])
	if back: q.reverse()
	return q
## way from a to b along real roads as a line of points (empty when not possible)
func route(a: Vector3, b: Vector3, walk := false) -> PackedVector3Array:
	var out := PackedVector3Array(); if not ready(): return out
	var g := foot if walk else star; var mr := 0 if walk else 1; var na := nearest(a, mr, 2); var nb := nearest(b, mr, 3)
	if na.i < 0 or nb.i < 0: return out
	if na.i == nb.i: return PackedVector3Array([na.at, nb.at])
	var ka: int = na.i * F; var best := PackedInt64Array(); var bl := 1e12; var sa := 0
	for s in ([e[ka + 3]] if e[ka + 5] and not walk else [e[ka + 2], e[ka + 3]]):
		var q := g.get_id_path(s, e[nb.i * F + 2])
		if q.size() == 0: q = g.get_id_path(s, e[nb.i * F + 3])
		if q.size() == 0: continue
		var l := g.get_point_position(s).distance_to(na.at); for i in q.size() - 1: l += g.get_point_position(q[i]).distance_to(g.get_point_position(q[i + 1]))
		if l < bl: bl = l; best = q; sa = s
	if best.size() == 0: return out
	out.append(na.at); var fst := pts(na.i, sa == e[ka + 2]); var from := 0; var dd := 1e9
	for j in fst.size(): if fst[j].distance_to(na.at) < dd: dd = fst[j].distance_to(na.at); from = j
	for j in range(from + 1, fst.size()): out.append(fst[j])
	for i in best.size() - 1:
		var q := _piece(best[i], best[i + 1])
		if q[0] < 0: continue
		var l := pts(q[0], q[1]); if i == best.size() - 2 and q[0] == nb.i: break
		out.append_array(l.slice(1))
	out.append(nb.at); return out
static func length(q: PackedVector3Array) -> float:
	var l := 0.; for i in q.size() - 1: l += q[i].distance_to(q[i + 1])
	return l
func find_place(t: String) -> Dictionary:
	var w := t.to_lower(); var best := {}; var bs := 0.
	for q in points:
		var n: String = q[3].to_lower(); if n.length() < 4: continue
		var s := 1. if n == w else .9 if w.contains(n) else .0; if s == 0. and w.length() > 3 and n.contains(w): s = .8 - n.length() * .002
		if s > bs: bs = s; best = {"name": q[3], "pos": Vector3(q[0], 0, q[1])}
	return best
