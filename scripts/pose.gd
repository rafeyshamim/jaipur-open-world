class_name Pose
## puts a body on a seat: hands really hold the handlebar or the wheel, feet stand on the pegs or the floor
## kind: hip under the eye, hip behind the eye, lean of the back, feet (x, y, z from the hip), knees out, hands forward of the grip
const SIT := {"motorbike": [.66, .16, .34, Vector3(.20, -.50, .08), .55], "scooter": [.70, .06, .06, Vector3(.13, -.52, -.40), .12], "bicycle": [.63, .20, .42, Vector3(.11, -.66, -.06), .10], "cyclerickshaw": [.64, .16, .36, Vector3(.12, -.66, -.08), .12], "auto": [.70, .06, .04, Vector3(.17, -.42, -.40), .22], "erickshaw": [.70, .06, .04, Vector3(.17, -.40, -.42), .22],
	"superbike": [.47, .40, .72, Vector3(.17, -.45, .04), .35], "sportbike": [.47, .42, .72, Vector3(.17, -.45, .02), .35], "truck": [.69, .08, -.05, Vector3(.13, -.34, -.52), .12], "bus": [.69, .08, -.05, Vector3(.13, -.36, -.50), .12], "van": [.68, .08, -.05, Vector3(.13, -.30, -.52), .12]}
const CAR := [.66, .14, -.20, Vector3(.13, -.20, -.66), .10]
## where the hands hold when the steering part does not tell it (right hand, vehicle space; the left one mirrors at the second number)
const HOLD := {"commuter": [Vector3(.31, 1.0, -.31), 0.], "scooter": [Vector3(.27, 1.02, -.23), 0.], "superbike": [Vector3(.23, .885, -.50), 0.], "sportbike": [Vector3(.23, .895, -.44), 0.], "auto": [Vector3(.33, 1.0, -.70), 0.], "erickshaw": [Vector3(.31, .915, -.47), 0.], "motorbike": [Vector3(.30, 1.03, -.255), 0.], "hatchback": [Vector3(.50, .90, -.46), .34], "van": [Vector3(.49, 1.22, -1.10), .30], "nano": [Vector3(.55, 1.11, -.52), .40]}
static var _g := {}
## the two places where the hands hold, in the steering part's own space
static func grips(r: Node3D, kind: String) -> Array:
	if _g.has(kind): return _g[kind]
	var st: Node3D = r.find_child("Steer*", true, false); if st == null: _g[kind] = []; return []
	var ms := st.find_children("*", "MeshInstance3D", true, false); if st is MeshInstance3D: ms.append(st)
	var pts := PackedVector3Array()
	for m: MeshInstance3D in ms: var x := Transform3D.IDENTITY if m == st else m.transform; for q in m.mesh.get_faces(): pts.append(x * q)
	var two: bool = Ride.like(kind) in ["motorbike", "scooter", "bicycle", "cyclerickshaw", "auto", "erickshaw"]; var mx := 0.; for q in pts: mx = maxf(mx, absf(q.x))
	if not two:
		var xs := []; for q in pts: xs.append(absf(q.x))
		xs.sort(); mx = xs[int(xs.size() * .96)]
	var lim := mx; if kind == "scooter": lim = .33
	var a := Vector3.ZERO; var n := 0
	for q in pts: if q.x > lim * .86 and q.x <= lim * 1.01: a += q; n += 1
	if n: a /= n
	else: a = Vector3(.2, 0, 0)
	if not two: a.x = lim * .97
	if a.x < .1: a = Vector3(.24, .03, .10)
	_g[kind] = [Vector3(-a.x, a.y, a.z), a]; return _g[kind]
class Rig:
	var s: Skeleton3D; var i := {}; var ln := {}; var rest := {}
static func rig(p: Person) -> Rig:
	if p.has_meta("rig"): return p.get_meta("rig")
	var r := Rig.new(); r.s = p.skel
	for n in ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle", "upperarm", "lowerarm", "hand", "middle_01", "index_01", "pinky_01", "thigh", "calf", "foot", "ball"]:
		for q in ([""] if n.begins_with("p") and n == "pelvis" or n.begins_with("s") or n in ["neck_01", "head"] else ["_l", "_r"]): r.i[n + q] = r.s.find_bone(n + q); r.rest[n + q] = r.s.get_bone_global_rest(r.i[n + q])
	p.set_meta("rig", r); return r
