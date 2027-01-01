shader_type spatial;
#include "look.gdshaderinc"
// parts fixed to houses and standing in the street. Colour alpha: 1 own colour, .75 glass, .5 wall colour, .25 cloth, 0 glows at night
uniform sampler2DArray col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform float night;
varying vec4 v; varying flat vec4 k; varying vec3 p; varying vec3 on;
void vertex() { v = COLOR; k = INSTANCE_CUSTOM; p = VERTEX; on = NORMAL; if (abs(NORMAL.y) > .7) { TANGENT = vec3(1., 0., 0.); BINORMAL = vec3(0., 0., 1.); } else { TANGENT = normalize(cross(vec3(0., 1., 0.), NORMAL)); BINORMAL = vec3(0., -1., 0.); } }
float ns(vec2 q) { return texture(noise, q).r; }
void fragment() {
	vec3 a = v.rgb, nn = vec3(.5, .5, 1.), em = vec3(0.); float r = .75, m = 0., sp = .35, ao = 1.; int st = int(k.g * 16. + .5); vec3 N = normalize(on); vec2 g = abs(N.y) > .7 ? p.xz : abs(N.x) > abs(N.z) ? p.zy : p.xy, go = g + vec2(k.b * 17., k.a * 29.); float n = ns(p.xy / 2. + p.zy / 3. + k.b), n2 = ns(go / 1.1), run = ns(vec2(go.x * 1.7, go.y * .06)), top = smoothstep(.4, .8, N.y), close = 1. - smoothstep(14., 30., length(VERTEX));
	float hi = max(max(a.r, a.g), a.b);
	if (v.a > .4 && v.a < .6) {                       // plaster like the wall behind
		a = wall_colour(k.g < .06 ? 3 : st > 5 ? 3 : st, k.r); vec3 t = texture(col, vec3(go / 2.3, 2.)).rgb; a *= mix(.62, 1.22, smoothstep(.08, .75, dot(t, vec3(.33)))); nn = texture(nrm, vec3(go / 1.6, 13.)).rgb; r = .92; float s = dot(a, vec3(.33)); a = mix(a, mix(vec3(s), a, .72) * 1.15, smoothstep(.45, .65, n) * .6);
		a = mix(a, vec3(.085, .078, .066) + a * .18, clamp(smoothstep(.52, .74, run * .7 + n2 * .3) * .7 * (1. - top) + top * smoothstep(.35, .65, n2) * .6, 0., .8)); float pe = n2 * .7 + n * .3; a = mix(a, vec3(.46, .375, .29), smoothstep(.655, .675, pe) * .8);
	} else if (v.a > .2 && v.a < .3) {                // cloth: folds, weave, a border, tie-dye dots or waves, faded by the sun
		float c1 = h1(floor(k.b * 97.) + floor(p.x * 3.3) * 2.3), c2 = h1(c1 * 19. + 2.); vec3 c[8] = vec3[8](vec3(.42, .035, .045), vec3(.58, .23, .035), vec3(.05, .13, .27), vec3(.55, .36, .07), vec3(.05, .20, .12), vec3(.38, .045, .19), vec3(.55, .49, .40), vec3(.24, .08, .06)); a = c[int(c1 * 7.99)]; vec3 b2 = c[int(c2 * 7.99)];
		float fold = sin(p.x * 34. + n * 7. + sin(p.y * 3.) * .8), way = h1(c1 * 3.3 + 5.); if (way < .45) { vec2 d = fract(g * 17.) - .5; a = mix(a, vec3(.62, .55, .42), (1. - smoothstep(.10, .20, length(d))) * close * .8); } else if (way < .75) a = mix(a, b2, smoothstep(.42, .58, abs(fract(g.y * 6. + sin(g.x * 22.) * .22) - .5) * 2.) * .8);
		a = mix(a, b2 * .9, step(.86, fract(p.y * 2.))); a = mix(a, vec3(dot(a, vec3(.33))) * 1.5, .16 + .18 * n); a *= (.70 + .32 * fold) * (.9 + .1 * sin(g.y * 900.) * close); nn.x += fold * .16; r = 1.; sp = .12; ao = .75 + .25 * fold;
	} else if (v.a > .7 && v.a < .8) {                // window glass: the sky in dusty panes by day, a lit room with curtains by night
		float lit = step(.42, h1(k.b * 91. + k.a * 37.)), cu = smoothstep(.18, .30, abs(p.x)) * step(.5, h1(k.b * 13.)); vec3 c = mix(vec3(1., .66, .34), h1(k.a * 71.) < .3 ? vec3(.75, .88, 1.) : vec3(1., .8, .52), h1(k.b * 7.));
		em = c * lit * night * mix(.35, 1.25, smoothstep(.8, 2.3, p.y)) * mix(1., .42, cu) * (.7 + .5 * n); float du = .12 + .5 * smoothstep(.3, .8, n2 * .4 + n * .6), pn = floor(p.x * 2.6) + floor(p.y * 1.7) * 7. + k.b * 31.; a = mix(vec3(.13, .14, .15), vec3(.30, .24, .20) * (.7 + .3 * sin(p.x * 60.)), cu * .45); a = mix(a * .8, vec3(.26, .22, .17), du * .4); m = .55 * (1. - du * .6) * (1. - cu * .4); r = .07 + .3 * du; sp = .7; nn.xy += (vec2(h1(pn), h1(pn * 3.)) - .5) * .06;
	} else if (v.a >= .1) {
		if (hi < .4 && a.b > a.r * 1.03 && a.b < a.r * 1.35 + .004) {      // steel and iron: dull zinc, rust in the corners
			float ru = smoothstep(.42, .80, n2 * .55 + run * .45 + (hi < .1 ? .05 : -.04)); a = mix(a * (1.05 + .5 * n), vec3(.15, .07, .036) * (.6 + .8 * n2), ru * .8); m = .75 * (1. - ru); r = mix(.38 + .25 * n2, .95, ru); sp = .5;
		} else if (a.r > a.b * 2.4 && hi < .2) {      // wood
			vec2 gr = abs(N.y) > .7 ? g : g.yx; vec3 t = texture(col, vec3(gr / 1.3 + k.b, 10.)).rgb; a *= .45 + 2.6 * t.g; nn = texture(nrm, vec3(gr / 1.3 + k.b, 10.)).rgb; a = mix(a, vec3(.19, .155, .12) * (.4 + 1.5 * t.g), smoothstep(.25, .85, n2 * .5 + run * .5 + (t.g - .3) * .5) * .5); r = .72 + .2 * n2;
		} else if (hi < .03) { r = .38 + .4 * n2; a += .012 * n2; }        // rubber, black plastic
		else {                                        // painted or bare: stained, chipped, dusty
			nn = mix(nn, texture(nrm, vec3(go / 1.6, 13.)).rgb, .7); a *= .60 + .45 * n; a = mix(a, a * vec3(.60, .54, .48), smoothstep(.50, .72, run * .6 + n2 * .4) * (1. - top) * .8); r = .62 + .3 * n2; a = mix(a, vec3(.27, .215, .16), smoothstep(.54, .72, n2 * .7 + n * .3) * .45 * step(.4, hi)); a = mix(a, vec3(.30, .235, .17), .10 + .12 * run);
		}
	}
	if (v.a > .3 && v.a < .7 || v.a > .9) { a = mix(a, vec3(.36, .28, .20), top * smoothstep(.25, .7, n2) * (hi < .03 ? .22 : .42)); r = mix(r, .95, top * .5); m *= 1. - top * .4; }      // dust lies on every top
	EMISSION = v.a > .7 && v.a < .8 ? em : v.a < .1 ? a * (.15 + night * 5.) : vec3(0.);
	ALBEDO = clamp(a, 0., .9); METALLIC = m; ROUGHNESS = r; SPECULAR = sp; AO = ao; NORMAL_MAP = clamp(nn, 0., 1.);
}
