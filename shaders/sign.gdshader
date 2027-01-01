shader_type spatial;
#include "look.gdshaderinc"
uniform sampler2D signs : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform float night;
varying flat vec2 cell; varying flat vec4 k;
void vertex() { k = INSTANCE_CUSTOM; cell = floor(vec2(h1(INSTANCE_CUSTOM.b * 13.) * 4., h1(INSTANCE_CUSTOM.b * 5. + 3.) * 32.)); if (INSTANCE_CUSTOM.g < .01) cell.x = 3.; }
void fragment() {     // printed tin and flex: bleached, dusty at the bottom, streaked from the top
	vec3 a = texture(signs, (vec2(UV.x, 1. - UV.y) + cell) / vec2(4., 32.)).rgb, e = a; vec2 g = UV * vec2(2.8, .56) + k.b * 43.; float n = texture(noise, g / 1.3).r, run = texture(noise, vec2(g.x * 1.4, g.y * .15)).r; a = mix(a, vec3(dot(a, vec3(.33))) * 1.15 + .02, .12 + .22 * h1(k.b * 77.)); a *= .62 + .36 * n; a = mix(a, vec3(.20, .165, .125), smoothstep(.50, .74, run * .7 + n * .3) * .5); a = mix(a, vec3(.36, .28, .20), smoothstep(.25, 0., min(UV.y, 1. - UV.y)) * .22);
	ALBEDO = a; ROUGHNESS = .38 + .45 * n; EMISSION = e * night * .7;
}
