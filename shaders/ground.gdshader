shader_type spatial;
// every ground surface of a tile in one draw: CUSTOM0 = surface, grass, rock, town
uniform sampler2DArray col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform float wet;
varying vec4 c; varying vec3 p;
void vertex() { c = CUSTOM0; p = VERTEX; TANGENT = vec3(1., 0., 0.); BINORMAL = vec3(0., 0., 1.); }
vec3 tx(vec2 uv, float l) { return texture(col, vec3(uv, l)).rgb; }
void fragment() {
	int m = int(c.r * 255. + .5); vec2 w = p.xz; float n = texture(noise, w / 64.).r, n2 = texture(noise, w / 8. + .3).r, far = smoothstep(20., 140., length(VERTEX)); vec3 a; vec3 nn = vec3(.5, .5, 1.); float r = .92, d = .8;
	if (m == 0) {
		float g = smoothstep(.35, .75, c.g + (n2 - .5) * .7), k = smoothstep(.3, .7, c.b + (n2 - .5) * .5), t = smoothstep(.25, .6, c.a + (n - .5) * .5);
		vec2 u = w / 2.; vec3 e = tx(u, 0.); e = mix(e, tx(w / 16., 4.), far * .6); a = mix(vec3(dot(e, vec3(.33))), e, .72) * vec3(.94, .90, .83); a *= .78 + .4 * texture(noise, w / 128. + .6).r;
		a = mix(a, mix(tx(w / 4., 6.), tx(w / 37., 14.), far * .8) * vec3(.95, .88, .6), g * .8 * (1. - t)); a = mix(a, mix(tx(w / 8., 13.), tx(w / 53., 13.), far * .7), k * (1. - t)); a = mix(a, mix(tx(w / 4., 5.), tx(w / 4., 0.), .35 + .4 * n2) * vec3(.9, .85, .79), t); nn = texture(nrm, vec3(mix(w / 2., w / 8., k), k > .5 ? 13. : 0.)).rgb;
	} else if (m == 1 || m == 9 || m == 12) {
		vec2 u = w / 4.; a = mix(tx(u, 1.), tx(w / 16. + .37, 9.), .35) * .82; a *= .82 + .4 * n; a = mix(a, vec3(.42, .36, .29), smoothstep(.55, .85, n2) * .28); nn = texture(nrm, vec3(u, 1.)).rgb; r = .84;
		if (m != 1) { float wear = smoothstep(.38, .62, n2 * .7 + texture(noise, w * .9).r * .45); a = mix(a, m == 9 ? vec3(.74, .73, .69) : vec3(.8, .55, .1), wear * .82); r = .7; }
	} else if (m == 2) { vec2 u = w / 4.; a = mix(tx(u, 2.), tx(w / 4., 5.), smoothstep(.4, .65, n)) * vec3(.80, .77, .73); a = mix(a, tx(w / 2., 0.), smoothstep(.3, 1., n2) * .3); nn = texture(nrm, vec3(u, 2.)).rgb; }
	else if (m == 5) { a = tx(vec2(w.x + w.y, p.y * 2.) / 2., 5.); vec3 q = c.a > .5 ? (c.g > .5 ? vec3(.75, .55, .08) : vec3(.05)) : (c.g > .5 ? vec3(.7) : vec3(.32, .28, .25)); a = mix(a, q, .55 * smoothstep(.75, .35, n2)); }
	else { float s = m == 6 ? 4. : m == 8 ? 2. : 2.; a = tx(w / s, float(m)); nn = texture(nrm, vec3(w / s, float(m))).rgb; a *= .85 + .3 * n; if (m == 3) { a = mix(a, tx(w / 2., 15.), .55) * vec3(1., .92, .86); } if (m == 6) { a *= vec3(.8, .85, .62); } }
	a *= .9 + .2 * n; float puddle = wet * smoothstep(.55, .7, n) * step(.95, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz).y); a *= mix(1., .55, wet * .8);
	ALBEDO = a; ROUGHNESS = mix(mix(r, .55, wet), .04, puddle); SPECULAR = .4; NORMAL_MAP = mix(nn, vec3(.5, .5, 1.), puddle); NORMAL_MAP_DEPTH = d * (1. - far);
}
