shader_type spatial;
#include "look.gdshaderinc"
// far houses: a box with painted windows; hidden where the detailed tile is loaded
uniform sampler2D mask : filter_nearest; uniform vec4 area; global uniform float night;
varying flat vec4 k; varying vec3 q; varying vec3 no; varying flat vec3 s;
void vertex() { k = INSTANCE_CUSTOM; vec3 o = (MODEL_MATRIX * vec4(0., 0., 0., 1.)).xyz; s = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz)); q = VERTEX; no = NORMAL; if (texture(mask, (o.xz - area.xy) / area.zw).r > .5) VERTEX = vec3(0. / 1.) ; }
void fragment() { vec3 a = wall_colour(k.g > .5 ? 2 : 0, k.r); float g = 0.; if (no.y > .5) a = vec3(.42, .39, .35) * (.75 + .5 * h1(k.r * 50.)); else { vec2 z = vec2(abs(no.x) > .5 ? q.z * s.z : q.x * s.x, q.y * s.y - 4.); vec2 f = fract(z / vec2(3., 3.15)); float d = step(.3, f.x) * step(f.x, .7) * step(.3, f.y) * step(f.y, .72) * step(0., z.y); float b = smoothstep(900., 250., length(VERTEX)); a = mix(a * .8, vec3(.06), d * .85 * b); a *= .75 + .25 * smoothstep(0., 3., z.y); g = d * step(.55, h1(floor(z.x / 3.) + floor(z.y / 3.15) * 7. + k.r * 99.)); } ALBEDO = a * .92; ROUGHNESS = .95; SPECULAR = .2; EMISSION = vec3(1., .7, .4) * g * night; }
