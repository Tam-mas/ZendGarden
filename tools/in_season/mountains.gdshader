shader_type spatial;
render_mode cull_disabled;
uniform float snowline;
varying vec3 pos;
varying float slope;
void vertex() {
    pos = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    slope = (MODEL_NORMAL_MATRIX*NORMAL).y;
}
float rock(vec2 p) {
    return fract(sin(dot(p,vec2(24.65,17.36)))*1252.);
}
float detail(vec2 p) {
    vec2 i = floor(p), w = smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(rock(i),rock(i+vec2(1.,0.)),w.x),
               mix(rock(i+vec2(0.,1.)),rock(i+vec2(1.)),w.x),w.y);
}
void fragment(){
    vec2 p = vec2(pos.x+.37*pos.y,pos.y+pos.z*.26);
    float grain = detail(p*.46)*.54+detail(p*1.7)*.29+detail(p*5.1)*.17;
    float band = smoothstep(2.,8.,pos.y+grain*2.);
    vec3 stone = mix(vec3(.078,.15,.135),vec3(.29,.32,.37),band);
    float snow = smoothstep(snowline,snowline+3.,pos.y+grain*4.5+slope*3.);
    ALBEDO = mix(stone*(.52+grain*.68),vec3(.86,.9,.97),snow);
    ROUGHNESS = .94;
    SPECULAR = .02;
}
