shader_type spatial;
// still, murky lake: small ripples that calm down far away, algae, sky at a flat angle
render_mode cull_disabled;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
float h(vec2 q) { return texture(noise, q / 19. + TIME * .006).r * .55 + texture(noise, q.yx / 7. - TIME * .011).r * .3 + texture(noise, q / 3.1 + TIME * vec2(.02, -.013)).r * .07; }
void fragment() {
	float dist = length(VERTEX), e = .16 + dist * .006, c = h(w.xz); vec2 g = vec2(c - h(w.xz + vec2(e, 0.)), c - h(w.xz + vec2(0., e))) / e; float calm = mix(.42, .20, smoothstep(5., 260., dist)) * (.35 + texture(noise, w.xz / 140. + TIME * .002).r);
	NORMAL = normalize(mat3(VIEW_MATRIX) * normalize(vec3(g.x * calm, 1., g.y * calm))); float f = pow(1. - clamp(dot(NORMAL, VIEW), 0., 1.), 4.);
	float alg = smoothstep(.58, .78, texture(noise, w.xz / 31. + .2).r * .7 + texture(noise, w.xz / 5.3).r * .3), big = texture(noise, w.xz / 210. + .6).r; vec3 mud = mix(vec3(.017, .026, .014), vec3(.030, .036, .019), big); mud = mix(mud, vec3(.034, .052, .012), alg * .6);
	ALBEDO = mud * (1. - .6 * f); ROUGHNESS = mix(.07, .2, smoothstep(20., 300., dist)) + alg * .12; SPECULAR = .5;
}
