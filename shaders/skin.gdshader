shader_type spatial;
#include "car.gdshaderinc"
// skin: light goes a little way in and comes out red at the edge of the shade; oily and dry places, fine pores near the camera
uniform sampler2D tex : source_color, filter_linear_mipmap;
void fragment() {
	vec3 t = texture(tex, UV).rgb; float n = vn(vec3(UV * 60., 1.)), px = length(fwidth(UV)), near = smoothstep(.0016, .0004, px); vec2 e = vec2(h31(vec3(floor(UV * 900.), 2.)), h31(vec3(floor(UV * 900.), 5.))) - .5;
	ALBEDO = t * (.94 + .12 * n); NORMAL = normalize(NORMAL + (TANGENT * e.x + BINORMAL * e.y) * .10 * near); ROUGHNESS = .46 + .16 * n; SPECULAR = .38; BACKLIGHT = t * vec3(.24, .08, .05);
}
