// what paint, metal, rubber and glass of all vehicles share: dust that sits low, on flat tops and in patches
global uniform float night;
float h31(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
const vec3 DUST = vec3(.27, .21, .145);
float dust(vec3 p, float up, float s) { float n = vn(p * 1.9 + s * 40.) * .68 + vn(p * 17. + s * 9.) * .32, y = p.y + (n - .5) * .22; return clamp(smoothstep(.62, .10, y) * .50 + smoothstep(1.0, .3, y) * .14 * n + smoothstep(.55, .98, up) * n * .22, 0., .85); }
