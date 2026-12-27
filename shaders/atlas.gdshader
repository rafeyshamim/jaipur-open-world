shader_type spatial;
// motorbikes: the strongly coloured parts of the picture get another colour
uniform sampler2D tex : source_color, filter_linear_mipmap; uniform vec3 one : source_color = vec3(0.); varying flat vec3 c;
void vertex() { vec3 p[7] = vec3[7](vec3(.02), vec3(.40, .02, .02), vec3(.03, .06, .25), vec3(.25, .26, .28), vec3(.45, .16, .02), vec3(.02), vec3(.02, .13, .10)); c = dot(one, vec3(1.)) > 0. ? one : p[int(INSTANCE_CUSTOM.g * 6.99)]; }
void fragment() { vec3 t = texture(tex, UV).rgb; float mx = max(t.r, max(t.g, t.b)), s = (mx - min(t.r, min(t.g, t.b))) / (mx + .001); ALBEDO = mix(t, c * (mx * 2.2), smoothstep(.72, .85, s) * step(.12, mx)); ROUGHNESS = .42; METALLIC = .25; SPECULAR = .5; }
