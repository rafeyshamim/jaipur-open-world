shader_type spatial;
#include "look.gdshaderinc"
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform float night;
varying vec4 v; varying flat vec4 k; varying vec3 p; varying flat float far;
void vertex() { v = COLOR; k = INSTANCE_CUSTOM; p = VERTEX; }
void fragment() {
	vec3 a = v.rgb; float r = .75; int st = int(k.g * 16. + .5); float n = texture(noise, p.xy / 2. + p.zy / 3. + k.b).r;
	if (v.a > .4 && v.a < .6) { a = wall_colour(k.g < .06 ? 3 : st > 5 ? 3 : st, k.r) * .97; r = .9; }
	else if (v.a > .2 && v.a < .3) { float q = floor(k.b * 97. + p.x * .3 + floor(p.y * 2.) * 1.7); vec3 c[7] = vec3[7](vec3(.62, .06, .08), vec3(.80, .36, .04), vec3(.07, .24, .42), vec3(.76, .55, .08), vec3(.08, .34, .20), vec3(.55, .07, .32), vec3(.72, .66, .55)); a = c[int(h1(q) * 6.99)] * (.8 + .25 * sin(p.x * 25.) * .3); r = .95; }
	vec3 em = vec3(0.);
	if (v.a > .7 && v.a < .8) {                       // window glass: dark and shiny by day, a lit room with curtains by night
		float on = step(.42, h1(k.b * 91. + k.a * 37.)), cu = smoothstep(.18, .30, abs(p.x)) * step(.5, h1(k.b * 13.)); vec3 c = mix(vec3(1., .66, .34), h1(k.a * 71.) < .3 ? vec3(.75, .88, 1.) : vec3(1., .8, .52), h1(k.b * 7.));
		em = c * on * night * mix(.35, 1.25, smoothstep(.8, 2.3, p.y)) * mix(1., .42, cu) * (.7 + .5 * n); a = mix(a * .6, vec3(.30, .24, .20), cu * .35); r = .07;
	}
	EMISSION = v.a > .7 && v.a < .8 ? em : v.a < .1 ? a * (.15 + night * 5.) : vec3(0.);
	ALBEDO = a * (.78 + .4 * n); ROUGHNESS = max(max(a.r, a.g), a.b) < .03 && v.a > .9 ? .25 : r; SPECULAR = .4;
}
