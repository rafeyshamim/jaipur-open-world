shader_type spatial;
#include "look.gdshaderinc"
// far houses: a box with painted windows; hidden where the detailed tile is loaded
uniform sampler2D mask : filter_nearest; uniform vec4 area; uniform sampler2D noise : filter_linear_mipmap, repeat_enable; global uniform float night;
varying flat vec4 k; varying vec3 q; varying vec3 no; varying flat vec3 s;
void vertex() { k = INSTANCE_CUSTOM; vec3 o = (MODEL_MATRIX * vec4(0., 0., 0., 1.)).xyz; s = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz)); q = VERTEX; no = NORMAL; if (texture(mask, (o.xz - area.xy) / area.zw).r > .5) VERTEX = vec3(0. / 1.) ; }
void fragment() {
	float age = age_of(k.r); vec3 a = wall_colour(k.g > .5 ? 2 : 0, k.r); float g = 0., r = .95;
	if (no.y > .5) { vec2 z = q.xz * s.xz + k.r * 531.; float n = texture(noise, z / 23.).r * .6 + texture(noise, z / 4.7).r * .4; a = roof_colour(k.r) * .92 * mix(1.05, .62, smoothstep(.42, .66, n)); }
	else {
		vec2 z = vec2(abs(no.x) > .5 ? q.z * s.z : q.x * s.x, q.y * s.y - 4.); vec2 f = fract(z / vec2(3., 3.15)); float d = step(.32, f.x) * step(f.x, .68) * step(.3, f.y) * step(f.y, .71) * step(0., z.y), b = smoothstep(900., 250., length(VERTEX)), n = texture(noise, (z + k.r * 91.) / 14.).r, st = texture(noise, vec2(z.x * .62 + k.r * 37., z.y * .018)).r;
		a *= mix(.86, 1.08, smoothstep(.3, .65, n)); a = mix(a, vec3(.085, .078, .066) + a * .2, smoothstep(.50, .74, st) * smoothstep(s.y - 7.5, s.y - 3.6, z.y) * (.3 + .5 * age)); a = mix(a * .88, vec3(.10, .10, .105), d * .8 * b); r = mix(.95, .35, d * b); a *= .70 + .30 * smoothstep(0., 3., z.y); g = d * step(.55, h1(floor(z.x / 3.) + floor(z.y / 3.15) * 7. + k.r * 99.));
	}
	ALBEDO = a * .92; ROUGHNESS = r; SPECULAR = .3; EMISSION = vec3(1., .7, .4) * g * night;
}
