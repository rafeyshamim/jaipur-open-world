class_name SkyTime extends Node3D
## sun, sky, haze and lamps for every hour of the day
var hour := 16.2
var speed := 1.0 / 60.0      # game hours per real second / 60: one day = 24 min x 60 / 60
var sun := DirectionalLight3D.new(); var env := Environment.new(); var sm := ShaderMaterial.new(); var we := WorldEnvironment.new()
## what makes the light: tools can try other values (TUNE of ./shot.sh)
var K := {"sun": 3.6, "exposure": .56, "ambient": 1.25, "sat": .8, "sky_gain": 1.9, "fog": .00034, "night_exposure": .5, "night_ambient": 1.1, "bounce": 1.6}
var night := 0.0; var overcast := 0.; var flash := 0.
func _ready() -> void:
	sm.shader = load("res://shaders/sky.gdshader")
	for s in [["day", "kloofendal_48d_partly_cloudy_puresky"], ["dusk", "qwantani_sunset_puresky"], ["dark", "qwantani_night_puresky"]]: sm.set_shader_parameter(s[0], load("res://assets/sky/%s.hdr" % s[1]))
	var sky := Sky.new(); sky.sky_material = sm; sky.radiance_size = Sky.RADIANCE_SIZE_128; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_agx_white = 12.; env.tonemap_agx_contrast = 1.42; env.ssao_enabled = true; env.ssao_radius = 1.1; env.ssao_intensity = 2.6; env.ssao_power = 1.6; env.ssao_detail = .8; env.ssao_light_affect = .12; env.ssr_enabled = false; env.ssr_max_steps = 48; env.ssr_fade_in = .1; env.ssr_fade_out = 1.5; env.glow_enabled = true; env.glow_intensity = .35; env.glow_bloom = .03; env.glow_hdr_threshold = 1.4
	env.sdfgi_cascades = 4; env.sdfgi_min_cell_size = .25; env.sdfgi_use_occlusion = true; env.sdfgi_bounce_feedback = .45; env.sdfgi_energy = 1.; env.sdfgi_read_sky_light = true; env.ssil_intensity = .8; env.ssil_radius = 4.; env.volumetric_fog_length = 90.; env.volumetric_fog_anisotropy = .55; env.volumetric_fog_sky_affect = 0.; env.volumetric_fog_ambient_inject = 0.; env.volumetric_fog_albedo = Color(.95, .93, .9)
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_sky_affect = 0.; env.fog_aerial_perspective = .35; env.adjustment_enabled = true; env.adjustment_saturation = 1.08; env.adjustment_contrast = 1.02
	we.environment = env; add_child(we); _lens()
	sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 260.; sun.directional_shadow_split_1 = .05; sun.directional_shadow_split_2 = .14; sun.directional_shadow_split_3 = .4; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.2; sun.light_angular_distance = .5; sun.directional_shadow_blend_splits = true; add_child(sun); _apply()
func _process(d: float) -> void: flash = maxf(0., flash - d * 3.); hour = fposmod(hour + d * speed, 24.); _apply()
func _apply() -> void:
	var a := (hour - 6.2) / 12.0 * PI; var el := sin(a) * 1.08; var up := clampf(el, -1, 1); var az := PI * .5 - (hour - 6.2) / 12. * PI                     # sunrise east, noon south, sunset west
	var dir := Vector3(sin(az) * cos(up), sin(up), cos(az) * .75 * cos(up) + .25).normalized() if up > -.02 else Vector3(.4, .8, .45).normalized()
	sun.look_at_from_position(Vector3.ZERO, -dir, Vector3.UP if absf(dir.y) < .99 else Vector3.RIGHT); var dayk := smoothstep(-.02, .35, up); var low := smoothstep(.5, .08, up)
	night = smoothstep(.12, -.08, up); var moon := up <= -.02
	sun.light_color = Color(.55, .65, .95) if moon else Color(1., .96, .88).lerp(Color(1., .58, .28), low); sun.light_energy = .17 if moon else lerpf(.05, K.sun, smoothstep(-.02, .3, up))
	sm.set_shader_parameter("k_dusk", low * .92); sm.set_shader_parameter("k_dark", smoothstep(.02, -.2, up)); var hz := Color(.70, .68, .64).lerp(Color(.80, .52, .34), low).lerp(Color(.035, .038, .055), night); sm.set_shader_parameter("haze", hz); sm.set_shader_parameter("haze_k", .62); var az2 := atan2(dir.x, -dir.z) / TAU; sm.set_shader_parameter("turn", .0947 - az2); sm.set_shader_parameter("turn2", .0996 - az2); sm.set_shader_parameter("sat", K.sat); sm.set_shader_parameter("sun_el", asin(dir.y)); sm.set_shader_parameter("sun_dir", dir); sm.set_shader_parameter("sun_col", sun.light_color.srgb_to_linear() * (.35 if moon else lerpf(6., 22., dayk)) * (1. - overcast)); sm.set_shader_parameter("moon", 1. if moon else 0.); sm.set_shader_parameter("gain", K.sky_gain)
	env.fog_light_color = hz; env.fog_density = K.fog; env.fog_light_energy = 1.; env.ambient_light_energy = lerpf(.5, K.ambient, dayk) + night * K.night_ambient; env.tonemap_exposure = lerpf(1.35, K.exposure, smoothstep(.3, 1., dayk)) + night * K.night_exposure; env.sdfgi_energy = K.bounce
	env.volumetric_fog_density = lerpf(.0016, .0085, maxf(night, low * .5)) + overcast * .006
	if overcast > 0.: sun.light_energy *= 1. - .82 * overcast; env.fog_density = lerpf(K.fog, .0016, overcast); env.ambient_light_energy *= 1. - .25 * overcast; var gz := Color(.40, .43, .47).lerp(Color(.03, .034, .045), night); env.fog_light_color = hz.lerp(gz, overcast); sm.set_shader_parameter("haze", hz.lerp(gz, overcast))
	sm.set_shader_parameter("cloudy", overcast); sm.set_shader_parameter("flash", flash); env.ambient_light_energy += flash * 1.6
	RenderingServer.global_shader_parameter_set("night", night)
## the lens: corners a little darker and fine film grain, drawn under the menus
func _lens() -> void:
	var l := CanvasLayer.new(); l.layer = -1; add_child(l); var r := ColorRect.new(); r.set_anchors_preset(Control.PRESET_FULL_RECT); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; var h := Shader.new()
	h.code = "shader_type canvas_item; void fragment() { vec2 q = UV - .5; float v = smoothstep(.35, .85, length(q * vec2(1., .82))) * .32; vec2 f = floor(FRAGCOORD.xy) + floor(fract(TIME * 7.) * 64.) * vec2(37., 17.); vec3 k = fract(vec3(f.xyx) * .1031); k += dot(k, k.yzx + 33.33); float g = fract((k.x + k.y) * k.z); g = (g - .5) * .022; float a = v + abs(g); COLOR = vec4(vec3(max(g, 0.) / max(a, .0001)), a); }"
	var m := ShaderMaterial.new(); m.shader = h; r.material = m; l.add_child(r)