static func turn_to(r: Rig, n: String, b: Basis) -> void:
	var i: int = r.i[n]; r.s.set_bone_pose_rotation(i, (r.s.get_bone_global_pose(r.s.get_bone_parent(i)).basis.orthonormalized().inverse() * b).get_rotation_quaternion())
static func _to(a: Vector3, b: Vector3) -> Basis:
	a = a.normalized(); b = b.normalized(); if a.dot(b) < -.9999: return Basis(Vector3.RIGHT, PI)
	return Basis(Quaternion(a, b))
## two bones reach a point; the joint in the middle points to pole
static func reach(r: Rig, up: String, lo: String, en: String, to: Vector3, pole: Vector3) -> void:
	var a: Vector3 = r.s.get_bone_global_pose(r.i[up]).origin; var l1: float = r.rest[up].origin.distance_to(r.rest[lo].origin); var l2: float = r.rest[lo].origin.distance_to(r.rest[en].origin); var v := to - a; var L := clampf(v.length(), absf(l1 - l2) + .02, (l1 + l2) * .995); var dir := v.normalized(); var x := (l1 * l1 - l2 * l2 + L * L) / (2. * L); var h := sqrt(maxf(0., l1 * l1 - x * x)); var side := (pole - dir * pole.dot(dir)).normalized(); var mid := a + dir * x + side * h; var end := a + dir * L
	turn_to(r, up, _to(r.rest[lo].origin - r.rest[up].origin, mid - a) * r.rest[up].basis.orthonormalized()); turn_to(r, lo, _to(r.rest[en].origin - r.rest[lo].origin, end - mid) * r.rest[lo].basis.orthonormalized())
static func _frame(d: Vector3, s: Vector3) -> Basis: d = d.normalized(); var n := s.cross(d).normalized(); return Basis(n.cross(d), n, d)
## turns a hand so that the fingers point along d and the back of the hand has the thumb side at s
static func hand(r: Rig, q: String, d: Vector3, thumb: Vector3) -> void:
	var R: Transform3D = r.rest["hand" + q]; var d0: Vector3 = r.rest["middle_01" + q].origin - R.origin; var t0: Vector3 = r.rest["index_01" + q].origin - r.rest["pinky_01" + q].origin; turn_to(r, "hand" + q, _frame(d, thumb) * _frame(d0, t0).inverse() * R.basis.orthonormalized())
static func curl(r: Rig, q: String, k: float) -> void:
	for f in ["index", "middle", "ring", "pinky"]:
		for j in 3:
			var i := r.s.find_bone("%s_0%d%s" % [f, j + 1, q]); var par := r.s.get_bone_parent(i); var g := r.s.get_bone_global_pose(par).basis.orthonormalized() * r.s.get_bone_rest(i).basis.orthonormalized(); var ax: Vector3 = (r.s.get_bone_global_pose(r.i["index_01" + q]).origin - r.s.get_bone_global_pose(r.i["pinky_01" + q]).origin).normalized(); r.s.set_bone_pose_rotation(i, (r.s.get_bone_global_pose(par).basis.orthonormalized().inverse() * Basis(ax, k * [.9, 1.2, .8][j] * (-1. if q == "_l" else 1.)) * g).get_rotation_quaternion())
	var ti := r.s.find_bone("thumb_02" + q); r.s.set_bone_pose_rotation(ti, r.s.get_bone_rest(ti).basis.get_rotation_quaternion())
static func reset(r: Rig) -> void:
	r.s.reset_bone_poses()
