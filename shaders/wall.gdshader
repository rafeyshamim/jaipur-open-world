shader_type spatial;
#include "look.gdshaderinc"
// UV = metres along the wall and above the ground floor, UV2 = wall length and house height, CUSTOM0 = style, seed, floors, flags
uniform sampler2DArray col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D signs : source_color, filter_linear_mipmap_anisotropic;
instance uniform float detail = 0.;
global uniform float night;
varying flat vec4 c; varying vec3 p;
void vertex() { c = CUSTOM0; p = VERTEX; if (abs(NORMAL.y) > .5) { TANGENT = vec3(1., 0., 0.); BINORMAL = vec3(0., 0., 1.); } else { TANGENT = normalize(cross(vec3(0., 1., 0.), NORMAL)); BINORMAL = vec3(0., -1., 0.); } }
float bx(vec2 q, vec2 h) { vec2 d = abs(q) - h; return max(d.x, d.y); }
void fragment() {
	int st = int(c.r * 255. + .5), fl = int(c.a * 255. + .5); float seed = c.g, floors = max(1., c.b * 255.), L = UV2.x, H = UV2.y; vec2 w = UV; float n = texture(noise, vec2(w.x + seed * 37., w.y) / 14.).r, n2 = texture(noise, (w + seed * 13.) / 3.).r; vec3 a; float r = .9, m = 0., glow = 0.; vec3 em = vec3(0.); vec3 nn;
	if (st == 6) {
		a = texture(col, vec3(p.xz / 3., 3.)).rgb * vec3(1.02, .97, .9); nn = texture(nrm, vec3(p.xz / 3., 3.)).rgb; a = mix(vec3(dot(a, vec3(.33))), a, .35) * vec3(.98, .95, .9); a = mix(a, a * vec3(.72, .69, .66), smoothstep(.3, .8, texture(noise, p.xz / 23.).r));
		if ((fl & 2) > 0) { a = texture(col, vec3(p.xz / 2., 7.)).rgb * mix(vec3(.7, .75, .8), vec3(.75, .5, .38), h1(seed)); nn = texture(nrm, vec3(p.xz / 2., 7.)).rgb; m = .3; r = .6; }
	} else if (st == 9) { a = texture(col, vec3((w + p.xz) / 3., 3.)).rgb * mix(.5, 1.1, seed); nn = texture(nrm, vec3(w / 3., 3.)).rgb; if (seed < .3) { a = vec3(.25, .2, .17); m = .8; r = .45; } }
	else {
		vec3 base = wall_colour(st, seed); if ((fl & 4) > 0) { float q = h1(seed * 255. + 3.); base = st == 3 || st == 2 ? mix(vec3(.80, .72, .62), base * .9, .35) : q < .45 ? vec3(.80, .77, .71) : q < .7 ? base * .55 : q < .85 ? vec3(.52, .24, .16) : vec3(.36, .40, .43); } float lay = st == 7 ? 11. : st == 3 || st == 2 ? 2. : st == 5 ? 4. : seed < .12 ? 4. : seed < .5 ? 0. : 1.; vec3 t = texture(col, vec3(w / 3., lay)).rgb; float lum = dot(t, vec3(.33)); nn = texture(nrm, vec3(w / 3., lay)).rgb;
		a = lay == 4. && st != 5 ? t * mix(vec3(1.), base, .35) : base * mix(.62, 1.25, smoothstep(.08, .75, lum));
		if (st == 5) a = mix(t, texture(col, vec3(w / 2., 7.)).rgb * vec3(.7, .78, .85), step(.5, h1(seed * 9.)));
		a = mix(a, a * vec3(.68, .63, .59), smoothstep(.35, .95, n * .7 + n2 * .35) * .6); a *= .88 + .24 * n2; a *= mix(.62, 1., smoothstep(-.2, .9 + n * .8, w.y)); float drip = texture(noise, vec2(w.x / 2., w.y / 40.) + seed).r; a *= mix(1., .55, smoothstep(.55, .8, drip) * smoothstep(H - 3.5, H + .8, w.y));
		if (st == 7) { if (w.y > H - .9 && c.a > 0. && fract(w.x / 1.1) > .62) { discard; } a = mix(a, vec3(.72, .66, .58), (1. - step(.05, abs(w.y - H + 1.05))) * .7); }
		else if (w.y > 0. && w.y < H && L > 1.7 && st != 5) {
			float fh = H / floors, bays = max(1., floor(L / 3. + .5)), bw = L / bays; vec2 id = floor(vec2(w.x / bw, w.y / fh)); vec2 q = vec2(fract(w.x / bw) - .5, fract(w.y / fh)) * vec2(bw, fh); vec2 sc = vec2(bw / 3., fh / 3.15); float hh = h1(id.x * 3.1 + id.y * 17.7 + seed * 99.);
			vec3 trim = vec3(.75, .70, .62); bool pinkish = st == 2 || st == 3;
			if (pinkish) { float ln = min(min(abs(q.y - .12), abs(q.y - fh + .16)), abs(abs(q.x) - bw * .5 + .09)); a = mix(a, trim, (1. - smoothstep(.018, .03, ln)) * (st == 3 ? .85 : .5)); vec2 z = vec2(abs(q.x), q.y - 2.72 * sc.y); float fw = length(z - vec2(.0, .0)); float pet = .10 + .05 * cos(atan(z.y, z.x) * 6.); a = mix(a, trim, (1. - smoothstep(pet, pet + .012, fw)) * (st == 3 ? .8 : 0.)); }
			else { a = mix(a, trim * .9, (1. - smoothstep(.10, .12, abs(q.y - .02))) * .35); }
			if (id.y < .5 && (fl & 2) > 0) {
				vec2 z = q / sc; if (abs(z.x) < 1.25 && z.y < 2.45) { if (detail > .5) discard; if (hh < .5) { a = vec3(.33, .36, .38) * (.8 + .2 * sin(z.y * 60.)); m = .5; r = .5; } else { a = vec3(.05, .04, .035) + .12 * vec3(h1(floor(z.x * 5.) + 3. * hh), h1(floor(z.x * 5.) + 5.), h1(floor(z.y * 5.) + 9. * hh)); glow = .8; } }
				else if (z.y > 2.5 && z.y < 3.06 && abs(z.x) < 1.4) { a = vec3(.7); vec2 cell = floor(vec2(h1(seed * 7. + id.x) * 4., h1(seed * 3. + id.x * 5.) * 32.)); a = texture(signs, (vec2((z.x + 1.4) / 2.8, (3.06 - z.y) / .56) + cell) / vec2(4., 32.)).rgb; glow = .25; }
			} else {
				float ww = .525 + (st == 4 ? .35 : 0.); vec2 z = q / sc - vec2(0., 1.6); float d = bx(z, vec2(ww, .65)); bool noface = (fl & 1) == 0; float skip = noface ? .45 : 0.;
				if (hh > skip) {
					a = mix(a, a * .45, (1. - smoothstep(0., .5, z.y > 0. ? 9. : bx(z - vec2(0., -1.0), vec2(ww, .3)))) * .5 * n);
					if (d < .09) { a = trim * .85; r = .7; } if (d < 0.) { vec2 g = z / vec2(ww, .65); vec3 V = normalize((INV_VIEW_MATRIX * vec4(VERTEX, 0.)).xyz); float mull = min(abs(g.x), abs(abs(g.x) - 1.)) * ww; a = vec3(.045, .042, .04) + .05 * step(.6, h1(floor(g.x * 2. + 3.) + hh * 31.)) * vec3(.7, .5, .3); r = .12; if (mull < .03 || abs(z.y - .26) < .025) { a = vec3(.13, .08, .05); r = .6; } glow = step(.55, h1(hh * 77. + seed)) * step(.03, mull) * mix(.3, 1., smoothstep(-.65, .65, z.y)) * mix(1., .4, smoothstep(.35, .55, abs(g.x)) * step(.5, h1(hh * 5.))); nn = vec3(.5, .5, 1.); }
				}
			}
		} else if (w.y >= H && st != 5) { a = mix(a, vec3(.72, .66, .58), (1. - smoothstep(.05, .07, abs(w.y - H - .85))) * .6); if (st == 3 || st == 2) { float s = abs(fract(w.x / .9) - .5); a *= mix(1., .55, step(.36, s) * step(H + .2, w.y) * step(w.y, H + .7)); } }
	}
	ALBEDO = clamp(a, 0., .9); ROUGHNESS = r; METALLIC = m; SPECULAR = .35; NORMAL_MAP = nn; NORMAL_MAP_DEPTH = .7; EMISSION = mix(vec3(1., .62, .30), vec3(1., .84, .6), h1(floor(UV.x / 3.) + seed * 9.)) * glow * night * .9;
}
