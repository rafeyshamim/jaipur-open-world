shader_type spatial;
render_mode cull_disabled;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; TANGENT = vec3(1., 0., 0.); BINORMAL = vec3(0., 0., 1.); }
void fragment() { vec2 e = vec2(.004, 0.); vec2 a = w.xz / 23. + TIME * .01, b = w.zx / 9. - TIME * .017; float h = texture(noise, a).r + .5 * texture(noise, b).r, hx = texture(noise, a + e).r + .5 * texture(noise, b + e.yx).r, hz = texture(noise, a + e.yx).r + .5 * texture(noise, b + e).r; NORMAL = normalize(mat3(VIEW_MATRIX) * normalize(vec3(h - hx, .16, h - hz))); ALBEDO = vec3(.045, .06, .045); ROUGHNESS = .08; SPECULAR = .6; }
