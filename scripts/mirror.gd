class_name Mirror extends ReflectionProbe
## what paint, chrome and glass near the player show: the real street around, taken again after some metres
var sky: SkyTime; var _hour := -9.; var _wait := 0.
func _ready() -> void:
	update_mode = ReflectionProbe.UPDATE_ONCE; size = Vector3(90, 40, 90); max_distance = 160.; enable_shadows = false; mesh_lod_threshold = 6.; ambient_mode = ReflectionProbe.AMBIENT_DISABLED; blend_distance = 12.; intensity = 1.
func _process(d: float) -> void:
	var c := get_viewport().get_camera_3d(); _wait -= d; if c == null or not visible or _wait > 0.: return
	var p := c.global_position + Vector3.UP * .4; var far := p.distance_to(global_position)
	if far > 9. or absf(sky.hour - _hour) > .3: global_position = p; _hour = sky.hour; _wait = 1.5
