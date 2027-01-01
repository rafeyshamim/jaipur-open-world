shader_type spatial;
#include "look.gdshaderinc"
// the famous places: UV is in metres (v goes down), weather follows the place in the world, the height and the way a face looks
uniform sampler2DArray col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray arm : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 paint = vec3(.5); uniform float lay = 2.; uniform float size = 3.; uniform int kind = 0;      // kind 0 stone or plaster, 1 painted wood, 2 glass
uniform float wear = 1.; uniform bool rubble = false; global uniform float night;      // rubble: small stones show where the plaster is gone
varying vec3 wp; varying vec3 wn;
void vertex() { wp = mat3(MODEL_MATRIX) * VERTEX; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
float ns(vec2 q) { return texture(noise, q).r; }
float tw(vec2 p1, vec2 p2, vec2 x1, vec2 y1, vec2 x2, vec2 y2, vec2 b, float s, float o) { return textureGrad(noise, p1 / s + o, x1 / s, y1 / s).r * b.x + (b.y > .02 ? textureGrad(noise, p2 / s + o, x2 / s, y2 / s).r * b.y : 0.); }
void fragment() {
	// the noise lies on the two sides a face looks to most: two reads instead of three
	vec3 N = normalize(wn), A = abs(N), gx = dFdx(wp), gy = dFdy(wp); ivec3 i1 = A.x > A.y && A.x > A.z ? ivec3(0, 2, 1) : A.y > A.z ? ivec3(1, 0, 2) : ivec3(2, 0, 1), i3 = A.x < A.y && A.x < A.z ? ivec3(0, 2, 1) : A.y < A.z ? ivec3(1, 0, 2) : ivec3(2, 0, 1); int im = 3 - i1.x - i3.x; ivec3 i2 = im == 0 ? ivec3(0, 2, 1) : im == 1 ? ivec3(1, 0, 2) : ivec3(2, 0, 1); vec2 bw = clamp((vec2(A[i1.x], A[i2.x]) - .5773) / .4227, 0., 1.); bw = bw.x + bw.y < .01 ? vec2(.5) : bw / (bw.x + bw.y);
	vec2 p1 = vec2(wp[i1.y], wp[i1.z]), p2 = vec2(wp[i2.y], wp[i2.z]), x1 = vec2(gx[i1.y], gx[i1.z]), y1 = vec2(gy[i1.y], gy[i1.z]), x2 = vec2(gx[i2.y], gx[i2.z]), y2 = vec2(gy[i2.y], gy[i2.z]); float dist = length(VERTEX), close = 1. - smoothstep(14., 40., dist); float n = tw(p1, p2, x1, y1, x2, y2, bw, 17., 0.), n2 = tw(p1, p2, x1, y1, x2, y2, bw, 3.7, .37), n3 = tw(p1, p2, x1, y1, x2, y2, bw, .9, .71); vec2 uv = UV; float along = dot(wp, normalize(vec3(-N.z, 0., N.x) + vec3(1e-4, 0., 0.))); float wall = smoothstep(.6, .3, abs(N.y));
	vec3 a, nn = vec3(.5, .5, 1.); float r = .9, m = 0., ao = 1., sp = .3, glow = 0.;
	if (kind == 2) {                                  // old glass in small panes: each hangs a little differently
		vec2 g = uv / vec2(.24, .30), id = floor(g), f = abs(fract(g) - .5); float px = max(fwidth(g.x), fwidth(g.y)), bar = smoothstep(.45 - px, .45 + px * .2, max(f.x, f.y)) * (1. - smoothstep(.25, .7, px)); float k = h1(id.x * 1.7 + id.y * 5.3); nn.xy += (vec2(k, h1(k * 7.)) - .5) * .09 * (1. - smoothstep(.3, .8, px)) + (n3 - .5) * .06;
		float dust = .15 + .45 * smoothstep(.3, .75, n3 * .3 + n2 * .7); a = mix(paint * (.3 + .4 * k) + vec3(.012, .014, .016), vec3(.20, .165, .125), dust * .22); m = .38 * (1. - dust * .5); r = .08 + .35 * dust; sp = .7; a = mix(a, vec3(.13, .09, .06), bar); m *= 1. - bar; r = mix(r, .75, bar); glow = (1. - bar) * step(.45, n) * .35;
	} else if (kind == 1) {                           // old paint on wood: slats in the small windows, planks and battens in the gates
		bool gate = wp.y < 4.6 && wp.y > -1.; vec2 gv = (gate ? uv.yx : uv) / 1.4 + n * .3; float t = texture(col, vec3(gv, 10.)).g, sh = n2 * .6 + n3 * .4; nn = texture(nrm, vec3(gv, 10.)).rgb; vec3 fresh = mix(vec3(dot(paint, vec3(.33))), paint, .82) * (.8 + .9 * n), dead = mix(vec3(dot(paint, vec3(.4))), paint, .55) * 2.1 + .035; a = mix(fresh, dead, smoothstep(.38, .66, n * .6 + n2 * .4)); a *= .55 + 1.1 * t;
		float bare = smoothstep(.56, .80, sh * .75 + n * .2 + (.35 - t) * .55) * .8; a = mix(a, vec3(.13, .105, .08) * (.4 + 1.8 * t), bare); r = mix(.62, .92, bare) + .1 * n3;
		if (gate) { float px = fwidth(uv.x) / .17, e = abs(fract(uv.x / .17) - .5); a *= 1. - .65 * smoothstep(.44 - px, .47, e) * (1. - smoothstep(.4, 1., px)); float q = abs(fract(uv.y / 1.05) - .5); float ba = step(.43, q); a *= mix(1., 1.18, ba); a *= 1. - .5 * smoothstep(.405, .43, q) * (1. - ba); nn.y += (smoothstep(.41, .43, q) - smoothstep(.43, .45, q)) * .3; a = mix(a, vec3(.34, .24, .16), smoothstep(1.1, 0., wp.y + n3 - .5) * .45); ao = .8; }
		else { float g = uv.y / .062, px = fwidth(g), s = fract(g), k = 1. - smoothstep(.35, .9, px); a *= mix(.74, .32 + .85 * (1. - s), k); nn.y += (s - .5) * .7 * k; ao = .75; }
	} else {
		vec2 tv = uv / size + (n - .5) * .16; vec3 t = texture(col, vec3(tv, lay)).rgb, f = texture(arm, vec3(tv, lay)).rgb, mean = textureLod(col, vec3(.5, .5, lay), 9.).rgb; nn = texture(nrm, vec3(tv, lay)).rgb; float lum = dot(t, vec3(.33)) / dot(mean, vec3(.33)); a = paint * clamp(mix(t / mean, vec3(lum), .7), .35, 1.4); ao = mix(1., f.r, .85); r = clamp(f.g * .5 + .5, .72, 1.);
		vec2 fx = dFdx(uv) * 1.27, fy = dFdy(uv) * 1.27; if (close > 0.) nn.xy += (textureGrad(nrm, vec3(uv * 1.27, 13.), fx, fy).xy - .5) * close * .9;
		float big = n * .6 + n2 * .4, s = dot(a, vec3(.33)); a = mix(a, mix(vec3(s), a, .74) * 1.16, smoothstep(.46, .66, big) * .7 * wear); a = mix(a, a * vec3(.66, .60, .57), smoothstep(.52, .32, big) * .85 * wear); a *= .88 + .24 * n3;
		// new coats that do not quite match
		vec2 pc = vec2(along, wp.y) / vec2(4.7, 3.1); float ph = h1(floor(pc.x + .3 * n) * 3.1 + floor(pc.y + .4 * n2) * 7.7); a *= mix(1., mix(.88, 1.10, ph), wall * wear * .8);
		// rain: black streaks down the walls, black crust and dust on every top, soft shade below
		float s1 = ns(vec2(along * .55, wp.y * .02)), s2 = ns(vec2(along * 2.3, wp.y * .035)), run = smoothstep(.44, .68, s1 * .55 + s2 * .45) * smoothstep(.28, .50, n2 * .5 + n * .5) * wall; vec3 mould = vec3(.10, .088, .072); a = mix(a, mould + a * .22, run * .85 * wear);
		float top = smoothstep(.10, .60, N.y); a = mix(a, mix(vec3(.24, .175, .13), mould * 1.1, smoothstep(.42, .62, n2 * .6 + n3 * .4)), top * min(1., wear * (.60 + .4 * smoothstep(.35, .55, n)))); ao *= mix(1., .62, smoothstep(-.2, -.8, N.y)); a = mix(a, a * vec3(.80, .74, .70), smoothstep(-.2, -.8, N.y));
		// chipped paint shows the lime below
		float pe = n2 * .55 + n3 * .45 + smoothstep(1.8, 0., wp.y) * .05, pg = fwidth(pe) + .004, ch = lay < 3. || lay == 13. ? wear : 0., k1 = smoothstep(.665 - pg, .665 + pg, pe) * ch, k2 = smoothstep(.70 - pg, .70 + pg, pe) * ch; a = mix(a, mix(vec3(.50, .41, .32), paint * 1.05, .5) * (.6 + .4 * lum), k1 * .7); vec3 raw = vec3(.29, .235, .18); if (rubble && k2 > 0.) raw = mix(raw, paint * .75, .4) * (.55 + .45 * textureGrad(col, vec3(uv / 1.5, 9.), fx * .525, fy * .525).g / max(textureLod(col, vec3(.5, .5, 9.), 9.).g, .05)); a = mix(a, raw, k2 * .8); a *= 1. - .4 * (1. - smoothstep(0., .008 + pg, abs(pe - .665))) * close * ch;
		if (wp.y > -1.) { float low = smoothstep(1.3, 0., wp.y + (n2 - .5) * .9); a = mix(a, vec3(.36, .255, .17), low * .5 * wall); ao *= mix(1., .7, smoothstep(.4, 0., wp.y) * wall); }
		nn.xy = (nn.xy - .5) * 1.35 + .5;
	}
	ALBEDO = clamp(a, 0., .9) * mix(1., ao, .5); AO = ao; AO_LIGHT_AFFECT = .35; ROUGHNESS = clamp(r, .05, 1.); METALLIC = m; SPECULAR = sp; NORMAL_MAP = clamp(nn, 0., 1.); EMISSION = vec3(1., .68, .36) * glow * night;
}
