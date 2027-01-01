shader_type spatial;
#include "car.gdshaderinc"
// car paint: colour coat with fine metal flakes under a clear coat, dust on top; rims painted with the body become alloy
uniform vec3 one : source_color = vec3(0.); uniform bool own = false; uniform float wheel = 0.; uniform vec4 hub = vec4(9., 9., 0., 0.); uniform float seed = 0.;
varying flat vec3 c; varying flat float s; varying flat float metal; varying vec3 p; varying vec3 n;
void vertex() {
	vec3 q[10] = vec3[10](vec3(.60), vec3(.36, .37, .39), vec3(.018, .018, .022), vec3(.27, .012, .014), vec3(.015, .045, .17), vec3(.52, .49, .42), vec3(.10, .11, .12), vec3(.012, .10, .09), vec3(.58, .57, .54), vec3(.17, .13, .085)); int i = int(INSTANCE_CUSTOM.r * 9.99);
	c = own ? one : q[i]; s = own ? seed : fract(INSTANCE_CUSTOM.r * 17.3 + INSTANCE_CUSTOM.g * 5.1); float l = dot(c, vec3(.33)); metal = l > .48 || i == 3 && !own ? 0. : .55; p = VERTEX; n = NORMAL;
}
void fragment() {
	float d = dust(p, normalize(n).y, s), px = length(fwidth(p)); vec3 a = c;
	// flakes: tiny mirrors that glitter near the camera and melt into the colour further away
	vec3 cell = floor(p * 700.); float near = smoothstep(.0022, .0005, px) * metal, f = near > 0. ? h31(cell) : .5; float rim = max(wheel, hub.w > 0. && abs(p.x) > .42 ? step(min(length(p.yz - hub.zx), length(p.yz - hub.zy)), hub.w) : 0.);
	if (rim > .5) { a = vec3(.30, .305, .31); d = clamp(.25 + .5 * vn(p * 9. + s), 0., .7); METALLIC = .85 * (1. - d); ROUGHNESS = mix(.34, .85, d); CLEARCOAT = 0.; }
	else { a *= 1. + near * (f - .5) * .7; if (near > 0.) NORMAL = normalize(NORMAL + (vec3(f, h31(cell + 3.), h31(cell + 7.)) - .5) * near * .16); METALLIC = metal * (1. - d); ROUGHNESS = mix(.36, .9, d); CLEARCOAT = 1. - d; CLEARCOAT_ROUGHNESS = .04 + .25 * d; }
	ALBEDO = mix(a, DUST, d * .72); SPECULAR = .5;
}
