class_name Geo
## latitude and longitude <-> metres on the map (transverse Mercator centred on Badi Chaupar, as in tools/geo.py)
const LAT0 := 26.92258; const LON0 := 75.82671; const A := 6378137.0; const E2 := 0.00669437999014
static func _m(p: float) -> float: return A * ((1 - E2 / 4 - 3 * E2 * E2 / 64 - 5 * E2 ** 3 / 256) * p - (3 * E2 / 8 + 3 * E2 * E2 / 32 + 45 * E2 ** 3 / 1024) * sin(2 * p) + (15 * E2 * E2 / 256 + 45 * E2 ** 3 / 1024) * sin(4 * p) - (35 * E2 ** 3 / 3072) * sin(6 * p))
static func xz(lat: float, lon: float) -> Vector2:
	var p := deg_to_rad(lat); var t := tan(p) ** 2; var ep := E2 / (1 - E2); var c := ep * cos(p) ** 2; var a := deg_to_rad(lon - LON0) * cos(p); var n := A / sqrt(1 - E2 * sin(p) ** 2)
	return Vector2(n * (a + (1 - t + c) * a ** 3 / 6), -(_m(p) - _m(deg_to_rad(LAT0)) + n * tan(p) * (a * a / 2 + (5 - t + 9 * c + 4 * c * c) * a ** 4 / 24)))
static func latlon(x: float, z: float) -> Vector2:
	var g := Vector2(LAT0 - z / 110790., LON0 + x / 99250.)
	for i in 4: var q := xz(g.x, g.y); g += Vector2((q.y - z) / 110790., (x - q.x) / 99250.)
	return g