## model: the vehicle's model node; the person must be a child of it. pas: 0 driver, 1.. passenger. a: steering
static func sit(p: Person, model: Node3D, kind: String, eye: Vector3, pas := 0, a := 0., pedal := 0.) -> void:
	var r := rig(p); var S: Array = SIT.get(kind, SIT.get(Ride.like(kind), CAR)); var k: float = p.get_child(0).scale.x; reset(r); p.now = "sit"; p.ap.stop(true); p.rotation = Vector3.ZERO
	var two: bool = Ride.like(kind) in ["motorbike", "scooter", "bicycle"]; var behind := pas > 0; var lean: float = S[2] if not behind else (.10 if two else -.12); var hip := eye + Vector3(0, -S[0], S[1]); if behind and two: hip = eye + Vector3(0, -S[0] + .04, S[1] * .6)
	var pr: Vector3 = r.rest.pelvis.origin; p.position = hip - pr * k; var inv := func(q: Vector3) -> Vector3: return (q - p.position) / k                # vehicle space -> body space
	turn_to(r, "pelvis", Basis(Vector3.RIGHT, -lean * .5) * r.rest.pelvis.basis.orthonormalized())
	for n in ["spine_01", "spine_02", "spine_03"]: turn_to(r, n, Basis(Vector3.RIGHT, -lean * {"spine_01": .75, "spine_02": 1., "spine_03": 1.15}[n]) * r.rest[n].basis.orthonormalized())
	for n in ["neck_01", "head"]: turn_to(r, n, Basis(Vector3.RIGHT, -lean * .25) * r.rest[n].basis.orthonormalized())
	var gr := grips(model, kind) if not behind else []; var st: Node3D = model.find_child("Steer*", true, false); var bar := Ride.like(kind) in ["motorbike", "scooter", "bicycle", "cyclerickshaw", "auto", "erickshaw"]
	var hold := []
	if not behind:                                      # where the wrists go; the body moves forward until the arms are long enough
		var far := 0.
		for q in 2:
			var sx := -1. if q == 0 else 1.; var g: Vector3
			if HOLD.has(kind):
				var H: Array = HOLD[kind]; g = H[0]; g.x = H[1] + sx * (g.x - H[1]); var c := Vector3(H[1], g.y, g.z) if not bar else st.position if st else Vector3(0, g.y, g.z - .1); g = c + Basis(Vector3(0, .35, .94).normalized() if not bar else Vector3(0, .914, .407), -a * (1. if bar else 4.)) * (g - c)
			elif gr.size() and st: g = st.transform * (gr[q] as Vector3)
			else: g = eye + Vector3(sx * .18, -.34, -.45)
			var fd := Vector3(sx * .10, -.30, -1.).normalized() if bar else Vector3(-sx * .32, .42, -.85).normalized(); var wr := g - fd * (.075 if bar else .07) * k + (Vector3(0, .028, 0) if bar else Vector3(sx * .015, 0, .02)); hold.append([wr, fd]); var sh: Vector3 = p.position + r.s.get_bone_global_pose(r.i["upperarm" + ["_l", "_r"][q]]).origin * k; var L: float = (r.rest.upperarm_r.origin.distance_to(r.rest.lowerarm_r.origin) + r.rest.lowerarm_r.origin.distance_to(r.rest.hand_r.origin)) * k * .96; var dd := wr - sh; var flat := sqrt(maxf(.0025, L * L - dd.x * dd.x - dd.y * dd.y)); far = maxf(far, -dd.z - flat)
		if far > 0.: p.position.z -= minf(far, .34); hip.z -= minf(far, .34) * .6
	for q in 2:
		var sx := -1. if q == 0 else 1.; var e: String = ["_l", "_r"][q]; var f: Vector3 = S[3]; var ft := hip + Vector3(sx * f.x, f.y, f.z); if behind: ft = hip + (Vector3(sx * .22, -.44, -.04) if two else Vector3(sx * .12, -.40, -.42))
		if kind in ["bicycle", "cyclerickshaw"] and not behind: var c := pedal + (PI if q else 0.); ft = hip + Vector3(sx * .11, -.70 + cos(c) * .16, -.12 + sin(c) * .16)
		var ank: Vector3 = inv.call(ft + Vector3(0, .09, .05)); var kn: float = S[4] if not behind else (.5 if two else .1); reach(r, "thigh" + e, "calf" + e, "foot" + e, ank, Vector3(sx * kn, .75, -.75)); var F: Transform3D = r.rest["foot" + e]; turn_to(r, "foot" + e, Basis(Vector3.RIGHT, .25 if bar and not behind and Ride.like(kind) != "motorbike" else -.05 if two else .45) * F.basis.orthonormalized())
		if behind:
			var h2 := hip + (Vector3(sx * .20, .22, -.34) if two else Vector3(sx * .13, .10, -.40)); reach(r, "upperarm" + e, "lowerarm" + e, "hand" + e, inv.call(h2), Vector3(sx * .8, -.6, .3)); hand(r, e, Vector3(-sx * .25, -.35, -1), Vector3(-sx, .1, 0)); curl(r, e, .35); continue
		var fd: Vector3 = hold[q][1]; reach(r, "upperarm" + e, "lowerarm" + e, "hand" + e, inv.call(hold[q][0]), Vector3(sx * .8, -.55, .35) if bar else Vector3(sx * .12, -.95, .2)); hand(r, e, fd, Vector3(-sx, .12, -.1) if bar else Vector3(-sx * .55, .8, .2)); curl(r, e, .95 if bar else .85)
