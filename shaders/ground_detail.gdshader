shader_type spatial;
uniform sampler2D earth : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float texture_scale = .72;
uniform bool is_lawn=false;
uniform float broad_mix = .32;
#include "res://shaders/garden_weather.gdshaderinc"
#include "res://shaders/terrain_grain.gdshaderinc"
varying vec3 world;
void vertex(){world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;}
void fragment(){
 vec2 p=world.xz;
 vec3 close=texture(earth,p*texture_scale).rgb;
 vec3 broad=texture(earth,mat2(vec2(.73,.68),vec2(-.68,.73))*p*.113+vec2(.37,.19)).rgb;
 float flecks=texture(earth,p*3.7).r;
 ALBEDO=mix(close,broad,broad_mix)*mix(.88,1.12,flecks)*tint.rgb;
 ROUGHNESS=clamp(.82+flecks*.18,0.,1.);
 NORMAL_MAP=texture(relief,p*texture_scale).rgb;
 float drift=garden_drift(p);
 if(is_lawn) ALBEDO=meadow_tone(ALBEDO,drift);
 vec3 grain=ground_grain(world.xz);
 ALBEDO=natural_floor(ALBEDO,world.xz,grain,is_lawn?1.:0.);
 NORMAL_MAP.xy=clamp(NORMAL_MAP.xy+vec2(grain.g-.46,grain.b-.5)*.52,vec2(.06),vec2(.94));
 float powder=powder_cover(drift,flecks)*(is_lawn?1.:.53);
 ALBEDO=garden_finish(ALBEDO,powder,flecks);
 ROUGHNESS=mix(ROUGHNESS-.3*garden_weather.x,.94,powder);
 NORMAL_MAP_DEPTH=mix(.55,.2,powder);
}
