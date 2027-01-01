shader_type spatial;
#include "car.gdshaderinc"
// head and tail lamps: ribbed lens over a bright bowl, seen deeper than the glass
uniform vec3 c = vec3(1., .93, .75); uniform float lit = 1.; varying vec3 p; varying vec3 n;
void vertex() { p = VERTEX; n = NORMAL; }
void fragment() {
	vec3 vw = normalize((inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(VIEW, 0.)).xyz), q = p - vw * .035; float red = step(c.g, .3), rib = .5 + .5 * sin(q.x * 190.), bowl = vn(q * 34.), e = pow(clamp(dot(NORMAL, VIEW), 0., 1.), 1.5);
	vec3 a = red > .5 ? c * mix(.22, .75, rib * .5 + bowl * .5) : vec3(.62, .64, .66) * mix(.18, 1., bowl * .65 + rib * .35) * mix(.5, 1., e); ALBEDO = a; METALLIC = red > .5 ? 0. : .55; ROUGHNESS = .22; SPECULAR = .6; CLEARCOAT = 1.; CLEARCOAT_ROUGHNESS = .03; EMISSION = c * (.03 + night * 5.) * lit * mix(.7, 1.2, bowl);
}
