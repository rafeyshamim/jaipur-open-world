shader_type spatial;
// leaves on cards: light shines through, density stays the same far away, crown normals and inner shade come from the mesh (tools/trees.py)
render_mode cull_disabled, diffuse_burley;
uniform sampler2D tex : source_color, filter_linear_mipmap;
varying flat vec3 tone;
float h2(vec2 p) { return fract(sin(dot(p, vec2(12.99, 78.23))) * 43758.55); }
void vertex() {
	vec3 w0 = (MODEL_MATRIX * vec4(0., 0., 0., 1.)).xyz; float a = h2(floor(w0.xz * 3.1)), b = h2(floor(w0.zx * 2.3) + 7.); float up = smoothstep(1.2, 7., VERTEX.y);
	tone = mix(vec3(.74, .92, .86), vec3(1., 1., .74), a) * mix(.84, 1.1, b);
	// slow sway of the whole crown, small quick flutter of every twig
	float t = TIME * .9 + w0.x * .13 + w0.z * .09, f = TIME * 3.1 + dot(VERTEX, vec3(2.3, 1.7, 2.9)) + w0.x; VERTEX += vec3(sin(t), 0., cos(t * .8)) * .06 * up + vec3(sin(f), sin(f * 1.3) * .6, cos(f * .9)) * .014 * smoothstep(.2, 2.5, VERTEX.y);
}
void fragment() {
	vec4 t = texture(tex, UV); vec2 px = fwidth(UV) * vec2(textureSize(tex, 0)); float lod = max(0., log2(max(px.x, px.y)));
	float edge = abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), VIEW));      // cards seen from the side would look like spikes
	if (t.a * (1. + lod * .18) < mix(1.05, .42, smoothstep(.05, .30, edge))) discard;
	vec3 c = t.rgb * COLOR.rgb * tone; float g = dot(c, vec3(.3, .6, .1)); c = mix(vec3(g), c, .95) * vec3(.94, 1., .90);      // dust of the dry winter
	ALBEDO = c * 1.15; ROUGHNESS = .78; SPECULAR = .14; BACKLIGHT = c * vec3(1.2, 1.35, .45); AO = clamp(COLOR.g * 1.3, 0., 1.); AO_LIGHT_AFFECT = .3;
	if (!FRONT_FACING) NORMAL = -NORMAL;      // the crown normal always points out of the crown
}
