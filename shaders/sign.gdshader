shader_type spatial;
#include "look.gdshaderinc"
uniform sampler2D signs : source_color, filter_linear_mipmap_anisotropic;
global uniform float night;
varying flat vec2 cell;
void vertex() { cell = floor(vec2(h1(INSTANCE_CUSTOM.b * 13.) * 4., h1(INSTANCE_CUSTOM.b * 5. + 3.) * 32.)); if (INSTANCE_CUSTOM.g < .01) cell.x = 3.; }
void fragment() { ALBEDO = texture(signs, (vec2(UV.x, 1. - UV.y) + cell) / vec2(4., 32.)).rgb; ROUGHNESS = .6; EMISSION = ALBEDO * night * .7; }
