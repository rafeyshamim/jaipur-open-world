shader_type spatial;
// blades and small stones on one 8 m square: placed, thinned out and moved here, see scripts/grass.gd
render_mode cull_disabled;
#include "earth.gdshaderinc"
uniform sampler2DArray road : filter_linear, repeat_disable; uniform sampler2D noise : filter_linear_mipmap, repeat_enable; uniform float stone = 0.;
instance uniform vec4 h; instance uniform float slot = 0.;
varying vec3 tint; varying float up;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec2 w = o.xz, f = fract(w / 8. + 1e-5), t = mod(w, 256.); vec4 cd = INSTANCE_CUSTOM; float d = distance(CAMERA_POSITION_WORLD.xz, w), g = textureLod(road, vec3(t / 256., slot), 0.).g; vec4 e = earth_mix(noise, mod(w, 1024.), 0.);
	float y = f.x >= f.y ? h.x + (h.y - h.x) * f.x + (h.w - h.y) * f.y : h.x + (h.w - h.z) * f.x + (h.z - h.x) * f.y;
	float s = stone > .5 ? step(.1, g) * step(cd.x, .12 + .8 * max(e.y, .7 - g)) * mix(.012, .05, cd.y * cd.y * cd.y * cd.y) * smoothstep(20., 14., d) : smoothstep(cd.x - .1, cd.x + .25, g * (1. - .85 * e.y) * (.72 + .6 * e.w)) * (cd.w > .2214 ? smoothstep(8., 4.5, d) : smoothstep(39. - 70. * cd.w, 16., d) * (1. + .35 * smoothstep(4., 9., d))) * (.55 + .9 * e.w * cd.z + .35 * e.x);
	up = UV.y; VERTEX *= s; if (stone > .5) { VERTEX.y *= .55 + .4 * cd.z; VERTEX.x *= .7 + .7 * cd.x; NORMAL = normalize(mix(NORMAL, vec3(0., 1., 0.), .55)); VERTEX.y -= .1 * s; } else { vec2 b = vec2(textureLod(noise, w / 26. + TIME * .05, 0.).r - .45, sin(TIME * 2.3 + w.x * 1.7 + w.y) * .06); VERTEX.xz += (transpose(mat3(MODEL_MATRIX)) * vec3(b.x, 0., b.y)).xz * .22 * UV.y * UV.y * s; VERTEX.xz *= 1. + d * .02 * (1. - UV.y); }
	VERTEX.y += (y - (stone > .5 ? 0. : .004)) / length(MODEL_MATRIX[1].xyz);
	tint = stone > .5 ? mix(vec3(.30, .23, .17), vec3(.42, .38, .33), cd.z) * (.7 + .5 * cd.y) : mix(STRAW * 1.25, GREEN * 1.2, clamp(e.x * .9 + (cd.y - .5) * .7, 0., 1.)) * e.z * (.8 + .4 * fract(UV.x * 7.3 + cd.z));
}
void fragment() { ALBEDO = tint * (stone > .5 ? 1. : mix(.38, 1.2, up)); ROUGHNESS = .85; SPECULAR = .2; if (stone < .5) BACKLIGHT = tint * .35 * up; if (!FRONT_FACING) NORMAL = -NORMAL; }
