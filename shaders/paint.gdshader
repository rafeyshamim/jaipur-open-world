shader_type spatial;
// parked vehicles: every one gets its own colour
varying flat vec3 c;
void vertex() { vec3 p[10] = vec3[10](vec3(.72), vec3(.55, .56, .58), vec3(.06, .06, .07), vec3(.36, .02, .02), vec3(.03, .07, .22), vec3(.70, .68, .62), vec3(.16, .17, .18), vec3(.02, .16, .14), vec3(.50, .22, .02), vec3(.26, .20, .13)); c = p[int(INSTANCE_CUSTOM.r * 9.99)]; }
void fragment() { ALBEDO = c * mix(1., .75, UV.y * 0.); ROUGHNESS = .32; METALLIC = .15; SPECULAR = .6; CLEARCOAT = .5; }
