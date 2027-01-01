shader_type sky;
// photographed skies, turned so that their sun stands where the light comes from, with our own sun disc and the haze of a dusty city
uniform sampler2D day : source_color, filter_linear; uniform sampler2D dusk : source_color, filter_linear; uniform sampler2D dark : source_color, filter_linear;
uniform float k_dusk = 0.; uniform float k_dark = 0.; uniform float turn = 0.; uniform float turn2 = 0.; uniform vec3 haze : source_color = vec3(.7, .66, .6); uniform float haze_k = .5; uniform float gain = 1.; uniform float cloudy = 0.; uniform float flash = 0.; uniform float sat = .8;
uniform float sun_el = .8; uniform vec3 sun_dir = vec3(0., 1., 0.); uniform vec3 sun_col = vec3(10.); uniform float moon = 0.;
vec3 pan(sampler2D t, vec3 d, float r, float el, float top) { return min(texture(t, vec2(fract(atan(d.x, -d.z) / TAU + .5 + r), .5 - el / PI)).rgb, vec3(top)); }
void sky() {
	vec3 d = EYEDIR; d.y = max(d.y, .004); d = normalize(d); float el = asin(clamp(d.y, -1., 1.)), s = clamp(sun_el, .55, 1.15);
	float ed = el < s ? el / s * .841 : .841 + (el - s) / (PI * .5 - s) * (PI * .5 - .841);      // the photographed sun stands 48 degrees high
	vec3 c = mix(pan(day, d, turn, ed, 5.), pan(dusk, d, turn2, el, 5.) * .9, k_dusk); c = mix(vec3(dot(c, vec3(.25, .6, .15))) * vec3(1.03, 1., .95), c * mix(vec3(.92, 1.04, 1.), vec3(1.), k_dusk), mix(sat, 1., k_dusk));
	vec3 night = pow(pan(dark, d, .1, el, 12.), vec3(1.7)) * vec3(.020, .024, .032) * smoothstep(.12, 1.1, el) + vec3(.0022, .0028, .0052); night += vec3(.030, .017, .008) * exp(-max(EYEDIR.y, 0.) * 5.);      // lamps of the city on the dust
	c = mix(c, night, k_dark); vec3 g = vec3(.36, .39, .43) * mix(1., .05, k_dark) * (.75 + .5 * smoothstep(-.1, .8, d.y)); c = mix(c, g + c * .06, cloudy) + flash * vec3(.8, .85, 1.);
	float h = exp(-max(EYEDIR.y, 0.) * mix(4.5, 7., k_dark)) * haze_k; if (!AT_CUBEMAP_PASS) c *= mix(gain, 1., max(k_dark, k_dusk * .8)); c = mix(c, haze, h); float a = dot(normalize(EYEDIR), sun_dir);
	c += sun_col * (1. - moon) * (pow(max(a, 0.), 14.) * .006 + pow(max(a, 0.), 350.) * .05) * (1. - k_dark);      // light scattered around the sun
	if (!AT_CUBEMAP_PASS && EYEDIR.y > -.02) c += sun_col * mix(3., 4., moon) * smoothstep(cos(.0062), cos(.0045), a);
	COLOR = c;
}
