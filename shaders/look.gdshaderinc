// colours of the houses: the same rule for the walls and for the parts fixed to them
float h1(float x) { return fract(sin(x * 91.17) * 4375.53); }
float age_of(float seed) { return h1(seed * 255. + 21.); }        // 0 just painted, 1 never touched
vec3 wall_colour(int st, float seed) {
	float a = h1(seed * 255. + 1.), b = h1(seed * 255. + 7.3), k = .88 + .18 * b;
	if (st == 3) return mix(vec3(.50, .20, .135), vec3(.54, .26, .185), a) * (.88 + .2 * b);
	if (st == 2) return mix(vec3(.50, .215, .145), vec3(.51, .285, .20), a) * k;
	if (st == 7) return vec3(.43, .24, .165);
	if (st == 9) return vec3(.42, .40, .37);
	vec3 p[9] = vec3[9](vec3(.80, .72, .58), vec3(.78, .76, .70), vec3(.76, .60, .38), vec3(.70, .52, .42), vec3(.62, .66, .62), vec3(.80, .66, .50), vec3(.60, .58, .54), vec3(.55, .64, .70), vec3(.74, .70, .50));
	return p[int(a * 8.99)] * k * .74;
}
vec3 roof_colour(float seed) { float q = h1(seed * 255. + 11.); return q < .45 ? vec3(.27, .25, .225) : q < .7 ? vec3(.31, .26, .20) : q < .88 ? vec3(.46, .44, .40) : vec3(.33, .185, .13); }      // concrete, dusty concrete, whitewash, red mud
