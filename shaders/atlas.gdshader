shader_type spatial;
#include "car.gdshaderinc"
// everything on a vehicle that is not paint: the colour in the picture tells rubber, alloy, chrome and plastic apart. Motorbikes: the strongly coloured parts get another colour
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic; uniform vec3 one : source_color = vec3(0.); uniform bool bike = true; uniform float recolor = 1.; uniform float wheel = 0.; uniform float seed = 0.; varying flat vec3 c; varying flat float s; varying vec3 p; varying vec3 n;
void vertex() { vec3 q[7] = vec3[7](vec3(.02), vec3(.40, .02, .02), vec3(.03, .06, .25), vec3(.25, .26, .28), vec3(.45, .16, .02), vec3(.02), vec3(.02, .13, .10)); bool o = dot(one, vec3(1.)) > 0.; c = o ? one : q[int(INSTANCE_CUSTOM.g * 6.99)]; s = o ? seed : INSTANCE_CUSTOM.g + INSTANCE_CUSTOM.r; p = VERTEX; n = NORMAL; }
void fragment() {
	vec3 t = texture(tex, UV).rgb; float mx = max(t.r, max(t.g, t.b)), sat = (mx - min(t.r, min(t.g, t.b))) / (mx + .001), col = recolor * smoothstep(.72, .85, sat) * step(.12, mx); float w = max(wheel, step(p.y, .62) * (bike ? 1. : step(.5, abs(p.x))));
	float grey = (1. - smoothstep(.12, .28, sat)) * smoothstep(.10, .22, mx), rub = (1. - smoothstep(.05, .12, mx)), al = grey * max(w, bike ? step(p.y, .8) : 0.), d = wheel > .5 ? .18 + .5 * vn(p * 8. + s) : dust(p, normalize(n).y, s) * (bike ? .75 : 1.); d *= smoothstep(.5, 1.5, length(VERTEX));      // the driver keeps the wheel clean
	vec3 a = mix(t, c * (mx * 2.2), col); a = mix(a, vec3(.12 + .30 * mx) * vec3(1., 1., 1.02), al); a = mix(a, vec3(.022) + t * .35, rub); a = mix(a, a * .72, grey * (1. - al));
	METALLIC = al * .85 * (1. - d); ROUGHNESS = mix(mix(mix(.55, .36 + .2 * vn(p * 30.), al), .82, rub), .92, d); ROUGHNESS = mix(ROUGHNESS, .3, col * (1. - d)); CLEARCOAT = col * (1. - d); CLEARCOAT_ROUGHNESS = .08;
	ALBEDO = mix(a, DUST * .8, d * mix(.55, .38, rub)); SPECULAR = mix(.5, .25, rub);
}
