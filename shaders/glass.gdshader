shader_type spatial;
render_mode depth_draw_opaque;
#include "car.gdshaderinc"
// car windows: dark tint, mirror of the sky at flat angles, a thin film of dust with wiper-clean middle
varying vec3 p;
void vertex() { p = VERTEX; }
void fragment() { float f = pow(1. - clamp(dot(NORMAL, VIEW), 0., 1.), 4.), d = (.10 + .30 * vn(p * 5.)) * smoothstep(1.35, .7, p.y); ALBEDO = mix(vec3(.006, .009, .009), DUST, d * .10); ROUGHNESS = .03 + d * .10; SPECULAR = .5; ALPHA = mix(clamp(.88 + .12 * f, 0., 1.), .05 + .12 * f + .10 * d, smoothstep(2.1, 1.3, length(VERTEX)));      // clear for whoever sits inside
}
