#[compute]
#version 450
// smears what moves fast on the screen, as a camera does: step 0 writes the smeared picture beside, step 1 copies it back
layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D src;
layout(set = 0, binding = 1) uniform sampler2D vel;
layout(rgba16f, set = 0, binding = 2) uniform writeonly image2D dst;
layout(push_constant) uniform P { mat4 back; vec2 size; float k; float copy; } p;      // back: from this picture to the one before
layout(set = 0, binding = 3) uniform sampler2D dep;
vec2 v_at(vec2 uv) {
	vec2 v = textureLod(vel, uv, 0.).rg; if (all(greaterThan(v, vec2(-.99)))) return v;      // things that move by themselves
	vec4 h = p.back * vec4(uv * 2. - 1., textureLod(dep, uv, 0.).r, 1.); return h.w == 0. ? vec2(0.) : h.xy / h.w * .5 + .5 - uv;      // houses and road: only the camera moves
}
void main() {
	ivec2 q = ivec2(gl_GlobalInvocationID.xy); if (any(greaterThanEqual(q, ivec2(p.size)))) return;
	vec2 uv = (vec2(q) + .5) / p.size; vec4 c = textureLod(src, uv, 0.);
	if (p.copy < .5) {
		vec2 v = v_at(uv) * p.k; float l = length(v * p.size); v *= min(1., 26. / max(l, .001));
		if (l > 1.) {
			float j = fract(52.9829189 * fract(dot(vec2(q), vec2(.06711056, .00583715)))) - .5, w = 1.; vec3 a = c.rgb;
			for (int i = -4; i <= 4; i++) { if (i == 0) continue; vec2 u = uv + v * (float(i) + j) / 9.; if (any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) continue; float s = smoothstep(.15, .7, length(v_at(u) * p.k * p.size) / l); a += min(textureLod(src, u, 0.).rgb, vec3(30.)) * s; w += s; }
			c.rgb = a / w;
		}
	}
	imageStore(dst, q, c);
}
