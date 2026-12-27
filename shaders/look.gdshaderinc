// colours of the houses: the same rule for the walls and for the parts fixed to them
float h1(float x) { return fract(sin(x * 91.17) * 4375.53); }
vec3 wall_colour(int st, float seed) {
	float a = h1(seed * 255. + 1.), b = h1(seed * 255. + 7.3), k = .9 + .16 * b;
	if (st == 3) return vec3(.60, .255, .165) * (.95 + .1 * a);
	if (st == 2) return mix(vec3(.62, .29, .19), vec3(.70, .42, .30), a) * k;
	if (st == 7) return vec3(.55, .27, .18);
	if (st == 9) return vec3(.42, .40, .37);
	vec3 p[9] = vec3[9](vec3(.80, .72, .58), vec3(.78, .76, .70), vec3(.76, .60, .38), vec3(.70, .52, .42), vec3(.62, .66, .62), vec3(.80, .66, .50), vec3(.60, .58, .54), vec3(.55, .64, .70), vec3(.74, .70, .50));
	return p[int(a * 8.99)] * k;
}
