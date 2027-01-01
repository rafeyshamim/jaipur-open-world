shader_type spatial;
#include "look.gdshaderinc"
// UV = metres along the wall and above the ground floor, UV2 = wall length and house height, CUSTOM0 = style, seed, floors, flags
uniform sampler2DArray col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray arm : hint_default_white, filter_linear_mipmap, repeat_enable;      // shade, roughness, metal
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D signs : source_color, filter_linear_mipmap_anisotropic;
instance uniform float detail = 0.;
global uniform float night;
varying flat vec4 c; varying vec3 p;
void vertex() { c = CUSTOM0; p = VERTEX; if (abs(NORMAL.y) > .5) { TANGENT = vec3(1., 0., 0.); BINORMAL = vec3(0., 0., 1.); } else { TANGENT = normalize(cross(vec3(0., 1., 0.), NORMAL)); BINORMAL = vec3(0., -1., 0.); } }
float bx(vec2 q, vec2 h) { vec2 d = abs(q) - h; return max(d.x, d.y); }
float ns(vec2 q) { return texture(noise, q).r; }
float line(float d, float w) { float f = fwidth(d); return (1. - smoothstep(w, w + max(f, .012), d)) * min(1., w * 2. / max(f, .0001)); }     // stays thin far away, does not flicker
void fragment() {
	int st = int(c.r * 255. + .5), fl = int(c.a * 255. + .5); float seed = c.g, floors = max(1., c.b * 255.), L = UV2.x, H = UV2.y, age = age_of(seed), dist = length(VERTEX), close = 1. - smoothstep(18., 34., dist); vec2 w = UV, wo = w + vec2(seed * 37., seed * 91.);
	float n = ns(wo / 14.), n2 = ns(wo / 3.1), n3 = ns(wo.yx / .83); vec3 a; float r = .9, m = 0., glow = 0., ao = 1., spec = .3; vec3 nn, em = vec3(0.);
	if (st == 6) {                                    // flat roof: concrete, whitewash or red mud plaster; dried puddles, tar patches, dust
		vec2 g = p.xz + seed * 53.; n = ns(g / 23.); n2 = ns(g / 4.7); n3 = ns(g.yx / .9); float kind = h1(seed * 255. + 11.), lay = kind < .7 ? 3. : 12.;
		vec3 t = texture(col, vec3(g / 3., lay)).rgb; vec3 f = texture(arm, vec3(g / 3., lay)).rgb; nn = texture(nrm, vec3(g / 3., lay)).rgb; float lum = dot(t, vec3(.33)); vec3 base = roof_colour(seed); a = base * mix(.6, 1.25, smoothstep(.08, .75, lum));
		if (kind >= .7 && kind < .88) a = mix(a, vec3(.27, .25, .22) * (.7 + .6 * lum), smoothstep(.47, .56, n2 * .7 + n3 * .3 + age * .08));          // whitewash walked off
		float pud = n * .6 + n2 * .4; a *= mix(1., .62, smoothstep(.50, .66, pud)); a *= 1. - .3 * (1. - smoothstep(.0, .012, abs(pud - .55))); a = mix(a, vec3(.35, .28, .195), smoothstep(.52, .35, n2 * .6 + n * .4) * .45);
		vec2 cl = floor(g / vec2(5.3, 4.1)); vec2 cq = (fract(g / vec2(5.3, 4.1)) - .5) * vec2(5.3, 4.1); float hp = h1(cl.x * 3.7 + cl.y * 11.3 + seed * 77.); float pa = 1. - smoothstep(0., .05, bx(cq + (n3 - .5) * .25, vec2(.7 + 1.5 * h1(hp * 9.), .5 + 1.2 * h1(hp * 5.)))); if (hp < .16) { a = mix(a, vec3(.10, .095, .09) + .06 * n3, pa * .85); f.g = mix(f.g, .55, pa); }
		r = clamp(f.g + .1, .5, 1.); ao = f.r;
		if ((fl & 2) > 0) { a = texture(col, vec3(p.xz / 2., 7.)).rgb * mix(vec3(.7, .75, .8), vec3(.75, .5, .38), h1(seed)); nn = texture(nrm, vec3(p.xz / 2., 7.)).rgb; float ru = smoothstep(.48, .62, n2 * .6 + n * .4); a = mix(a, vec3(.27, .115, .05) * (.6 + .8 * n3), ru * .8); m = .6 * (1. - ru); r = mix(.45, .9, ru); }
	} else if (st == 9) {
		vec2 g = (w + p.xz) / 3.; a = texture(col, vec3(g, 3.)).rgb * mix(.5, 1.1, seed) * mix(.65, 1.1, n2); nn = texture(nrm, vec3(w / 3., 3.)).rgb; if (seed < .3) { float ru = smoothstep(.5, .6, n3 * .5 + n * .5); a = mix(vec3(.25, .22, .20), vec3(.26, .11, .05), ru); m = .8 * (1. - ru); r = mix(.4, .9, ru); }
	} else {
		bool pinkish = st == 2 || st == 3, old = pinkish || st == 7; vec3 base = wall_colour(st, seed); bool back = (fl & 4) > 0; if (back) { float q = h1(seed * 255. + 3.); base = pinkish ? mix(vec3(.46, .36, .28), base * .9, .5) : q < .45 ? vec3(.58, .55, .50) : q < .7 ? base * .55 : q < .85 ? vec3(.52, .24, .16) : vec3(.36, .40, .43); }
		float lay = st == 7 ? 11. : pinkish ? (seed < .5 ? 2. : 0.) : st == 5 ? 4. : seed < .12 ? 4. : seed < .5 ? 0. : 1.; vec2 tv = vec2(wo.x, w.y) / 2.7 + (n - .5) * .12;      // the bend hides the repeat
		vec3 t = texture(col, vec3(tv, lay)).rgb, f = texture(arm, vec3(tv, lay)).rgb; float lum = dot(t, vec3(.33)); nn = texture(nrm, vec3(tv, lay)).rgb; ao = mix(1., f.r, .8); r = clamp(f.g * .5 + .5, .72, 1.);
		vec3 up = vec3(0.); vec2 fx = dFdx(w) * 1.31, fy = dFdy(w) * 1.31; if (close > 0.) up.xy = (textureGrad(nrm, vec3(wo * 1.31, 13.), fx, fy).xy - .5) * close;                              // fine grain close by
		a = lay == 4. && st != 5 ? t * mix(vec3(1.), base, .35) : base * mix(.55, 1.2, smoothstep(.08, .75, lum));
		if (st == 5) a = mix(t, texture(col, vec3(w / 2., 7.)).rgb * vec3(.7, .78, .85), step(.5, h1(seed * 9.)));
		// years of sun, new paint over old
		float big = n * .65 + n2 * .35; float sat = dot(a, vec3(.33)); a = mix(a, mix(vec3(sat), a, .72) * 1.12, smoothstep(.42, .68, big) * (.3 + .6 * age)); a = mix(a, a * vec3(.68, .62, .58), smoothstep(.54, .30, big) * (.5 + .45 * age));
		vec2 rq = vec2(w.x - L * h1(seed * 31.), w.y - 1.1 - H * .5 * h1(seed * 17.)); float rep = 1. - smoothstep(0., .06, bx(rq + (n3 - .5) * .3, vec2(1.2 + 1.8 * h1(seed * 3.), .7 + h1(seed * 5.)))); if (st != 5 && st != 7) a = mix(a, a * mix(vec3(1.18, 1.12, 1.08), vec3(.80, .84, .86), step(.5, h1(seed * 41.))), rep * .7);
		if (H - w.y > -1.2 || st == 7) {
			// peeled paint: a pale older coat, below it the raw plaster, then brick
			float low = smoothstep(2.4, .1, w.y) * .10, hi = smoothstep(H - .9, H + .6, w.y) * .06; float pe = n * .42 + n2 * .40 + n3 * .18 + low + hi - mix(.76, .605, age * age), pg = fwidth(pe) + .004; 
			if (st != 5 && pe > -pg) {
				float k1 = smoothstep(-pg, pg, pe), k2 = smoothstep(.026 - pg, .026 + pg, pe), k3 = smoothstep(.075 - pg, .075 + pg, pe); vec3 und = pinkish ? vec3(.48, .385, .30) : vec3(.48, .45, .39); a = mix(a, und * (.65 + .6 * lum), k1 * .85); a = mix(a, vec3(.31, .26, .21) * (.6 + .8 * n3), k2);
				if (k3 > 0. && age > .35) { vec2 bv = w / 1.6; vec3 br = textureLod(col, vec3(bv, 14.), dist * .12).rgb, bn = textureLod(nrm, vec3(bv, 14.), dist * .12).rgb; a = mix(a, br * vec3(1.7, 1.35, 1.1) + .02, k3); nn = mix(nn, bn, k3); ao *= mix(1., .7, k3); }
				float rim = (1. - smoothstep(0., .012 + pg, abs(pe))) * close; a *= 1. - .45 * rim; up.y += rim * .25; r = mix(r, .97, k1);
			}
			// hairline cracks
			if (close > 0.) a *= 1. - .55 * (1. - smoothstep(0., .0022, abs(textureLod(noise, wo / 6.3 + (n3 - .5) * .012, dist * .04).r - .5))) * smoothstep(.45, .6, n2) * close * (.3 + .7 * age);
		}
		// rain: black streaks under the ledges and below the roof edge
		float fh = H / floors, st1 = ns(vec2(wo.x * .62, w.y * .018 + seed)), st2 = ns(vec2(wo.x * 1.9, w.y * .03)), dr = smoothstep(.48, .74, st1 * .6 + st2 * .4), under = fract(w.y / fh) * fh; float runs = dr * (smoothstep(H - 2.6, H + .9, w.y) * 1. + (w.y < H ? smoothstep(fh - 1.7, fh - .05, under) * .55 : 0.)) * (.5 + .6 * age); vec3 mould = vec3(.085, .078, .066); a = mix(a, mould + a * .16, clamp(runs, 0., .85));
		if (w.y > H) a = mix(a, mould + a * .2, smoothstep(H + .1, H + 1.05, w.y + (n3 - .5) * .5) * smoothstep(.38, .62, n2 * .6 + st2 * .4) * (.35 + .6 * age));
		// the ground: rising damp with a salt edge, splashed dust, soot, betel spit
		float dh = .25 + 1.3 * n * (.4 + age), dq = w.y + (n3 - .5) * .35; float damp = 1. - smoothstep(dh - .12, dh + .05, dq); a = mix(a, a * vec3(.60, .56, .53), damp * .75); a = mix(a, vec3(.55, .51, .46), (1. - smoothstep(0., .07, abs(dq - dh - .03))) * .28 * smoothstep(.4, .6, n2)); a = mix(a, vec3(.40, .285, .185), smoothstep(.75, 0., w.y + (n2 - .5) * .6) * .62); r = mix(r, .97, damp * .5);
		if (old) { a *= 1. - .30 * smoothstep(2.3, 1.2, w.y) * smoothstep(.42, .66, big); float sp = smoothstep(.66, .72, ns(wo * vec2(1.35, .9)) + .08 * n3) * smoothstep(1.25, .7, w.y) * smoothstep(.05, .2, w.y) * step(.35, h1(seed * 255. + floor(w.x / 4.) * 3.3)); a = mix(a, vec3(.20, .035, .02), sp * .75); }
		ao *= mix(.5, 1., smoothstep(-.05, .55, w.y)); if (w.x > 0. && L > 1.7) ao *= mix(.80, 1., smoothstep(0., .35, min(w.x, L - w.x)));
		if (st == 7) { if (w.y > H - .9 && c.a > 0. && fract(w.x / 1.1) > .62) { discard; } a = mix(a, vec3(.56, .50, .43), (1. - step(.05, abs(w.y - H + 1.05))) * .7); }
		else if (w.y > 0. && w.y < H && L > 1.7 && st != 5) {
			float bays = max(1., floor(L / 3. + .5)), bw = L / bays; vec2 id = floor(vec2(w.x / bw, w.y / fh)); vec2 q = vec2(fract(w.x / bw) - .5, fract(w.y / fh)) * vec2(bw, fh); vec2 sc = vec2(bw / 3., fh / 3.15); float hh = h1(id.x * 3.1 + id.y * 17.7 + seed * 99.);
			vec3 trim = vec3(.60, .55, .47) * (.72 + .5 * n3); float worn = 1. - .75 * smoothstep(.48, .66, n2 * .5 + n3 * .5 + age * .06), hand = (n2 - .5) * .035 + (n3 - .5) * .012; ao *= mix(.62, 1., smoothstep(0., .5, fh - q.y));
			if (pinkish) { float ln = min(min(abs(q.y - .12 + hand), abs(q.y - fh + .16 + hand)), abs(abs(q.x + hand) - bw * .5 + .09)); a = mix(a, trim, line(ln, .02 + .012 * (n3 - .5)) * (st == 3 ? .85 : .5) * worn); vec2 z = vec2(abs(q.x), q.y - 2.72 * sc.y); float fw = length(z) + hand * .5; float pet = .10 + .05 * cos(atan(z.y, z.x) * 6.); a = mix(a, trim, (1. - smoothstep(pet, pet + .012, fw)) * (st == 3 ? .8 : 0.) * worn); }
			else { a = mix(a, trim * .9, (1. - smoothstep(.10, .12, abs(q.y - .02))) * .35); }
			if (id.y < .5 && (fl & 2) > 0) {
				vec2 z = q / sc; if (abs(z.x) < 1.25 && z.y < 2.45) { if (detail > .5) discard; if (hh < .5) { a = vec3(.33, .36, .38) * (.8 + .2 * sin(z.y * 60.)) * (.6 + .6 * n2); m = .5; r = .5; } else { a = vec3(.05, .04, .035) + .12 * vec3(h1(floor(z.x * 5.) + 3. * hh), h1(floor(z.x * 5.) + 5.), h1(floor(z.y * 5.) + 9. * hh)); glow = .8; } }
				else if (z.y > 2.5 && z.y < 3.06 && abs(z.x) < 1.4) { vec2 cell = floor(vec2(h1(seed * 7. + id.x) * 4., h1(seed * 3. + id.x * 5.) * 32.)); a = texture(signs, (vec2((z.x + 1.4) / 2.8, (3.06 - z.y) / .56) + cell) / vec2(4., 32.)).rgb * (.65 + .5 * n2); glow = .25; r = .55; up = vec3(0.); }
			} else {
				float ww = .525 + (st == 4 ? .35 : 0.); vec2 hs = vec2(ww, .65), z = q / sc - vec2(0., 1.6); float d = bx(z, hs); float skip = (fl & 1) == 0 ? .45 : 0.;
				if (hh > skip) {
					float sill = z.y + .74; if (sill < 0. && abs(z.x) < ww + .12) a = mix(a, mould + a * .2, exp(sill * 1.5) * smoothstep(.40, .70, st2 * .6 + st1 * .2 + .2 * smoothstep(ww - .25, ww + .05, abs(z.x))) * (.4 + .5 * age));      // dirt that runs from the ends of the sill
					ao *= mix(.55, 1., smoothstep(.06, .32, bx(z + vec2(0., .07), hs)));
					if (d < .09) {
						a = trim; r = .75; ao = mix(.75, 1., smoothstep(0., .03, d)); up.xy *= .5; float ed = smoothstep(.055, .09, d); if (abs(z.x) - ww > abs(z.y) - .65) up.x += ed * .3 * sign(z.x); else up.y += ed * .3 * sign(z.y);
						if (d < 0.) {
							// look into the opening: the pane lies 16 cm behind the wall
							float sx = sign(dot(dFdx(VERTEX), TANGENT) * dFdx(UV.x) + dot(dFdy(VERTEX), TANGENT) * dFdy(UV.x)); vec3 vd = vec3(-dot(VIEW, TANGENT) * sx, dot(VIEW, BINORMAL), max(.12, dot(VIEW, NORMAL))); vec2 go = vd.xy / vd.z / sc; vec2 z2 = z + go * .16, z1 = z + go * .07; float d2 = bx(z2, hs); nn = vec3(.5, .5, 1.); up = vec3(0.);
							if (d2 > 0.) { bool side = abs(z2.x) - ww > abs(z2.y) - .65; ao = side ? .45 : z2.y > 0. ? .28 : .8; a = mix(base * .8, trim, .4) * (.7 + .5 * n3); r = .9; if (!side) up.y = z2.y > 0. ? .45 : -.45; else up.x = -.45 * sign(z2.x) * sx; }
							else {
								vec2 g2 = z2 / hs; float mull = min(abs(g2.x), abs(abs(g2.x) - 1.)) * ww, sh = smoothstep(0., .5, .65 - z2.y) * smoothstep(0., .18, ww - abs(z2.x)); float kind = h1(hh * 53. + seed * 7.); ao = mix(.35, 1., sh); vec3 wood = kind < .5 ? vec3(.12, .07, .04) : kind < .75 ? vec3(.07, .17, .14) : vec3(.10, .17, .25); wood *= .6 + .8 * n3;
								if (kind > .62 && kind < .80) { float sl = fract(z2.y * 16.); a = wood * (.45 + .75 * sl); up.y = (sl - .5) * .5; if (mull < .045 || abs(abs(z2.y) - .61) < .04) a = wood * 1.1; r = .8; }         // closed wooden shutters
								else if (mull < .03 || abs(z2.y - .26) < .025) { a = wood * 1.2; r = .6; }
								else { float pn = floor(g2.x * 2. + 3.) + hh * 31. + step(.26, z2.y) * 7.; float cu = step(.55, h1(pn * 1.7)) * smoothstep(-.2, .1, abs(g2.x) - .2); a = mix(vec3(.02, .022, .025), mix(vec3(.30, .20, .14), vec3(.20, .24, .26), h1(pn)) * (.6 + .4 * sin(z2.x * 70.)) * .6, cu * .6); a = mix(a, vec3(.30, .25, .19), .18 + .25 * smoothstep(.45, .7, n3)); m = .55 * (1. - cu * .5); a += vec3(.13, .14, .15) * m; r = .10 + .25 * n3; spec = .7; up.xy = (vec2(h1(pn * 3.), h1(pn * 5.)) - .5) * .07; ao = mix(.6, 1., sh); glow = step(.55, h1(hh * 77. + seed)) * step(.03, mull) * mix(.3, 1., smoothstep(-.65, .65, z2.y)) * mix(1., .4, smoothstep(.35, .55, abs(g2.x)) * step(.5, h1(hh * 5.))); }
								float ba = abs(fract(z1.x * 8. + .5) - .5) / 8.; if (kind < .62 && abs(z1.x) < ww && h1(hh * 19.) < .7) { float bk = line(ba, .008); a = mix(a, vec3(.05, .045, .04), bk); m *= 1. - bk; glow *= 1. - bk * .9; }     // iron bars
							}
						}
					}
				}
			}
		} else if (w.y >= H && st != 5) { a = mix(a, vec3(.52, .47, .40), (1. - smoothstep(.05, .07, abs(w.y - H - .85))) * .5); if (pinkish) { float s = abs(fract(w.x / .9) - .5); float ho = step(.36, s) * step(H + .2, w.y) * step(w.y, H + .7); a *= mix(1., .42 + .3 * smoothstep(H + .6, H + .2, w.y), ho); } }
		nn.xy = clamp((nn.xy - .5) * 1.5 + .5 + up.xy * vec2(1., -1.), 0., 1.);
	}
	ALBEDO = clamp(a, 0., .9) * mix(1., ao, .55); AO = ao; AO_LIGHT_AFFECT = .35; ROUGHNESS = r; METALLIC = m; SPECULAR = spec; NORMAL_MAP = nn; NORMAL_MAP_DEPTH = 1.; EMISSION = mix(vec3(1., .62, .30), vec3(1., .84, .6), h1(floor(UV.x / 3.) + seed * 9.)) * glow * night * .9;
}
