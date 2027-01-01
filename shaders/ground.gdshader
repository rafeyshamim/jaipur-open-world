shader_type spatial;
// every ground surface of a tile in one draw: CUSTOM0 = surface, grass, rock (kerb: 1 at the top), town
#include "earth.gdshaderinc"
uniform sampler2DArray col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray col2 : source_color, filter_linear_mipmap, repeat_enable;   // the same pictures for the second layers: a cheaper filter
uniform sampler2DArray nrm : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2DArray arm : filter_linear_mipmap, repeat_enable;   // AO, roughness
uniform sampler2DArray road : filter_linear, repeat_disable;        // x: metres to the edge of the road / 16, y: grass
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform float wet;
instance uniform float slot = -1.;
varying vec4 c; varying vec3 p; varying vec2 t0;
void vertex() { c = CUSTOM0; p = VERTEX; t0 = VERTEX.xz; p.xz += mod(MODEL_MATRIX[3].xz, 1024.); bool up = NORMAL.y > .4; TANGENT = up ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), NORMAL)); BINORMAL = up ? vec3(0., 0., 1.) : vec3(0., -1., 0.); }
vec2 rot(vec2 w) { return vec2(w.x * .819 - w.y * .574, w.x * .574 + w.y * .819); }
vec3 tx(vec2 uv, float l) { return texture(col, vec3(uv, l)).rgb; }
vec3 tx2(vec2 uv, float l, float k) { return mix(tx(uv, l), texture(col2, vec3(rot(uv) * .61 + .37, l)).rgb, k); }   // the same picture turned and larger, so that it never repeats
float ns(vec2 uv) { return texture(noise, uv).r; }
float hash(vec2 q) { return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
void fragment() {
	int m = int(c.r * 255. + .5); vec2 w = p.xz; float dist = length(VERTEX), n = ns(w / 64.), n2 = ns(w / 8. + .3), n3 = ns(w / 1.9 + .7), far = smoothstep(25., 160., dist), near = 1. - smoothstep(3., 14., dist), brk = smoothstep(.42, .58, n2 * .6 + n * .4);
	vec3 a, nn = vec3(.5, .5, 1.); float r = .9, ao = 1., d = 1., sp = .4; vec2 u = w / 2.; float l = float(m), dust = 0.;
	if (m == 0 || m == 6) {
		vec4 e = earth_mix(noise, w, dist * .02); float t = m == 0 ? smoothstep(.25, .6, c.a + (n - .5) * .5) : 0., k = m == 0 ? smoothstep(.3, .7, c.b + (n2 - .5) * .5) : 0., g = m == 6 ? 1. : smoothstep(.12, .5, c.g + (n2 - .5) * .5) * (1. - t);
		vec3 soil = tx2(u, 0., brk) * vec3(.68, .92, 1.2); soil = mix(soil, tx(w / 4., 4.) * vec3(.82, .68, .53), clamp(.15 + 1.1 * (n2 - .3), 0., .85)) * (.66 + .4 * n3); vec3 ar = texture(arm, vec3(u, 0.)).rgb;
		vec3 lg = tx2(w / 2., 6., brk * .8); float lum = dot(lg, vec3(.33)) / .22; lum = mix(lum, 1., far * .6); vec3 turf = mix(STRAW, GREEN, clamp(e.x * .85 + (n3 - .5) * .5, 0., 1.)) * lum; turf = mix(turf, lg * vec3(.85, .8, .7), .25);
		float bare = clamp(e.y + (n3 - .5) * .9 * e.y + (1. - g), 0., 1.); a = mix(turf, soil, smoothstep(.25, .75, bare)) * e.z;
		if (k > .003) { a = mix(a, mix(tx(w / 8., 13.), tx(w / 53., 13.), far * .7), k * (1. - t)); }
		if (t > .003) { a = mix(a, mix(tx2(w / 4., 5., brk) * 1.7, soil, .45 + .4 * n2) * vec3(.9, .85, .79), t * .8); }
		nn = texture(nrm, k > .5 ? vec3(w / 8., 13.) : bare > .5 ? vec3(u, 0.) : vec3(u, 6.)).rgb; ao = ar.r; r = .95; d = .9; sp = .2;
	} else if (m == 1 || m == 9 || m == 12 || m == 2) {
		float edge = slot < 0. ? 3. : texture(road, vec3(t0 / 256., slot)).r * 16. - .5, lane = m == 2 ? 1. : 0.; u = w / 3.;
		vec3 g1 = tx2(u, 1., brk); vec3 g2 = texture(col2, vec3(rot(w) / 5., 9.)).rgb * .5; a = mix(g1, g2, .25 + .35 * n); vec3 ar = texture(arm, vec3(u, 1.)).rgb; nn = texture(nrm, vec3(u, 1.)).rgb; r = ar.g * 1.08; ao = ar.r;
		if (m == 2) { vec3 g3 = tx2(w / 3.3, 2., brk) * vec3(1.35, 1.75, 2.1); a = mix(a, g3, smoothstep(.35, .65, n) * .7); }
		a = mix(vec3(dot(a, vec3(.33))), a, .6) * vec3(1.04, 1., .93) * (.72 + .5 * n);
		// newer tar: square patches with a sealed rim
		vec2 q = rot(w) / vec2(9., 6.), id = floor(q); vec2 f = (fract(q) - .5) * vec2(9., 6.) + (vec2(n3, n2) - .5) * .12; float h = hash(id); vec2 hs = vec2(.7 + 3. * hash(id + 3.), .5 + 2. * hash(id + 7.)); float box = max(abs(f.x) - hs.x, abs(f.y) - hs.y);
		if (h > .72) { float in_ = smoothstep(.04, -.04, box); a = mix(a, vec3(.034, .033, .032) * (.75 + .5 * n3) + g1 * .2, in_ * .85); r = mix(r, .72, in_); a *= 1. - .45 * smoothstep(.05, .0, abs(box)); }
		// cracks, wheel tracks, oil in the middle of the lane, sand from the edges
		float cr = dist > 45. ? 0. : (1. - smoothstep(.002, .012, abs(ns(rot(w) / 17.) - .5))) * smoothstep(.45, .6, ns(w / 29. + .1)); cr *= smoothstep(.35, .6, n2) - smoothstep(.35, .6, n2) * smoothstep(10., 45., dist); a *= 1. - .4 * cr;
		float lp = mod(max(edge, 0.), 3.5) - 1.75, tr = smoothstep(.55, .1, abs(abs(lp) - .8)) * smoothstep(.3, 1., edge) * (.5 + n2); a *= 1. - .27 * tr; r -= .09 * tr;
		float oil = smoothstep(.70, .80, ns(w / 3.7 + .5)) * smoothstep(.7, .1, abs(lp)); a *= 1. - .55 * oil; r -= .22 * oil;
		dust = smoothstep(1.15, -.05, edge + (n2 - .5) * 2.4 + (n3 - .5) * 1.4) * .94 + smoothstep(.6, .85, n2 * .7 + n3 * .3) * .22; dust = min(dust + .06 + lane * .10, .96) * (1. - .5 * tr); d = 1.5; sp = .35;
		if (m == 9 || m == 12) { float wear = smoothstep(.30, .52, n2 * .35 + n3 * .3 + ns(w * 1.7) * .35 - .10 * tr) * (.55 + .45 * smoothstep(.5, .8, ar.r)); a = mix(a, (m == 9 ? vec3(.56, .54, .49) : vec3(.58, .38, .07)) * (.7 + .4 * n3), wear * .85); r = mix(r, .6, wear); dust *= .55; }
	} else if (m == 5) {
		vec2 k = vec2(w.x + w.y, p.y); float top = c.b, s1 = ns(k / vec2(1.1, .6)), s2 = ns(k * 2.3); a = tx(k / 1.5, 5.) * 2.6 * vec3(1., .94, .85); nn = texture(nrm, vec3(k / .9, 5.)).rgb;
		vec3 q = c.a > .5 ? (c.g > .5 ? vec3(.52, .35, .05) : vec3(.07)) : (c.g > .5 ? vec3(.46, .44, .40) : vec3(.075)); float paint = smoothstep(.70, .40, s1 * .45 + s2 * .55 + .16 * smoothstep(.75, 1., top) + .10 * smoothstep(.35, .0, top));
		a = mix(a, q, paint * .72) * (.75 + .5 * s2); dust = .22 + .6 * smoothstep(.75, .1, top + (s1 - .5) * .7); r = .93; sp = .25; ao = .55 + .45 * top; u = k;
	} else {
		a = tx2(u, l, m == 3 || m == 10 ? 0. : brk); vec3 ar = texture(arm, vec3(u, l)).rgb; nn = texture(nrm, vec3(u, l)).rgb; ao = ar.r; r = ar.g; d = 1.4; a *= .75 + .5 * n;
		if (m == 3) { a = mix(a, tx(u, 15.) * 1.3, .35 * brk) * vec3(1., .93, .86); a *= .68 + .32 * n3; dust = .08 + .34 * smoothstep(.5, .75, n2 * .5 + n * .2 + n3 * .3) + .4 * smoothstep(.80, .66, ar.r); float st = smoothstep(.73, .80, ns(w / 2.7 + .15)); a *= mix(vec3(1.), vec3(.55, .42, .38), st * .7); }
		else if (m == 10) { a *= vec3(1.1, 1.12, 1.12); dust = .2 + .4 * smoothstep(.45, .7, n2); }
	}
	// fine grain close to the eye
	if (near > .01) { vec3 fn = texture(nrm, vec3(rot(u) * 5.3, m == 5 ? 5. : 1.)).rgb; nn.xy += (fn.xy - .5) * .8 * near; a *= 1. + (ns(rot(w) * 3.1) - .5) * .35 * near; }
	if (m != 0 && m != 6) { vec3 grit = texture(col2, vec3(w / 1.6, 4.)).rgb / vec3(.429, .373, .31); a = mix(a, DUST * .86 * (.72 + .5 * n3) * mix(vec3(1.), grit * grit, .8 * (1. - far)), dust); }
	 r = mix(r, .96, dust); nn = mix(nn, vec3(.5, .5, 1.), dust * .55); ao = mix(ao, 1., dust * .5); a *= mix(1., ao, .45);
	float puddle = wet * smoothstep(.55, .7, n) * step(.95, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz).y); a *= mix(1., .55, wet * .8);
	ALBEDO = a; ROUGHNESS = mix(mix(r, .55, wet), .04, puddle); SPECULAR = sp; AO = mix(ao, 1., far); NORMAL_MAP = mix(nn, vec3(.5, .5, 1.), puddle); NORMAL_MAP_DEPTH = d * (1. - far);
}
