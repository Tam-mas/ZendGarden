// Rain, settled snow, autumn and winter. One world-space pattern continues
// through sculpted meshes, paving, planting margins and the valley floor.
global uniform vec4 garden_weather;

float garden_drift(vec2 p) {
 vec2 q=mat2(vec2(.8,.6),vec2(-.6,.8))*p;
 return .5+.23*sin(q.x*.71+sin(q.y*.38))+.17*sin(q.y*1.31+sin(q.x))
        +.10*sin(q.x*3.7+q.y*4.1);
}
vec3 meadow_tone(vec3 grass,float drift) {
 vec3 straw=vec3(1.39,.94,.61);
 vec3 dormant=vec3(1.09,.90,.79);
 vec3 season=mix(vec3(1.),straw,garden_weather.z);
 season=mix(season,dormant,garden_weather.w);
 return grass*mix(vec3(.82,.94,.82),vec3(1.15,1.05,.97)*season,drift);
}
float powder_cover(float drift,float grain) {
 return smoothstep(.04,.85,garden_weather.y*(.62+.44*drift+.24*grain));
}
vec3 garden_finish(vec3 base,float powder,float grain) {
 vec3 damp=base*(1.-garden_weather.x*.25);
 return mix(damp,vec3(.79,.86,.94)*(.84+grain*.24),powder);
}
