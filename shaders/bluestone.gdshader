shader_type spatial;

uniform sampler2D stone : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec4 stone_tint : source_color = vec4(.54,.55,.51,1.);
uniform vec4 joint_tint : source_color = vec4(.527,.501,.449,1.);
uniform bool stepping_stones=false;
#include "res://shaders/garden_weather.gdshaderinc"
#include "res://shaders/terrain_grain.gdshaderinc"
varying vec3 world;
varying vec3 up_axis;
void vertex() {
 world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 up_axis=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment() {
 vec2 p=world.xz;
 // Match the actual 480 mm courses and staggered stones in garden_paving.py.
 float row=floor(p.y/.48),course=mod(row,3.);
 float pitch=course<.5?.60:course<1.5?.90:1.20;
 float shift=course<.5?0.:course<1.5?.30:.45;
 vec2 tile=vec2((p.x-shift)/pitch,p.y/.48);
 vec2 cell=floor(tile);
 vec2 side=fract(tile)-.5;
 vec2 gap=(.5-abs(side))*vec2(pitch,.48);
 vec3 grain=ground_grain(p);
 float edge=min(gap.x,gap.y);
 float rim=max(0.,-path_offset(p));
 float view_width=max(.0005,length(fwidth(p))*.44);
 float chip=.016*max(0.,grain.b-.34)+.011*max(0.,grain.g-.53);
 float seam=stepping_stones?rim:edge;
 float joint=1.-smoothstep(.004+chip-view_width,.004+chip+view_width,seam);
 joint*=1.-smoothstep(.016,.068,view_width);
 float bevel=1.-smoothstep(.004,.024+chip,seam);
 // Random offsets per slab without mip seams along the saw cuts.
 vec2 offsets=fract(sin(vec2(dot(cell,vec2(13.71,79.23)),dot(cell,vec2(47.27,18.63))))*4375.1);
 vec2 uv=p/1.15;
 if(stepping_stones){
  uv+=world.y*vec2(.45,.74);
  offsets=vec2(.5);
 }
 vec2 dx=dFdx(uv),dy=dFdy(uv);
 vec3 pigment=textureGrad(stone,uv+offsets,dx,dy).rgb;
 vec3 relief_map=textureGrad(relief,uv+offsets,dx,dy).rgb;
 vec3 rock=pigment*stone_tint.rgb*mix(.78,1.08,offsets.x);
 rock*=mix(vec3(.84,.94,1.06),vec3(1.12,1.,.86),offsets.y);
 rock*=.94+.85*(grain.b-.5)+.32*(grain.g-.46);
 float border=1.-smoothstep(.02,.34,rim+.14*(grain.b-.5));
 float moss=smoothstep(.44,.65,texture(terrain_grain,p*.13).b+.31*(grain.g-.5));
 vec3 sand=joint_tint.rgb*(.22+.53*grain.g);
 rock=mix(rock*(1.-.26*bevel),sand,joint);
 rock=mix(rock,vec3(.107,.14,.047)*(.65+grain.r),moss*min(1.,joint*.72+border*.68));
 float wear=(1.-border)*(1.-bevel);
 float powder=powder_cover(garden_drift(p),grain.b)*mix(.81,.38,wear)*smoothstep(.22,.86,up_axis.y);
 ALBEDO=garden_finish(rock,powder,grain.b);
 ROUGHNESS=mix(.94-.19*wear-.36*garden_weather.x+.08*(grain.b-.5),.95,powder);
 SPECULAR=.32;
 // Tilt the face near worn edges. Fade bevels before they alias at distance.
 vec2 axis=gap.x<gap.y?vec2(sign(side.x),0.):vec2(0.,sign(side.y));
 float lip=bevel*(1.-joint)*(1.-smoothstep(.004,.025,view_width));
 if(!stepping_stones) NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(axis.x,0.,axis.y)*(.42*lip));
 NORMAL_MAP=relief_map;
 NORMAL_MAP_DEPTH=mix(.76,.22,powder)*(1.-.7*joint);
}
