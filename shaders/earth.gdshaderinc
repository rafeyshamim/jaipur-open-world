// how the open ground is mixed (the same rule for the ground and for the grass on it): x = green, y = bare earth, z = light and dark, w = clumps
vec4 earth_mix(sampler2D ns, vec2 w, float lod) {
	float a = textureLod(ns, w / 151., lod).r, b = textureLod(ns, w / 43. + .4, lod).r, d = textureLod(ns, w / 11. + .2, lod).r;
	return vec4(smoothstep(.46, .66, a * .45 + b * .35 + d * .2), smoothstep(.54, .66, (1. - b) * .5 + d * .32 + (1. - a) * .18), .72 + .56 * (a * .4 + d * .6), d);
}
const vec3 STRAW = vec3(.29, .225, .115); const vec3 GREEN = vec3(.115, .145, .045); const vec3 DUST = vec3(.335, .262, .182);
