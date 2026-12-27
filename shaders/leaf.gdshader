shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha;
uniform sampler2D tex : source_color, filter_linear_mipmap;
varying vec3 w0;
void vertex() { w0 = (MODEL_MATRIX * vec4(0., 0., 0., 1.)).xyz; float t = TIME * 1.1 + w0.x * .2 + VERTEX.x + VERTEX.z; VERTEX += vec3(sin(t), sin(t * 1.7) * .4, cos(t * .8)) * .035 * smoothstep(1.5, 6., VERTEX.y); NORMAL = normalize(mix(NORMAL, normalize(VERTEX - vec3(0., 4.5, 0.)), .75)); }
void fragment() { vec4 t = texture(tex, vec2(UV.x, UV.y)); if (t.a < .42) discard; ALBEDO = t.rgb * COLOR.rgb * mix(vec3(.92, .95, .9), vec3(1.1, 1.05, .85), fract(w0.x * .37 + w0.z * .11)); ROUGHNESS = .7; SPECULAR = .25; BACKLIGHT = t.rgb * .35; if (!FRONT_FACING) NORMAL = -NORMAL; NORMAL = normalize(NORMAL); }
