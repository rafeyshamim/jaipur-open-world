shader_type spatial;
// far land under and beyond the detailed tiles
uniform sampler2D pic : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D mask : filter_nearest; uniform sampler2D noise : filter_linear_mipmap, repeat_enable; uniform vec4 area;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() { vec2 u = (w.xz - area.xy) / area.zw; if (texture(mask, u).r > .5) discard; ALBEDO = texture(pic, u).rgb * (.8 + .4 * texture(noise, w.xz / 90.).r) * .85; ROUGHNESS = 1.; SPECULAR = .1; }
