shader_type spatial;
render_mode cull_disabled;
#include "car.gdshaderinc"
// cotton: matt, with threads near the camera, soft creases, lighter fuzz at the edges and a bit of light through it
uniform sampler2D tex : source_color, filter_linear_mipmap; uniform vec3 tint : source_color = vec3(1.); uniform float seed = 0.;
void fragment() {
	vec3 t = texture(tex, UV).rgb * tint; vec2 q = UV * 620.; float px = max(length(dFdx(q)), length(dFdy(q))), near = smoothstep(2.2, .5, px); vec2 th = vec2(sin(q.x * 3.14159), sin(q.y * 3.14159)); float over = th.x * th.y;
	float h = vn(vec3(UV * vec2(17., 9.) + seed * 30., seed)) * .65 + vn(vec3(UV * vec2(38., 21.), seed + 3.)) * .35;      // creases
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX), r1 = cross(dy, NORMAL), r2 = cross(NORMAL, dx); float det = dot(dx, r1); vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2) * .016; NORMAL = normalize(abs(det) * NORMAL - g);
	if (near > 0.) NORMAL = normalize(NORMAL + (TANGENT * cos(q.x * 3.14159) + BINORMAL * cos(q.y * 3.14159)) * .12 * near);
	ALBEDO = t * (.80 + .28 * h) * (1. + over * .16 * near); ROUGHNESS = .94; SPECULAR = .18; RIM = .22; RIM_TINT = .7; BACKLIGHT = t * .10;
}
