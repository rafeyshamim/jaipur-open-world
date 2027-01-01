shader_type spatial;
// bark: photo with relief, dust and sun on the lower trunk
uniform sampler2D col : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; varying float y; varying flat float s;
void vertex() { y = VERTEX.y; vec3 w = (MODEL_MATRIX * vec4(0., 0., 0., 1.)).xyz; s = fract(w.x * .37 + w.z * .71); }
void fragment() { vec3 t = texture(col, UV).rgb; ALBEDO = mix(t * mix(.85, 1.2, s) * COLOR.rgb, vec3(.40, .32, .23) * (.5 + t.g), smoothstep(.9, 0., y) * .5); NORMAL_MAP = texture(nrm, UV).rgb; NORMAL_MAP_DEPTH = 1.3; ROUGHNESS = .92; SPECULAR = .25; }
