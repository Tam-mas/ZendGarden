// Distances in metres from the outer paving boundary, negative inside.
// Both the soil and the stone sample the same verge through every junction.
uniform sampler2D path_distance : filter_linear_mipmap, repeat_disable;
uniform sampler2D terrain_grain : filter_linear_mipmap, repeat_enable;

float path_offset(vec2 p) {
 return (texture(path_distance,(p+vec2(20.,112.))/128.).r*255.-128.)/128.;
}

// The red channel holds short blades, green holds grit, blue holds mineral grain.
vec3 ground_grain(vec2 p) {
 vec3 fine=texture(terrain_grain,p*.78).rgb;
 vec3 coarse=texture(terrain_grain,mat2(vec2(.18,.14),vec2(-.14,.18))*p).rgb;
 return mix(fine,coarse,.36);
}

vec3 natural_floor(vec3 base,vec2 p,vec3 grain,float lawn) {
 float scatter=texture(terrain_grain,p*.047).b;
 float wear=path_offset(p)+.15*(grain.b-.5)+.33*(scatter-.5);
 float verge=1.-smoothstep(.015,.26,wear);
 float blades=mix(grain.g,grain.r,lawn);
 vec3 ground=base*clamp(.98+1.62*(blades-.46)+.9*(grain.b-.5),.44,1.64);
 ground*=mix(vec3(.85,.93,.79),vec3(1.23,1.06,.98),scatter);
 vec3 loam=vec3(.225,.159,.097)*(.46+grain.g*1.04);
 loam=mix(loam,vec3(.45,.39,.31),smoothstep(.62,.89,grain.g));
 ground=mix(ground,loam,verge*.81);
 return ground*mix(.61,1.,smoothstep(-.03,.09,wear));
}
