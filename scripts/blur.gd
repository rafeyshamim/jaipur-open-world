class_name Blur extends CompositorEffect
## motion blur in vehicles (shaders/blur.glsl)
var rd: RenderingDevice; var sh: RID; var pipe: RID; var smp: RID; var last := 0; var was := Transform3D(); var lens := Projection.IDENTITY; var strength := .42
func _init() -> void:
	effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT; needs_motion_vectors = true; access_resolved_color = true; access_resolved_depth = true
	RenderingServer.call_on_render_thread(_make)
func _make() -> void:
	rd = RenderingServer.get_rendering_device(); if rd == null: return
	sh = rd.shader_create_from_spirv((load("res://shaders/blur.glsl") as RDShaderFile).get_spirv()); pipe = rd.compute_pipeline_create(sh); var s := RDSamplerState.new(); s.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; s.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; smp = rd.sampler_create(s)
func _notification(w: int) -> void:
	if w == NOTIFICATION_PREDELETE and rd: for r in [smp, sh]: if r.is_valid(): rd.free_rid(r)
func _u(t: int, b: int, ids: Array) -> RDUniform:
	var u := RDUniform.new(); u.uniform_type = t; u.binding = b; for i in ids: u.add_id(i)
	return u
func _render_callback(_t: int, data: RenderData) -> void:
	var now := Time.get_ticks_usec(); var dt := clampf((now - last) / 1e6, .004, .1); last = now; if not pipe.is_valid(): return
	var b := data.get_render_scene_buffers() as RenderSceneBuffersRD; if b == null: return
	var s := b.get_internal_size(); if s.x == 0 or s.y == 0: return
	var use := RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT; if not b.has_texture("blur", "out"): b.create_texture("blur", "out", RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, use, RenderingDevice.TEXTURE_SAMPLES_1, s, 1, 1, true, false)
	var col := b.get_color_layer(0); var vel := b.get_velocity_layer(0); var out := b.get_texture_slice("blur", "out", 0, 0, 1, 1); if not vel.is_valid(): return
	var sd := data.get_render_scene_data(); var at := sd.get_cam_transform(); var pr := sd.get_cam_projection(); var bk := lens * Projection(was.affine_inverse() * at) * pr.inverse(); was = at; lens = pr; if dt >= .1: return
	var mt := PackedFloat32Array(); 
	for c in 4:
		for r in 4: mt.append(bk[c][r])
	for step in 2:
		var pc := (mt + PackedFloat32Array([s.x, s.y, strength * minf(1.5, .0167 / dt), step])).to_byte_array(); var a := col if step == 0 else out; var z := out if step == 0 else col
		var st := UniformSetCacheRD.get_cache(sh, 0, [_u(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 0, [smp, a]), _u(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 1, [smp, vel]), _u(RenderingDevice.UNIFORM_TYPE_IMAGE, 2, [z]), _u(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 3, [smp, b.get_depth_layer(0)])])
		var l := rd.compute_list_begin(); rd.compute_list_bind_compute_pipeline(l, pipe); rd.compute_list_bind_uniform_set(l, st, 0); rd.compute_list_set_push_constant(l, pc, pc.size()); rd.compute_list_dispatch(l, ceili(s.x / 8.), ceili(s.y / 8.), 1); rd.compute_list_end()
